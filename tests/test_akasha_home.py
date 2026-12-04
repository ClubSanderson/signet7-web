from __future__ import annotations

import unittest

from tests.site_html import ROOT, home_page_markup


class AkashaHomeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.home = home_page_markup()

    def test_akasha_shell_and_assets(self) -> None:
        self.assertIn("akasha", self.home.lower())
        self.assertIn('class="by">by Signet7</p>', self.home)
        self.assertIn("akasha.css", self.home)
        self.assertIn("akasha.js", self.home)
        self.assertIn('content="#0c1018"', self.home)
        self.assertNotIn("home-app.js", self.home)
        self.assertNotIn("sell-hero", self.home)
        self.assertNotIn("site-nav", self.home)

    def test_header_bar_not_site_header(self) -> None:
        self.assertIn('class="bar"', self.home)
        self.assertIn('class="desk"', self.home)
        self.assertNotIn('class="site-header"', self.home)
        self.assertNotIn("drop-btn", self.home)

    def test_inline_json_ld_with_csp_hash(self) -> None:
        self.assertIn('type="application/ld+json"', self.home)
        self.assertIn("sha256-O8ZQBQMIRKaw10KozDGt/Hi2db6yXBE6nvX7FtHoJBs=", self.home)
        self.assertIn('"@type": "WebSite"', self.home)

    def test_minimal_footer_privacy_only_link(self) -> None:
        self.assertIn('href="/privacy"', self.home)
        self.assertNotIn('href="ai"', self.home)
        self.assertNotIn("site-footer", self.home)

    def test_footer_rights_line(self) -> None:
        self.assertIn("© 2026 Signet7. All rights reserved.", self.home)
        self.assertNotIn("All wrongs revenged", self.home)

    def test_home_upload_copy_is_plain_not_absolute(self) -> None:
        phrase = "Your file stays yours. We check it, then delete it—we don't hold on to it."
        llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
        self.assertIn(phrase, self.home)
        self.assertIn(phrase, llms)
        combined = self.home + llms
        self.assertNotIn("Nobody else can open the upload", combined)
        self.assertNotIn("does not keep a copy", combined.lower())
        self.assertIn("Akasha by Signet7", self.home)
        self.assertIn("<h1>Akasha</h1>", self.home)