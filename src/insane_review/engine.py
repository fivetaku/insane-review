"""Locate the bundled engine. Never downloads anything."""
from __future__ import annotations

import os
from pathlib import Path

_HERE = Path(__file__).resolve().parent


def engine_path() -> Path:
    """INSANE_REVIEW_ENGINE > packaged copy > repo checkout bin/ (development)."""
    env = os.environ.get("INSANE_REVIEW_ENGINE")
    if env:
        return Path(env).expanduser()
    packaged = _HERE / "_engine" / "pack_and_ask.py"
    if packaged.is_file():
        return packaged
    # src/insane_review/engine.py -> repo root is two levels above the package dir
    dev = _HERE.parent.parent / "bin" / "pack_and_ask.py"
    if dev.is_file():
        return dev
    raise FileNotFoundError(
        "insane-review engine not found (looked at INSANE_REVIEW_ENGINE, "
        f"{packaged}, {dev})"
    )
