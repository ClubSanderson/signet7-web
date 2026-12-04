from __future__ import annotations

import unittest
from pathlib import Path

from tests.site_html import home_page_markup

ROOT = Path(__file__).resolve().parents[1]

INNER = (
    "about.html",
    "docs.html",
    "terms.html",
    "privacy.html",
    "ai.html",
    "cancel.html",
    "disclaimer.html",
    "pilot.html",
    "providers.html",
    "safety.html",
)

PAPER = INNER + (
    "product.html",
    "programs.html",
    "pricing.html",
    "download.html",
    "trust-center.html",
)


class InnerPagesPaperChromeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.check = (ROOT / "check.html").read_text(encoding="utf-8")
        cls.home = home_page_markup()
        cls.pages = {name: (ROOT / name).read_text(encoding="utf-8") for name in PAPER}

    def test_check_and_home_chrome(self) -> None:
        self.assertIn('data-theme="dark"', self.check)
        self.assertIn('content="#050608"', self.check)
        self.assertIn("<h1>Akasha</h1>", self.home)
        self.assertIn('content="#0c1018"', self.home)
        self.assertIn("cryptographic seal", self.home.lower())

    def test_inner_pages_match_check_paper_chrome(self) -> None:
        for name, html in self.pages.items():
            with self.subTest(page=name):
                self.assertIn('data-theme="dark"', html)
                self.assertIn('content="#050608"', html)
                self.assertNotIn('content="#030609"', html)
                if name == "product.html":
                    self.assertIn("verify.signet7.io/vsn", html)

    def test_prior_inner_pages_do_not_name_vsn(self) -> None:
        for name in INNER:
            html = self.pages[name]
            with self.subTest(page=name):
                self.assertNotIn("VSN", html)

    def test_product_and_programs_do_not_name_vsn(self) -> None:
        product = self.pages["product.html"]
        programs = self.pages["programs.html"]
        for name, html in (("product.html", product), ("programs.html", programs)):
            with self.subTest(page=name):
                self.assertNotIn("VSN", html)
                if name == "product.html":
                    self.assertTrue(
                        'href="vsn"' in html or "verify.signet7.io/vsn" in html
                    )
                self.assertIn("<h1>Akasha</h1>", self.home)
                self.assertNotIn("Qual", html)
        self.assertIn("listing lookup", product.lower())
        self.assertNotIn("VSN lookup", product)
        self.assertIn("https://verify.signet7.io/vsn", product)
        self.assertIn("Each of those emails gets its own listing.", programs)
        self.assertNotIn("VSN identity", programs)

    def test_watch_and_download_do_not_name_vsn(self) -> None:
        download = (ROOT / "download.html").read_text(encoding="utf-8")
        for name, html in (("download.html", download),):
            with self.subTest(page=name):
                self.assertNotIn("VSN", html)
                self.assertIn("<h1>Akasha</h1>", self.home)
                self.assertNotIn("Qual", html)
                self.assertIn("Each of those emails gets its own listing.", html)
                self.assertNotIn("VSN identity", html)