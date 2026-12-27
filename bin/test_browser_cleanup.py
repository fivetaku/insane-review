"""리뷰가 끝난 뒤 남는 탭과 브라우저 정리 회귀 테스트 — 브라우저·네트워크 없이 판정만 본다.
Run: python3 bin/test_browser_cleanup.py
"""
import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location("review", Path(__file__).with_name("pack_and_ask.py"))
review = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(review)

HOME_TAB = "https://chatgpt.com/"


class FakePage:
    def __init__(self, ctx, tab_id, url=HOME_TAB):
        self.ctx, self.tab_id, self.url = ctx, tab_id, url
        ctx.pages.append(self)

    def close(self):
        self.ctx.pages.remove(self)

    def goto(self, url):
        self.url = url


class FakeContext:
    def __init__(self):
        self.pages = []


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.reg = self.dir / "tabs.json"
        for name, value in (("CONFIG_PATH", self.dir / "config.json"), ("TAB_REGISTRY", self.reg)):
            p = patch.object(review, name, value)
            p.start()
            self.addCleanup(p.stop)
        self.addCleanup(self.tmp.cleanup)


class CloseWhenDoneTest(Base):
    def close(self, tabs, on=True, live=()):
        review._save_config_key("close_when_done", on)
        closed = []
        with patch.object(review, "is_port_open", lambda *a: not closed):
            done = review.close_browser_when_done(urls=lambda: tabs, closer=lambda: closed.append(1),
                                                  alive=lambda pid: pid in live)
        self.assertEqual(done, bool(closed))
        return done

    def test_off_by_default(self):
        with patch.object(review, "_cdp_close_browser", lambda: self.fail("closed without opt-in")):
            self.assertFalse(review.close_browser_when_done(urls=lambda: []))

    def test_closes_when_only_idle_tabs_remain(self):
        for tabs in ([], ["about:blank"], ["chrome://newtab/", HOME_TAB], ["https://chatgpt.com/?model=x"]):
            self.assertTrue(self.close(tabs), tabs)

    def test_keeps_browser_with_other_tabs(self):
        for url in ("https://chatgpt.com/c/123", "https://example.com/", "https://chatgpt.com.evil.test/"):
            self.assertFalse(self.close([HOME_TAB, url]), url)

    def test_keeps_browser_when_tabs_are_unknown(self):
        self.assertFalse(self.close(None))

    def test_keeps_browser_while_another_run_is_live(self):
        review._tabs_save([{"id": "other", "pid": 4242}], self.reg)
        self.assertFalse(self.close([HOME_TAB], live={4242}))
        self.assertTrue(self.close([HOME_TAB]))  # 그 실행이 죽었으면 끈다

    def test_off_switch(self):
        self.assertFalse(self.close([HOME_TAB], on=False))


class ProbeTabTest(Base):
    def setUp(self):
        super().setUp()
        p = patch.object(review, "_page_target_id", lambda page: page.tab_id)
        p.start()
        self.addCleanup(p.stop)
        self.ctx = FakeContext()

    def ids(self):
        return [e["id"] for e in review._tabs_load()]

    def test_tab_left_for_login_is_closed_once_login_is_confirmed(self):
        FakePage(self.ctx, "newtab", "chrome://newtab/")
        page = FakePage(self.ctx, "T1")
        review._finish_probe_tab(self.ctx, page, created=True, login="unknown")
        self.assertIn(page, self.ctx.pages)
        self.assertEqual(self.ids(), ["T1"])
        review._finish_probe_tab(self.ctx, page, created=False, login="ok")  # 다음 점검이 같은 탭을 재사용한다
        self.assertNotIn(page, self.ctx.pages)
        self.assertEqual(self.ids(), [])

    def test_tab_opened_by_the_user_is_left_alone(self):
        FakePage(self.ctx, "newtab", "chrome://newtab/")
        page = FakePage(self.ctx, "user")
        for login in ("no", "unknown", "ok"):
            review._finish_probe_tab(self.ctx, page, created=False, login=login)
        self.assertIn(page, self.ctx.pages)
        self.assertEqual((page.url, self.ids()), (HOME_TAB, []))

    def test_tab_of_another_live_run_is_left_alone(self):
        FakePage(self.ctx, "newtab", "chrome://newtab/")
        page = FakePage(self.ctx, "T1", "https://chatgpt.com/c/1")
        entry = {"id": "T1", "pid": 4242}
        review._tabs_save([entry], self.reg)
        with patch.object(review, "_pid_alive", lambda pid: True):
            for login in ("no", "unknown", "ok"):
                review._finish_probe_tab(self.ctx, page, created=False, login=login)
        self.assertIn(page, self.ctx.pages)
        self.assertEqual((page.url, review._tabs_load()), ("https://chatgpt.com/c/1", [entry]))

    def test_tab_left_for_login_survives_another_run_until_ttl(self):
        review._finish_probe_tab(self.ctx, FakePage(self.ctx, "T1"), created=True, login="no")
        with patch.object(review.os, "getpid", lambda: -1):
            self.assertEqual(review.sweep_stale_tabs(closer=lambda i: True, alive=lambda pid: False), [])
            late = review.time.time() + review.TAB_IDLE_TTL_SECS + 1
            self.assertEqual(review.sweep_stale_tabs(now=late, closer=lambda i: True, alive=lambda pid: False), ["T1"])

    def test_last_tab_is_blanked_not_closed(self):
        page = FakePage(self.ctx, "T1")
        review._finish_probe_tab(self.ctx, page, created=True, login="ok")
        self.assertEqual((self.ctx.pages, page.url), ([page], "about:blank"))


@unittest.skipIf(os.name == "nt", "SingletonLock is a symlink on mac/linux only")
class KillProfileBrowserTest(Base):
    def spawn(self, *args):
        proc = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(20)", *args])
        self.addCleanup(proc.wait)
        self.addCleanup(proc.kill)
        return proc

    def test_only_the_browser_that_owns_the_profile_is_stopped(self):
        profile = self.dir / "browser-profile"
        profile.mkdir()
        owner = self.spawn(f"--user-data-dir={profile}", "--no-first-run")
        other = self.spawn(f"--user-data-dir={profile}-comet")
        mention = self.spawn("grep", str(profile))
        (profile / "SingletonLock").symlink_to(f"some-host.local-{owner.pid}")
        review._kill_profile_browsers(profile)
        self.assertEqual(owner.wait(timeout=5), -15)
        self.assertEqual((other.poll(), mention.poll()), (None, None))

    def test_stale_lock_pointing_to_another_process_is_ignored(self):
        profile = self.dir / "browser-profile"
        profile.mkdir()
        self.assertIsNone(review._profile_browser_pid(profile))
        reused = self.spawn(f"--user-data-dir={profile}-comet")
        (profile / "SingletonLock").symlink_to(f"some-host-{reused.pid}")
        review._kill_profile_browsers(profile)
        self.assertIsNone(reused.poll())


if __name__ == "__main__":
    unittest.main()
