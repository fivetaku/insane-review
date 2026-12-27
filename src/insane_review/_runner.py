"""Detached job runner: runs the engine, then records its exit code in <job_dir>/rc.

Started by jobs.start() with start_new_session=True so it outlives the MCP server.
Usage: python _runner.py <job_dir> <engine> [engine args...]
"""
from __future__ import annotations

import os
import signal
import subprocess
import sys
from pathlib import Path


def main() -> int:
    job_dir = Path(sys.argv[1])
    cmd = [sys.executable, sys.argv[2], *sys.argv[3:]]
    os.umask(0o077)
    out = open(job_dir / "stdout", "ab")
    err = open(job_dir / "stderr", "ab")
    cwd = os.environ.get("INSANE_REVIEW_JOB_CWD") or None
    try:
        child = subprocess.Popen(cmd, stdout=out, stderr=err, stdin=subprocess.DEVNULL, cwd=cwd)
    except OSError as e:
        err.write(f"runner: cannot start engine: {e}\n".encode())
        err.flush()
        _write_rc(job_dir, 127)
        return 127

    def _forward(signum, _frame):
        try:
            child.send_signal(signum)
        except OSError:
            pass

    for name in ("SIGTERM", "SIGHUP"):  # Windows has no SIGHUP
        if hasattr(signal, name):
            signal.signal(getattr(signal, name), _forward)
    rc = child.wait()
    _write_rc(job_dir, rc)
    return 0


def _write_rc(job_dir: Path, rc: int) -> None:
    tmp = job_dir / "rc.tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(str(rc))
    os.replace(tmp, job_dir / "rc")


if __name__ == "__main__":
    sys.exit(main())
