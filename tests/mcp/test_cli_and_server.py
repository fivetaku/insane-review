import subprocess
import sys

import pytest

from insane_review.engine import engine_path


def test_cli_passes_args_to_engine(env):
    out = subprocess.run([sys.executable, "-m", "insane_review.cli", "--check-env"],
                         capture_output=True, text=True, timeout=30)
    assert out.returncode == 0 and "STATUS ok" in out.stdout


def test_engine_env_override(env, monkeypatch):
    assert engine_path().name == "fake_engine.py"
    monkeypatch.delenv("INSANE_REVIEW_ENGINE")
    assert engine_path().name == "pack_and_ask.py"  # dev checkout fallback


def test_server_module_imports_without_mcp():
    import insane_review.mcp_server as m  # lazy: must import even if mcp is absent
    assert callable(m.main)
