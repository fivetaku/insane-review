"""File-backed job store. State survives MCP server restarts.

Layout: <jobs_dir>/<job_id>/{meta.json, prompt.txt, stdout, stderr, rc}
(dir 0700, files 0600). One running job at a time (the 9222 browser is shared).
"""
from __future__ import annotations

import errno
import json
import os
import subprocess
import sys
import time
import uuid
from pathlib import Path
from typing import Any, Optional

from .engine import engine_path

try:
    import fcntl
except ImportError:  # Windows
    fcntl = None
    import msvcrt

TAIL_BYTES = 2000
RESULT_MAX_BYTES = 2_000_000
CHECK_ENV_TIMEOUT = 90
ENV_HINT = (
    "Launch the browser with remote debugging: add --remote-debugging-port=9222 to its command "
    "(on macOS, e.g. `open -a Comet --args --remote-debugging-port=9222`), "
    "log into chatgpt.com in it, then retry."
)


def jobs_dir() -> Path:
    d = Path(os.environ.get("INSANE_REVIEW_JOBS_DIR") or Path.home() / ".insane-review" / "jobs").expanduser()
    d.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(d, 0o700)
    return d


def _lock(fd: int) -> None:
    """Wait until this process holds the lock. Closing fd releases it."""
    if fcntl:
        fcntl.flock(fd, fcntl.LOCK_EX)
        return
    while True:  # msvcrt gives up after about 10 seconds; keep waiting as flock does
        try:
            msvcrt.locking(fd, msvcrt.LK_LOCK, 1)
            return
        except OSError as e:
            if e.errno not in (errno.EDEADLK, errno.EACCES):
                raise


def _pid_alive_win(pid: int) -> bool:
    """os.kill(pid, 0) sends Ctrl+C on Windows instead of probing, so open the process and look."""
    import ctypes
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.OpenProcess.restype = ctypes.c_void_p
    handle = k32.OpenProcess(0x1000, False, int(pid))  # PROCESS_QUERY_LIMITED_INFORMATION
    if not handle:
        return ctypes.get_last_error() == 5  # access denied means it is running
    code = ctypes.c_ulong()
    k32.GetExitCodeProcess(ctypes.c_void_p(handle), ctypes.byref(code))
    k32.CloseHandle(ctypes.c_void_p(handle))
    return code.value == 259  # STILL_ACTIVE


def _pid_alive(pid: int) -> bool:
    if os.name == "nt":
        return _pid_alive_win(pid)
    try:  # reap if it is our own finished child, otherwise kill(0) sees a zombie
        os.waitpid(pid, os.WNOHANG)
    except (ChildProcessError, OSError):
        pass
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def _read(p: Path) -> Optional[str]:
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def _tail(p: Path, n: int = TAIL_BYTES) -> str:
    try:
        with open(p, "rb") as f:
            f.seek(0, os.SEEK_END)
            size = f.tell()
            f.seek(max(0, size - n))
            return f.read().decode("utf-8", errors="replace")
    except OSError:
        return ""


def _meta(job_id: str) -> Optional[dict]:
    if not job_id or "/" in job_id or job_id.startswith("."):
        return None
    raw = _read(jobs_dir() / job_id / "meta.json")
    try:
        return json.loads(raw) if raw else None
    except ValueError:
        return None


def _exit_code(d: Path) -> Optional[int]:
    raw = (_read(d / "rc") or "").strip()
    return int(raw) if raw.lstrip("-").isdigit() else None


def job_state(job_id: str) -> dict[str, Any]:
    meta = _meta(job_id)
    if meta is None:
        return {"job_id": job_id, "state": "unknown", "error": "no such job"}
    d = jobs_dir() / job_id
    elapsed = round(time.time() - meta["started_at"], 1)
    rc = _exit_code(d)
    alive = rc is None and _pid_alive(meta["pid"])
    if rc is None and not alive:
        rc = _exit_code(d)  # it may have finished between the two looks above
    if rc is not None:
        state = "done" if rc == 0 else "failed"
        return {"job_id": job_id, "state": state, "rc": rc, "elapsed_s": elapsed,
                "stderr_tail": _tail(d / "stderr")}
    if alive:
        return {"job_id": job_id, "state": "running", "elapsed_s": elapsed,
                "stderr_tail": _tail(d / "stderr")}
    return {"job_id": job_id, "state": "failed", "rc": None, "elapsed_s": elapsed,
            "error": "runner process died without recording an exit code",
            "stderr_tail": _tail(d / "stderr")}


def _running_job() -> Optional[str]:
    root = jobs_dir()
    for d in sorted(root.iterdir()):
        if d.is_dir() and (d / "meta.json").exists() and job_state(d.name)["state"] == "running":
            return d.name
    return None


def _private_write(p: Path, text: str) -> None:
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(text)


def start(prompt: str, target: Optional[str] = None, include: Optional[str] = None,
          ignore: Optional[str] = None, model: Optional[str] = None,
          max_wait: Optional[int] = None, force_answer_after: Optional[int] = None) -> dict[str, Any]:
    if not prompt or not prompt.strip():
        return {"ok": False, "error": "prompt is empty"}
    try:
        engine = engine_path()
    except FileNotFoundError as e:
        return {"ok": False, "error": str(e)}
    root = jobs_dir()
    lock_fd = os.open(root / ".lock", os.O_WRONLY | os.O_CREAT, 0o600)
    try:
        _lock(lock_fd)
        busy = _running_job()
        if busy:
            return {"ok": False, "error": "another review is already running (one at a time: the 9222 browser is shared)",
                    "job_id": busy}
        job_id = time.strftime("%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:6]
        d = root / job_id
        d.mkdir(mode=0o700)
        _private_write(d / "prompt.txt", prompt)
        for name in ("stdout", "stderr"):
            _private_write(d / name, "")
        args = ["--council", "--prompt-file", str(d / "prompt.txt")]
        for flag, val in (("--target", target), ("--include", include), ("--ignore", ignore),
                          ("--model", model), ("--max-wait", max_wait),
                          ("--force-answer-after", force_answer_after)):
            if val is not None and val != "":
                args += [flag, str(val)]
        env = dict(os.environ)
        if target and Path(target).expanduser().is_dir():
            env["INSANE_REVIEW_JOB_CWD"] = str(Path(target).expanduser())
        proc = subprocess.Popen(
            # By path, not `-m`: `-m` searches the current (user's project) folder first.
            [sys.executable, str(Path(__file__).with_name("_runner.py")), str(d), str(engine), *args],
            start_new_session=True, stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env,
        )
        meta = {"job_id": job_id, "pid": proc.pid, "started_at": time.time(),
                "engine": str(engine), "args": args}
        _private_write(d / "meta.json", json.dumps(meta))
        return {"ok": True, "job_id": job_id}
    finally:
        os.close(lock_fd)


def result(job_id: str) -> dict[str, Any]:
    st = job_state(job_id)
    if st["state"] != "done":
        return {**st, "ok": False}
    d = jobs_dir() / job_id
    size = (d / "stdout").stat().st_size
    with open(d / "stdout", "rb") as f:
        data = f.read(RESULT_MAX_BYTES)
    out = {"ok": True, "job_id": job_id, "state": "done", "result": data.decode("utf-8", errors="replace").replace("\r\n", "\n")}
    if size > RESULT_MAX_BYTES:
        out["truncated"] = True
    return out


def check_env() -> dict[str, Any]:
    """Never raises: failures come back as {ok: False, reason, hint}."""
    try:
        engine = engine_path()
        p = subprocess.run([sys.executable, str(engine), "--check-env"], capture_output=True,
                           text=True, timeout=CHECK_ENV_TIMEOUT, stdin=subprocess.DEVNULL, encoding="utf-8", errors="replace")
    except FileNotFoundError as e:
        return {"ok": False, "reason": str(e), "hint": "Reinstall insane-review."}
    except subprocess.TimeoutExpired:
        return {"ok": False, "reason": f"check timed out after {CHECK_ENV_TIMEOUT}s", "hint": ENV_HINT}
    except Exception as e:  # noqa: BLE001 - the server must stay alive
        return {"ok": False, "reason": f"{type(e).__name__}: {e}", "hint": ENV_HINT}
    lines = [ln for ln in (p.stdout or "").splitlines() if ln.strip()]
    status = next((ln for ln in reversed(lines) if ln.startswith("STATUS")), "")
    if p.returncode == 0:
        return {"ok": True, "status": status, "detail": "\n".join(lines[-12:])}
    reason = status or (lines[-1] if lines else (p.stderr or "").strip()[-300:] or f"exit {p.returncode}")
    return {"ok": False, "reason": reason, "hint": ENV_HINT, "detail": "\n".join(lines[-12:])}
