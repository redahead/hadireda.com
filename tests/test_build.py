"""Build the actual website and check its public pages before publication."""
import json
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


SOURCE = Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.references = []
        self.ids = set()
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        for key in ("href", "src"):
            if attrs.get(key):
                self.references.append(attrs[key])


class WebsiteBuild(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.output.cleanup)
        cls.root = Path(cls.output.name).resolve()
        subprocess.run([sys.executable, str(SOURCE / "build.py"), str(cls.root)], check=True)
        cls.pages = {p.relative_to(cls.root).as_posix(): p.read_text(encoding="utf-8")
                     for p in cls.root.rglob("*.html")}

    def test_stapel_privacy_is_rendered_with_provider_and_contact(self):
        html = self.pages["stapel/datenschutz/index.html"]
        self.assertIn("<h1>Datenschutzerklärung Stapel</h1>", html)
        self.assertIn("2. Zugriff auf deine Fotomediathek", html)
        self.assertIn("Compare 123 GmbH, Gartenheimstraße", html)
        self.assertIn('href="mailto:hello@hadireda.com"', html)
        self.assertNotIn("Erklärung in Vorbereitung", html)

    def test_support_faq_follows_shared_contact(self):
        html = self.pages["stapel/support/index.html"]
        self.assertLess(html.index("<h2>Kontakt</h2>"), html.index("<h2>Häufige Fragen</h2>"))
        self.assertLess(html.index("<h2>Häufige Fragen</h2>"), html.index("<h2>Daten und Konto löschen</h2>"))
        self.assertIn("Ein Screenshot liegt im falschen Stapel.", html)
        self.assertIn("Zuletzt gelöscht", html)
        self.assertIn('href="mailto:hello@hadireda.com?subject=Stapel%20Support"', html)

    def test_existing_apps_keep_fallback_when_no_fragment_exists(self):
        for app in json.loads((SOURCE / "apps.json").read_text(encoding="utf-8")):
            slug = app["slug"]
            content = SOURCE / "content" / slug
            if not (content / "datenschutz.html").exists() and not (content / "pages/datenschutz/index.html").exists():
                self.assertIn("Erklärung in Vorbereitung", self.pages[f"{slug}/datenschutz/index.html"])
            if not (SOURCE / "content" / slug / "support.html").exists():
                self.assertNotIn("Ein Screenshot liegt im falschen Stapel.", self.pages[f"{slug}/support/index.html"])

    def test_generated_links_assets_and_tokens(self):
        parsed = {path: Page(html) for path, html in self.pages.items()}
        for path, html in self.pages.items():
            with self.subTest(page=path):
                self.assertNotRegex(html, r"\{\{[A-Z_]+\}\}")
                for reference in parsed[path].references:
                    url = urlsplit(reference)
                    if url.scheme or url.netloc:
                        continue
                    target = ((self.root / unquote(url.path.lstrip("/"))) if url.path.startswith("/")
                              else (self.root / path).parent / unquote(url.path))
                    if not url.path:
                        target = self.root / path
                    if target.is_dir():
                        target = target / "index.html"
                    target = target.resolve()
                    self.assertTrue(target.exists(), f"{path}: missing {reference}")
                    if url.fragment and target.suffix == ".html":
                        target_path = target.relative_to(self.root).as_posix()
                        self.assertIn(unquote(url.fragment), parsed[target_path].ids, f"{path}: missing anchor {reference}")

    def test_stapel_identity_and_hosting_files(self):
        html = self.pages["stapel/index.html"]
        self.assertIn("Screenshots aufräumen. Platz frei.", html)
        self.assertIn('src="../assets/apps/stapel/icon.png"', html)
        self.assertNotIn("App in Vorbereitung", html)
        self.assertEqual((self.root / "CNAME").read_text().strip(), "hadireda.com")
        self.assertTrue((self.root / ".nojekyll").exists())
        self.assertEqual((self.root / "robots.txt").read_text(), "User-agent: *\nDisallow: /\n")
        for path, html in self.pages.items():
            with self.subTest(page=path):
                self.assertIn('name="robots" content="noindex, nofollow"', html)
                self.assertIn('class="preview-notice"', html)


if __name__ == "__main__":
    unittest.main()
