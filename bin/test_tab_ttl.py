"""브릿지 탭 수명(idle TTL) 장부와 코드 묶기 명령의 회귀 테스트 — 브라우저·네트워크 없이 장부·판정 로직만 본다.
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


class PackCommandTest(unittest.TestCase):
    def test_npx_never_starts_inside_the_reviewed_repo(self):
        """npx는 띄운 폴더의 node_modules와 .npmrc를 쓴다. 검토할 저장소에서 띄우면 심어 둔 repomix가 돈다."""
        self._pack_and_check_start_folder()

    def test_npx_starts_even_when_the_home_folder_does_not_exist(self):
        from unittest.mock import patch
        gone = str(Path(tempfile.gettempdir()) / "insane-review-no-such-home")
        with patch.dict(os.environ, {"HOME": gone, "USERPROFILE": gone}):
            self._pack_and_check_start_folder()

    def _pack_and_check_start_folder(self):
        import types
        from unittest.mock import patch
        seen = {}

        def fake_run(cmd, **kw):
            seen.update(cmd=cmd, cwd=kw.get("cwd"))
            Path(cmd[cmd.index("-o") + 1]).write_text('<file path="a.py">\nx\n</file>\n', encoding="utf-8")
            return types.SimpleNamespace(returncode=0, stdout="Total Files: 1 files\nTotal Tokens: 10 tokens\n", stderr="")

        with tempfile.TemporaryDirectory() as repo, tempfile.TemporaryDirectory() as out, \
                patch.object(review, "_which", return_value="/usr/bin/npx"), \
                patch.object(review.subprocess, "run", fake_run):
            review.pack_repo(Path(repo), include=None, ignore=None, compress=False, style="xml",
                             token_budget=None, out_path=Path(out) / "p.xml")
            self.assertTrue(Path(seen["cwd"]).is_dir())
            self.assertNotIn(Path(repo).resolve(), [Path(seen["cwd"]).resolve(), *Path(seen["cwd"]).resolve().parents])
            self.assertTrue(Path(seen["cmd"][seen["cmd"].index("-o") + 1]).is_absolute())
            self.assertIn(repo, seen["cmd"])

    def test_npx_is_not_looked_up_in_relative_path_folders(self):
        """PATH에 ./node_modules/.bin 같은 상대 경로가 있어도 검토할 저장소에 든 npx를 고르지 않는다."""
        from unittest.mock import patch
        here = os.getcwd()
        with tempfile.TemporaryDirectory() as repo, tempfile.TemporaryDirectory() as real:
            for folder in (Path(repo) / "node_modules" / ".bin", Path(real)):
                folder.mkdir(parents=True, exist_ok=True)
                for name in ("npx", "npx.cmd"):
                    (folder / name).write_text("", encoding="utf-8")
                    (folder / name).chmod(0o755)
            try:
                os.chdir(repo)
                with patch.dict(os.environ, {"PATH": os.pathsep.join(["./node_modules/.bin", "", real])}):
                    self.assertEqual(Path(review._which("npx")).parent, Path(real))
            finally:
                os.chdir(here)


if __name__ == "__main__":
    unittest.main()
