from __future__ import annotations

import re
import unittest

from tests.site_html import ROOT, home_page_markup


class LayoutLoginDownloadTests(unittest.TestCase):
    """Public zip is not a login gate. Layout must not overflow or miscount."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.download = (ROOT / "download.html").read_text(encoding="utf-8")
        cls.docs = (ROOT / "docs.html").read_text(encoding="utf-8")
        cls.product = (ROOT / "product.html").read_text(encoding="utf-8")
        cls.home = home_page_markup()
        cls.css = (ROOT / "assets" / "site.css").read_text(encoding="utf-8")

    def test_download_zips_come_before_optional_unlock_form(self) -> None:
        html = self.download
        self.assertIn('id="watch-files"', html)
        self.assertIn('id="company-setup-wizard"', html)
        self.assertNotIn('id="unlock-form"', html)
        self.assertIn("A file address on this site is not a lock", html)
        self.assertIn("company account", html)
        self.assertNotIn("No zip until you register", html)
        self.assertNotIn("Email my unlock code", html)
        self.assertNotIn("$12", html)
        self.assertNotIn("$29", html)
        self.assertNotIn("$99", html)
        self.assertNotIn("Placeholder $", html)

    def test_docs_point_to_company_account_before_desktop(self) -> None:
        html = self.docs
        self.assertIn("company account", html)
        self.assertIn("account.signet7.io/account", html)
        self.assertIn('id="desktop-apps"', html)

    def test_product_desktop_card_sends_people_to_account(self) -> None:
        card = self.product.split('id="watch"', 1)[1].split("</article>", 1)[0]
        self.assertIn("account.signet7.io/account", card)

    def test_download_brochure_says_register_then_desk(self) -> None:
        html = self.download
        self.assertIn("After you register", html)
        self.assertIn("company account", html)

    def test_akasha_home_hero_copy(self) -> None:
        self.assertIn("<h1>Akasha</h1>", self.home)
        self.assertIn("cryptographic seal on the letter", self.home)
        self.assertIn("they install nothing", self.home.lower())
        self.assertNotIn("Four things. That is the product.", self.home)

    def test_art_trio_images_are_constrained(self) -> None:
        self.assertIn(".art-trio", self.css)
        self.assertIn(".art-trio img", self.css)
        self.assertRegex(self.css, r"\.art-trio img\s*\{[^}]*max-width:\s*100%")
        self.assertNotIn("art-trio", self.product)

    def test_site_css_does_not_pin_h1_to_sixteen_ch_on_nutshell(self) -> None:
        block = re.search(r"\.nutshell \.billboard\s*\{[^}]+\}", self.css)
        self.assertIsNotNone(block)
        self.assertNotIn("max-width: 16ch", block.group(0))


if __name__ == "__main__":
    unittest.main()