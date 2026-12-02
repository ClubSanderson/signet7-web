from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

from tests.site_html import home_page_markup  # noqa: E402


class WatchZipNotIphoneTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.watch = (ROOT / "download.html").read_text(encoding="utf-8")
        cls.download = (ROOT / "download.html").read_text(encoding="utf-8")
        cls.home = home_page_markup()

    def test_watch_page_says_unsigned_zip_not_iphone(self) -> None:
        watch = self.watch
        self.assertIn('id="watch-not-iphone"', watch)
        self.assertIn("Not the desktop app on iPhone.", watch)
        self.assertIn("Windows or Mac", watch)
        self.assertIn("This zip is for Windows or Mac.", watch)
        self.assertIn("On a phone, use the check page.", watch)
        self.assertIn("https://verify.signet7.io/email/verify", watch)

    def test_download_page_says_unsigned_zip_not_iphone(self) -> None:
        download = self.download
        self.assertIn('id="watch-not-iphone"', download)
        self.assertIn("Not the desktop app on iPhone.", download)
        self.assertIn("Windows or Mac", download)
        self.assertIn("On a phone, use the check page.", download)
        self.assertIn("https://verify.signet7.io/email/verify", download)

    def test_watch_and_download_stay_claim_safe(self) -> None:
        for name, html in (("watch", self.watch), ("download", self.download)):
            with self.subTest(page=name):
                self.assertNotIn("Qual", html)
                self.assertNotIn("VSN identity", html)
                self.assertNotIn("VSN", html)
                self.assertIn("Each of those emails gets its own listing.", html)
                self.assertNotIn("is safe to pay", html)
                self.assertNotIn("you’re safe", html)
                self.assertNotIn("you're safe", html)
                self.assertNotIn("App Store", html)
                self.assertNotIn("Play Store", html)
        self.assertIn("<h1>Akasha</h1>", self.home)
        self.assertIn("install nothing", self.home.lower())
        self.assertNotIn("Watch on iPhone", self.home)


if __name__ == "__main__":
    unittest.main()
