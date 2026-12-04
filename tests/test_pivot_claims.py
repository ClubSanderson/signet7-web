from __future__ import annotations

import json
import re
import unittest

from tests.site_html import ROOT, home_page_markup, root_html_pages

_AKASHA_EXEMPT = frozenset({"index.html", "register.html", "preview-agreement.html"})


class AgentActionGatingPivotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.pages = {
            path.name: path.read_text(encoding="utf-8")
            for path in root_html_pages()
        }
        cls.pages["index.html"] = home_page_markup()
        cls.all_copy = "\n".join(cls.pages.values())

    def test_pilot_page_exists_and_is_linked_from_product(self) -> None:
        self.assertIn("pilot.html", self.pages)
        self.assertIn('href="pilot"', self.pages["product.html"])
        self.assertIn('href="pilot"', self.pages["programs.html"])

    def test_public_export_has_canonical_discovery_metadata(self) -> None:
        sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
        robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("Sitemap: https://signet7.io/sitemap.xml", robots)
        for name, html in self.pages.items():
            with self.subTest(page=name):
                if name == "register.html":
                    self.assertIn('<link rel="canonical" href="https://account.signet7.io/account">', html)
                    continue
                canonical = "https://signet7.io/" if name == "index.html" else f"https://signet7.io/{name.removesuffix('.html')}"
                self.assertIn(f'<link rel="canonical" href="{canonical}">', html)
                self.assertIn(f'<meta property="og:url" content="{canonical}">', html)
                if name in {"terms.html", "disclaimer.html", "preview-agreement.html"}:
                    self.assertIn('<meta name="robots" content="noindex, nofollow">', html)
                    self.assertIn(f"<loc>{canonical}</loc>", sitemap)
                elif name == "404.html":
                    self.assertNotIn(f"<loc>{canonical}</loc>", sitemap)
                else:
                    self.assertIn(f"<loc>{canonical}</loc>", sitemap)

    def test_homepage_exposes_claim_safe_structured_data(self) -> None:
        ld_path = ROOT / "assets" / "ld-website.json"
        payload = json.loads(ld_path.read_text(encoding="utf-8"))
        home = self.pages["index.html"]
        self.assertNotIn('type="application/ld+json" src=', home)
        self.assertIn('rel="alternate" type="application/ld+json" href="assets/ld-website.json"', home)
        types = {node.get("@type") for node in payload["@graph"]}
        self.assertEqual(types, {"WebSite", "Organization"})
        combined = json.dumps(payload).lower()
        for banned in ("compliant", "certified", "soc 2", "eidas", "five stars", "aggregateRating"):
            self.assertNotIn(banned, combined)
        self.assertIn("signet 7", json.dumps(payload["@graph"][0]["alternateName"]).lower())
        self.assertIn("email", payload["@graph"][0]["description"].lower())

    def test_bing_indexnow_key_file_matches_its_name(self) -> None:
        key = "31c6ab5cca284146bb0b26bd193d25e2"
        key_file = ROOT / f"{key}.txt"
        self.assertEqual(key_file.read_text(encoding="utf-8").strip(), key)

    def test_google_search_console_file_is_exact(self) -> None:
        path = ROOT / "googled2cf3c6d0c5a81c5.html"
        self.assertEqual(
            path.read_text(encoding="utf-8").strip(),
            "google-site-verification: googled2cf3c6d0c5a81c5.html",
        )
        sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
        self.assertNotIn("googled2cf3c6d0c5a81c5", sitemap)

    def test_legal_drafts_exist_and_are_linked_once_from_every_page(self) -> None:
        for target in ("terms", "disclaimer"):
            self.assertIn(f"{target}.html", self.pages)
            for name, html in self.pages.items():
                if name in _AKASHA_EXEMPT:
                    continue
                with self.subTest(page=name, target=target):
                    self.assertIn(f'href="{target}"', html)
        self.assertEqual(self.pages["terms.html"].count("DRAFT — NON-OPERATIVE"), 1)
        self.assertEqual(self.pages["disclaimer.html"].count("DRAFT — NON-OPERATIVE"), 1)

    def test_front_door_owns_consequential_email(self) -> None:
        home = self.pages["index.html"].lower()
        self.assertIn("akasha", home)
        self.assertIn("cryptographic seal", home)
        self.assertIn("verify.signet7.io/email/verify", home)
        for phrase in (
            "they install nothing",
            "wording still matches",
            "whether the sender is listed",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, home)
        self.assertNotIn("call them on a number you already have", home)
        self.assertNotIn("listed is not trusted", home.lower())
        self.assertNotIn("you still decide", home.lower())
        self.assertNotIn("cryptographic agent-action gating", home)
        self.assertNotIn("gate what the agent does.", home)

    def test_enterprise_page_is_plain_and_linked(self) -> None:
        self.assertIn("enterprise.html", self.pages)
        ent = self.pages["enterprise.html"]
        self.assertIn("A company can prove the email before anyone acts.", ent)
        self.assertIn("Technical specification", ent)
        self.assertIn("This brochure site does not take passwords.", ent)
        self.assertNotIn("<form", ent)
        self.assertNotIn("API token", ent)
        self.assertNotIn("EXECUTEWIRE", ent)
        self.assertNotIn("pip install", ent)
        self.assertIn('href="enterprise"', self.pages["product.html"])
        for name, html in self.pages.items():
            with self.subTest(page=name):
                self.assertNotIn("AKIA", html)
                self.assertNotIn("BEGIN PRIVATE KEY", html)
                self.assertNotIn("ghp_", html)

    def test_current_product_truth_is_bounded_to_implemented_contract(self) -> None:
        spec = self.pages["docs.html"].lower()
        product = self.pages["product.html"]
        for phrase in (
            "no separate inbound/outbound",
            "executewire",
            "purchase",
            "refund",
            "transfer",
            "s7-email-1",
            "text and html parts",
            "caller enforces the decision",
            "allow or refuse",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, spec)
        self.assertNotIn("signet7-circuit.jpg", self.pages["index.html"])
        self.assertNotIn("door-loop.mp4", product)
        self.assertNotIn("seasons-scene", product)
        self.assertNotIn("signet7-circuit.jpg", product)
        self.assertNotIn("EXECUTEWIRE", product)
        self.assertNotIn("EXECUTEWIRE", self.pages["index.html"])

    def test_docs_name_desktop_largest_email(self) -> None:
        docs = self.pages["docs.html"]
        self.assertIn('id="misc"', docs)
        self.assertIn("Miscellaneous", docs)
        self.assertIn('href="#misc"', docs)
        self.assertIn("3.75 MB", docs)
        self.assertNotIn("3.75 MiB", docs)
        self.assertNotIn("3,932,100", docs)
        self.assertIn("signet7 desktop can seal an email up to", docs.lower())
        self.assertIn('<li id="largest-email">', docs)
        self.assertNotIn("Product limits that are not part of a setup guide.", docs)
        self.assertLess(docs.find('id="spec"'), docs.find('id="misc"'))

    def test_docs_page_is_a_customer_handbook(self) -> None:
        docs = self.pages["docs.html"]
        self.assertIn("account.signet7.io/account", docs)
        self.assertIn("verify.signet7.io/email/verify", docs)
        self.assertIn("verify.signet7.io/vsn", docs)
        self.assertIn("this website never asks for it", docs.lower())
        self.assertIn("company inbox", docs.lower())
        self.assertNotIn("Create a Google Cloud app for Gmail", docs)
        self.assertNotIn("console.cloud.google.com", docs)
        self.assertNotIn("gmail.googleapis.com", docs)
        self.assertNotIn("Create the Google Cloud app first", docs)
        self.assertNotIn("check@signet7.io", docs)
        self.assertNotIn("Forward the original", docs)
        self.assertIn("outlook/manifest.xml", docs)
        self.assertIn("127.0.0.1", docs)
        self.assertTrue((ROOT / "docs" / "index.html").is_file())
        self.assertIn("/docs.html", (ROOT / "docs" / "index.html").read_text(encoding="utf-8"))
        self.assertIn("class=\"docs-manual\"", docs)
        self.assertIn("contents", docs.lower())
        self.assertIn("docs-sidebar", docs)
        self.assertIn("assets/docs.css", docs)
        self.assertIn("assets/docs-nav.js", docs)
        self.assertNotIn("door-loop.mp4", docs)
        self.assertNotIn("seasons-scene", docs)
        self.assertNotIn("admin.signet7.io", docs)
        self.assertNotIn("qual.signet7.io", docs)
        self.assertNotIn("pip install", docs)
        self.assertLess(docs.find('id="verify"'), docs.find('id="setup-sender"'))
        self.assertLess(docs.find('id="desktop-apps"'), docs.find('id="apple-mail"'))
        self.assertLess(docs.find('id="apple-mail"'), docs.find('id="spec"'))

    def test_apple_mail_docs_use_captured_screenshots(self) -> None:
        docs = self.pages["docs.html"]
        self.assertIn('id="apple-mail"', docs)
        self.assertIn('href="#apple-mail"', docs)
        self.assertIn("Seal from Apple Mail", docs)
        self.assertIn("Other Mail Account", docs)
        self.assertIn("Save this company inbox", docs)
        self.assertIn("docs-apple-mail-add-account.png", docs)
        self.assertIn("docs-apple-mail-server-settings.png", docs)
        self.assertIn("docs-signet7-mailbox-helper.png", docs)
        self.assertIn("Authentication <strong>None</strong>", docs)
        for asset in (
            "docs-apple-mail-add-account.png",
            "docs-apple-mail-server-settings.png",
            "docs-signet7-mailbox-helper.png",
        ):
            with self.subTest(asset=asset):
                self.assertTrue((ROOT / "assets" / asset).is_file())
        add_pos = docs.find("docs-apple-mail-add-account.png")
        settings_pos = docs.find("docs-apple-mail-server-settings.png")
        listening_pos = docs.find("docs-signet7-mailbox-helper.png")
        self.assertLess(add_pos, settings_pos)
        self.assertLess(settings_pos, listening_pos)
        self.assertGreaterEqual(docs.count('class="docs-figure"'), 3)

    def test_trust_page_separates_identity_evidence_and_compliance(self) -> None:
        spec = self.pages["docs.html"].lower()
        for phrase in (
            "signature-bound",
            "self-signed",
            "unresolved",
            "does not block every phishing technique",
            "evidence support is not certification",
            "seven-year default",
            "bind a signing key to a domain",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, spec)

    def test_integration_page_keeps_caller_enforcement_explicit(self) -> None:
        spec = self.pages["docs.html"].lower()
        for phrase in (
            "api / mcp-first",
            "not a replacement mailbox",
            "traditional seg",
            "endpoint agent",
            "integration is still required",
            "caller enforces",
            "treating the answer as a hint and executing anyway defeats the point",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, spec)

    def test_spec_documents_builder_http_apis(self) -> None:
        spec = self.pages["docs.html"]
        self.assertIn('id="http-apis"', spec)
        self.assertIn("https://verify.signet7.io/openapi.json", spec)
        self.assertIn("https://api.signet7.io", spec)
        self.assertIn("not live yet", spec.lower())
        self.assertIn("Authorization: Bearer", spec)
        self.assertIn("company-account machine credential", spec)
        self.assertIn("POST /api/v1/email/verify", spec)
        self.assertIn("POST /api/v1/decisions", spec)
        self.assertIn("GET /api/v1/verify", spec)
        self.assertIn("ledger integrity", spec.lower())
        self.assertIn("SIGNET7_MCP_BASE_URL", spec)
        self.assertIn("stdio FastMCP", spec)
        self.assertIn("Public Docs do not catalog admin", spec)
        self.assertNotIn("GET /api/v1/admin", spec)

    def test_program_page_retires_old_public_prices(self) -> None:
        programs = self.pages["programs.html"]
        for phrase in (
            "checking email is free. signing the email you send is the paid part.",
            "free while signet7 is in early access",
            "why there is no price on this page.",
            "pricing will not be per employee",
            "no card can be charged",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, programs.lower())
        self.assertNotIn("$0 now", programs)
        for stale_price in (
            "$12 / $29 / $99 / from $1,000",
            "$12/month",
            "$29/month",
            "$99/month",
            "$1,000/month",
        ):
            self.assertNotIn(stale_price, programs)

    def test_pilot_is_bounded_and_not_a_production_offer(self) -> None:
        pilot = self.pages["pilot.html"]
        for phrase in (
            "Founding Design Partner Evaluation",
            "four-week",
            "No automatic paid conversion",
            "not a production service",
            "Synthetic or lower-risk actions first",
            "Test one payment-instruction email.",
            "Senders with one payment-instruction workflow.",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, pilot)
        self.assertNotRegex(pilot, r"<form\b")
        self.assertNotRegex(pilot, r"Placeholder \$")

    def test_check_page_exists_and_is_honest_about_hosting(self) -> None:
        self.assertIn("check.html", self.pages)
        check = self.pages["check.html"].lower()
        self.assertIn("check the email that asks you to act", check)
        self.assertIn("this brochure site cannot run that check", check)
        self.assertIn("this brochure does not run the check", check)
        self.assertIn("unknown means no seal was found", check)
        self.assertIn("will not say a message is safe", check)
        self.assertIn("/email/verify", check)
        self.assertNotIn("no install for the other side", check)
        self.assertIn('href="/product"', self.pages["index.html"])

    def test_scenarios_page_is_living_and_cross_platform(self) -> None:
        self.assertIn("scenarios.html", self.pages)
        page = self.pages["scenarios.html"].lower()
        for phrase in (
            "living document",
            "windows and mac",
            "not a mail app",
            "small company",
            "corporation",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, page)
        self.assertIn('href="scenarios"', self.pages["product.html"])

    def test_smtp_recipes_are_cross_platform(self) -> None:
        self.assertIn("docs.html", self.pages)
        page = self.pages["docs.html"].lower()
        for phrase in ("127.0.0.1", "2525", "outlook", "apple mail", "thunderbird"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, page)

    def test_it_one_pager_exists(self) -> None:
        self.assertIn("download.html", self.pages)
        page = self.pages["download.html"].lower()
        for phrase in ("several named emails", "windows and mac", "127.0.0.1"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, page)

    def test_download_page_ships_unsigned_watch_zips(self) -> None:
        self.assertIn("download.html", self.pages)
        download = self.pages["download.html"]
        self.assertNotIn("pip install", download)
        self.assertNotIn("pypi.org", download)
        self.assertNotIn("money mailbox", download.lower())
        self.assertNotIn("is-off", download)
        self.assertNotIn("Not open yet", download)
        self.assertNotIn("unlock-form", download)
        self.assertIn("Recipients are not required to install", download)
        self.assertIn("not finished signing the app yet", download)
        self.assertIn('href="status"', download)
        self.assertIn("Register to download", download)
        self.assertIn("https://account.signet7.io/account", download)
        self.assertNotIn("href=\"files/signet7-watch-windows.zip\"", download)
        self.assertNotIn("href=\"files/signet7-watch-macos.zip\"", download)
        self.assertNotIn("href=\"files/signet7-watch-linux.zip\"", download)
        self.assertTrue((ROOT / "files" / "Signet7-Windows.zip").is_file())
        self.assertTrue((ROOT / "files" / "Signet7-Mac.zip").is_file())
        self.assertFalse((ROOT / "files" / "signet7-watch-linux.zip").exists())
        self.assertFalse((ROOT / "files" / "signet7-macos.dmg").exists())
        self.assertTrue((ROOT / "files" / "latest.json").is_file())

    def test_customer_copy_never_says_money_mailbox(self) -> None:
        paths = root_html_pages() + list((ROOT / "outlook").glob("*.html")) + [ROOT / "assets" / "motion.js"]
        for path in paths:
            with self.subTest(path=path.name):
                text = path.read_text(encoding="utf-8")
                self.assertNotIn("money mailbox", text.lower())
                self.assertNotIn("money inbox", text.lower())
                self.assertNotIn("Inbox Watch", text)
                self.assertNotIn("Recipients are not required to install Watch", text)
                self.assertNotIn("Account is not the Watch app", text)
                self.assertNotIn("qual.signet7.io", text.lower())

    def test_feedback_page_posts_send_without_mailto(self) -> None:
        html = self.pages["feedback.html"]
        js = (ROOT / "assets" / "feedback.js").read_text(encoding="utf-8")
        self.assertNotIn("<form", html)
        self.assertIn("Tell us what to build, fix, or change.", html)
        self.assertIn("Press Send", html)
        self.assertNotIn("mailto:", html)
        self.assertNotIn("qual", html.lower())
        self.assertIn('href="pilot"', self.pages["product.html"])
        self.assertIn("https://verify.signet7.io/api/v1/feedback", js)
        self.assertIn("fetch(", js)
        self.assertNotIn("mailto:", js)
        self.assertNotIn("qual", js.lower())
        programs = self.pages["programs.html"]
        self.assertIn('href="feedback"', programs)
        contact = self.pages["contact.html"]
        self.assertIn('href="feedback"', contact)
        home = self.pages["index.html"]
        self.assertIn('href="/about"', home)
        self.assertNotIn('href="feedback">Feedback</a>', home)

    def test_homepage_situation_chooser_and_terminal_install(self) -> None:
        home = self.pages["index.html"]
        self.assertNotIn("If you received one email, check it. If you run a company, register.", home)
        self.assertNotIn("data-install-chooser", home)
        self.assertNotIn("irm https://signet7.io/install.ps1 | iex", home)
        self.assertNotIn("Show options", home)
        self.assertNotIn("pip install signet7", home)
        download = self.pages["download.html"]
        self.assertNotIn("data-install-chooser", download)
        self.assertNotIn("Show options", download)
        self.assertNotIn("Chrome Web Store", home)
        self.assertNotIn("Play Store", home)
        js = (ROOT / "assets" / "install-chooser.js").read_text(encoding="utf-8")
        self.assertIn("https://account.signet7.io/account", js)
        self.assertNotIn("install.sh", js)
        self.assertNotIn("install.ps1", js)
        self.assertNotIn("pip install signet7", js)
        self.assertFalse((ROOT / "install.ps1").exists())
        self.assertFalse((ROOT / "install.sh").exists())
        integrations = self.pages["download.html"]
        self.assertIn("Do you need a download?", integrations)
        self.assertIn("Browser check — nothing to install", integrations)
        self.assertIn("Not in any app store", integrations)
        self.assertNotIn("Play Store", integrations)
        self.assertNotIn("AppSource listing", integrations.replace("not an AppSource listing", ""))
        self.assertNotIn("qual", integrations.lower())

    def test_outlook_directory_has_index_for_pages(self) -> None:
        index = ROOT / "outlook" / "index.html"
        self.assertTrue(index.is_file())
        html = index.read_text(encoding="utf-8")
        self.assertIn("manifest.xml", html)
        self.assertIn("Sideload", html)
        self.assertIn("Checkout is not live", html)
        self.assertIn("verify.signet7.io/email/verify", html)
        self.assertNotIn("qual", html.lower())

    def test_pay_page_stays_closed(self) -> None:
        self.assertIn("programs.html", self.pages)
        pay = self.pages["programs.html"]
        self.assertIn("no card can be charged", pay.lower())
        self.assertNotIn("Placeholder $", pay)
        self.assertNotIn("Placeholder $12", pay)
        self.assertNotIn("Placeholder $29", pay)
        self.assertNotIn("Placeholder $99", pay)
        self.assertIn("Registering is free", pay)
        self.assertIn("nothing can be billed today", pay)
        self.assertNotIn("free forever", pay.lower())
        self.assertNotRegex(pay, r"<form\b")
        for name, html in self.pages.items():
            with self.subTest(page=name):
                if name == "index.html":
                    self.assertIn("account.signet7.io/account", html)
                else:
                    self.assertTrue(
                        re.search(r'href="(\.\./)?register"', html)
                        or "account.signet7.io/account" in html
                    )
                self.assertNotIn("pypi.org", html)
                if name in {"product.html", "enterprise.html", "public-sector.html"}:
                    self.assertIn('class="facts"', html)
                elif name not in _AKASHA_EXEMPT:
                    self.assertNotIn('class="facts"', html)

    def test_every_page_keeps_live_service_boundary(self) -> None:
        for name, html in self.pages.items():
            if name in _AKASHA_EXEMPT:
                continue
            with self.subTest(page=name):
                self.assertIn("email check and company accounts are available", html.lower())

    def test_every_page_has_dropdown_nav(self) -> None:
        for name, html in self.pages.items():
            with self.subTest(page=name):
                if '<nav class="site-nav"' not in html or name == "docs.html":
                    continue
                self.assertIn("drop-btn", html)
                self.assertNotIn("Use cases", html)
                self.assertNotIn("Install (pip)", html)
                nav = html.split('<nav class="site-nav"', 1)[1].split("</nav>", 1)[0]
                self.assertIn(">About</button>", nav)
                self.assertNotIn(">Product</button>", nav)
                self.assertNotIn(">Solutions</button>", nav)
                self.assertNotIn(">Company</button>", nav)
                self.assertNotIn("Download the app", nav)
                self.assertNotIn(">Help</button>", nav)
                self.assertNotIn("How it works", nav)
                self.assertRegex(nav, r'href="/about">Meet the Team</a>')
                self.assertRegex(nav, r'href="/#/faq">FAQ</a>')
                self.assertRegex(nav, r'href="https://account\.signet7\.io/pricing">Pricing</a>')
                self.assertRegex(nav, r'href="/#/security">Trust &amp; security</a>')
                self.assertRegex(nav, r'href="/docs">Docs</a>')
                # Register is a header button beside the nav, not a nav item.
                self.assertNotIn(">Register</a>", nav)
                self.assertIn('class="header-register"', html)
                self.assertNotIn(">Check</button>", nav)
                self.assertNotIn(">Legal</button>", nav)
                self.assertNotIn(">Docs</button>", nav)
                self.assertNotIn('<p class="drop-head">Product</p>', nav)
                self.assertNotIn(">About Signet7</a>", nav)
        self.assertNotIn("Inbox Watch", self.pages["index.html"])
        self.assertIn("Team", self.pages["about.html"])

    def test_public_copy_does_not_overclaim(self) -> None:
        visible = re.sub(r"<[^>]+>", " ", self.all_copy).lower()
        forbidden = (
            r"signet7\s+(?:prevents|blocks|stops)\s+(?:phishing|fraud|scams|malware|ransomware)",
            r"signet7\s+makes\s+(?:email|messages?|actions?)\s+safe",
            r"verified\s+means\s+safe",
            r"unverified\s+means\s+fraud",
            r"hipaa compliant email",
            r"seven-year retention by default",
            r"no integration required",
        )
        for pattern in forbidden:
            with self.subTest(pattern=pattern):
                self.assertIsNone(re.search(pattern, visible))

    def test_public_pages_have_no_mascot(self) -> None:
        for name, html in self.pages.items():
            with self.subTest(page=name):
                low = html.lower()
                self.assertNotIn("sidekick", low)
                self.assertNotIn("data-buddy", low)
                self.assertNotIn("meet-buddy", low)
                self.assertNotIn("click me", low)
        motion = (ROOT / "assets" / "motion.js").read_text(encoding="utf-8").lower()
        css = (ROOT / "assets" / "site.css").read_text(encoding="utf-8").lower()
        for blob in (motion, css):
            self.assertNotIn("data-buddy", blob)
            self.assertNotIn("sidekick", blob)
            self.assertNotIn("buddy-hit", blob)

    def test_homepage_is_a_customer_front_door(self) -> None:
        home = self.pages["index.html"]
        low = home.lower()
        self.assertIn("<h1>akasha</h1>", low)
        self.assertIn("akasha.css", low)
        self.assertNotIn("site-nav", low)
        self.assertNotIn("pip install signet7", home)
        self.assertNotIn("Verifiable Sender Network", home)
        self.assertIn("https://account.signet7.io/account", home)
        self.assertIn("/s7-mark.png", home)
        self.assertIn("verify.signet7.io/email/verify", low)
        self.assertIn('href="/programs"', low)
        self.assertNotRegex(home, r"<form\b")
        self.assertNotIn("executewire", low)
        self.assertIn("they install nothing", low)
        self.assertIn("Programs", self.pages["product.html"])
        self.assertIn('href="programs"', self.pages["product.html"])
        self.assertIn("What Signet7 desktop does", self.pages["download.html"])
        self.assertIn("What does Signet7 desktop do?", self.pages["faq.html"])
        self.assertIn("the no-install door", self.pages["faq.html"])
        self.assertIn("Recipients are still not required to install", self.pages["faq.html"])
        self.assertNotIn("going to the factory", self.pages["faq.html"])
        self.assertIn("id=\"three-jobs\"", self.pages["faq.html"])
        self.assertIn("id=\"status-chips\"", self.pages["faq.html"])
        self.assertIn("only between you and them", self.pages["faq.html"])
        self.assertIn("company account", self.pages["faq.html"].lower())
        self.assertIn("Sideload is not the desktop app", self.pages["faq.html"])
        self.assertNotIn("Inbox Watch", self.pages["faq.html"])
        self.assertNotIn("Recipients are not required to install Watch", self.pages["faq.html"])
        self.assertIn("more than one work email", self.pages["faq.html"])
        self.assertIn("own key", self.pages["faq.html"])
        self.assertNotIn("One listing covers every mailbox", self.pages["faq.html"])
        self.assertIn("Named work emails", self.pages["enterprise.html"])
        programs = self.pages["programs.html"]
        self.assertNotIn("Governed agents", programs)
        self.assertIn("Free access should buy real evidence, not unused licences.", programs)
        self.assertIn('href="status"', programs)


class ContentSecurityPolicy(unittest.TestCase):
    """GitHub Pages cannot set response headers, so the policy ships in the markup.

    frame-ancestors is ignored when delivered via <meta>; it is declared here so the
    policy is correct the moment the domain moves behind a header-capable layer, which
    must happen before any verification surface is hosted on signet7.io.
    """

    def setUp(self) -> None:
        self.pages = {
            path.name: path.read_text(encoding="utf-8") for path in root_html_pages()
        }
        self.pages["index.html"] = home_page_markup()

    def test_every_page_declares_the_restrictive_policy(self) -> None:
        self.assertTrue(self.pages)
        home = self.pages["index.html"]
        self.assertIn("Content-Security-Policy", home)
        self.assertIn("sha256-", home)
        for name, html in self.pages.items():
            if name in _AKASHA_EXEMPT:
                continue
            with self.subTest(page=name):
                self.assertIn("Content-Security-Policy", html)
                for directive in (
                    "default-src 'self'",
                    "object-src 'none'",
                    "base-uri 'none'",
                    "frame-ancestors 'none'",
                    "upgrade-insecure-requests",
                ):
                    self.assertIn(directive, html)
                self.assertIn('<meta name="referrer" content="strict-origin-when-cross-origin">', html)
                self.assertIn('<meta http-equiv="X-Content-Type-Options" content="nosniff">', html)

    def test_no_inline_script_or_style_can_silently_rely_on_an_exemption(self) -> None:
        """Self-hosted motion scripts are allowed. index.html may ship hashed inline JSON-LD."""
        for name, html in self.pages.items():
            with self.subTest(page=name):
                self.assertNotIn("unsafe-inline", html)
                self.assertNotIn("<style", html)
                self.assertNotIn('style="', html)
                for match in re.finditer(r"<script([^>]*)>(.*?)</script>", html, flags=re.I | re.S):
                    attrs, body = match.group(1), match.group(2)
                    if name == "index.html" and 'type="application/ld+json"' in attrs:
                        self.assertIn("sha256-", html)
                        continue
                    self.assertTrue('src="assets/' in attrs or 'src="/assets/' in attrs)
                    self.assertNotIn("http:", attrs.lower())
                    self.assertEqual(body.strip(), "")

    def test_every_page_has_theme_switch_and_dark_scene_asset(self) -> None:
        css = (ROOT / "assets" / "site.css").read_text(encoding="utf-8")
        self.assertNotIn("tech-scene.jpg", css)
        self.assertNotIn("tech-scene-dark.jpg", css)
        self.assertTrue((ROOT / "assets" / "theme.js").is_file())
        for name, html in self.pages.items():
            with self.subTest(page=name):
                if name == "index.html":
                    self.assertIn('content="#0c1018"', html)
                    self.assertNotIn("theme.js", html)
                    continue
                if name in {"register.html"}:
                    continue
                self.assertIn('data-theme="dark"', html)
                self.assertNotIn("data-theme-toggle", html)
                self.assertNotIn("Dark mode", html)
                self.assertNotIn("Light mode", html)
                self.assertIn('src="assets/theme.js', html)
                self.assertIn('src="/s7-mark.png"', html)
                self.assertIn('class="header-verify"', html)
                self.assertIn(">Login</a>", html)
                self.assertNotIn(">Login to Signet7</a>", html)
                self.assertNotIn("signet7-logo-mark.png", html)
                register = re.search(r'class="header-register" href="([^"]+)"', html)
                login = re.search(r'class="account-login" href="([^"]+)"', html)
                self.assertIsNotNone(register)
                self.assertIsNotNone(login)
                self.assertNotEqual(register.group(1), login.group(1))
        theme = (ROOT / "assets" / "theme.js").read_text(encoding="utf-8")
        self.assertIn('data-theme", "dark"', theme)
        self.assertNotIn("s7-theme-v2", theme)
        home = self.pages["index.html"]
        low = home.lower()
        self.assertIn("akasha", low)
        self.assertNotIn("cad-envelope", low)
        self.assertNotIn("sell-hero", low)
        self.assertNotIn("signet7-circuit.jpg", low)
        motion = (ROOT / "assets" / "motion.js").read_text(encoding="utf-8")
        self.assertNotIn("Next · Verifiable Sender Network (VSN)", motion)
        self.assertIn("Next · Look up a company", motion)

    def test_dark_mode_uses_tokens_so_menus_keep_ink(self) -> None:
        css = (ROOT / "assets" / "site.css").read_text(encoding="utf-8")
        self.assertIn("--card:", css)
        self.assertIn("--ink:", css)
        self.assertIn('html[data-theme="dark"]', css)
        self.assertIn(".home .site-nav .drop-menu a", css)
        self.assertNotIn(".drop-menu a { color: #e8eef4", css)

    def test_outlook_stay_in_mail(self) -> None:
        manifest = (ROOT / "outlook" / "manifest.xml").read_text(encoding="utf-8")
        self.assertIn("<SupportsPinning>true</SupportsPinning>", manifest)
        self.assertIn("MessageComposeCommandSurface", manifest)
        self.assertIn("https://signet7.io/contact", manifest)
        self.assertIn("<Version>1.0.2.0</Version>", manifest)
        self.assertNotIn("OnMessageSend", manifest)
        self.assertNotIn("LaunchEvent", manifest)
        self.assertNotIn("signet7.io/support", manifest)
        edit = manifest.split('xsi:type="ItemEdit"', 1)[1].split("</Form>", 1)[0]
        self.assertNotIn("RequestedHeight", edit)
        pane = (ROOT / "outlook" / "taskpane.html").read_text(encoding="utf-8")
        self.assertIn("inviteBtn", pane)
        js = (ROOT / "outlook" / "taskpane.js").read_text(encoding="utf-8")
        self.assertIn("/api/v1/vsn/listing", js)
        self.assertIn("account.signet7.io/account?invite=", js)
        self.assertNotIn("This message was sealed with Signet7", js)
        compose = (ROOT / "outlook" / "compose.js").read_text(encoding="utf-8")
        self.assertIn("signet7-invite-asked-v1", compose)
        self.assertIn("signet7-sender-token-v1", compose)
        self.assertIn("roamingSettings", compose)
        self.assertIn("invitePrompt", compose)
        # compose may inject an invitation line when appropriate; sealing still stays in Signet7.
        self.assertNotIn("verify.signet7.io/email/verify", compose)
        html = (ROOT / "outlook" / "compose.html").read_text(encoding="utf-8")
        self.assertIn("inviteBtn", html)
        self.assertIn("Do not put a check link in the business letter", html)

    def test_outlook_pane_uses_same_two_facts_as_the_website_check(self) -> None:
        js = (ROOT / "outlook" / "taskpane.js").read_text(encoding="utf-8")
        pane = (ROOT / "outlook" / "taskpane.html").read_text(encoding="utf-8")
        self.assertIn("function wordsLine", js)
        self.assertIn("function listingLine", js)
        self.assertIn("function formatRecipientResult", js)
        self.assertIn("formatRecipientResult(", js)
        self.assertIn("Words match", js)
        self.assertIn("Words do not match", js)
        self.assertIn("No seal", js)
        self.assertIn("Listed", js)
        self.assertIn("Not listed", js)
        self.assertIn("Listing doesn’t match this address", js)
        self.assertIn("The words still match the seal.", js)
        self.assertIn("Do not pay.", js)
        self.assertNotIn("Call a number you already have.", js)
        self.assertNotIn("Call the person you already know.", js)
        self.assertNotIn("known callback", js)
        self.assertIn("Ordinary mail", js)
        self.assertNotIn("safe to pay", js.lower())
        self.assertNotIn("congrats", js.lower())
        self.assertNotIn("Words matching is not safe to pay", js)
        self.assertNotIn("VSN lookup", js)
        self.assertNotIn("Verifiable Sender", js)
        self.assertNotIn("safe to pay", pane.lower())
        self.assertNotIn("VSN", pane)

    def test_outlook_check_stays_on_the_signet7_host(self) -> None:
        pane = (ROOT / "outlook" / "taskpane.html").read_text(encoding="utf-8")
        js = (ROOT / "outlook" / "taskpane.js").read_text(encoding="utf-8")
        compose = (ROOT / "outlook" / "compose.js").read_text(encoding="utf-8")
        self.assertNotIn('id="baseUrl"', pane)
        self.assertNotIn('getElementById("baseUrl")', js)
        self.assertNotIn('getElementById("baseUrl")', compose)
        self.assertIn("https://verify.signet7.io", js)
        self.assertIn("https://seal.signet7.io", compose)

    def test_marketing_kit_honest_watch_and_frozen_h1(self) -> None:
        home = self.pages["index.html"]
        self.assertIn("<h1>Akasha</h1>", home)
        self.assertIn("cryptographic seal", home.lower())
        self.assertIn("https://verify.signet7.io/email/verify", home)
        how = self.pages["check.html"]
        self.assertIn("https://verify.signet7.io/email/verify", how)
        self.assertIn("Check the email that asks you to act.", how)
        self.assertNotIn("never check this", how.lower())
        self.assertNotIn("never check them again", how.lower())
        download = self.pages["download.html"]
        self.assertNotIn("uninstall.ps1", download)
        self.assertIn("The app has Check for update", download)
        self.assertIn("Records on the office computer", download)
        watch = self.pages["download.html"]
        self.assertNotIn("uninstall.ps1", watch)
        self.assertIn("This is not set and forget", watch)
        vsn = self.pages["vsn.html"]
        self.assertIn("You list your address", vsn)
        self.assertIn("They list theirs", vsn)
        self.assertIn("link-loop", vsn)
        self.assertIn("https://verify.signet7.io/email/verify", vsn)
        self.assertIn("Check an email now", vsn)
        self.assertNotIn("door-loop.mp4", vsn)
        kit = "\n".join(
            self.pages[n]
            for n in ("check.html", "download.html", "vsn.html")
        ).lower()
        self.assertNotIn("verified means trusted", kit)
        self.assertNotIn("is safe to pay", kit)
        one = self.pages["check.html"]
        self.assertIn("Accounts payable", one)
        self.assertIn('href="/product"', home)
        self.assertNotIn("site-nav", home)
        self.assertIn("account.signet7.io/account", self.pages["product.html"])
        self.assertIn('href="docs#seal"', self.pages["product.html"])
        self.assertIn("What Signet7 does", self.pages["product.html"])
        self.assertIn("Signing what you send", self.pages["product.html"])
        self.assertNotIn("Optional stamp", self.pages["product.html"])
        self.assertNotIn("one company inbox", self.pages["docs.html"].lower())
        self.assertNotIn("one company inbox", self.pages["download.html"].lower())
        self.assertNotIn("one company inbox", self.pages["download.html"].lower())
    def test_try_samples_and_locked_register_login(self) -> None:
        home = self.pages["index.html"]
        self.assertIn("verify.signet7.io/email/verify", home)
        self.assertIn("account.signet7.io/account", home)
        self.assertIn("account.signet7.io/login", home)
        self.assertNotIn("cad-envelope", home.lower())
        css = (ROOT / "assets" / "site.css").read_text(encoding="utf-8")
        self.assertIn(".site-header {\n  position: fixed;", css)

    def test_outlook_sideload_does_not_whisper_hedge(self) -> None:
        manifest = (ROOT / "outlook" / "manifest.xml").read_text(encoding="utf-8")
        readme = (ROOT / "outlook" / "README.md").read_text(encoding="utf-8")
        for blob in (manifest, readme):
            lower = blob.lower()
            self.assertNotIn("verified is not safe", lower)
            self.assertNotIn("unknown is not fraud", lower)
            self.assertNotIn("listed is not trusted", lower)
            self.assertNotIn("you still decide", lower)
            self.assertNotIn("safe to pay", lower)
        self.assertIn("Sign and verify email using Signet7", manifest)
        self.assertIn("Not Exchange.", readme)
        self.assertIn("Sideload `manifest.xml`.", readme)

    def _assert_page_does_not_name_vsn(self, html: str) -> None:
        visible = re.sub(r"<[^>]+>", " ", html)
        self.assertIsNone(re.search(r"\bVSN\b", visible))
        desc = re.search(r'<meta name="description" content="([^"]*)"', html)
        self.assertIsNotNone(desc)
        self.assertNotIn("VSN", desc.group(1))
        og = re.search(r'<meta property="og:description" content="([^"]*)"', html)
        self.assertIsNotNone(og)
        self.assertNotIn("VSN", og.group(1))
        self.assertNotIn("Verifiable Sender Network", html)

    def test_customer_pages_do_not_name_vsn(self) -> None:
        for name in (
            "about.html",
            "check.html",
            "vsn.html",
            "docs.html",
            "enterprise.html",
            "check.html",
            "index.html",
            "download.html",
            "download.html",
            "vsn.html",
            "check.html",
            "pilot.html",
            "scenarios.html",
            "docs.html",
            "trust-center.html",
            "product.html",
            "programs.html",
            "vsn.html",
            "download.html",
            "download.html",
        ):
            with self.subTest(page=name):
                self._assert_page_does_not_name_vsn(self.pages[name])

    def test_docs_page_does_not_lead_with_vsn(self) -> None:
        page = self.pages["docs.html"]
        self._assert_page_does_not_name_vsn(page)
        self.assertIn("verify.signet7.io/vsn", page)
        self.assertIn("Look up a company", page)
        self.assertIn("Listing lookup", page)
        self.assertIn("https://verify.signet7.io/vsn", page)
        self.assertIn("listing doesn't match this address", page.lower())
        self.assertIn("listing lookup is available", page.lower())
        self.assertNotIn("a managed company directory is not", page)
        self.assertNotIn("VSN lookup", page)

    def test_docs_page_visible_copy_does_not_name_vsn(self) -> None:
        """Recipients never need the word VSN. Keep the /vsn lookup URL."""
        page = self.pages["docs.html"]
        visible = re.sub(r"<[^>]+>", " ", page)
        self.assertIsNone(re.search(r"vsn", visible, re.I))
        self.assertIn('href="https://verify.signet7.io/vsn"', page)
        self.assertIn("Look up a company", page)
        self.assertIn("Listing lookup", page)

    def test_docs_nav_uses_direct_faq_and_security_links(self) -> None:
        nav = self.pages["docs.html"].split('<nav class="site-nav"', 1)[1].split("</nav>", 1)[0]
        self.assertRegex(nav, r'href="/faq">FAQ</a>')
        self.assertRegex(nav, r'href="/security">Trust &amp; security</a>')
        self.assertNotIn('href="/#/faq"', nav)
        self.assertNotIn('href="/#/security"', nav)

    def test_docs_page_does_not_whisper_then_you_decide(self) -> None:
        page = self.pages["docs.html"]
        self.assertIn("Verified, Not Verified, or Unknown.", page)
        self.assertNotIn("then you decide", page.lower())
        self.assertNotIn("you still decide", page.lower())
        self.assertNotIn("permission to pay", page.lower())
        self.assertNotIn("Verified is not safe", page)

    def test_check_page_does_not_whisper_then_you_decide(self) -> None:
        check = self.pages["check.html"]
        self._assert_page_does_not_name_vsn(check)
        self.assertIn("https://verify.signet7.io/vsn", check)
        self.assertIn("Listed for this address", check)
        self.assertIn("Unknown means no seal was found", check)
        self.assertNotIn("then you decide", check.lower())
        self.assertNotIn("you still decide", check.lower())
        self.assertNotIn("permission to pay", check.lower())
        self.assertNotIn("Verified is not safe", check)

    def test_check_page_visible_copy_does_not_name_vsn(self) -> None:
        """Recipients never need the word VSN. Keep the /vsn lookup URL."""
        check = self.pages["check.html"]
        visible = re.sub(r"<[^>]+>", " ", check)
        self.assertIsNone(re.search(r"vsn", visible, re.I))
        self.assertIn('href="https://verify.signet7.io/vsn"', check)
        self.assertIn("Look up a company", check)
        self.assertIn("Listed for this address", check)

    def test_how_page_does_not_whisper_permission_to_pay(self) -> None:
        how = self.pages["check.html"]
        self._assert_page_does_not_name_vsn(how)
        self.assertIn("Unknown means no seal was found", how)
        self.assertIn("Checking does not create a seal", how)
        self.assertNotIn("permission to pay", how.lower())
        self.assertIn("Check the email that asks you to act.", how)

    def test_companies_page_does_not_lead_with_vsn(self) -> None:
        page = self.pages["vsn.html"]
        self._assert_page_does_not_name_vsn(page)
        self.assertIn("Look up a company", page)
        lower = page.lower()
        self.assertIn("listing doesn", lower)
        self.assertIn("match this address", lower)
        self.assertIn("You list your address", page)
        self.assertIn("They list theirs", page)
        self.assertNotIn("VSN lookup", page)
        self.assertNotIn("one listing covers every mailbox", page.lower())
        self.assertIn("https://verify.signet7.io/email/verify", page)

    def test_watch_and_download_do_not_name_vsn(self) -> None:
        download = self.pages["download.html"]
        self._assert_page_does_not_name_vsn(download)
        self.assertIn("Each of those emails gets its own listing.", download)
        self.assertIn("not every staff laptop", download.lower())
        self.assertIn("Recipients are not required to install it", download)
        self.assertNotIn("Qual", download)

    def test_homepage_does_not_name_vsn(self) -> None:
        home = self.pages["index.html"]
        self._assert_page_does_not_name_vsn(home)
        motion = (ROOT / "assets" / "motion.js").read_text(encoding="utf-8")
        css = (ROOT / "assets" / "site.css").read_text(encoding="utf-8")
        self.assertNotIn("Verifiable Sender Network (VSN)", motion)
        self.assertNotIn("VSN (Verifiable Sender Network)", motion)
        self.assertNotIn('data-panel="vsn"', home)
        self.assertNotIn('data-panel="listing"', home)
        self.assertNotIn('name === "vsn"', motion)
        self.assertIn('name === "listing"', motion)
        self.assertNotIn(".vsn-section", css)
        self.assertIn("akasha", home.lower())

    def test_public_copy_does_not_say_one_listing_covers_every_mailbox(self) -> None:
        for name, html in self.pages.items():
            low = html.lower()
            with self.subTest(page=name):
                self.assertNotIn("one listing covers every mailbox", low)
                self.assertNotIn("covers every mailbox", low)
                self.assertNotIn("bound to a domain", low)
        docs = self.pages["docs.html"]
        self.assertIn("addresses assigned to it", docs)
        self.assertIn("Domain-wide is a choice", docs)

    def test_seal_path_is_unsigned_preview_not_a_signed_wait(self) -> None:
        faq = self.pages["faq.html"]
        docs = self.pages["docs.html"]
        smtp = self.pages["docs.html"]
        self.assertIn("Seal: Early access (signing incomplete).", faq)
        self.assertNotIn("Seal: Not yet as a signed product", faq)
        self.assertIn("App signing is not finished yet — not Authenticode", docs)
        self.assertIn("this is not Authenticode", docs)
        self.assertNotIn("Not available yet.", docs)
        self.assertNotIn("The signed helper is not downloadable yet", docs)
        self.assertIn("desktop helper cryptographically seals that exact message", smtp)
        self.assertIn("Early access status", smtp)
        self.assertIn("not Authenticode", smtp)
        self.assertNotIn("Verified is not safe", smtp)

    def test_faq_status_still_names_pay_visible_and_off(self) -> None:
        faq = self.pages["faq.html"]
        self.assertIn("Pay: visible and off", faq)
        self.assertIn("Signet7 desktop: Early access (signing incomplete)", faq)
        self.assertNotIn("Inbox Watch", faq)


if __name__ == "__main__":
    unittest.main()

