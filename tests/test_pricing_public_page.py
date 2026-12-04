from __future__ import annotations

import unittest

from tests.site_html import ROOT, root_html_pages


class PricingPublicPageTests(unittest.TestCase):
  def test_pricing_page_states_introduction_and_free_check(self) -> None:
    html = (ROOT / "pricing.html").read_text(encoding="utf-8")
    low = html.lower()
    self.assertIn("price is not published", low)
    self.assertIn("checking an email", low)
    self.assertIn("90-day introduction", low)
    self.assertIn("outbound sealing", low)
    self.assertIn("verify stays free", low)
    self.assertIn("no card can be charged", low)
    self.assertIn('href="/pricing">Pricing</a>', html)

  def test_customerservice_removed_from_public_contact_and_ld(self) -> None:
    contact = (ROOT / "contact.html").read_text(encoding="utf-8")
    ld = (ROOT / "assets" / "ld-website.json").read_text(encoding="utf-8")
    home = (ROOT / "index.html").read_text(encoding="utf-8")
    for label, blob in (
        ("contact.html", contact),
        ("ld-website.json", ld),
        ("index.html inline ld", home),
    ):
      with self.subTest(surface=label):
        self.assertNotIn("customerservice@signet7.io", blob.lower())

  def test_pilot_uses_check_result_vocabulary_not_words_match(self) -> None:
    pilot = (ROOT / "pilot.html").read_text(encoding="utf-8")
    self.assertIn("not an agent product", pilot.lower())
    self.assertIn("no card is charged", pilot.lower())
    self.assertIn("Verified", pilot)
    self.assertIn("Not Verified", pilot)
    self.assertNotIn("words do not match", pilot.lower())
    self.assertNotIn("words match", pilot.lower())

  def test_deferred_nav_pages_still_point_at_account_pricing_for_conflict_with_262(self) -> None:
    deferred = (
        "docs.html",
        "about.html",
        "check.html",
        "faq.html",
        "privacy.html",
        "product.html",
        "status.html",
    )
    needle = 'href="https://account.signet7.io/pricing">Pricing</a>'
    for name in deferred:
      with self.subTest(page=name):
        html = (ROOT / name).read_text(encoding="utf-8")
        self.assertIn(needle, html)


if __name__ == "__main__":
  unittest.main()