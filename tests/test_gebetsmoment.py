"""Build the website from source and check the public legal-page navigation."""
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import unquote, urljoin, urlsplit

SOURCE = Path(__file__).resolve().parents[1]
PAIRS = {
    "datenschutz": "en/privacy",
    "support": "en/support",
    "impressum": "en/imprint",
    "nutzungsbedingungen": "en/terms",
}


class Document(HTMLParser):
    def __init__(self, content):
        super().__init__()
        self.tags = []
        self.feed(content)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


class GebetsmomentBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.temp.name).resolve() / "site"
        subprocess.run([sys.executable, str(SOURCE / "build.py"), str(cls.root)], check=True)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_all_eight_pages_have_content_and_correct_language(self):
        for de, en in PAIRS.items():
            for route, language in [(de, "de"), (en, "en")]:
                with self.subTest(route=route):
                    html = (self.root / "gebetsmoment" / route / "index.html").read_text()
                    doc = Document(html)
                    self.assertIn(("html", {"lang": language}), doc.tags)
                    self.assertIn('href="mailto:hello@hadireda.com', html)
                    self.assertIn("Compare 123 GmbH", html)
                    self.assertNotIn("{{", html)
                    self.assertNotIn("EINTRAGEN", html)
                    self.assertNotIn("Erklärung in Vorbereitung", html)
                    self.assertTrue(any(tag == "h1" for tag, _ in doc.tags))
                    self.assertIn('<meta name="robots" content="noindex, nofollow">', html)
                    self.assertNotIn('class="preview-notice"', html)

    def test_language_switch_and_canonical_return_to_same_document(self):
        for de, en in PAIRS.items():
            for route, other, language in [(de, en, "en"), (en, de, "de")]:
                url = f"https://hadireda.com/gebetsmoment/{route}/"
                target = f"https://hadireda.com/gebetsmoment/{other}/"
                doc = Document((self.root / "gebetsmoment" / route / "index.html").read_text())
                self.assertTrue(any(tag == "a" and attrs.get("hreflang") == language
                                    and urljoin(url, attrs.get("href", "")) == target
                                    for tag, attrs in doc.tags), route)
                self.assertTrue(any(tag == "link" and attrs.get("rel") == "canonical"
                                    and attrs.get("href") == url for tag, attrs in doc.tags), route)

    def test_all_local_links_assets_and_anchors_resolve(self):
        for page in self.root.rglob("*.html"):
            url = "https://hadireda.com/" + page.relative_to(self.root).as_posix()
            for tag, attrs in Document(page.read_text()).tags:
                for key in ("href", "src"):
                    if key not in attrs:
                        continue
                    ref = urlsplit(urljoin(url, attrs[key]))
                    if ref.scheme not in ("http", "https") or ref.netloc != "hadireda.com":
                        continue
                    target = self.root / unquote(ref.path).lstrip("/")
                    if target.is_dir():
                        target = target / "index.html"
                    self.assertTrue(target.is_file(), f"{page.relative_to(self.root)} -> {attrs[key]}")
                    if ref.fragment and target.suffix == ".html":
                        ids = [a.get("id") for _, a in Document(target.read_text()).tags]
                        self.assertIn(unquote(ref.fragment), ids, f"{page} -> {attrs[key]}")

    def test_shared_provider_and_existing_routes_are_preserved(self):
        for route in ["impressum", "en/imprint"]:
            html = (self.root / "gebetsmoment" / route / "index.html").read_text()
            self.assertIn("Hadi Reda", html)
        for route in ["", "gebetsmoment", "gebetsmoment/datenloeschung", "stapel", "arzt24", "bildschirmzeit"]:
            self.assertTrue((self.root / route / "index.html").is_file(), route)
        self.assertIn('class="preview-notice"', (self.root / "arzt24/index.html").read_text())
        self.assertEqual((self.root / "CNAME").read_text().strip(), "hadireda.com")
        self.assertTrue((self.root / ".nojekyll").exists())


if __name__ == "__main__":
    unittest.main()
