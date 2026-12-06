import os
import sys
import textwrap
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"

FAKE_ENGINE = textwrap.dedent('''
    import os, sys, time
    a = sys.argv[1:]
    if "--check-env" in a:
        print("=== fake check ===")
        if os.environ.get("FAKE_CHECK_FAIL"):
            print("STATUS browser=down login=unknown")
            sys.exit(1)
        print("STATUS ok")
        sys.exit(0)
    prompt = open(a[a.index("--prompt-file") + 1], encoding="utf-8").read()
    sys.stderr.write("fake engine log line\\n"); sys.stderr.flush()
    time.sleep(float(os.environ.get("FAKE_SLEEP", "1.0")))
    if os.environ.get("FAKE_FAIL"):
        sys.stderr.write("boom\\n"); sys.exit(3)
    print("FAKE-ANSWER: " + prompt + " args=" + " ".join(a))
''')


@pytest.fixture(autouse=True)
def env(tmp_path, monkeypatch):
    eng = tmp_path / "fake_engine.py"
    eng.write_text(FAKE_ENGINE)
    monkeypatch.setenv("INSANE_REVIEW_ENGINE", str(eng))
    monkeypatch.setenv("INSANE_REVIEW_JOBS_DIR", str(tmp_path / "jobs"))
    monkeypatch.setenv("PYTHONPATH", str(SRC) + os.pathsep + os.environ.get("PYTHONPATH", ""))
    monkeypatch.syspath_prepend(str(SRC))
    return tmp_path
