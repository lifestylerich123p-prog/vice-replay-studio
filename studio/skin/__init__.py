"""The look of vicereplay.com, put on the finished pages at the end of a site build. How to write a part: docs/SKIN.md.

One module per part (PARTS below), one switch per part in config/skin.json, styles in site/assets/skin/<part>.css written
into the pages that use the part. The look never changes a page's words, links, addresses or dates: it runs
after fix_lastmod and the guide fingerprints, and before studio/csp.py, which must stay last.

Two pages are written by hand and patched in place by the build (HANDMADE). The build has to start from the page without
the look: that version is site/handmade/ in this repository, and begin() puts it into the site folder first."""
import hashlib
import importlib
import json
import re
import shutil
import subprocess
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config" / "skin.json"
ASSETS = ROOT / "site" / "assets" / "skin"
FONTS = ROOT / "site" / "assets" / "fonts" / "fonts.css"
PICTURES = ROOT / "site" / "assets" / "art-guides"
PICTURE_DATA = ROOT / "site" / "pictures.json"
PARTS = ("cards", "tables", "guidetop", "home", "progress", "rest", "menu")   # the order they run and their styles stand in
NEEDS = {"home": "cards"}   # a part that is off takes these with it: half of them would be a broken page
HANDMADE = ("index.html", "gear/index.html")
ORIGINALS = ROOT / "site" / "handmade"   # the hand-made pages without the look: edit them here
BEFORE = ROOT / "output" / "skin" / "before.json"   # never committed: the same pages as the last build had them, for the tests
SKIP = re.compile(r"(?:\.git|e|v|r|offline)/")   # counter pages, campaign redirects, the offline page browsers keep a copy of
MARK = re.compile(r"(?s)<!--SKIN-->.*?<!--/SKIN-->")
WORDS = re.compile(r'<meta name="vr-words" content="([0-9a-f]+)">')
FINISHED = re.compile(r'<meta name="vr-finished" content="([0-9a-f]+)">')
CSP_TAG = re.compile(r'<meta http-equiv="Content-Security-Policy" content="[^"]*">')
LOOK, ART = "/skin/", "/img/g/"   # where the scripts and the pictures live on the site
KEEP, KEEP_KB = 3, 200   # versions of a script that stay in /skin/ (see _keep), and the limit of the whole folder


def config(path=None):
    try:
        return json.loads(Path(path or CONFIG).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def enabled(path=None):
    return bool(config(path).get("enabled"))


def _read(f):
    return Path(f).read_bytes().decode("utf-8")   # bytes: a changed line ending would change a script's hash


def _write(f, text):
    f = Path(f)
    f.parent.mkdir(parents=True, exist_ok=True)
    if not f.exists() or _read(f) != text:
        f.write_bytes(text.encode("utf-8"))


def _finished(doc):
    """What of a finished page tells whether someone edited it since: everything but the security policy
    and the mark itself."""
    return hashlib.sha1(FINISHED.sub("", CSP_TAG.sub("", doc)).encode("utf-8")).hexdigest()


# ---------------------------------------------------------------- dates: the words of a page before the look
def words_mark(words):
    return hashlib.sha1(words.encode("utf-8")).hexdigest()[:16]


def same_words(published, now, words):
    """For fix_lastmod: are the words of the page being built (no look yet) those of the published page? A published page
    with the look carries the mark of its words from before the look, because the look may move blocks around."""
    m = WORDS.search(published)
    return m.group(1) == words_mark(words(now)) if m else words(published) == words(now)


# ---------------------------------------------------------------- the hand-made pages
_back = {}   # site folder: the pages begin() put back, so install() knows which ones came from ORIGINALS


def begin(site, originals=None):
    """First thing in a build: the hand-made pages as they were before the look. Returns the pages put back."""
    site, back = Path(site), []
    for rel in HANDMADE:
        f, plain = site / rel, Path(originals or ORIGINALS) / rel
        if not f.exists() or "<!--SKIN-->" not in _read(f):
            continue   # already without the look
        mark = FINISHED.search(_read(f))
        if not mark or _finished(_read(f)) != mark.group(1):
            raise SystemExit(f"{rel} was edited after the look was put on, and this build would lose that edit. Put the page "
                             f"back from the last commit and make the change in site/handmade/{rel} of the studio, or in tools/site_guides.py")
        if not plain.exists():
            raise SystemExit(f"{rel} has the look but site/handmade/{rel} is missing in the studio: take it from the last commit")
        _write(f, _read(plain))
        back.append(rel)
    _back[site] = back
    return back


def _remember(site, plain, marks, originals):
    """The hand-made pages as this build had them before the look. ORIGINALS changes only when the page in the site folder
    had no look yet, so a daily build leaves the studio as it is: the build makes the same page from an older original.
    Builds in a throwaway folder (tests: no git checkout) save nothing unless they name their own folder."""
    if not originals and not (site / ".git").exists():
        return
    for rel, doc in plain.items():
        f = Path(originals or ORIGINALS) / rel
        if rel not in _back.get(site, []) and (not f.exists() or _read(f) != doc):
            _write(f, doc)
            print(f"look: site/handmade/{rel} is new, commit it with the studio")
    if not originals:
        _write(BEFORE, json.dumps({rel: {"page": doc, "finished": marks[rel]} for rel, doc in plain.items()}, ensure_ascii=False))


def before(site, rel):
    """For the tests: a hand-made page as the build that made this site had it before the look, or "" (built elsewhere)."""
    try:
        saved, mark = json.loads(_read(BEFORE))[rel], FINISHED.search(_read(Path(site) / rel))
    except (OSError, ValueError, KeyError):
        return ""
    return saved["page"] if mark and mark.group(1) == saved["finished"] else ""


# ---------------------------------------------------------------- what every part gets
class Context:
    """site: the folder being built. on: the parts that are on. pictures/icons: see picture() and icon()."""

    def __init__(self, site, cfg):
        self.site, self.cfg = Path(site), cfg
        self.skip = set(cfg.get("skip", []))
        self.notes, self._pages, self._scripts = [], {}, {}
        on = {p for p in PARTS if cfg.get("parts", {}).get(p)}
        for p, needs in NEEDS.items():
            if p in on and needs not in on:
                on.remove(p)
                self.note(p, f"needs the part {needs}, which is off: these pages keep their old look")
        self.on = [p for p in PARTS if p in on]
        self.data = json.loads(PICTURE_DATA.read_text(encoding="utf-8"))

    def note(self, part, text):
        """A line for the build's printout."""
        self.notes.append(f"look, {part}: {text}")

    def page(self, rel):
        """Another page of the site as it is now, or "" when it doesn't exist."""
        if rel not in self._pages:
            f = self.site / rel
            self._pages[rel] = _read(f) if f.exists() else ""
        return self._pages[rel]

    def twin(self, slug):
        """The English guide a Spanish guide belongs to (its hreflang link), or the slug itself."""
        m = re.search(r'hreflang="en" href="https://vicereplay\.com/guides/([a-z0-9-]+)/"', self.page(f"es/guias/{slug}/index.html"))
        return m.group(1) if m else slug

    def art(self, slug):
        """{"art": name} or {"tile": {...}} for a guide of either language."""
        g = self.data["guides"]
        return g.get(slug) or g.get(self.twin(slug))

    def fact(self, slug):
        """The short line under a card title, or ""."""
        return self.data["facts"].get(slug, "")

    def script(self, name):
        """The address of site/assets/skin/<name>.js on the site, copied there. Add it with a deferred <script src>."""
        if name not in self._scripts:
            text = _read(ASSETS / f"{name}.js")
            file = f"{name}-{hashlib.sha1(text.encode()).hexdigest()[:8]}.js"
            _write(self.site / "skin" / file, text)
            self._scripts[name] = LOOK + file
        return self._scripts[name]


def picture(name, sizes="", eager=False, alt="", cls="", w=960):
    """<picture> of a drawing. sizes "" = card use: the small square on phones, 480 px above."""
    c, load = f' class="{cls}"' if cls else "", 'fetchpriority="high"' if eager else 'loading="lazy"'
    if not sizes:
        return (f'<picture{c}><source media="(max-width:719px)" type="image/avif" srcset="{ART}{name}-sq.avif">'
                f'<source type="image/avif" srcset="{ART}{name}-480.avif"><img src="{ART}{name}-480.webp" width="480" height="252" alt="{alt}" {load}></picture>')
    s = lambda e: f"{ART}{name}-480.{e} 480w, {ART}{name}-960.{e} 960w"
    return (f'<picture{c}><source type="image/avif" srcset="{s("avif")}" sizes="{sizes}"><img src="{ART}{name}-480.webp" srcset="{s("webp")}" '
            f'sizes="{sizes}" width="{w}" height="{w * 504 // 960}" alt="{alt}" {load}></picture>')


def lang_of(rel):
    return "es" if rel.startswith("es/") else "en"


def kind(rel):
    """home, list, guide, map, night, progress, gear or other: the page's class is sk-<kind>."""
    rel = re.sub(r"^es/", "", rel)
    if rel == "index.html":
        return "home"
    if rel in ("guides/index.html", "guias/index.html"):
        return "list"
    if re.match(r"(guides/gta-6-map-leonida-places|guias/mapa-gta-6)/", rel):
        return "map"
    if re.match(r"(guides|guias)/", rel):
        return "guide"
    return {"night": "night", "noche": "night", "progress": "progress", "progreso": "progress", "gear": "gear", "equipo": "gear"}.get(rel.split("/")[0], "other")


# ---------------------------------------------------------------- the styles, written into each page
# No stylesheet to wait for: a file of its own cost 0.2 s before the first text on a slow phone (it shared the line with the
# fonts), and a saved page can never lose its look. A page carries only the parts it uses: a part named here goes on pages
# whose markup matches, every other part on all pages.
USES = {"tables": r"<table\b", "guidetop": r'\bclass="[^"]*\b(?:gh|gb|toc)\b', "home": r'\bclass="[^"]*\bsk-home\b',
        "progress": r'\bclass="[^"]*\bsk-progress\b', "rest": r'\bclass="[^"]*\b(?:sk-r|sk-map|r-codes|r-news)\b|/js/vr-night'}
FONT_LINK = re.compile(r'<link rel="stylesheet" href="/fonts/fonts[^"]*\.css">\n?')


def _small(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s*\n\s*", "", css)
    return re.sub(r"\s*([{};,])\s*", r"\1", css).replace(";}", "}").strip() + "\n"


@lru_cache(None)
def _part(name):
    f = ASSETS / f"{name}.css"
    return _small(_read(f)) if f.exists() else ""


# Pages whose heading takes another number of lines in the stand-in of Anton than in Anton itself, with the size-adjust that
# breaks it at the same words. `node tools/skin_check.js <built site> joined all` names a page that needs a line here.
HEADING_FIT = {"es/guias/codigo-gta-6-no-funciona/index.html": 80, "guides/gta-6-how-long-to-beat/index.html": 80}


@lru_cache(None)
def font_faces(fit=None):
    """fonts.css, so no page of the look waits for that file either. Montserrat is "optional": when it isn't there for the
    first picture of the page, the stand-in stays until the next page. Swapping it later broke lines anew and moved whole
    pages (0.05 to 0.29 on 34 of 158 pages). Anton, the headings, still takes over when it arrives."""
    css = re.sub(r"(@font-face\{font-family:'Montserrat';[^}]*?font-display:)swap", r"\1optional", _small(_read(FONTS)))
    if fit:
        face = re.search(r"@font-face\{font-family:'Anton Fallback';[^}]*\}", css)[0]
        old = float(re.search(r"size-adjust:([\d.]+)%", face)[1])
        new = re.sub(r"(size-adjust|ascent-override|descent-override):([\d.]+)%",   # wider or narrower, the same line height
                     lambda m: f"{m[1]}:{fit if m[1] == 'size-adjust' else float(m[2]) * old / fit:.2f}%", face)
        css = css.replace(face, new)
    return css


def stylesheet(on, doc=None):
    """The styles of the parts that are on, or only of those a page uses."""
    return "".join(_part(p) for p in ("base", *on, "contrast") if doc is None or p not in USES or re.search(USES[p], doc))


def _git(site, name):
    """A file as the site was last published (its last commit), or None."""
    if not (Path(site) / ".git").exists():
        return None
    r = subprocess.run(["git", "-C", str(site), "show", f"HEAD:{name}"], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def _keep(site, now):
    """The scripts that stay in /skin/ beside the ones of this build (now): the last versions that were published.
    A page someone opened before a release, or that a search engine draws later, still asks for them. skin/files.json has
    the order, newest first, and it is read from the last commit: a clone knows it, a second build changes nothing, and
    versions that only existed on this machine never push a published one out. Returns the names under /skin/."""
    try:
        old = json.loads(_git(site, "skin/files.json") if (Path(site) / ".git").exists() else _read(Path(site) / "skin/files.json"))
    except (OSError, ValueError, TypeError):   # TypeError: nothing published yet
        old = {}
    now, kept = {n.rsplit("-", 1)[0]: n for n in now}, {}
    size = sum((Path(site) / "skin" / n).stat().st_size for n in now.values())
    for i in range(KEEP):
        for kind_ in sorted(set(old) | set(now)):
            mine = [n for n in (now.get(kind_), *(x for x in old.get(kind_, []) if x != now.get(kind_))) if n][:KEEP]
            if i >= len(mine):
                continue
            f = Path(site) / "skin" / mine[i]
            if mine[i] != now.get(kind_):
                raw = f.read_bytes() if f.exists() else _git(site, f"skin/{mine[i]}")
                if raw is None or size + len(raw) > KEEP_KB * 1024:
                    continue
                size += len(raw)
                f.write_bytes(raw)
            kept.setdefault(kind_, []).append(mine[i])
    _write(Path(site) / "skin/files.json", json.dumps(kept, indent=0, sort_keys=True) + "\n")
    return [n for names in kept.values() for n in names]


def _tidy(site, keep):
    """Only what this build names stays in /skin/ and /img/g/."""
    for folder in ("skin", "img/g"):
        d = Path(site) / folder
        for f in d.glob("*") if d.is_dir() else ():
            if f.relative_to(site).as_posix() not in keep:
                f.unlink()
        if d.is_dir() and not any(d.iterdir()):
            d.rmdir()


def _pictures(site):
    names = []
    for f in sorted(PICTURES.glob("*.*")):
        if f.suffix in (".avif", ".webp"):
            to = Path(site) / "img" / "g" / f.name
            to.parent.mkdir(parents=True, exist_ok=True)
            if not to.exists() or to.read_bytes() != f.read_bytes():
                shutil.copyfile(f, to)
            names.append(f"img/g/{f.name}")
    return names


# ---------------------------------------------------------------- putting it on
def dress(doc, rel, ctx, modules, words=None):
    """One finished page with the look. Running it on the result again changes nothing."""
    if "<!--SKIN-->" in doc or 'http-equiv="refresh"' in doc or "</head>" not in doc:
        return doc
    lang, mark = lang_of(rel), ""
    if words and "<!--vr-sig " not in doc:   # guides carry their own fingerprint
        mark = f'<meta name="vr-words" content="{words_mark(words(doc))}">'
    for m in modules:
        if hasattr(m, "apply"):
            doc = m.apply(doc, rel, lang, ctx)
    doc = re.sub(r"<body(?: class=\"([^\"]*)\")?", lambda m: f'<body class="{(m.group(1) or "") + " " if m.group(1) else ""}sk sk-{kind(rel)}"', doc, count=1)
    doc, own_fonts = FONT_LINK.subn("", doc, count=1)
    css = (font_faces(HEADING_FIT.get(rel)) if own_fonts else "") + stylesheet(ctx.on, doc)
    return doc.replace("</head>", f'<!--SKIN-->{mark}<style id="vr-skin">{css}</style><!--/SKIN--></head>', 1)


def install(site, words=None, path=None, originals=None):
    """Put the look on every page of a built site. words(doc) = tools/site_guides.page_words. Returns the pages dressed."""
    site, cfg = Path(site), config(path)
    if not cfg.get("enabled"):
        _tidy(site, set())
        return 0
    ctx = Context(site, cfg)
    modules = [importlib.import_module(f"studio.skin.{p}") for p in ctx.on]
    plain, marks, n = {}, {}, 0
    pages = []
    for f in sorted(site.rglob("*.html")):
        rel = f.relative_to(site).as_posix()
        if not SKIP.match(rel) and rel not in ctx.skip:
            pages.append((f, rel, _read(f)))
    for f, rel, doc in pages:
        new = dress(doc, rel, ctx, modules, words)
        n += "<!--SKIN-->" in new
        if rel in HANDMADE:
            if new == doc:
                raise SystemExit(f"{rel} already had the look when the build put it on: studio.skin.begin() must run first")
            plain[rel] = CSP_TAG.sub("", doc)
            marks[rel] = _finished(new)
            new = new.replace("<!--/SKIN-->", f'<meta name="vr-finished" content="{marks[rel]}"><!--/SKIN-->', 1)
        _write(f, new)
    for m in modules:
        if hasattr(m, "install"):   # work that isn't about one page
            m.install(site, ctx)
    _remember(site, plain, marks, originals)
    kept = _keep(site, [s[len(LOOK):] for s in ctx._scripts.values()])
    _tidy(site, {"skin/files.json", *(f"skin/{x}" for x in kept), *_pictures(site)})
    for line in sorted(set(ctx.notes)):
        print(line)
    return n
