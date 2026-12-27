import json
import os
import re
import stat
import subprocess
import sys
import time
from pathlib import Path

import pytest

from insane_review import jobs

ROOT = Path(__file__).resolve().parents[2]


def wait_state(job_id, want, timeout=15):
    end = time.time() + timeout
    while time.time() < end:
        st = jobs.job_state(job_id)
        if st["state"] == want:
            return st
        time.sleep(0.1)
    raise AssertionError(f"never reached {want}: {jobs.job_state(job_id)}")


def test_start_returns_fast_then_done_with_stdout(monkeypatch):
    monkeypatch.setenv("FAKE_SLEEP", "1.5")
    t = time.time()
    r = jobs.start("hello pro", model="pro", max_wait=60)
    assert time.time() - t < 1.0
    assert r["ok"] and r["job_id"]
    assert jobs.job_state(r["job_id"])["state"] == "running"
    st = wait_state(r["job_id"], "done")
    assert st["rc"] == 0
    assert "fake engine log line" in st["stderr_tail"]
    res = jobs.result(r["job_id"])
    assert res["ok"]
    assert res["result"] == (Path(jobs.jobs_dir() / r["job_id"] / "stdout").read_text())
    assert res["result"].startswith("FAKE-ANSWER: hello pro")
    assert "--council" in res["result"] and "--model pro" in res["result"] and "--max-wait 60" in res["result"]


def test_no_model_pinned_by_default():
    r = jobs.start("x")
    wait_state(r["job_id"], "done")
    assert "--model" not in jobs.result(r["job_id"])["result"].split("args=")[1]


def test_concurrent_start_rejected(monkeypatch):
    monkeypatch.setenv("FAKE_SLEEP", "3")
    a = jobs.start("one")
    b = jobs.start("two")
    assert a["ok"] and not b["ok"]
    assert b["job_id"] == a["job_id"]
    wait_state(a["job_id"], "done")
    c = jobs.start("three")
    assert c["ok"]
    wait_state(c["job_id"], "done")


def test_failed_job_reports_stderr(monkeypatch):
    monkeypatch.setenv("FAKE_FAIL", "1")
    monkeypatch.setenv("FAKE_SLEEP", "0.2")
    r = jobs.start("x")
    st = wait_state(r["job_id"], "failed")
    assert st["rc"] == 3 and "boom" in st["stderr_tail"]
    assert jobs.result(r["job_id"])["ok"] is False


def test_dead_pid_is_failed():
    d = jobs.jobs_dir() / "dead-1"
    d.mkdir(mode=0o700)
    p = subprocess.Popen([sys.executable, "-c", "pass"])
    p.wait()
    (d / "meta.json").write_text(json.dumps({"job_id": "dead-1", "pid": p.pid, "started_at": time.time()}))
    st = jobs.job_state("dead-1")
    assert st["state"] == "failed" and "died" in st["error"]
    # a dead job must not block new ones
    assert jobs.start("x")["ok"]


def test_finishing_between_the_two_looks_is_not_a_failure(monkeypatch):
    """The runner writes rc and exits right after we looked for rc: that review is done, not dead."""
    d = jobs.jobs_dir() / "race-1"
    d.mkdir(mode=0o700)
    (d / "meta.json").write_text(json.dumps({"job_id": "race-1", "pid": 1, "started_at": time.time()}))

    def finishes_now(_pid):
        (d / "rc").write_text("0")
        return False

    monkeypatch.setattr(jobs, "_pid_alive", finishes_now)
    st = jobs.job_state("race-1")
    assert st["state"] == "done" and st["rc"] == 0


def test_unknown_and_traversal_job_ids():
    assert jobs.job_state("nope")["state"] == "unknown"
    assert jobs.job_state("../etc")["state"] == "unknown"


@pytest.mark.skipif(os.name == "nt", reason="Windows has no POSIX permission bits")
def test_permissions():
    r = jobs.start("secret prompt")
    wait_state(r["job_id"], "done")
    d = jobs.jobs_dir() / r["job_id"]
    assert stat.S_IMODE(d.stat().st_mode) == 0o700
    assert stat.S_IMODE(jobs.jobs_dir().stat().st_mode) == 0o700
    names = {p.name for p in d.iterdir()}
    assert {"meta.json", "stdout", "stderr", "rc"} <= names
    for p in d.iterdir():
        assert stat.S_IMODE(p.stat().st_mode) == 0o600, p.name


def test_check_env_ok():
    assert jobs.check_env()["ok"] is True


def test_check_env_failure_gives_guidance_not_exception(monkeypatch):
    monkeypatch.setenv("FAKE_CHECK_FAIL", "1")
    r = jobs.check_env()
    assert r["ok"] is False
    assert "9222" in r["hint"] and "chatgpt.com" in r["hint"]
    assert "browser=down" in r["reason"]


def test_check_env_missing_engine(monkeypatch):
    monkeypatch.setenv("INSANE_REVIEW_ENGINE", "/nonexistent/engine.py")
    r = jobs.check_env()  # python exits 2 for a missing script: still no exception
    assert r["ok"] is False and r["hint"]


def test_no_urlopen_in_package_sources():
    hits = [str(p) for p in (ROOT / "src").rglob("*.py")
            if "urlopen" in p.read_text() or "urllib.request" in p.read_text()]
    assert hits == []
    # the engine is vendored from the repo, never fetched: no download code, no pinned remote SHA
    assert not re.search(r"https?://\S+pack_and_ask", "".join(p.read_text() for p in (ROOT / "src").rglob("*.py")))


def test_no_hardcoded_model_requirement():
    for p in (ROOT / "src").rglob("*.py"):
        assert "require_model" not in p.read_text() and "require-model" not in p.read_text()
