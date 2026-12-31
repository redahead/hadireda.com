"""Generates the static hadireda.com pages with shared header/footer and relative links."""
import os, sys, json, shutil, re
from pathlib import Path
from urllib.parse import quote
from html import escape

SOURCE = Path(__file__).resolve().parent
ROOT = str(Path(sys.argv[1]).resolve()) if len(sys.argv) > 1 else str(SOURCE / "docs")
Path(ROOT).mkdir(parents=True, exist_ok=True)
shutil.copytree(SOURCE / "assets", Path(ROOT) / "assets", dirs_exist_ok=True)

ICON = ('<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" '
        'stroke-linejoin="round" stroke-linecap="round" aria-hidden="true">'
        '<path d="M12 3 2 8l10 5 10-5-10-5Z"/><path d="m2 13 10 5 10-5"/>'
        '<path d="m2 17.5 10 5 10-5" opacity=".55"/></svg>')

COMPANY = "Compare 123 GmbH"
DIRECTOR = "Reda Hadi"
EMAIL = "hello@hadireda.com"
SUPPORT = "hello@hadireda.com"
# Prepared for operator approval; only these complete app pages omit the preview banner.
LEGAL_RELEASE_PAGES = {"gebetsmoment"}
TODO = lambda s: f'<span class="todo">{s}</span>'


GLYPH = ('<svg class="glyph" viewBox="0 0 26 26" aria-hidden="true">'
         '<rect x="5" y="9" width="18" height="14" rx="2" fill="#c8d1e2" transform="rotate(6 14 16)"/>'
         '<rect x="4" y="7" width="18" height="14" rx="2" fill="#eef1f7" stroke="#1d2233" stroke-width="1.5" transform="rotate(-3 13 14)"/>'
         '<path d="M3 5.5a2 2 0 0 1 2-2h5l2 2h9a2 2 0 0 1 2 2V18a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2Z" fill="#2b44d6"/></svg>')

ARROW = ('<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2" '
         'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 10h12M11 5l5 5-5 5"/></svg>')
APPLE = ('<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M16.4 12.6c0-2.6 2.1-3.8 2.2-3.9-1.2-1.8-3.1-2-3.7-2-1.6-.2-3.1.9-3.9.9-.8 0-2-.9-3.3-.9-1.7 0-3.3 1-4.2 2.5-1.8 3.1-.5 7.7 1.3 10.2.9 1.2 1.9 2.6 3.2 2.6 1.3-.1 1.8-.8 3.3-.8 1.6 0 2 .8 3.4.8 1.4 0 2.3-1.3 3.1-2.5 1-1.4 1.4-2.8 1.4-2.9 0 0-2.8-1-2.8-4Z"/><path d="M13.9 4.9c.7-.9 1.2-2 1-3.2-1 .1-2.3.7-3 1.6-.7.8-1.2 2-1.1 3.1 1.2.1 2.4-.6 3.1-1.5Z"/></svg>')


def binder(tabs, active, inner, stacked=True):
    """Blatt mit Reitern. tabs: Liste (key, label, href)."""
    links = ""
    for k, label, href in tabs:
        current = ' aria-current="page"' if k == active else ''
        links += f'<a class="tab" href="{href}"{current}>{label}</a>'
    cls = "binder stacked" if stacked else "binder"
    return f'<div class="{cls}"><nav class="tabs" aria-label="Seiten">{links}</nav><div class="sheet">{inner}</div></div>'


def page(path, title, desc, body, current=""):
    depth = path.count("/") + 1 if path else 0
    p = "../" * depth  # prefix to site root
    def nav(href, label, key):
        cur = ' aria-current="page"' if key == current else ""
        return f'<a href="{p}{href}"{cur}>{label}</a>'
    html = f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#dde3ee">
<link rel="preload" href="{p}assets/fonts/schibsted-grotesk-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{p}assets/style.css">
<link rel="icon" href="{p}assets/favicon.svg" type="image/svg+xml">
</head>
<body>
<a class="skip-link" href="#inhalt">Zum Inhalt</a>
<header class="site-header">
  <div class="wrap">
    <a class="wordmark" href="{p}index.html">{GLYPH}hadireda</a>
    <nav class="nav" aria-label="Hauptnavigation">
      {nav("index.html", "Apps", "apps")}
      {nav("impressum/index.html", "Impressum", "impressum")}
      {nav("datenschutz/index.html", "Datenschutz", "datenschutz")}
    </nav>
  </div>
</header>
<aside class="preview-notice"><div class="wrap"><strong>Vorschau</strong> · Die Rechtstexte sind noch in Vorbereitung. Diese Fassung ist noch nicht für die Verwendung als App-Store-Rechtstext vorgesehen.</div></aside>
<main id="inhalt">
{body.replace("{{ROOT}}", p)}
</main>
<footer class="site-footer">
  <div class="wrap">
    <span>© 2026 {COMPANY}</span>
    <nav aria-label="Fußnavigation">
      <a href="{p}impressum/index.html">Impressum</a>
      <a href="{p}datenschutz/index.html">Datenschutz</a>
      <a href="mailto:{EMAIL}">{EMAIL}</a>
    </nav>
  </div>
</footer>
</body>
</html>
"""
    html = re.sub(r'href="([^"#?]*)index\.html"', lambda m: 'href="' + (m[1] or './') + '"', html)
    out = os.path.join(ROOT, path, "index.html") if path else os.path.join(ROOT, "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as f:
        f.write(html)


# ---------------------------------------------------------------
# APPS – neue App hinzufügen: Eintrag ergänzen, Icon und Screens unter
# assets/apps/<slug>/ ablegen (icon.png, screen-1.jpg … screen-3.jpg).
# ---------------------------------------------------------------
APPS = json.loads((SOURCE / "apps.json").read_text())


def fragment(slug, name):
    """Optionales HTML-Fragment aus content/<slug>/<name>.html; {{COMPANY}} und {{EMAIL}} werden ersetzt."""
    path = SOURCE / "content" / slug / f"{name}.html"
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8").replace("{{COMPANY}}", COMPANY).replace("{{EMAIL}}", EMAIL)


def t(app, text):
    """Platzhalter nur bei Apps, für die noch Inhalte fehlen."""
    return text


def app_tabs(app, prefix):
    base = f"{prefix}{app['slug']}/"
    return [("app", app["name"], f"{base}index.html"),
            ("support", "Support", f"{base}support/index.html"),
            ("datenschutz", "Datenschutz", f"{base}datenschutz/index.html")]

LEGAL_TABS = lambda prefix: [("impressum", "Impressum", f"{prefix}impressum/index.html"),
                             ("datenschutz", "Datenschutz", f"{prefix}datenschutz/index.html")]


def icon(app, root):
    if app.get("missing"):
        return f'<div class="app-icon is-missing"><span aria-hidden="true">S</span></div>'
    return (f'<img class="app-icon" src="{root}assets/apps/{app["slug"]}/icon.png" '
            f'width="256" height="256" alt="App-Icon {app["name"]}">')


def fan(app, root):
    if not app["screens"]:
        return ""
    phones = "".join(
        f'<figure class="phone p{i}"><img src="{root}assets/apps/{app["slug"]}/screen-{i}.jpg" '
        f'width="600" height="1298" alt="{alt}" loading="lazy"></figure>'
        for i, alt in enumerate(app["screens"], 1))
    return f'<div class="fan-stage" style="--app:{app["color"]}"><div class="fan">{phones}</div></div>'


def home_card(app):
    return f"""<div class="app-id">
  {icon(app, "")}
  <div><h2>{app["name"]}</h2><p>{t(app, app["platform"])}</p></div>
</div>
<p class="app-blurb">{t(app, app["blurb"])}</p>
<div class="actions">
  <a class="btn" href="{app["slug"]}/index.html">{app["name"]} ansehen</a>
</div>"""


# ---------- Startseite ----------
cards = "\n  ".join(binder(app_tabs(a, ""), "app", home_card(a)) for a in APPS)
page("", "hadireda – Apps",
     "Alle Apps im Überblick – mit Support, Datenschutzerklärung und Impressum.",
f"""<section class="portfolio-head wrap">
  <h1>Apps</h1>
  <p class="lead">Zu jeder App findest du hier Infos, Support und die Datenschutzerklärung.</p>
</section>
<section class="portfolio wrap" aria-label="Alle Apps">
  {cards}
</section>
<section class="legal-strip wrap" aria-label="Rechtliches">
  <a href="impressum/index.html"><strong>Impressum</strong><span>Angaben zum Anbieter aller Apps</span></a>
  <a href="datenschutz/index.html"><strong>Datenschutz</strong><span>Für diese Website</span></a>
  <a href="mailto:{SUPPORT}"><strong>Kontakt</strong><span>{SUPPORT}</span></a>
</section>""", "apps")


for app in APPS:
    n, slug = app["name"], app["slug"]
    tabs = lambda pre: app_tabs(app, pre)
    support_fragment = fragment(slug, "support")
    support_extra = f"\n{support_fragment.rstrip()}" if support_fragment.strip() else ""

    # ---------- App-Seite ----------
    feats = "\n    ".join(f'<li><strong>{t(app, a)}</strong><span>{b}</span></li>' for a, b in app["features"])
    app_inner = f"""<div class="app-page">
  <div class="app-intro">
    <div>
      <div class="app-id">
        {icon(app, "../")}
        <div><h1>{n}</h1><p>{t(app, app["platform"])}</p></div>
      </div>
      <p class="app-claim">{t(app, app["claim"])}</p>
      <p class="app-about">{t(app, app["about"])}</p>
      <div class="actions">
        <a class="btn btn-quiet" href="support/index.html">Hilfe bekommen</a>
      </div>
    </div>
    {fan(app, "../")}
  </div>
  {f'<h2 class="section-title">Was {n} kann</h2>' if app["features"] else ""}
  <ul class="features">
    {feats}
  </ul>
</div>"""
    page(slug, f"{n} – {app['claim'] if not app.get('missing') else 'App'}", f"{n}: {app['blurb'] if not app.get('missing') else 'App-Infos, Support und Datenschutz.'}",
         f'<div class="page page-app wrap">{binder(tabs("../"), "app", app_inner)}</div>', "apps")

    # ---------- Support ----------
    page(f"{slug}/support", f"Support – {n}", f"Hilfe und Kontakt für die App {n}.",
'<div class="page wrap">' + binder(tabs("../../"), "support", f"""<article class="prose">
  <h1>Support</h1>
  <p class="lead">Du hast eine Frage, ein Problem oder eine Idee für {n}? Schreib uns einfach.</p>

  <h2>Kontakt</h2>
  <p>E-Mail: <a href="mailto:{SUPPORT}?subject={n}%20Support">{SUPPORT}</a><br>
  </p>
  <p>Hilfreich ist, wenn du mitschickst: Gerät, Betriebssystem-Version, App-Version und eine kurze Beschreibung, was passiert ist.</p>{support_extra}

  <h2>Daten und Konto löschen</h2>
  <p>Du möchtest Auskunft zu deinen Daten oder eine Löschung anfragen? Auf der <a href="../datenloeschung/index.html">Seite zur Datenlöschung</a> findest du den Kontakt und die benötigten Angaben.</p>

  <h2>Problem melden</h2>
  <p>Beschreibe möglichst genau, welche Schritte zu dem Problem führen. Bitte sende keine Passwörter, Zahlungsdaten oder sensiblen Gesundheitsdaten mit.</p>

  <h2>Rechtliches</h2>
  <p><a href="../datenschutz/index.html">Datenschutzerklärung {n}</a> · <a href="../../impressum/index.html">Impressum</a></p>
</article>""") + '</div>', "apps")

    # ---------- Datenschutz: eigener Text je App ----------
    privacy_body = fragment(slug, "datenschutz") or f"""<h1>Datenschutz {n}</h1>
  <div class="draft-note"><strong>Erklärung in Vorbereitung</strong><p>Die vollständige Datenschutzerklärung für {n} ist noch nicht veröffentlicht. Dieser Hinweis ersetzt keine Datenschutzerklärung.</p></div>
  <p>Bei Fragen zur Verarbeitung deiner Daten wende dich an <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
  <p><a href="../../impressum/index.html">Angaben zum Anbieter</a> · <a href="../datenloeschung/index.html">Datenlöschung anfragen</a></p>"""
    page(f"{slug}/datenschutz", f"Datenschutz – {n}", f"Datenschutzinformationen zur App {n}.",
         '<div class="page wrap">' + binder(tabs("../../"), "datenschutz", f'<article class="prose">{privacy_body}</article>') + '</div>', "apps")

    # Stabile Impressums-URL pro App; gemeinsame Anbieterangaben zentral pflegen.
    page(f"{slug}/impressum", f"Impressum – {n}", f"Anbieterinformationen zur App {n}.",
         '<div class="page wrap">' + binder(tabs("../../"), "", f"""<article class="prose"><h1>Impressum {n}</h1>
         <p>Anbieter dieser App ist {COMPANY}.</p><p>Die vollständigen Anbieterangaben findest du im <a href="../../impressum/index.html">zentralen Impressum</a>.</p></article>""") + '</div>', "impressum")

    # Mail-Link öffnet nur eine Nachricht. Es werden keine Formulardaten gespeichert.
    subject = quote(f"{n}: Anfrage zur Datenlöschung")
    page(f"{slug}/datenloeschung", f"Datenlöschung – {n}", f"Kontakt für Anfragen zur Datenlöschung in {n}.",
         '<div class="page wrap">' + binder(tabs("../../"), "", f"""<article class="prose"><h1>Datenlöschung</h1>
         <p class="lead">Anfragen zu {n}</p>
         <p>Wenn wir personenbezogene Daten zu deiner Nutzung von {n} verarbeiten, kannst du eine Auskunft oder Löschung per E-Mail anfragen.</p>
         <p><a class="btn" href="mailto:{EMAIL}?subject={subject}">Löschung per E-Mail anfragen</a></p>
         <h2>Diese Angaben helfen uns</h2>
         <ul><li>Name der App: {n}</li><li>Falls du ein Konto hast: die zugehörige E-Mail-Adresse</li><li>Ob du einzelne Daten oder dein gesamtes Konto löschen lassen möchtest</li></ul>
         <p>Sende keine Passwörter oder Ausweiskopien mit. Falls eine Identitätsprüfung nötig ist, klären wir den passenden Weg mit dir.</p>
         <h2>Was passiert anschließend?</h2>
         <p>Wir prüfen, welche Daten deiner Anfrage zugeordnet werden können, und informieren dich über die Bearbeitung sowie mögliche gesetzliche Aufbewahrungspflichten. Eine E-Mail-Anfrage löscht noch keine Daten automatisch.</p>
         <p>Details zu gespeicherten Daten und appinternen Löschfunktionen werden in der <a href="../datenschutz/index.html">Datenschutzerklärung für {n}</a> ergänzt.</p>
         </article>""") + '</div>', "apps")


APP_DS_LINKS = ", ".join(f'<a href="../{a["slug"]}/datenschutz/index.html">{a["name"]}</a>' for a in APPS)

# ---------- Impressum ----------
page("impressum", "Impressum – hadireda",
     "Impressum und Offenlegung gemäß ECG, UGB und MedienG.",
'<div class="page wrap">' + binder(LEGAL_TABS("../"), "impressum", f"""<article class="prose">
  <h1>Impressum</h1>
  <div class="draft-note"><strong>Impressum – Entwurf</strong><p>Die Anbieterangaben stammen aus der bereitgestellten Vorlage. Die markierten Angaben werden noch vervollständigt.</p></div>
  <p class="meta">Informationen gemäß § 5 ECG, § 14 UGB und § 63 GewO sowie Offenlegung gemäß § 25 MedienG.</p>

  <h2>Anbieter</h2>
  <dl>
    <dt>Firma</dt><dd>{COMPANY}</dd>
    <dt>Anschrift</dt><dd>Gartenheimstraße 29a/Haus 10/T<br>1220 Wien, Österreich</dd>
    <dt>E-Mail</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd>
    <dt>Geschäftsführer</dt><dd>{DIRECTOR}</dd>
    <dt>Firmenbuchnummer</dt><dd>FN 498482 m</dd>
    <dt>Firmenbuchgericht</dt><dd>Handelsgericht Wien</dd>
    <dt>UID-Nummer</dt><dd>ATU73739047</dd>
    <dt>Unternehmensgegenstand</dt><dd>Online-Dienste und IT-Consulting</dd>
  </dl>

  <h2>Gewerberecht</h2>
  <dl>
    <dt>Kammer</dt><dd>{TODO("Wirtschaftskammer Wien, Fachgruppe UBIT – prüfen")}</dd>
    <dt>Gewerbe</dt><dd>{TODO("z. B. Dienstleistungen in der automatischen Datenverarbeitung und Informationstechnik")}</dd>
    <dt>Behörde</dt><dd>{TODO("Magistratisches Bezirksamt für den 22. Bezirk – prüfen")}</dd>
    <dt>Rechtsvorschriften</dt><dd>Gewerbeordnung, abrufbar unter <a href="https://www.ris.bka.gv.at">www.ris.bka.gv.at</a></dd>
  </dl>

  <h2>Offenlegung gemäß § 25 MedienG</h2>
  <p>Medieninhaber: {COMPANY}, Gartenheimstraße 29a/Haus 10/T, 1220 Wien<br>
  Geschäftsführer: {DIRECTOR}<br>
  Gesellschafter: {TODO("Gesellschafter und Anteile eintragen")}</p>
  <p>Grundlegende Richtung: Portfolio der Apps der {COMPANY} mit Support- und Datenschutzinformationen.</p>

  <h2>Haftung für Inhalte und Links</h2>
  <p>Die Inhalte dieser Website werden mit Sorgfalt erstellt. Für die Richtigkeit, Vollständigkeit und Aktualität kann jedoch keine Gewähr übernommen werden. Für Inhalte externer Websites, auf die verlinkt wird, sind ausschließlich deren Betreiber verantwortlich.</p>

  <h2>Datenschutz</h2>
  <p>Informationen zur Verarbeitung personenbezogener Daten findest du in der <a href="../datenschutz/index.html">Datenschutzerklärung dieser Website</a> sowie in den Datenschutzerklärungen der jeweiligen Apps: {APP_DS_LINKS}.</p>
</article>""") + '</div>', "impressum")


# ---------- Datenschutz Website ----------
page("datenschutz", "Datenschutzerklärung – hadireda.com",
     "Datenschutzerklärung der Website hadireda.com.",
'<div class="page wrap">' + binder(LEGAL_TABS("../"), "datenschutz", f"""<article class="prose">
  <h1>Datenschutzerklärung</h1>
  <p class="meta">für die Website hadireda.com · Stand: 04.12.2026</p>
  <p>Die Datenschutzerklärungen der einzelnen Apps: {APP_DS_LINKS}.</p>

  <h2>1. Verantwortlicher</h2>
  <p>{COMPANY}, Gartenheimstraße 29a/Haus 10/T, 1220 Wien, Österreich<br>
  E-Mail: <a href="mailto:{EMAIL}">{EMAIL}</a></p>

  <h2>2. Aufruf der Website</h2>
  <p>Beim Aufruf dieser Website verarbeitet der Hosting-Anbieter technisch notwendige Daten (IP-Adresse, Datum und Uhrzeit, aufgerufene Seite, Browser und Betriebssystem), um die Seite auszuliefern und die Sicherheit des Betriebs zu gewährleisten. Rechtsgrundlage ist das berechtigte Interesse an einem sicheren und funktionsfähigen Angebot (Art. 6 Abs. 1 lit. f DSGVO).</p>
  <p>Hosting-Anbieter: GitHub, Inc., USA (GitHub Pages). GitHub protokolliert IP-Adressen von Besuchern aus Sicherheitsgründen. Dabei kann eine Verarbeitung in den USA stattfinden. Einzelheiten zu Verarbeitung, Speicherdauer und internationalen Datentransfers beschreibt die <a href="https://docs.github.com/de/site-policy/privacy-policies/github-general-privacy-statement">Datenschutzerklärung von GitHub</a>.</p>

  <h2>3. Keine Cookies, kein Tracking</h2>
  <p>Diese Website setzt keine Cookies, verwendet keine Analyse- oder Trackingdienste und bindet keine externen Schriftarten oder Inhalte von Drittanbietern ein.</p>

  <h2>4. Kontakt per E-Mail</h2>
  <p>Wenn du uns eine E-Mail schreibst, verarbeiten wir deine Adresse und den Inhalt nur, um deine Anfrage zu beantworten (Art. 6 Abs. 1 lit. b bzw. f DSGVO). Die Daten werden gelöscht, sobald sie nicht mehr benötigt werden, sofern keine gesetzlichen Aufbewahrungspflichten bestehen.</p>

  <h2>5. Deine Rechte</h2>
  <p>Du hast das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung, Datenübertragbarkeit und Widerspruch. Außerdem kannst du dich bei der Österreichischen Datenschutzbehörde beschweren (Barichgasse 40–42, 1030 Wien, <a href="https://www.dsb.gv.at">www.dsb.gv.at</a>).</p>
</article>""") + '</div>', "datenschutz")

# 404
page("404-tmp", "Seite nicht gefunden – hadireda", "Seite nicht gefunden.",
"""<section class="lost wrap"><h1>Dieses Blatt fehlt im Stapel.</h1>
<p>Die Adresse gibt es nicht oder nicht mehr.</p><p><a class="btn" href="/">Zur Startseite</a></p></section>""")
os.replace(os.path.join(ROOT, "404-tmp", "index.html"), os.path.join(ROOT, "404.html"))
os.rmdir(os.path.join(ROOT, "404-tmp"))
# 404 lives at root, fix asset path depth
with open(os.path.join(ROOT, "404.html")) as f:
    s = f.read().replace('href="../', 'href="/')
with open(os.path.join(ROOT, "404.html"), "w") as f:
    f.write(s)

with open(os.path.join(ROOT, "assets", "favicon.svg"), "w") as f:
    f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="8" fill="#ff5a36"/>'
            '<g transform="translate(4 4)" fill="none" stroke="#fff" stroke-width="2" stroke-linejoin="round" stroke-linecap="round">'
            '<path d="M12 3 2 8l10 5 10-5-10-5Z"/><path d="m2 13 10 5 10-5"/><path d="m2 17.5 10 5 10-5" opacity=".55"/></g></svg>')

# GitHub Pages: ausschließlich statische Dateien, kein Jekyll-Build.
(Path(ROOT) / ".nojekyll").touch()
(Path(ROOT) / "robots.txt").write_text("User-agent: *\nDisallow: /\n")
domain = SOURCE / "CNAME"
if domain.exists():
    shutil.copyfile(domain, Path(ROOT) / "CNAME")
elif (Path(ROOT) / "CNAME").exists():
    (Path(ROOT) / "CNAME").unlink()

# Vollständige App-Seiten überschreiben die generischen Seiten erst am Ende.
# Damit bleiben eigene Gestaltung und Sprachvarianten bei jedem Build erhalten.
for app in APPS:
    pages = SOURCE / "content" / app["slug"] / "pages"
    for source in sorted(pages.rglob("index.html")):
        html = source.read_text(encoding="utf-8")
        for key, value in {"COMPANY": COMPANY, "EMAIL": EMAIL, "DIRECTOR": DIRECTOR}.items():
            html = html.replace("{{" + key + "}}", escape(value, quote=True))
        if "{{" in html:
            raise ValueError(f"Unbekannter Platzhalter in {source}")
        english = '<html lang="en"' in html
        notice = (
            '<strong>Preview</strong> · These legal texts are still being prepared. '
            'This version is not yet intended for use as App Store legal documentation.'
            if english else
            '<strong>Vorschau</strong> · Die Rechtstexte sind noch in Vorbereitung. '
            'Diese Fassung ist noch nicht für die Verwendung als App-Store-Rechtstext vorgesehen.'
        )
        # Derselbe Veröffentlichungsstatus wie bei den übrigen Rechtstexten.
        html = html.replace('</head>', '''<meta name="robots" content="noindex, nofollow">
<style>
.preview-notice{max-width:716px;margin:20px auto 0;padding:14px 18px;border:1px solid var(--acc);border-radius:12px;font-size:14px;line-height:1.5}
body{overflow-wrap:anywhere}h1{font-size:clamp(28px,6vw,38px)}
@media(max-width:760px){.preview-notice{margin-left:22px;margin-right:22px}th,td{padding:8px 5px}}
</style></head>''')
        if app["slug"] not in LEGAL_RELEASE_PAGES:
            html = html.replace('</header>', '</header>\n<aside class="preview-notice">' + notice + '</aside>', 1)
        target = Path(ROOT) / app["slug"] / source.relative_to(pages)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding="utf-8")

print("ok")
