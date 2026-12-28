"""Dec 28: the 80 GTA 6 challenges as one list with boxes to tick (/guides/gta-6-challenges/ + the Spanish pair).

table() prints the whole list from site/challenges.json where a guide section holds <!--CHALLENGES-->: plain text that
reads, prints and searches the same without scripts. site/assets/vr-challenges.js adds the boxes, the counter and the
"to do" view on top of THAT list; nothing is drawn twice. Ticks are saved on the visitor's device only
(vr-challenges = {challenge id: 1}); an id never changes once it is published. Which challenge is never sent or counted.

The cheats a category unlocks are read from site/cheats.json, never typed again here. config/challenges.json
{"enabled": false} + a rebuild takes the boxes and the /js/ files out and leaves the list."""
import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "challenges.json"
DATA = ROOT / "site" / "challenges.json"
CHEATS = ROOT / "site" / "cheats.json"
ASSETS = ("vr-challenges.js", "vr-challenges.css")
TAG = "<!--CHALLENGES-->"
TOTAL, PER_CATEGORY = 80, 10

T = {
    "en": {"h": "Your challenges", "intro": "Tick the ones you've done. Kept in this browser only; to keep a copy, download a backup on the",
           "tracker": "progress page", "track": "/progress/#vrme-export", "bar": "Challenges done", "show": "Show",
           "all": "All", "todo": "To do", "done": "Done", "of": "{n} of {total} done",
           "next": "{m} more for {what}", "every": "All {total} done. Nice work.",
           "noneleft": "Nothing left to do here.", "nonedone": "Nothing ticked yet.",
           "noSave": "This browser won't save your ticks, so they're gone when you close the page.",
           "noRead": "We can't read what this browser saved before, so your ticks aren't being saved. Your old data is untouched.",
           "late": "The boxes didn't load. The list below still works.",
           "five": "5 done", "ten": "all 10", "cheat": "cheat", "goals": {"50": "the One Last Thing trophy", "70": "the challenge part of 100%", "80": "all of them"}},
    "es": {"h": "Tus desafíos", "intro": "Marca los que ya hiciste. Solo se guarda en este navegador; si quieres guardar una copia, descárgala en la",
           "tracker": "página de progreso", "track": "/es/progreso/#vrme-export", "bar": "Desafíos hechos", "show": "Mostrar",
           "all": "Todos", "todo": "Pendientes", "done": "Hechos", "of": "{n} de {total} hechos",
           "next": "Te faltan {m} para {what}", "every": "Hiciste los {total}. ¡Buen trabajo!",
           "noneleft": "Aquí ya no te queda nada.", "nonedone": "Todavía no marcas ninguno.",
           "noSave": "Este navegador no guarda tus marcas: se borran cuando cierras la página.",
           "noRead": "No podemos leer lo que este navegador guardó antes, así que tus marcas no se están guardando. Tus datos anteriores siguen intactos.",
           "late": "Las casillas no cargaron. La lista de abajo funciona igual.",
           "five": "con 5", "ten": "con los 10", "cheat": "truco", "goals": {"50": "el trofeo One Last Thing", "70": "la parte de desafíos del 100%", "80": "completarlos todos"}},
}
JS_WORDS = ("of", "next", "every", "noneleft", "nonedone", "noSave", "noRead", "goals")


def enabled(config=None):
    try:
        return bool(json.loads(Path(config or CONFIG).read_text(encoding="utf-8")).get("enabled"))
    except (OSError, ValueError, AttributeError):
        return False


def data(path=None):
    """The checked list; a mistake in it stops the build (a wrong count or a doubled id would mix up saved ticks)."""
    d = json.loads(Path(path or DATA).read_text(encoding="utf-8"))
    items, cats = d["items"], [c["id"] for c in d["categories"]]
    ids = [i["id"] for i in items]
    if len(ids) != TOTAL or len(set(ids)) != TOTAL:
        raise ValueError(f"site/challenges.json: {len(ids)} challenges, {len(set(ids))} different ids, expected {TOTAL}")
    bad = [i for i in ids if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", i)]
    uneven = {c: sum(i["cat"] == c for i in items) for c in cats}
    if bad or set(uneven.values()) != {PER_CATEGORY}:
        raise ValueError(f"site/challenges.json: wrong ids {bad} or uneven categories {uneven}")
    empty = [i["id"] for i in items if not (i.get("name") and i.get("en") and i.get("es"))]
    if empty:
        raise ValueError(f"site/challenges.json: no name or rule for {empty}")
    return d


def rewards(cat_en, cheats=None):
    """[(5 or 10, English cheat name, Spanish cheat name)] a category unlocks, from the checked cheat list."""
    rows = json.loads(CHEATS.read_text(encoding="utf-8"))["cheats"] if cheats is None else cheats
    want = {f"5 {cat_en.lower()} challenges": 5, f"all {cat_en.lower()} challenges": 10}
    return sorted((want[c["unlock_en"].lower()], c["en"], c["es"]) for c in rows if c["unlock_en"].lower() in want)


def _panel(lang):
    t = T[lang]
    words = json.dumps({k: t[k] for k in JS_WORDS}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return (f'<link rel="stylesheet" href="/js/vr-challenges.css"><section class="ch" id="challenge-list" aria-labelledby="ch-h">'
            f'<p class="ch-late">{t["late"]}</p><div class="ch-in"><h3 id="ch-h">{t["h"]}</h3>'
            f'<p class="ch-n" role="status">{t["of"].format(n=0, total=TOTAL)}</p>'
            f'<progress class="ch-bar" max="{TOTAL}" value="0" aria-label="{t["bar"]}"></progress><p class="ch-next"></p>'
            f'<div class="ch-show" role="group" aria-label="{t["show"]}">'
            + "".join(f'<button type="button" data-show="{k}" aria-pressed="{"true" if k == "all" else "false"}">{t[k]}</button>' for k in ("all", "todo", "done"))
            + f'</div><p class="ch-intro">{t["intro"]} <a href="{t["track"]}">{t["tracker"]}</a>.</p><p class="ch-msg" role="alert"></p></div>'
            f'<script type="application/json" class="ch-data">{words}</script><script src="/js/vr-challenges.js" defer></script></section>')


def table(lang="en", d=None, on=None):
    """Every challenge by category: its in-game name, what to do, and a note when the guides disagree or limit it."""
    d, e, t = d or data(), html.escape, T[lang]
    on = enabled() if on is None else on
    out = [_panel(lang) if on else ""]
    out.append('<p class="ch-jump">' + " · ".join(f'<a href="#ch-{c["id"]}">{e(c[lang])}</a>' for c in d["categories"]) + "</p>")
    for c in d["categories"]:
        gets = " · ".join(f'{t["five"] if n == 5 else t["ten"]}: <b>{e(es if lang == "es" else en)}</b> ({t["cheat"]})' for n, en, es in rewards(c["en"]))
        out.append(f'<h3 id="ch-{c["id"]}" class="ch-cat">{e(c[lang])}</h3>' + (f'<p class="ch-gets">{gets[0].upper() + gets[1:]}</p>' if gets else "")
                   + f'<ul class="ch-list" data-cat="{c["id"]}">')
        for i in d["items"]:
            if i["cat"] == c["id"]:
                note = i.get(f"note_{lang}")
                out.append(f'<li id="challenge-{i["id"]}"><b>{e(i["name"])}</b> <span>{e(i[lang])}</span>' + (f' <small>{e(note)}</small>' if note else "") + "</li>")
        out.append("</ul>")
    return "".join(out)


def install(site, on=None):
    """Copies (or takes away) the script and its style."""
    js, on = Path(site) / "js", enabled() if on is None else on
    for a in ASSETS:
        if on:
            js.mkdir(exist_ok=True)
            shutil.copy(ROOT / "site" / "assets" / a, js / a)
        else:
            (js / a).unlink(missing_ok=True)
    return on
