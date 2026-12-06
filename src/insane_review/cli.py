"""`insane-review`: pass every argument straight to the engine."""
from __future__ import annotations

import os
import sys

from .engine import engine_path


def main() -> None:
    try:
        engine = engine_path()
    except FileNotFoundError as e:
        sys.exit(f"insane-review: {e}")
    os.execv(sys.executable, [sys.executable, str(engine), *sys.argv[1:]])


if __name__ == "__main__":
    main()
