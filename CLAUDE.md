# Liber-noodindex – werkinstructie voor Claude

`index.html` is een statische noodpagina (±3,4 MB, alles in één bestand) met alle vakken, modules en bestanden van
`https://coornhert.sharepoint.com/sites/liber`, gemaakt op 14-12-2026 uit REST-dumps. Hij staat online via GitHub Pages
in twee repo's (remotes `origin` = tomkooij/liber → tomkooij.nl/liber, `coornhert` = Coornhert-Gymnasium/liber).
De bestanden zelf blijven in SharePoint; de index bevat alleen links.

Achtergrond over de SharePoint-structuur: `C:\Users\Tom\github\speyk\Liber-structuur-en-scripts.md`
(§2 hiërarchie, §3.4 module-bibliotheken, §8 noodindex). Ruwe dumps van 14-12: `speyk\liber-data.json`, `speyk\liber-paginas.json`.

## Snel een link toevoegen

```
python liber.py where "<url>"              # laat zien in welke view en welk blok hij komt
python liber.py add "<url>" [--name "..."] # voegt toe; --dry-run om alleen te kijken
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
**Niet committen of pushen zonder dat de gebruiker erom vraagt**: pushen = publiceren op twee openbare sites.
Publiceren gaat zoals `bijwerken.bat`: `git add index.html`, commit "Noodindex bijgewerkt: …", push naar beide remotes.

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
- **Footer**: "Index van … (7978 bestanden en pagina's, stand 14 december 2026)…". `liber.py add` hoogt het getal op;
  pas de datum alleen aan na een volledige scan.

## Handmatig: nieuwe module (subsite)

1. Voeg één regel toe vóór `<div class="view" id="v-zoeken"`, naar het voorbeeld van een bestaande module:
   `<div class="view" id="v-{vak}-{domein}-{module}" data-title="…" data-crumb="Vak › Domein › Module" data-parent="{vak}" data-sp="https://coornhert.sharepoint.com/sites/liber/{Vak}/{Domein}/{Module}">…blokken…</div>`
   (gebruik de echte URL-segmenten uit SharePoint, niet zelf afleiden uit de titel).
2. Zet een item `<li><a href="#{vak}-{domein}-{module}"><span class="nm">Titel</span></a></li>` in het juiste domeinblok van de vakview.
3. Hoog het aantal modules op in de tegel op `v-home`.
4. Daarna kunnen de bestanden met `liber.py add`.

## Scannen op nieuwe bestanden

Nodig: een browser die is ingelogd op coornhert.sharepoint.com (de ingebouwde browser van de app; de gebruiker logt
zelf in). Open `https://coornhert.sharepoint.com/sites/liber` en voer in de pagina uit (javascript-tool), met `since` =
datum van de vorige scan (stand in de footer, of de laatste commit):

```js
const since = '2026-12-14';
const q = `path:"https://coornhert.sharepoint.com/sites/liber" LastModifiedTime>=${since}`;
let all = [], start = 0;
while (true) {
  const url = `/sites/liber/_api/search/query?querytext='${encodeURIComponent(q)}'`
    + `&selectproperties='Path,LastModifiedTime'&rowlimit=500&startrow=${start}&trimduplicates=false`;
  const j = await fetch(url, {headers: {accept: 'application/json;odata=nometadata'}}).then(r => r.json());
  const rows = j.PrimaryQueryResult.RelevantResults.Table.Rows;
  rows.forEach(r => all.push(r.Cells.find(c => c.Key === 'Path').Value));
  if (rows.length < 500) break;
  start += 500;
}
all.filter(p => /\/(Documenten|Paginas|Vakinhoud)\/.+\.[A-Za-z0-9]+$/.test(p)).join('\n')
```

Zet de uitvoer in een bestand in de scratchpad en draai `python liber.py missing <bestand>`: dat geeft de paden die
nog niet in de index staan. Voeg die toe met `add` (en meld welke het script weigerde). Let op:
- De zoekindex van SharePoint loopt soms uren achter; een bestand dat net is geüpload kan nog ontbreken.
- `Handige links` (externe links) en nieuwe subsites komen niet uit deze query. Nieuwe subsites:
  `/_api/web/webs?$select=Title,ServerRelativeUrl,Created` per vak/domein, en filter op `Created`.
- Verwijderde of hernoemde bestanden ziet de scan niet; die blijven als dode link staan.
- Deze scanmethode is nog niet in de praktijk getest (de liber.py-kant wel).
