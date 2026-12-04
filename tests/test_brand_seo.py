from __future__ import annotations

import json
import re
import unittest

from tests.site_html import ROOT, home_page_markup


class BrandSeoMetadataTests(unittest.TestCase):
    """Focused checks for Signet7 brand discoverability metadata."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.home = home_page_markup()
        cls.sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
        cls.ld_inline = ROOT / "assets" / "ld-website.json"

    def test_homepage_title_and_descriptions_name_signet7_and_email(self) -> None:
        title = "Akasha by Signet7 — A cryptographic seal on an email"
        description = (
            "Signet7 puts a cryptographic seal on an email. Anyone can check, free and with nothing "
            "to install, whether the wording still matches and whether the sender is listed."
        )
        self.assertIn(f"<title>{title}</title>", self.home)
        self.assertIn(f'<meta name="description" content="{description}"', self.home)
        self.assertIn(f'<meta property="og:title" content="{title}"', self.home)
        self.assertIn(f'<meta property="og:description" content="{description}"', self.home)
        self.assertIn(f'<meta name="twitter:title" content="{title}"', self.home)
        self.assertIn(f'<meta name="twitter:description" content="{description}"', self.home)

    def test_homepage_json_ld_is_inline_without_src(self) -> None:
        self.assertNotIn('type="application/ld+json" src=', self.home)
        self.assertIn('rel="alternate" type="application/ld+json" href="assets/ld-website.json"', self.home)
        blocks = re.findall(
            r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>',
            self.home,
            flags=re.DOTALL,
        )
        self.assertEqual(len(blocks), 1, "homepage should have exactly one inline JSON-LD block")
        payload = json.loads(blocks[0])
        website = next(n for n in payload["@graph"] if n["@type"] == "WebSite")
        org = next(n for n in payload["@graph"] if n["@type"] == "Organization")
        self.assertEqual(website["name"], "Signet7")
        self.assertIn("Signet 7", website["alternateName"])
        self.assertIn("Akasha", website["alternateName"])
        self.assertIn("email", website["description"].lower())
        self.assertIn("Signet 7", org["alternateName"])

    def test_ld_website_json_matches_inline_graph(self) -> None:
        file_payload = json.loads(self.ld_inline.read_text(encoding="utf-8"))
        blocks = re.findall(
            r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>',
            self.home,
            flags=re.DOTALL,
        )
        inline_payload = json.loads(blocks[0])
        self.assertEqual(file_payload, inline_payload)

    def test_sitemap_lists_legal_pages_and_refreshed_home(self) -> None:
        for loc in (
            "https://signet7.io/",
            "https://signet7.io/faq",
            "https://signet7.io/terms",
            "https://signet7.io/disclaimer",
            "https://signet7.io/preview-agreement",
        ):
            with self.subTest(loc=loc):
                self.assertIn(f"<loc>{loc}</loc>", self.sitemap)
        self.assertIn("<loc>https://signet7.io/</loc><lastmod>2026-12-02</lastmod>", self.sitemap)
        self.assertNotIn("googled2cf3c6d0c5a81c5", self.sitemap)

    def test_faq_meta_uses_verified_wording(self) -> None:
        faq = (ROOT / "faq.html").read_text(encoding="utf-8")
        snippet = "what Verified, Not Verified, and Unknown mean"
        self.assertIn(f'meta name="description" content="Plain answers: what to do with an important email, {snippet}', faq)


if __name__ == "__main__":
    unittest.main()