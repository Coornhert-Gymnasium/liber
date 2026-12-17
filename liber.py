"""Hulpscript voor de Liber-noodindex (index.html).

Gebruik (vanuit de repo-map):
  python liber.py add <url> [--name "Weergavenaam"] [--dry-run]
  python liber.py missing <bestand-met-urls>      # één URL of serverpad per regel
  python liber.py add-all <scanbestand> [--dry-run]  # alles uit een scan toevoegen (scan.bat)
  python liber.py where <url>                     # laat zien waar een link terecht zou komen

Zie CLAUDE.md voor de opbouw van index.html.
"""
import html
import re
import sys
import urllib.parse

INDEX = "index.html"
HOST = "https://coornhert.sharepoint.com"
OFFICE = {"doc", "docx", "ppt", "pptx", "xls", "xlsx"}
FT = {"pdf": "pdf", "doc": "doc", "docx": "doc", "ppt": "ppt", "pptx": "ppt",
      "xls": "xls", "xlsx": "xls", "mp3": "vid", "mp4": "vid", "aspx": "pag",
      "jpg": "img", "jpeg": "img", "png": "img", "svg": "img"}
SEC = {"compendium": "Compendium", "opdrachten": "Opdrachten", "toetsen": "Toetsen"}
# Volgorde van blokken in een moduleview.
ORDER = ["compendium", "opdrachten", "toetsen", "insl", "grey", "links"]


def read():
    with open(INDEX, encoding="utf-8", newline="") as f:
        return f.read()


def write(s):
    with open(INDEX, "w", encoding="utf-8", newline="") as f:
        f.write(s)


def server_path(url):
    """Ontsleutelde serverpad (/sites/liber/...) zonder query."""
    u = url.strip()
    if u.startswith(HOST):
        u = u[len(HOST):]
    u = u.split("?", 1)[0].split("#", 1)[0]
    return urllib.parse.unquote(u).replace("~/", "/sites/liber/")


def norm(url):
    return server_path(url).rstrip("/").lower()


def views(s):
    """(start, end, id, data-sp) per view; één view = één regel."""
    out = []
    for m in re.finditer(r'<div class="view" id="v-([^"]+)"[^>]*?(?: data-sp="([^"]*)")?>', s):
        end = s.index("\n", m.start())
        out.append((m.start(), end, m.group(1), m.group(2) or ""))
    return out


def href_for(path):
    ext = path.rsplit(".", 1)[-1].lower() if "." in path.rsplit("/", 1)[-1] else ""
    h = HOST + urllib.parse.quote(path, safe="/")
    return h + ("?web=1" if ext in OFFICE else ""), ext


def li_for(path, name=None):
    href, ext = href_for(path)
    leaf = path.rsplit("/", 1)[-1]
    if name is None:
        name = leaf.rsplit(".", 1)[0] if "." in leaf else leaf
        name = name.replace("_", " ")
    ft = FT.get(ext, "file")
    label = "pagina" if ft == "pag" else ext
    return (f'<li class="fr"><a href="{href}" target="_blank" rel="noopener">'
            f'<span class=nm>{html.escape(name)}</span><span class="ft {ft}">{label}</span></a></li>'), name, ft


def locate(s, path):
    """Bepaal view en blok voor een serverpad. Geeft dict of gooit ValueError."""
    best = None
    for v in views(s):
        sp = server_path(v[3]) if v[3] else ""
        if sp and path.lower().startswith(sp.lower() + "/"):
            if best is None or len(sp) > len(best[1]):
                best = (v, sp)
    if not best:
        raise Refused("geen vak of module in de index waar dit pad onder valt")
    v, sp = best
    rest = path[len(sp) + 1:].split("/")
    lib = rest[0]
    folders = rest[1:-1]
    if lib == "Vakinhoud":
        f = folders[0] if folders else "Algemeen"
        title = re.sub(r"^Leerjaar ", "Klas ", f)
        return dict(view=v, kind="blue", title=title)
    if lib not in ("Documenten", "Paginas"):
        if len(rest) > 2:
            raise Refused(f"de module onder {sp}/{lib} staat nog niet in de index (nieuwe subsite; zie CLAUDE.md)")
        raise Refused(f"onbekende bibliotheek '{lib}' (verwacht Documenten, Paginas of Vakinhoud)")
    if not folders:
        return dict(view=v, kind="grey", title="Overig" if lib == "Documenten" else "Pagina's")
    top = folders[0]
    if top.lower() in SEC:
        return dict(view=v, kind=top.lower(), title=SEC[top.lower()])
    if "insluit" in top.lower():
        return dict(view=v, kind="insl", title=top)
    return dict(view=v, kind="grey", title=top)


def block_re(kind, title):
    t = re.escape(html.escape(title))
    if kind == "insl":
        return re.compile(r'<details class="insl"[^>]*><summary>' + t + r' <span>.*?</details>')
    return re.compile(r'<section class="wp ' + kind + r'"><h2>' + t + r'</h2><ul>.*?</ul></section>')


def insert_li(block, li, name, ft):
    """Zet li in een blok: pagina's vóór bestanden, binnen elke soort op naam."""
    items = list(re.finditer(r'<li class="fr">.*?</li>', block))
    key = name.casefold()
    is_pag = ft == "pag"
    pos = None
    last_same = None
    for it in items:
        it_pag = 'class="ft pag"' in it.group(0)
        it_name = html.unescape(re.search(r"<span class=nm>(.*?)</span>", it.group(0)).group(1)).casefold()
        if it_pag == is_pag:
            last_same = it
            if pos is None and it_name > key:
                pos = it.start()
        elif is_pag and not it_pag and pos is None:
            pos = it.start()  # eerste bestand: pagina komt ervoor
    if pos is None:
        pos = last_same.end() if last_same else block.index("<ul>") + 4
    return block[:pos] + li + block[pos:]


class Refused(ValueError):
    pass


def add_to(s, url, name=None):
    """Voeg één link toe aan de tekst s. Geeft (nieuwe tekst, melding); gooit Refused."""
    path = server_path(url)
    loc = locate(s, path)
    vstart, vend, vid, sp = loc["view"]
    view = s[vstart:vend]
    li, name, ft = li_for(path, name)
    m = block_re(loc["kind"], loc["title"]).search(view)
    if m:
        newblock = insert_li(m.group(0), li, name, ft)
        if loc["kind"] == "insl":
            newblock = re.sub(r"<span>· (\d+) ", lambda mm: f"<span>· {int(mm.group(1)) + 1} ", newblock, count=1)
        view2 = view[:m.start()] + newblock + view[m.end():]
        how = f"in bestaand blok '{loc['title']}'"
    else:
        if loc["kind"] == "blue":
            raise Refused(f"vakview #{vid} heeft nog geen blok '{loc['title']}'; voeg dat met de hand toe (zie CLAUDE.md)")
        if loc["kind"] == "insl":
            raise Refused(f"module #{vid} heeft nog geen insluitblok '{loc['title']}'; voeg dat met de hand toe (zie CLAUDE.md)")
        t = html.escape(loc["title"])
        newblock = f'<section class="wp {loc["kind"]}"><h2>{t}</h2><ul>{li}</ul></section>'
        empty = re.search(r'<p class="empty">.*?</p>', view)
        if empty:
            view2 = view[:empty.start()] + newblock + view[empty.end():]
        else:
            rank = ORDER.index(loc["kind"])
            pos = None
            for later in ORDER[rank + 1:]:
                pat = r'<details class="insl"' if later == "insl" else r'<section class="wp ' + later + '"'
                mm = re.search(pat, view)
                if mm and (pos is None or mm.start() < pos):
                    pos = mm.start()
            if pos is None:
                pos = view.rindex("</div>")
            view2 = view[:pos] + newblock + view[pos:]
        how = f"in nieuw blok '{loc['title']}'"
    s2 = s[:vstart] + view2 + s[vend:]
    s2 = re.sub(r"\((\d+) bestanden en pagina's",
                lambda mm: f"({int(mm.group(1)) + 1} bestanden en pagina's", s2, count=1)
    return s2, f"#{vid} {how}: {name} [{ft}]"


def add(url, name=None, dry=False):
    s = read()
    if norm(url) in hrefs(s):
        print("Staat al in de index:", server_path(url))
        return 1
    try:
        s2, msg = add_to(s, url, name)
    except ValueError as e:
        print("Niet toegevoegd:", e)
        return 2
    print(msg)
    if dry:
        print("(dry-run, niets opgeslagen)")
    else:
        write(s2)
    return 0


def hrefs(s):
    return {norm(h) for h in re.findall(r'href="(https://coornhert\.sharepoint\.com[^"]*)"', s)}


def read_scan(fn):
    """Lees een scanbestand: URL's, regels 'SUBSITE <url>' en een kopregel
    '# liber-scan sinds JJJJ-MM-DD, gemaakt JJJJ-MM-DD'."""
    urls, subsites, made = [], [], None
    with open(fn, encoding="utf-8-sig") as f:
        for line in f:
            u = line.strip()
            if not u:
                continue
            if u.startswith("#"):
                m = re.search(r"gemaakt (\d{4}-\d{2}-\d{2})", u)
                made = m.group(1) if m else made
            elif u.startswith("SUBSITE "):
                subsites.append(u[8:].strip())
            else:
                urls.append(u)
    return urls, subsites, made


def missing(fn):
    have = hrefs(read())
    urls, subsites, _ = read_scan(fn)
    n = 0
    for u in urls:
        if norm(u) not in have:
            print(server_path(u))
            n += 1
    print(f"-- {n} ontbreken", file=sys.stderr)


MAANDEN = ["januari", "februari", "maart", "april", "mei", "juni", "juli",
           "augustus", "september", "oktober", "november", "december"]


def add_all(fn, dry=False):
    """Verwerk een scanbestand: voeg alle ontbrekende links toe en meld wat handwerk is."""
    s = read()
    urls, subsites, made = read_scan(fn)
    have = hrefs(s)
    known = {norm(v[3]) for v in views(s) if v[3]}
    added, refused, seen = [], [], set()
    for u in urls:
        k = norm(u)
        if k in have or k in seen:
            continue
        seen.add(k)
        if "/siteassets/" in k or "/forms/" in k:
            continue  # ingesloten bestanden en systeemmappen horen niet in de index
        try:
            s, msg = add_to(s, u)
            added.append(msg)
        except ValueError as e:
            refused.append(f"{server_path(u)}\n      -> {e}")
    new_sites = sorted({server_path(u) for u in subsites if norm(u) not in known})
    if added and made:
        y, mo, d = (int(x) for x in made.split("-"))
        s = re.sub(r"stand \d{1,2} \w+ \d{4}\)", f"stand {d} {MAANDEN[mo - 1]} {y})", s, count=1)

    print(f"Scanbestand: {len(urls)} gewijzigde bestanden" + (f" (scan van {made})" if made else ""))
    print(f"\nToegevoegd: {len(added)}")
    for a in added:
        print("  +", a)
    if refused:
        print(f"\nNiet toegevoegd, met de hand doen of aan Claude vragen: {len(refused)}")
        for r in refused:
            print("  !", r)
    if new_sites:
        print(f"\nNieuwe subsites (modules/domeinen) die nog niet in de index staan: {len(new_sites)}")
        for n in new_sites:
            print("  !", n)
    if not added:
        print("\nNiets nieuws; index.html is niet gewijzigd.")
    elif dry:
        print("\n(dry-run, niets opgeslagen)")
    else:
        write(s)
    return 0


def main(a):
    if len(a) >= 2 and a[0] == "add":
        name = a[a.index("--name") + 1] if "--name" in a else None
        return add(a[1], name, "--dry-run" in a)
    if len(a) >= 2 and a[0] == "add-all":
        return add_all(a[1], "--dry-run" in a)
    if len(a) == 2 and a[0] == "missing":
        return missing(a[1])
    if len(a) == 2 and a[0] == "where":
        s = read()
        loc = locate(s, server_path(a[1]))
        print(f"#{loc['view'][2]} -> {loc['kind']} '{loc['title']}'")
        return 0
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]) or 0)
