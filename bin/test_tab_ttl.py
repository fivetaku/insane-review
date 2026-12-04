"""브릿지 탭 수명(idle TTL) 장부 회귀 테스트 — 브라우저·네트워크 없이 장부·판정 로직만 본다.
Run: python3 bin/test_tab_ttl.py
"""
import importlib.util
import os
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("review", Path(__file__).with_name("pack_and_ask.py"))
review = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(review)


class TabTTLTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.reg = Path(self.tmp.name) / "tabs.json"
        self.closed = []

    def tearDown(self):
        self.tmp.cleanup()

    def closer(self, tid):
        self.closed.append(tid)
        return True

    def test_register_and_unregister(self):
        review.register_tab("T1", self.reg, now=100.0)
        entries = review._tabs_load(self.reg)
        self.assertEqual([e["id"] for e in entries], ["T1"])
        self.assertEqual(entries[0]["pid"], os.getpid())
        self.assertIn("idle_ttl_sec", entries[0])
        review.unregister_tab("T1", self.reg)
        self.assertEqual(review._tabs_load(self.reg), [])

    def test_sweep_closes_dead_owner_tabs_only(self):
        review._tabs_save([
            {"id": "dead", "pid": 999999, "last_used": 1000.0, "idle_ttl_sec": 7200},
            {"id": "live", "pid": 4242, "last_used": 1000.0, "idle_ttl_sec": 7200},
        ], self.reg)
        closed = review.sweep_stale_tabs(self.reg, now=1500.0, closer=self.closer,
                                         alive=lambda pid: pid == 4242)
        self.assertEqual(closed, ["dead"])
        self.assertEqual(self.closed, ["dead"])
        self.assertEqual([e["id"] for e in review._tabs_load(self.reg)], ["live"])

    def test_sweep_closes_idle_tabs_past_ttl(self):
        review._tabs_save([
            {"id": "old", "pid": 4242, "last_used": 0.0, "idle_ttl_sec": 60},
            {"id": "fresh", "pid": 4242, "last_used": 990.0, "idle_ttl_sec": 60},
        ], self.reg)
        closed = review.sweep_stale_tabs(self.reg, now=1000.0, closer=self.closer, alive=lambda pid: True)
        self.assertEqual(closed, ["old"])
        self.assertEqual([e["id"] for e in review._tabs_load(self.reg)], ["fresh"])

    def test_sweep_never_closes_own_process_tabs(self):
        review._tabs_save([{"id": "mine", "pid": os.getpid(), "last_used": 0.0, "idle_ttl_sec": 1}], self.reg)
        self.assertEqual(review.sweep_stale_tabs(self.reg, now=10_000.0, closer=self.closer, alive=lambda p: True), [])
        self.assertEqual(self.closed, [])

    def test_corrupt_registry_is_treated_as_empty(self):
        self.reg.write_text("{not json", encoding="utf-8")
        self.assertEqual(review.sweep_stale_tabs(self.reg, closer=self.closer), [])


if __name__ == "__main__":
    unittest.main()
