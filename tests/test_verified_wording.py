from __future__ import annotations

import unittest

from tests.site_html import ROOT, root_html_pages


class VerifiedWordingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.docs = (ROOT / "docs.html").read_text(encoding="utf-8")
        cls.status = (ROOT / "status.html").read_text(encoding="utf-8")
        cls.product = (ROOT / "product.html").read_text(encoding="utf-8")

    def test_create_account_introduction_period(self) -> None:
        self.assertIn("90-day introduction", self.docs)
        self.assertNotIn("credit card", self.docs.lower())
        self.assertIn("90-day introduction", self.status)

    def test_docs_and_product_footers_do_not_claim_proves_unaltered(self) -> None:
        self.assertNotIn("proves an important email has not been altered", self.docs)
        self.assertNotIn("proves an important email has not been altered", self.product)

    def test_public_root_html_has_no_daines(self) -> None:
        for path in root_html_pages():
            with self.subTest(page=path.name):
                self.assertNotIn("Daines", path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()