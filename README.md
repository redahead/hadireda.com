# hadireda.com

Zentrale statische App-Website mit lokal eingebundenen Schriften und Bildern, ohne JavaScript, Datenbank oder Tracking.

## Adressen

- `/` – App-Übersicht
- `/impressum/` – gemeinsames Impressum
- `/datenschutz/` – Datenschutz dieser Website
- `/<app>/` – Informationen zur App
- `/<app>/support/` – Support
- `/<app>/datenschutz/` – appbezogene Datenschutzerklärung
- `/<app>/impressum/` – Verweis auf das gemeinsame Impressum
- `/<app>/datenloeschung/` – Kontakt zur Datenlöschung

Vorbereitet für `gebetsmoment`, `bildschirmzeit`, `arzt24` und `stapel`.

## Inhalte pflegen

App-Beschreibungen stehen in `apps.json`. Eine zusätzliche App wird als neuer Eintrag ergänzt. Icons und optionale Screenshots liegen in `assets/apps/<slug>/`. Bei Apps ohne Bildmaterial `missing: true` und `screens: []` setzen.

Die verbindliche Datenschutzerklärung einer App kommt als HTML-Fragment nach `content/<slug>/datenschutz.html`. Ohne diese Datei erscheint ausdrücklich „Erklärung in Vorbereitung“; es wird keine pauschale, möglicherweise falsche Datenschutzerklärung erzeugt. Die ursprünglich gelieferten widersprüchlichen Varianten zu lokaler Speicherung, Cloud und Konten wurden nicht veröffentlicht.

Gemeinsame Anbieterangaben, Website-Datenschutz, Support- und Löschseiten werden in `build.py` gepflegt.

```sh
python3 build.py
python3 -m http.server 8765 --directory docs
```

Optional ergänzt `content/<slug>/support.html` die Support-Seite (z. B. häufige Fragen). In beiden Fragmenten werden `{{COMPANY}}` und `{{EMAIL}}` beim Build ersetzt.

Bei jedem Push auf `main`, der `apps.json`, `build.py`, `content/` oder `assets/` ändert, baut die GitHub Action `.github/workflows/build.yml` die Seiten neu und committet `docs/`. Lokal bauen ist dann nicht mehr nötig.

`docs/` enthält nur auslieferbare Dateien. Generierte HTML-Dateien nicht direkt bearbeiten; Änderungen dort würden beim nächsten Build überschrieben. Nach einem Build `apps.json`, `build.py`, `content/`, Assets und `docs/` gemeinsam committen und pushen. GitHub Pages veröffentlicht `main:/docs` automatisch.

## Aktueller Inhaltsstatus

Die Website ist eine Vorschau mit `noindex, nofollow` und einem sichtbaren Hinweis. Vor der Verwendung in App Store Connect oder Google Play fehlen:

- Bestätigung von Betreiber, Anschrift und erreichbaren E-Mail-Adressen.
- Gewerbe-/Kammerangaben, Behörde und gegebenenfalls erforderliche Offenlegungsangaben im Impressum.
- Je App: tatsächliche Datenarten, Zwecke, Rechtsgrundlagen, Empfänger/Dienstleister, Speicherfristen, Konten, Löschwege, Käufe und gegebenenfalls Daten Minderjähriger oder sensible Daten.
- App-Store-Links, sofern gewünscht. Leere Buttons wurden entfernt.

Erst nach Vervollständigung die Vorschauhinweise und `noindex` in `build.py` entfernen und `robots.txt` entsprechend anpassen. Eine Website ersetzt keine Prüfung, ob die Rechtstexte zur tatsächlich veröffentlichten App passen.

## Hosting und Domain

GitHub Pages unterstützt dieses statische Informationsportal im kostenlosen Tarif mit öffentlichem Repository und eigener Domain. Es gibt keine Zahlungen, Anmeldungen oder SaaS-Funktionalität auf der Website. Es gelten die [GitHub-Pages-Limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits).

Die Domainregistrierung und DNS bleiben bei easyname. Bestehende Mail-Einträge (MX, SPF, DKIM und DMARC) müssen bei der Web-Umstellung erhalten bleiben.

Die Domain `hadireda.com` ist dem Repository `redahead/hadireda.com` zugeordnet. Die `CNAME`-Dateien im Quellverzeichnis und in `docs/` halten diese Zuordnung bei weiteren Veröffentlichungen fest.

Bei easyname konfiguriert am 04.12.2026:

| Name | Typ | Ziel | TTL |
| --- | --- | --- | --- |
| @ | A | 185.199.108.153 | 300 |
| @ | A | 185.199.109.153 | 300 |
| @ | A | 185.199.110.153 | 300 |
| @ | A | 185.199.111.153 | 300 |
| www | CNAME | redahead.github.io | 300 |

Die Google-MX-Einträge, TXT-Einträge, Nameserver und der vorhandene Wildcard-A-Eintrag wurden nicht geändert. Die bisherige A-Adresse von Hauptdomain und `www` war `91.151.19.12` (TTL 3600). Bei der Umstellung kann diese Adresse in DNS-Caches noch bis zum Ablauf der alten TTL auftauchen.

Alle Kontaktlinks verwenden `hello@hadireda.com`. Ob diese Adresse bei Google als Postfach oder Alias eingerichtet ist, wurde nicht verifiziert. Es wurde keine Test-E-Mail verschickt und kein Mail-Tarif gebucht.
