from __future__ import annotations

import unittest

from tests.site_html import ROOT


class EntraDocsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.docs = (ROOT / "docs.html").read_text(encoding="utf-8")
        cls.download = (ROOT / "download.html").read_text(encoding="utf-8")
        cls.outlook = (ROOT / "outlook" / "index.html").read_text(encoding="utf-8")

    def test_entra_sections_and_nav(self) -> None:
        for section_id in (
            "entra",
            "entra-setup",
            "entra-push",
            "entra-troubleshoot",
            "enterprise",
            "seal-where",
            "deployment-options",
            "troubleshooting",
        ):
            self.assertIn(f'id="{section_id}"', self.docs)
        self.assertIn('href="#entra-setup"', self.docs)
        self.assertIn('href="#troubleshooting"', self.docs)

    def test_path_b_steps_and_honesty(self) -> None:
        docs = self.docs
        self.assertIn("Signet7-sealed.eml", docs)
        self.assertIn("Seal this draft", docs)
        self.assertIn("Do not send the Outlook draft", docs)
        self.assertIn("127.0.0.1:2525", docs)
        self.assertIn("Recipients are not required to install", docs)
        self.assertIn("company account", docs.lower())
        self.assertIn("aka.ms/olksideload", docs)
        self.assertIn("Microsoft Entra", docs)
        self.assertNotIn("pip install", docs)
        self.assertNotIn("admin.signet7.io", docs)
        self.assertNotIn(">VSN<", docs)

    def test_section_order(self) -> None:
        docs = self.docs
        self.assertLess(docs.find('id="enterprise"'), docs.find('id="entra-setup"'))
        self.assertLess(docs.find('id="entra"'), docs.find('id="how-it-works"'))
        self.assertLess(docs.find('id="seal-where"'), docs.find('id="spec"'))
        self.assertLess(docs.find('id="troubleshooting"'), docs.find('id="spec"'))

    def test_figures_exist(self) -> None:
        self.assertTrue((ROOT / "assets" / "docs-entra-flow.png").is_file())
        self.assertTrue((ROOT / "assets" / "docs-entra-permissions.png").is_file())

    def test_seal_where_table_and_satellite_pages(self) -> None:
        docs = self.docs
        self.assertIn("Outlook Pane Method", docs)
        self.assertIn("Desktop App Method", docs)
        self.assertIn("seal-where", docs)
        self.assertIn("download#mac-first-open", docs)


if __name__ == "__main__":
    unittest.main()