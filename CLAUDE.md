# Liber-noodindex – werkinstructie voor Claude

`index.html` is een statische noodpagina (±3,4 MB, alles in één bestand) met alle vakken, modules en bestanden van
`https://coornhert.sharepoint.com/sites/liber`, gemaakt op 14-12-2026 uit REST-dumps. Hij staat via GitHub Pages
in twee repo's; de bestanden zelf blijven in SharePoint, de index bevat alleen links.

## Test en live – pushregels

| Remote | Repo | Site | Rol |
|---|---|---|---|
| `origin` | tomkooij/liber | https://tomkooij.nl/liber/ | **test** |
| `coornhert` | Coornhert-Gymnasium/liber | https://coornhert-gymnasium.github.io/liber/ | **live** (leerlingen en docenten) |

- Committen en pushen alleen als de gebruiker erom vraagt.
- Een wijziging gaat **altijd eerst naar test**: push alleen naar `origin` (tomkooij). "Commit en push" zonder meer
  betekent dus: commit + push naar tomkooij, niet naar live.
- **Naar live (`coornhert`) alleen als de gebruiker daar expliciet om vraagt**, en dan als losse, aparte stap:
  nooit in dezelfde handeling als een commit, een push naar test of andere wijzigingen. Push naar live alleen
  commits die al op test staan (controleer dat `origin/main` en de te pushen commit gelijk zijn).
- Pushen via SSH werkt niet vanuit Claudes shell (geen sleutel). Gebruik HTTPS met de `gh`-login, zonder de
  remotes te wijzigen:
  `git -c credential.helper= -c credential.helper='!gh auth git-credential' push https://github.com/tomkooij/liber.git main`
- Live zetten = de stand van test naar live kopiëren, niets anders: haal `origin` op en push
  `origin/main` naar live. Zo gaat er nooit iets live dat niet eerst op test stond. Vanuit Claudes shell (HTTPS):
  ```
  git -c credential.helper= -c credential.helper='!gh auth git-credential' fetch https://github.com/tomkooij/liber.git main
  git log --oneline <live-commit>..FETCH_HEAD     # laten zien wat live gaat
  git -c credential.helper= -c credential.helper='!gh auth git-credential' push https://github.com/Coornhert-Gymnasium/liber.git FETCH_HEAD:refs/heads/main
  ```
  (live-commit: `gh api repos/Coornhert-Gymnasium/liber/commits/main --jq .sha`)
- Scripts voor de gebruiker (via SSH): `bijwerken.bat` commit `index.html` en pusht **alleen naar test**;
  `live-zetten.bat` haalt test en live op, laat zien welke commits live gaan, vraagt "JA" en pusht dan
  `origin/main` naar live. Het weigert als live commits heeft die niet op test staan. Het commit zelf niets.

Achtergrond over de SharePoint-structuur: `C:\Users\Tom\github\speyk\Liber-structuur-en-scripts.md`
(§2 hiërarchie, §3.4 module-bibliotheken, §8 noodindex). Ruwe dumps van 14-12: `speyk\liber-data.json`, `speyk\liber-paginas.json`.

## Snel een link toevoegen

```
python liber.py where "<url>"              # laat zien in welke view en welk blok hij komt
python liber.py add "<url>" [--name "..."] # voegt toe; --dry-run om alleen te kijken
python liber.py add-all <scanbestand>      # scan verwerken: toevoegen en opruimen (zie onderaan)
python liber.py remove "<url>"             # één link weghalen
```

`add` leidt alles af uit de URL: de juiste view (langste `data-sp` die een prefix is), het blok (map na `Documenten/`
of `Paginas/`), de naam (bestandsnaam zonder extensie, `_` → spatie), `?web=1` voor Office-bestanden, het
`ft`-label, de volgorde in het blok, en het totaal in de footer (+1). Het weigert dubbele links. Een kale URL uit de
adresbalk werkt, met `%20` of met spaties, en ook een serverpad (`/sites/liber/...`).
Getest door 300 bestaande links weg te halen en opnieuw toe te voegen: 292 kwamen op exact dezelfde plek, 8 in het goede
blok maar één plaats verschoven (de oorspronkelijke volgorde is niet overal strikt alfabetisch).

Het script stopt met een melding (dan met de hand doen, zie hieronder) als:
- de module nog niet in de index staat (nieuwe subsite);
- een studiewijzer in een nieuwe jaarlaagmap valt waarvoor de vakview nog geen blok heeft;
- een bestand in een insluitmap komt van een module die nog geen insluitblok heeft.

Na afloop: `git diff --stat` (verwacht: 1 regel gewijzigd per view + de footerregel).
Committen en pushen volgens de pushregels bovenaan: eerst alleen naar test (tomkooij), live alleen apart en expliciet.

## Opbouw van index.html

- Eén `<main>` met per pagina een `<div class="view" id="v-…">` **op één eigen regel**. Navigatie via `#hash`
  (`#nlt` toont `v-nlt`). Script onderaan bouwt kruimelpad, menu en zoekfunctie (zoekt over alle `li.fr`), er is geen
  aparte zoekindex om bij te werken.
- Attributen per view: `data-title`, `data-crumb` (`Vak › Domein › Module`), `data-parent` (vak-id, alleen bij
  modules), `data-sp` (SharePoint-URL van de subsite; bepaalt "Open in SharePoint").
- **Startpagina** `v-home`: tegels "Alle vakken" met `N modules · studiewijzers`. Het menu (`nav#menu`) staat in de header.
- **Vakview** `v-{vak}` (bv. `v-nlt`, data-sp `/sites/liber/NLT`):
  `<h3 class="sec">Studiewijzers</h3><div class="colsN">` met per jaarlaag
  `<section class="wp blue"><h2>Klas 4</h2><ul>…</ul></section>` (bron: bibliotheek `Vakinhoud/Leerjaar N` → "Klas N"),
  daarna `<h3 class="sec">Modules</h3><div class="colsN mods">` met per domein een blauw blok; elk item
  `<li><a href="#{moduleview-id}"><span class="nm">Titel</span></a></li>`.
- **Moduleview** `v-{vak}-{domein}-{module}` (ids = URL-segmenten in kleine letters), blokken in deze volgorde:
  1. `<section class="wp compendium"><h2>Compendium</h2><ul>…` ← `Documenten/Compendium/…` en `Paginas/Compendium/…`
  2. `wp opdrachten` / Opdrachten ← `…/Opdrachten/…`
  3. `wp toetsen` / Toetsen ← `…/Toetsen/…`
  4. `<details class="insl" open><summary>{mapnaam} <span>· N presentaties en bestanden uit de pagina's; open ze hier als ze in een pagina niet zichtbaar zijn</span></summary><ul>…</ul></details>` ← mappen met "insluit" in de naam
  5. `wp grey` met de mapnaam als kop ← overige mappen; bestanden in de hoofdmap van Documenten → "Overig", van Paginas → "Pagina&#x27;s"
  6. `<section class="wp links"><h2>Links</h2>` ← lijst "Handige links" (externe URL's)
  Lege module: `<p class="empty">Op deze vaksite staan geen bestanden of modules.</p>`.
  Binnen een blok: eerst pagina's (`.aspx`), dan bestanden, elk ongeveer alfabetisch.
- **Bestandsitem** (doorzoekbaar, klasse `fr`):
  `<li class="fr"><a href="{url}" target="_blank" rel="noopener"><span class=nm>{naam}</span><span class="ft {type}">{ext}</span></a></li>`
  - url = `https://coornhert.sharepoint.com` + pad met `urllib.parse.quote(pad, safe="/")` (spatie `%20`, `,` `%2C`, `–` `%E2%80%93`);
    doc/docx/ppt/pptx/xls/xlsx krijgen `?web=1`, pdf/aspx/rest niet.
  - type: pdf→`pdf`, doc(x)→`doc`, ppt(x)→`ppt`, xls(x)→`xls`, mp3/mp4→`vid`, jpg/png/svg→`img`, aspx→`pag` met label `pagina`, overig→`file`.
  - naam HTML-escaped (`&amp;`, `&#x27;`).
  - optioneel onder de naam: `<span class="warn">⚠ …</span>` (bv. dode Stream-video).
- **Externe link** (niet doorzocht): `<li><a href="{url}" target="_blank" rel="noopener"><span class=nm>{titel}</span><span class=ext>↗</span></a></li>`.
- **Docentmodus** (verborgen): alleen met `?docent` in de URL, vóór de hash (`…/liber/?docent#nlt`), niet onthouden.
  Het script zet dan ✏-links naar de SharePoint-bibliotheken (klassieke weergave, map via `?RootFolder=<serverpad>`;
  `?id=` werkt hier niet): per blok naar de map(pen) waar de bestanden van dat blok staan (afgeleid uit de links, dus
  niets in de view-regels), Links-blok → `Lists/Handige links/AllItems.aspx`, achter elk module-item in de vakview →
  `Documenten`, kop Studiewijzers → `Vakinhoud`, en in de kopbalk "✏ Documenten · Pagina's · Links" (module) of
  "✏ Studiewijzers" (vak). Paginas heeft als weergave `Forms/AllPages.aspx`, de rest `Forms/AllItems.aspx`.
  Gecontroleerd 17-12-2026: alle 1307 modules hebben Documenten, Paginas en Handige links met die URL's; Domus,
  Scheikunde 2.0, Systeembeheer en Wiskunde Vakoverstijgend hebben geen Vakinhoud (lijst `NOVI` in het script).
  Leerlingen zien niets; rechten controleren kan vanaf github.io niet (geen CORS), SharePoint doet dat zelf.
- **Footer**: "Index van … (7978 bestanden en pagina's, stand 14 december 2026)…". `liber.py add` hoogt het getal op;
  pas de datum alleen aan na een volledige scan.

## Handmatig: nieuwe module (subsite)

1. Voeg één regel toe vóór `<div class="view" id="v-zoeken"`, naar het voorbeeld van een bestaande module:
   `<div class="view" id="v-{vak}-{domein}-{module}" data-title="…" data-crumb="Vak › Domein › Module" data-parent="{vak}" data-sp="https://coornhert.sharepoint.com/sites/liber/{Vak}/{Domein}/{Module}">…blokken…</div>`
   (gebruik de echte URL-segmenten uit SharePoint, niet zelf afleiden uit de titel).
2. Zet een item `<li><a href="#{vak}-{domein}-{module}"><span class="nm">Titel</span></a></li>` in het juiste domeinblok van de vakview.
3. Hoog het aantal modules op in de tegel op `v-home`.
4. Daarna kunnen de bestanden met `liber.py add`.

## Scannen op nieuwe bestanden (halfautomatisch, ook zonder Claude)

Bestanden: `scan.html` (uitleg + bladwijzer + consolecode; de scancode staat alleen daar, in `<script id="scan">`),
`scan.bat`, `liber.py add-all`. Ook online op tomkooij.nl/liber/scan.html (en op de live site).

1. Gebruiker opent `https://coornhert.sharepoint.com/sites/liber` (ingelogd) en klikt op de bladwijzer "Liber-scan"
   (of plakt de code in de console, F12). De code vraagt een datum (standaard de vorige scan, onthouden in
   `localStorage.liberScanSince` van SharePoint, anders 2026-12-14) en doet dan:
   - zoek-API (`/_api/search/query`): bestanden in `Documenten`/`Paginas`/`Vakinhoud` met `LastModifiedTime>=datum`,
     en subsites met `contentclass:STS_Web Created>=datum`;
   - voor elke subsite (vak of module) waarin iets gewijzigd is: de **volledige** bestandslijst van `Documenten`,
     `Paginas` en `Vakinhoud` via `GetList(...)/items` (6 tegelijk). Lukt dat niet volledig (fout, >5000 items),
     dan komt die subsite niet in het bestand en wordt er niets opgeruimd.
   Resultaat: download `liber-nieuw.txt`:
   ```
   # liber-scan sinds 2026-12-14, gemaakt 2026-12-17
   https://coornhert.sharepoint.com/sites/liber/.../Documenten/Toetsen/x.pdf      (gewijzigd of nieuw)
   SUBSITE https://coornhert.sharepoint.com/sites/liber/Vak/Domein/Module         (nieuwe subsite)
   INHOUD https://coornhert.sharepoint.com/sites/liber/Vak/Domein/Module          (volgt: volledige lijst)
   BESTAAT https://coornhert.sharepoint.com/sites/liber/Vak/Domein/Module/Documenten/...
   ```
   (Het vaste begin `https://coornhert.sharepoint.com/sites/liber/` mag ook als `~/` geschreven worden.)
2. `scan.bat` pakt de nieuwste `liber-nieuw*.txt` uit Downloads en draait `python liber.py add-all <bestand>`:
   - **weghalen**: links in een INHOUD-subsite (alleen naar Documenten/Paginas/Vakinhoud) die niet in de
     BESTAAT-lijst staan, dus hernoemd of verwijderd. Lege blokken verdwijnen, insluittellers en footer gaan mee.
     Veiligheid: zou in één subsite meer dan 5 links én meer dan 30% verdwijnen, dan wordt daar niets weggehaald
     en volgt een melding;
   - **toevoegen**: alles uit de gewijzigde én BESTAAT-regels dat nog niet in de index staat;
   - footerdatum op de scandatum; melding van wat met de hand moet (nieuwe module, jaarlaag, insluitblok) en
     welke subsites nieuw zijn. Tweede keer draaien verandert niets.
3. Terugdraaien met `git checkout -- index.html`. Publiceren: `bijwerken.bat` (naar test), controleren op
   tomkooij.nl/liber, daarna apart `live-zetten.bat` (zie pushregels).

Losse link weghalen: `python liber.py remove "<url>"`.

Als Claude dit doet: zelfde stappen; in de ingebouwde browser de code uit `scan.html` uitvoeren met de
javascript-tool, met `prompt`/`alert`/`URL.createObjectURL` vervangen door stubs zodat de tekst terugkomt (geen
download). Lever de regels compact aan (per INHOUD-subsite een lijst relatieve paden) en bouw lokaal het bestand
terug; controleer met een SHA-256 over de gesorteerde regels dat het gelijk is aan de browseruitvoer. Let op:
SharePoint geeft bestandsnamen soms in NFD-vorm (losse accenten, bv. `franc\u0327ais`); `liber.py` vergelijkt
NFC-genormaliseerd, maar bij overtypen moet de oorspronkelijke vorm blijven voor een kloppende controlesom.
Daarna `python liber.py add-all <bestand>` en **controleer de uitvoer**: weggehaalde links moeten echt weg zijn in
SharePoint, toegevoegde links horen bij nieuwe of hernoemde bestanden.

Beperkingen:
- De zoekindex van SharePoint loopt soms uren achter; een net geüpload bestand kan pas bij de volgende scan komen.
- Opruimen gebeurt alleen in subsites waarin sinds de datum iets gewijzigd is. Een bestand verwijderen zonder dat
  er in die module iets anders verandert, ziet de scan niet.
- `Handige links` (externe links) komen niet mee.
- `path:"…/sites/liber"` matcht ook `/sites/liber-portal`; daarom filtert de code op `BASE + '/'`.
  Ingesloten bestanden in `SiteAssets/…` en `Forms/` worden overgeslagen (in de code én in `add-all`).

Getest op 17-12-2026 in de ingebouwde browser (ingelogd): scan sinds 14-12 duurde ±4 s, gaf 76 gewijzigde
bestanden in 39 subsites plus hun volledige inhoud (442 bestanden) en 0 nieuwe subsites (de subsitequery werkt:
sinds 1-1-2026 vindt hij er 42). `add-all` op de index van vóór de scan: 2 toegevoegd en 2 weggehaald
(O&O klas 1 kwartaal 3: les 18 en 19 waren hernoemd), verder niets; op de gecorrigeerde index: niets.
SharePoint zet alleen een `frame-ancestors`-CSP, dus de bladwijzer wordt niet geblokkeerd. Echt klikken op de
bladwijzer en de download in een gewone browser zijn niet door Claude getest.
