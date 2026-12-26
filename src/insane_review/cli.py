"""`insane-review`: pass every argument straight to the engine."""
from __future__ import annotations

import os
import subprocess
import sys

from .engine import engine_path


def main() -> None:
    try:
        engine = engine_path()
    except FileNotFoundError as e:
        sys.exit(f"insane-review: {e}")
    cmd = [sys.executable, str(engine), *sys.argv[1:]]
    if os.name == "nt":  # execv does not quote arguments there: --prompt "review the auth flow" would arrive as "review"
        sys.exit(subprocess.call(cmd))
    os.execv(sys.executable, cmd)


if __name__ == "__main__":
    main()
