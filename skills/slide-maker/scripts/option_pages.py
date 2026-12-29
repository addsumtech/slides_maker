#!/usr/bin/env python3
"""The options the user picks from, as REAL slides: the same pages, in the user's own words, once per direction.

    python3 option_pages.py _directions --new "Tide gauge"     # start a direction DRAWN for this topic
    python3 option_pages.py _directions --new "Front page" --on broadsheet     # ... or draw pages of it on a ready-made look
    python3 option_pages.py --forms                            # the ready forms of a structured option, and what each is for
    python3 option_pages.py _directions --new "Yearly round" --like report    # ... or start a form of your own from the nearest one
    python3 option_pages.py _directions --images none          # build every option, check it, write directions.html

WHY. The options page used to draw every direction with one fixed set of HTML boxes, so a look invented for the
topic could show a cover ornament and a colour, never its own points, process or chart page. The user chose between
colourways, and the invented option always looked weaker than the finished deck it would have become (2026-12-24).
Now each option is built as a .pptx, rendered, and shown as it really is:

  drawn      "draw": "<module>.py" in directions.json — cover / points / steps / chart drawn for THIS topic by the
             agent. One per set, two when no ready-made look fits; this is the option at the level of the templates.
  language   "vl": "<name>" — a ready-made visual language composes the pages. Nothing to write. With "draw":
             "<module>.py" the pages you draw on it yourself (steps first) replace its own, each taking the kit as a third
             argument: def steps(s, w, k): x, y, width, height = k.frame(s, title=w["title"]). That also counts as an
             option drawn for the topic, and is the safer one when the topic has no object of its own to carry four pages.
  structured a palette and type with none of the above: the deck most people expect. Soft blocks, one icon family, numbered
             steps, the chart with its message beside it. It needs an `accent` and a "form": one of the thirteen classic
             layouts that --forms lists (a title bar and a conclusion strip, a contents rail, ruled tables, tiles, a house on
             pillars ...), or, where none of them says how this deck's parts relate or the user described another structure,
             "<module>.py", a form you write for it (--new "<Name>" --like <the nearest>). Keep one in every set.
  plain      a preset ("dna"): quiet pages in its register. Nothing to write. Only when the user asks for that register
             (minimal, dark business, terminal ...), as a fourth option.
Three options in all: the drawn one, the language that fits (or the second drawn one), the structured one.

The folder holds two files. `directions.json`, the options in the order they are shown (a ready-made one needs only its name):

    [{"name": "Tide gauge", "draw": "tide_gauge.py", "rationale": "...", "bg": "#F6F5F0", "ink": "#1F2E35",
      "accent": "#2E7C93", "font_display": "Arial", "font_body": "Arial", "cover": "low-left", "skeleton": "full-bleed"},
     {"vl": "broadsheet"},
     {"name": "Structured", "form": "report", "rationale": "...", "accent": "#2E7C93", "bg": "#..."}]        `bg` is the page's own colour (white
                                                  without it): words and quiet fields follow it. Any field above may be set too, and
                                                  "accents": ["#...", ...]: the user's further colours, for the blocks and the chart (one
                                                  close in hue to the accent or to another is passed over: a hue names one kind of thing)

and `words.json`, the words every option shares:

    {"title": "...", "subtitle": "...",
     "points": {"title": "...", "items": [["head", "one line"], ...],                        2-4 of them
                "icons": ["tabler:ship", ...]},                                              one per item (tabler.io/icons)
     "steps":  {"title": "...", "items": [["head", "one line"], ...]},                       3-5 of them; "icons" optional
     "chart":  {"title": "...", "categories": [...], "series": [["name", [1, 2]], ...],
                "takeaway": "...", "source": "..."}}

`points`, `steps` and `chart` also take "nav": the section each belongs to, in one to three words. The forms `sidebar` and
`tabs` list them on every page.
An image-led language also takes "images": ["photo.jpg", ...] beside words.json (the user's pictures; bundled stand-ins
without it). Take the words from the user's request and material. Never invent a number: with no figures yet, leave `chart` out
(three pages), or set "sample": true and the page says itself, in place of a source, that its data is made up (in a language other
than English, Chinese, Japanese or Korean, write that note in place of `true`).

Each option is built in its own process (a palette set for one never reaches the next). directions.json gets a `pages`
record per option, which the hand-off gates read. Exit 0 ready to show · 2 something to fix (each is printed) ·
1 unreadable input or no renderer.
"""
import argparse
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import traceback
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_direction_applied
import structured_pages
from structured_pages import Plain, ea, source_line, value_fmt

PAGES = ("cover", "points", "steps", "chart")
SMALL_DRAWING = .20                      # finished ones cover 31-100 % of a page; the ones that read as clip art, 6-17 %


# ── the words every option shares ─────────────────────────────────────────────────────────────────────────────
def word_faults(w):
    """Everything wrong with words.json, as sentences (all of them in one go)."""
    out = []
    if not isinstance(w, dict):
        return ["words.json must be one object with title, subtitle, points, steps and chart"]
    for key in ("title", "subtitle"):
        if not str(w.get(key) or "").strip():
            out.append("`{}` is missing".format(key))
    for key, lo, hi in (("points", 2, 4), ("steps", 3, 5)):
        page = w.get(key)
        items = page.get("items") if isinstance(page, dict) else None
        if not isinstance(items, list) or not str((page or {}).get("title") or "").strip():
            out.append("`{}` needs a title and items".format(key))
        elif not lo <= len(items) <= hi:
            out.append("`{}` has {} items; it takes {} to {}".format(key, len(items), lo, hi))
        elif any(not isinstance(i, (list, tuple)) or len(i) != 2 or not str(i[0]).strip() for i in items):
            out.append('`{}`: every item is a pair, ["head", "one line"]'.format(key))
    for key in ("points", "steps", "chart"):
        nav = w[key].get("nav") if isinstance(w.get(key), dict) else None
        if nav is not None and not isinstance(nav, str):
            out.append('`{}`: "nav" is ONE name, the section of the deck this page belongs to, not a list'.format(key))
    c = w.get("chart")
    if c is not None:
        cats, series = (c.get("categories"), c.get("series")) if isinstance(c, dict) else (None, None)
        if not isinstance(cats, list) or len(cats) < 2 or not isinstance(series, list) or not series:
            out.append("`chart` needs a title, 2 or more categories and 1 or more series (or leave `chart` out)")
        elif any(not isinstance(s, (list, tuple)) or len(s) != 2 or not isinstance(s[1], list)
                 or len(s[1]) != len(cats) for s in series):
            out.append("`chart`: every series is [name, [one value per category]]")
        elif any(isinstance(v, bool) or not isinstance(v, (int, float)) for s in series for v in s[1]):
            out.append("`chart`: the values are numbers")
        if isinstance(c, dict):
            if not str(c.get("title") or "").strip():
                out.append("`chart` needs a title that says what the figures show")
            if not c.get("sample") and not str(c.get("source") or "").strip():
                out.append('`chart` needs a `source`: where the numbers come from. No real numbers yet: leave `chart` '
                           'out, or set "sample": true and the page says so')
    return out


def complete(ds):
    """(the list with every ready-made option filled in from its name, what is wrong with it)."""
    import archetypes_html as ah
    import presets
    import visual_languages as vl
    out, bad = [], []
    if not isinstance(ds, list) or not ds:
        return [], ["directions.json must be a list of directions"]
    for i, d in enumerate(ds):
        who = "direction {}".format(chr(ord("A") + i))
        if not isinstance(d, dict):
            bad.append(who + " must be an object")
            continue
        if d.get("vl") and d["vl"] not in vl.LANGS:
            bad.append("{}: no visual language is called {!r}. There are: {}".format(who, d["vl"], ", ".join(sorted(vl.LANGS))))
        elif d.get("dna") and d["dna"] not in presets.PRESETS:
            bad.append("{}: no preset is called {!r}. There are: {}".format(who, d["dna"], ", ".join(sorted(presets.PRESETS))))
        else:
            if not d.get("bg") and (d.get("vl") or d.get("dna")):
                d = dict(vl.direction(d["vl"]) if d.get("vl") else ah.preset_directions([d["dna"]])[0], **d)
            elif kind(d) == "structured":
                if d.get("form") and d["form"] not in structured_pages.FORMS and not structured_pages.own(d):
                    bad.append("{}: a structured option has no form called {!r}. There are: {} (--forms says what each is for), or a .py file "
                               "you wrote: --new \"<Name>\" --like <form>".format(who, d["form"], ", ".join(structured_pages.FORMS)))
                    continue
                d = structured_pages.defaults(d)
            d = {k: v for k, v in d.items() if k != "sample"}   # a language's sketch picture, 400 KB: the real pages replace it
            for k in ("bg", "ink", "grey", "mute", "line", "light", "accent", "accents"):
                vals = d.get(k) if isinstance(d.get(k), list) else [d.get(k)]
                odd = [v for v in vals if v and not re.fullmatch(r"#?[0-9A-Fa-f]{6}", str(v))]
                if odd:
                    bad.append("{} ({}): `{}` is {!r}; a colour is written #RRGGBB".format(who, d.get("name") or "no name", k, odd[0]))
                elif d.get(k):                                  # "2E7C93" and "#2E7C93" are the same colour
                    full = ["#" + str(v).lstrip("#") for v in vals if v]
                    d[k] = full if isinstance(d[k], list) else full[0]
            lost = [k for k in ("name", "bg", "ink", "accent", "font_display", "font_body", "cover", "skeleton") if not d.get(k)]
            if lost:
                bad.append("{} ({}) has no {}".format(who, d.get("name") or "no name", ", ".join(lost)))
        out.append(d)
    return out, bad


def pages_of(words):
    return [p for p in PAGES if p != "chart" or words.get("chart")]


def kind(d):
    return "language" if d.get("vl") else "drawn" if d.get("draw") else "plain" if d.get("dna") else "structured"


def _icons(words, out):
    """({page: its white icons, [] where the numbers stand}, faults)."""
    got, bad = {}, []
    for page in ("points", "steps"):
        names = words[page].get("icons")
        if names is None and page == "points":
            bad.append('words.json: `points` has no "icons". Name one per item from one family ("tabler:ship"; the names are on '
                       'tabler.io/icons), or write "icons": [] if the user wants none')
        if names:
            got[page], faults = structured_pages.fetch_icons(names, len(words[page]["items"]), out, page)
            bad += ["words.json, `{}`: {}".format(page, f) for f in faults]
    return got, bad


def build_structured(prs, d, words, out, folder):
    icons, bad = _icons(words, out)
    form = d.get("form") or "cards"
    if getattr(structured_pages.form_class(d, folder), "needs_nav", False):
        lost = [p for p in pages_of(words)[1:] if not str(words[p].get("nav") or "").strip()]
        if lost:
            bad.append('words.json: the form "{}" lists the sections of the deck on every page. Give {} a "nav", its section in one to '
                       'three words'.format(form, ", ".join("`{}`".format(p) for p in lost)))
    words = dict(words, **{p: dict(words[p], pngs=icons[p]) for p in icons})
    page = structured_pages.use(d, prs, words, folder)
    build_plain(prs, d, words, page=page)
    return bad + page.tight + page.thin


def build_plain(prs, d, words, folder=None, page=None):
    p = page or Plain(prs, d, words)
    p.cover(words)
    p.points(words["points"])
    p.steps(words["steps"])
    if words.get("chart"):
        p.chart(words["chart"], source_line(words))


# ── a ready-made visual language ──────────────────────────────────────────────────────────────────────────────
def build_language(prs, d, words, folder):
    import visual_languages as vl
    k = vl.use(d["vl"], prs, ground=d.get("vl_ground") or "light")
    cover, points = {}, {}
    if d["vl"] not in vl.NATIVE:                                # image-led: the user's pictures, or stand-ins
        pics = [str((folder / p).resolve()) for p in words.get("images") or []] or [
            vl.sample_picture(p) for p in vl.SAMPLE_IMAGES["watercolour" if d["vl"] == "storybook" else "photo"][:4]]
        cover = {"image": (pics * 3)[:3] if d["vl"] == "collage" else pics[0]}
        points = {"image": pics[1 % len(pics)]}
    c = words.get("chart")
    if "inside" in (vl.REGISTRY[d["vl"]].get("extras") or {}):   # a front page that lists what is inside: our own pages
        cover["inside"] = [words[p]["title"] for p in pages_of(words)[1:]]
    made = {
        "cover": lambda s: k.cover(s, title=words["title"], subtitle=words["subtitle"], **cover),
        "points": lambda s: k.points(s, title=words["points"]["title"], items=[tuple(i) for i in words["points"]["items"]],
                                     **points),
        "steps": lambda s: k.process(s, title=words["steps"]["title"], steps=[tuple(i) for i in words["steps"]["items"]]),
        "chart": lambda s: k.chart(s, title=c["title"], categories=c["categories"], series=[(n, v) for n, v in c["series"]],
                                   lead=0 if len(c["series"]) > 1 else None, takeaway=c.get("takeaway") or None,
                                   source=source_line(words), value_fmt=value_fmt(c))}
    mod = load_drawing(folder, d) if d.get("draw") else None
    drawn = {}                                                  # page -> how many shapes the template had put there first
    for name in pages_of(words):
        own, s = getattr(mod, name, None), k.new_slide()
        if own:                                                 # a page drawn on the template
            drawn[name] = len(s.shapes)
            own(s, page_words(words)[name], k)
        else:
            made[name](s)
    return drawn


# ── an option drawn for this topic ────────────────────────────────────────────────────────────────────────────
def load_drawing(folder, d):
    path = (folder / d["draw"]).resolve()
    if folder.resolve() not in path.parents or path.suffix != ".py" or not path.is_file():
        raise SystemExit("`draw` must name a .py file inside {} — got {!r}".format(folder, d["draw"]))
    sys.path.insert(0, str(folder.resolve()))
    spec = importlib.util.spec_from_file_location("option_" + re.sub(r"\W", "_", path.stem), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def page_words(words):
    """What each page's function is given."""
    return {"cover": words, "points": words["points"], "steps": words["steps"],
            "chart": dict(words.get("chart") or {}, source=source_line(words) if words.get("chart") else "")}


def build_drawn(prs, d, words, folder):
    import deckkit as dk
    mod = load_drawing(folder, d)
    missing = [p for p in pages_of(words) if not callable(getattr(mod, p, None))]
    if missing:
        raise SystemExit("{} has no {}(): draw every page, or give the option a ready-made look (\"vl\": \"<name>\"), which composes "
                         "the pages you leave out".format(d["draw"], "(), ".join(missing)))
    dk.set_palette(eafont=ea(d.get("font_body"), words), eadisplay=ea(d.get("font_display"), words))
    if callable(getattr(mod, "setup", None)):
        mod.setup(prs)
    for name in pages_of(words):
        getattr(mod, name)(dk.add_slide(prs), page_words(words)[name])


# ── is it really drawn, or the plain pages in another coat? ───────────────────────────────────────────────────
def _flat(shapes):
    for s in shapes:
        if s.shape_type == 6:                                   # a group: its members
            yield from _flat(s.shapes)
        else:
            yield s


def _boxy(xml):
    """Whether a freeform is a box after all: straight between its corners, or filling its own bounding box — a card with
    rounded corners made from sixteen points is still a card (a trial drew one to get past this check, 2026-12-24)."""
    pts = [(int(x), int(y)) for x, y in re.findall(r'<a:pt x="(-?\d+)" y="(-?\d+)"/>', xml)]
    if len(pts) < 6 or "<a:cubicBezTo>" in xml or "<a:arcTo" in xml:
        return len(pts) < 6 and "<a:cubicBezTo>" not in xml and "<a:arcTo" not in xml
    if "<a:close/>" not in xml:
        return False                                            # a stroke with corners: a wave, a root, a coastline
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    area = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))) / 2
    return area > .93 * (max(xs) - min(xs)) * (max(ys) - min(ys))


def _same_picture(slide, times, skip=0):
    """Whether a page shows one picture `times` over, unchanged: every mark comes in as many copies as there are items."""
    from collections import Counter
    seen = Counter()
    for s in _flat(list(slide.shapes)[skip:]):
        if not (getattr(s, "has_chart", False) or (s.has_text_frame and s.text_frame.text.strip()) or "<p:cxnSp" in s._element.xml):
            fill = re.search(r'srgbClr val="(\w+)"', s._element.xml)
            seen[round(s.width / 45720), round(s.height / 45720), fill and fill.group(1)] += 1
    marks = [c for c in seen.values() if c > 1]                 # what stands there once is the ground they share
    return times > 2 and len(marks) > 1 and len(marks) > len(seen) / 2 and all(c % times == 0 for c in marks)


def drawing_marks(slide, size=(13.333, 7.5), skip=0):
    """(drawn outlines and pictures, plain marks, the share of the page they cover) — what a drawing is made of. A straight
    rule, a leader or a four-cornered card is a plain mark however it was made, and a ground that covers the page is no
    drawing at all. `skip`: the shapes a template had already put there."""
    outlines, small, n, m, hit = 0, 0, 64, 36, set()
    for s in _flat(list(slide.shapes)[skip:]):
        if getattr(s, "has_chart", False) or (s.has_text_frame and s.text_frame.text.strip()):
            continue
        xml = s._element.xml
        corners = len(re.findall(r"<a:(?:lnTo|cubicBezTo|arcTo)[ >]", xml)) if "custGeom" in xml else 0
        box = [v / 914400.0 / size[i % 2] for i, v in enumerate((s.left, s.top, s.left + s.width, s.top + s.height))]
        if s.shape_type == 13 or corners and not _boxy(xml):
            outlines += 1
        else:
            small += 1
            if "<p:cxnSp" in xml or corners == 1:                 # a line covers what it runs over: one leader nothing, a hatch a lot
                hit.update((min(n - 1, max(0, int((box[0] + (box[2] - box[0]) * k / n) * n))),
                            min(m - 1, max(0, int((box[1] + (box[3] - box[1]) * k / n) * m)))) for k in range(n + 1))
                continue
            if (box[2] - box[0]) * (box[3] - box[1]) > .9:
                continue
        hit.update((a, b) for a in range(n) for b in range(m)
                   if box[0] <= (a + .5) / n <= box[2] and box[1] <= (b + .5) / m <= box[3])
    return outlines, small, len(hit) / (n * m)


def word_losses(slides, words):
    """Every option shows the same words, or the user compares content, not design."""
    said = {"cover": [words["title"]], "points": [words["points"]["title"]] + [i[0] for i in words["points"]["items"]],
            "steps": [words["steps"]["title"]] + [i[0] for i in words["steps"]["items"]],
            "chart": [(words.get("chart") or {}).get("title", "")]}
    out = []
    for name, s in zip(pages_of(words), slides):
        text = re.sub(r"\s", "", "".join(x.text_frame.text for x in _flat(s.shapes) if x.has_text_frame)).lower()
        lost = [t for t in said[name] if re.sub(r"\s", "", str(t)).lower() not in text]
        if lost:
            out.append("{}: these words are not on the page: {} — every option shows the same words, or the user "
                       "compares content, not design".format(name, " / ".join(lost)))
    return out


def drawing_faults(pages, size, words, other_way):
    """What says a page holds no drawing, or a stamp of one. `pages`: [(name, slide, the template's shapes on it)]; the chart
    is judged by its numbers. Two trials with a small model gave four pages of blank slips each: not one outline in them, and
    every finished option had five or more (2026-12-24)."""
    bare, light, same = [], [], []
    for name, s, skip in pages:
        if name in ("points", "steps") and _same_picture(s, len(words[name]["items"]), skip):
            same.append(name)
        outlines, small, share = drawing_marks(s, size, skip)
        if not outlines and small < 40:                         # a shelf or a facade may be all rectangles; it has many
            bare.append(name)
        elif share < SMALL_DRAWING:
            light.append("{} {:.0%}".format(name, share))
    out = []
    if bare:
        out.append("no drawing on {}: only rectangles, straight lines and dots. Draw the thing's own outline and the parts that "
                   "make it this thing (scene's poly takes any outline), or {}".format(" and ".join(bare), other_way))
    if same:
        out.append("{}: the same picture stands beside every item, so it says nothing. Let each show what its own words say: the "
                   "thing after THIS step, the part THIS point is about".format(" and ".join(same)))
    if light:
        out.append("the drawing is small (its share of the page: {}). It carries the option: draw what it stands in as well (the "
                   "ground, the room, the sky) until its window is full and cut at an edge, and give it a window of its own "
                   "proportions (scene.fit gives the camera). Blowing up its dots and labels only makes it coarse".format(", ".join(light)))
    return out


def drawn_faults(pptx, plain_pptx, words):
    """What says the option was NOT drawn for its topic, read from the file (never from a claim)."""
    import composition_probe as cp
    from pptx import Presentation
    slides, names, out = list(Presentation(str(pptx)).slides), pages_of(words), []
    if len(slides) != len(names):
        return ["it built {} slides for {} pages ({})".format(len(slides), len(names), ", ".join(names))]
    prs = Presentation(str(pptx))
    out += drawing_faults([(n, s, 0) for n, s in zip(names, slides) if n != "chart"],
                          (prs.slide_width / 914400.0, prs.slide_height / 914400.0), words,
                          "take the ready-made look that fits the topic and draw one or two pages on it: --new \"<Name>\" --on <look>")
    same = [n for i, n in enumerate(names)
            if cp.divergence(cp.signature(pptx, i), cp.signature(plain_pptx, i)) < cp.SAME_COMPOSITION]
    if len(same) > 1:
        out.append("{} are laid out like the plain option — same places, same sizes. Compose them round the "
                   "drawing".format(" and ".join(same)))
    return out + word_losses(slides, words)


# ── is a form the agent wrote ready to carry the whole deck? ──────────────────────────────────────────────────
def other_words(words):
    """The deck's own words as its later pages will bring them: [(what is different, words)], fewer things, more things, longer lines."""
    def about(text, more, units):
        """`text` brought to about `units` of width (a Chinese character is two): more words after it, or its first ones."""
        while more and sum(1 + (ord(c) > 0x2E7F) for c in text) < .7 * units:
            text, more = text + " " + more, ""
        n = 0
        for i, c in enumerate(text):
            n += 1 + (ord(c) > 0x2E7F)
            if n > units and (c == " " or ord(c) > 0x2E7F):
                return text[:i]
        return text

    def page(name, n, units, title):
        w = words[name]
        items = [list(i) for i in (w["items"] * 3)[:n + 1]]
        return dict({k: v for k, v in w.items() if k not in ("icons", "pngs")}, title=about(w["title"], words["subtitle"] if title > 60 else "", title),
                    items=[[a, about(b, items[i + 1][1] if units > 60 else "", units)] for i, (a, b) in enumerate(items[:n])])
    return [("2 points, 3 steps", dict(words, points=page("points", 2, 60, 60), steps=page("steps", 3, 60, 60))),
            ("4 points, 5 steps", dict(words, points=page("points", 4, 60, 60), steps=page("steps", 5, 60, 60))),
            ("longer lines", dict(words, points=page("points", 3, 80, 80), steps=page("steps", 4, 80, 80)))]


def mute_shape(slide, ground, size):
    """The share of a cover its shapes take when none of them is strong and nothing stands on any, else 0. On the covers of the thirteen
    forms a shape is a strong field or carries words, numbers or icons."""
    import deckkit as dk

    def at(x):
        return [v / 914400.0 for v in (x.left, x.top, x.left + x.width, x.top + x.height)]
    fields = [(at(x), x) for x in slide.shapes if getattr(getattr(x, "fill", None), "type", None) == 1]
    said = [(at(x), x) for x in slide.shapes if not hasattr(x, "fill") or x.has_text_frame and x.text_frame.text.strip()]
    total = 0
    for b, x in fields:
        area = (b[2] - b[0]) * (b[3] - b[1]) / (size[0] * size[1])
        if area > .015 and dk.contrast_ratio(x.fill.fore_color.rgb, ground) >= 3:
            return 0
        if any(y is not x and c[0] > b[0] - .1 and c[1] > b[1] - .1 and c[2] < b[2] + .1 and c[3] < b[3] + .1 for c, y in said):
            return 0
        total += area
    return total


def ornament(one, two, size):
    """Does a small shape (not a band along an edge) stand on both pages at the same place, in the same colours, with nothing on it?
    None of the thirteen forms has one: what stays small lights the section, lists the sections or carries words."""
    def small(slide):
        said = [y for y in slide.shapes if not hasattr(y, "fill") or y.has_text_frame and y.text_frame.text.strip()]
        out = {}
        for x in slide.shapes:
            box = tuple(round(v / 914400.0, 1) for v in (x.left, x.top, x.width, x.height))
            if (getattr(getattr(x, "fill", None), "type", None) == 1 and min(x.width, x.height) > .12 * 914400 and x not in said
                    and not any(x.left <= y.left + y.width / 2 <= x.left + x.width and x.top <= y.top + y.height / 2 <= x.top + x.height for y in said)):
                out[box] = str(x.fill.fore_color.rgb)
        return out
    a, b = small(one), small(two)
    both = [k for k in a if k in b]
    if not both or sum(k[2] * k[3] for k in both) < .003 * size[0] * size[1]:
        return False
    across = [max(k[i] + k[i + 2] for k in both) - min(k[i] for k in both) for i in (0, 1)]
    return across[0] < .3 * size[0] and across[1] < .3 * size[1] and all(a[k] == b[k] for k in both)


def staying(one, two, size):
    """The share of the page taken by shapes without words that stand at the same place on both pages: the part of a form that stays.
    A field that hangs from the top of the page grows with the title it holds, so its height may differ."""
    def bare(slide):
        out = {}
        for x in slide.shapes:
            if not (x.has_text_frame and x.text_frame.text.strip()):
                a, b, w, h = (round(v / 914400.0, 1) for v in (x.left, x.top, x.width, x.height))
                out[(a, b, w) if b <= 0 else (a, b, w, h)] = w * h
        return out
    a, b = bare(one), bare(two)
    return sum(min(a[k], b[k]) for k in a if k in b) / (size[0] * size[1])


def standing_on(slide):
    """The ready relations drawn on a page, large or small."""
    form = structured_pages.FORMS["cards"][0]
    return {kind for kind in form.RELATIONS for x in slide.shapes if form.PART.format(kind) in x.name}


def form_faults(pptx, d, words, size, folder):
    """What says a form the agent wrote cannot carry a deck yet. The thirteen ready ones were tried with other counts and other words
    before anyone could pick them; so is this one, and it is held to what they all hold."""
    import composition_probe as cp
    import deckkit as dk
    from pptx import Presentation
    names, slides = pages_of(words), list(Presentation(str(pptx)).slides)
    if len(slides) != len(names):
        return ["it built {} slides for {} pages ({}): each function adds one".format(len(slides), len(names), ", ".join(names))]
    prs = Presentation(str(pptx))
    out = word_losses(slides, words) + ["{}: {}".format(names[f["slide"] - 1], f["text"][:200]) for f in structured_pages.findings(prs)]
    out = list(dict.fromkeys(out))
    mine, near = [cp.signature(str(pptx), i) for i in range(len(names))], []
    with tempfile.TemporaryDirectory() as tmp:
        for form, (pages, _cover, _skeleton) in structured_pages.FORMS.items():
            ref = dk.blank_deck(*size)
            build_plain(ref, d, words, page=pages(ref, d, words))
            ref.save(tmp + "/ref.pptx")
            near.append(([cp.divergence(m, cp.signature(tmp + "/ref.pptx", i)) for i, m in enumerate(mine)], form))
    same, form = min((sum(far) / len(far), form) for far, form in near)
    inside = [min((far[names.index(p)], form) for far, form in near) for p in ("points", "steps")]
    cover, whose = min((far[0], form) for far, form in near)
    if cover < .02 <= same:
        out.append("its cover is the cover of `{}`. The first page the user sees shows the shape that says how the parts relate, large: "
                   "write cover()".format(whose))
    if ornament(slides[1], slides[2], size):
        out.append("a small shape stands at the same place on points and steps and says nothing there. Let it light the part the page is about: "
                   'give each page its "nav" in words.json (one of k.sections in the deck) and colour that part, '
                   "self.lit(self.section(page)), in self.deep. Or let it hold the title, or leave it out")
    if (pale := mute_shape(slides[0], dk.GROUND, size)) > .05:
        out.append("its cover shows a pale shape with nothing on it, {:.0%} of the page: an empty outline. Set on each part what it stands for "
                   '(self.mark(s, x, y, d, words["steps"], i, colour) puts its icon or number there; or its head), or draw the shape in '
                   "self.deep".format(pale))
    if same < cp.SAME_COMPOSITION:
        out.append('its pages are laid out like the ready form "{0}". Name that one ("form": "{0}"), or let the shape that says how these '
                   "parts relate decide where things stand".format(form))
    elif (max(inside)[0] < cp.SAME_COMPOSITION and staying(slides[1], slides[2], size) < .004 and not any("this page has room" in n for n in out)
          and not standing_on(slides[1]) & standing_on(slides[2])):
        out.append("only the cover says how the parts relate: points is laid out like `{}`, steps like `{}`, and nothing but the title stays "
                   "from page to page. Let page() draw the shape small, beside the title, with the part this page is about lit "
                   '(self.crest(title, "ring", at, gap) does it, where the page has its "nav"), and steps() set the steps on it, large'.format(inside[0][1], inside[1][1]))
    for what, other in other_words(words):
        prs = dk.blank_deck(*size)
        try:
            k = structured_pages.use(d, prs, other, folder)
            k.points(other["points"])
            k.steps(other["steps"])
        except Exception as exc:                                # its own code: whatever it raises is what to mend
            at = [f for f in traceback.extract_tb(exc.__traceback__) if Path(f.filename).name == d["form"]][-1:]
            out.append("a later page with {} does not build: {}: {}{}".format(what, type(exc).__name__, exc, "".join(
                " ({} line {}: {})".format(d["form"], f.lineno, f.line) for f in at)))
            continue
        said = ["{}: {}".format(("points", "steps")[f["slide"] - 1], f["text"][:160]) for f in structured_pages.findings(prs)] or k.tight
        if said:
            out.append("a later page with {} does not hold: {}".format(what, "; ".join(said[:2])))
    return out


# ── build one option (its own process) ────────────────────────────────────────────────────────────────────────
def build_one(folder, index, out, size):
    import deckkit as dk
    d = json.loads((folder / "directions.json").read_text(encoding="utf-8"))[index]
    words = json.loads((folder / "words.json").read_text(encoding="utf-8"))
    prs, what, notes = dk.blank_deck(*size), kind(d), []
    if what == "structured":
        notes += build_structured(prs, d, words, out, folder)
    else:
        own = {"drawn": build_drawn, "language": build_language, "plain": build_plain}[what](prs, d, words, folder)
    issues = dk.lint_layout(prs, verbose=False)
    pptx = out / "option.pptx"
    prs.save(str(pptx))
    bad = [i for i in issues or [] if "CRITICAL" in str(i).upper()]
    if d.get("draw"):
        notes += ["layout: " + " ".join(str(i).split())[:220] for i in bad]
        if what == "language":
            pages = [(n, s, own[n]) for n, s in zip(pages_of(words), prs.slides) if n in own and n != "chart"]
            notes += (drawing_faults(pages, size, words, "leave that page to the look (take its function out)") if pages else
                      ["{} draws none of cover, points and steps".format(d["draw"])]) + word_losses(list(prs.slides), words)
    if what == "drawn":
        ref = dk.blank_deck(*size)
        build_plain(ref, {k: v for k, v in d.items() if k != "dna"}, words)
        ref.save(str(out / "plain.pptx"))
        notes += drawn_faults(pptx, out / "plain.pptx", words)
    if what == "structured" and structured_pages.own(d):
        notes += form_faults(pptx, d, words, size, folder)
    (out / "notes.json").write_text(json.dumps(notes, ensure_ascii=False), encoding="utf-8")


def _shoot(pptx, out, letter):
    """Render one option to <letter>-<n>.jpg; returns the file names."""
    import pymupdf as fitz
    import render_deck as rd
    from PIL import Image
    with tempfile.TemporaryDirectory() as tmp:
        pdf, r, _cmd = rd._render_pdf(rd.find_soffice(), str(pptx), tmp)
        if r.returncode != 0 or not Path(pdf).exists():
            raise RuntimeError("LibreOffice could not render it: " + (r.stderr or r.stdout or "").strip()[:200])
        fitz.TOOLS.mupdf_display_errors(False)                  # LibreOffice's tagged PDF makes it chatter
        names, doc = [], fitz.open(pdf)
        for i, page in enumerate(doc):
            z = 1400.0 / max(page.rect.width, page.rect.height)
            px = page.get_pixmap(matrix=fitz.Matrix(z, z), alpha=False)
            names.append("{}-{}.jpg".format(letter, i + 1))
            Image.frombytes("RGB", (px.width, px.height), px.samples).save(out / names[-1], quality=88)
        return names


def build_all(folder, size):
    """Build and render every option. Returns ([(kind, [jpg names], [faults])], {index: what its pages look like}), one per direction."""
    ds = json.loads((folder / "directions.json").read_text(encoding="utf-8"))
    shots = folder / "pages"
    shots.mkdir(exist_ok=True)
    looks = {}

    def one(i):
        d, letter = ds[i], chr(ord("A") + i)
        with tempfile.TemporaryDirectory() as tmp:
            r = subprocess.run([sys.executable, str(Path(__file__).resolve()), str(folder), "--build", str(i),
                                "--out", tmp, "--size", "{}x{}".format(*size)], capture_output=True, text=True, encoding="utf-8", errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
            pptx = Path(tmp) / "option.pptx"
            if r.returncode != 0 or not pptx.exists():
                said = [ln.strip() for ln in (r.stderr or r.stdout).splitlines() if ln.strip()]
                where = [ln for ln in said if ln.startswith("File ") and str(d.get("draw") or structured_pages.own(d) and d["form"] or "\0") in ln][-1:]
                return kind(d), [], ["it did not build: {}{}".format(
                    said[-1] if said else "no message", " — " + where[0].replace(str(folder.resolve()) + "/", "") if where else "")]
            try:
                names = _shoot(pptx, shots, letter)
            except (RuntimeError, SystemExit) as exc:
                return kind(d), [], [str(exc)]
            notes = json.loads((Path(tmp) / "notes.json").read_text(encoding="utf-8"))
            looks[i] = check_direction_applied.look(pptx, d)
            (shots / (letter + ".pptx")).write_bytes(pptx.read_bytes())
            return kind(d), names, notes

    with ThreadPoolExecutor(4) as pool:
        return list(pool.map(one, range(len(ds)))), looks


# ── start a drawn option ──────────────────────────────────────────────────────────────────────────────────────
SCAFFOLD = '''"""{name} — an option drawn for this topic.

1. WHAT IS THE ONE THING this topic is about, that a stranger would recognise? (a gate, a vine, an engine, a street, a
   ledger). Look up its real shape and proportions. Draw it ONCE, in thing() below, in its own units (metres, millimetres).
2. Each page then lets the thing do that page's work. Decide the four sentences before drawing:
     cover   the thing at its most striking moment, large, running off or filling the page
     points  the thing with each point set ON the part it is about
     steps   the thing in its successive states (the same drawing, a changed argument), not boxes with arrows. Each picture
             shows what THAT step does to it, so a reader could put the words back under the right one
     chart   the real numbers, drawn with the thing's own material or beside it at the moment they peak
3. Draw its details, not its box: the parts, joints, edges and materials that make it this thing and no other. A stranger
   should name it with the words covered.
4. Words go where the drawing leaves room. No cards, no rounded boxes, no row of equal columns.
Read references/examples/option_drawn_example.py first: these four pages, finished, for another topic. Take its method, not
its look.
"""
import deckkit as dk
import line_words                  # line_words.fit(words, width, size, face, bold=True) -> the lines of a heading
import native_art as na            # na.poly(s, [(x, y), ...], fill="RRGGBB") and na.polyline(s, pts, "RRGGBB", w=1), in inches
import scene as sc                 # a World is drawn once in the thing's own units; shoot() is a camera, and cuts at its edge

PAPER, INK, MUTE = "F5F4EF", "1E2A30", "5E6B70"        # a neutral ground, one ink, then 3-4 soft hues, each with a meaning


def setup(prs):
    """Palette, faces and ground — before the first slide. (The Chinese, Japanese or Korean face is already set.)"""
    dk.set_palette(deep=INK, mute=MUTE, font="Arial", display="Arial")
    dk.set_ground(PAPER)


def thing(state=0.0):
    """The topic's own object in `state` 0..1 (open/closed, empty/full, before/after), as a scene.World."""
    w = sc.World()
    # w.poly("hull", [(x, y), ...], fill="RRGGBB", line="RRGGBB", line_w=1.0) · w.rect("deck", x, y, wide, high, fill=...) ·
    # w.disc("sun", left, top, across, fill=...) · w.line("rope", [(x, y), ...], "RRGGBB", width_pt=1.5). y runs down, keys are unique,
    # a rounded or turned part is a poly, bleed=True for what runs off the page (ground, water, sky). Then, as large as a window allows:
    #   T = thing(0.5).shoot(s, window=(x, y, wide, high), **sc.fit(thing(0.5), (wide, high)))
    #   steps: one camera for all states -> cam = sc.fit([thing(0), thing(.5), thing(1)], (wide, high))
    #   points: sc.callout(s, T, (part x, part y), x, y, head, line, size=22) sets the words and a line from them to the part
    raise NotImplementedError("draw the thing this topic is about")


def say(s, x, y, w, words, size, color=INK, bold=False):
    """Words at a measured height; a heading breaks between its words. Returns the y under them."""
    lines = line_words.fit(words, w - .1, size, dk.FONT, dk.EAFONT, bold)
    h = sum(dk.measure_text([(ln, bold)], w, size) for ln in lines) + .05
    dk.text(s, x, y, w, h, [[(ln, size, color, bold, False)] for ln in lines], space_after=0)
    return y + h


def cover(s, w):                   # w["title"], w["subtitle"]
    raise NotImplementedError("cover: the thing at its most striking")


def points(s, w):                  # w["title"], w["items"] = [[head, line], ...]
    raise NotImplementedError("points: each point on the part it is about")


def steps(s, w):                   # w["title"], w["items"]
    raise NotImplementedError("steps: the thing in its successive states")


def chart(s, w):                   # w["title"], w["categories"], w["series"], w["takeaway"], w["source"]
    raise NotImplementedError("chart: the real numbers in the thing's own material")
'''


SCAFFOLD_ON = '''"""{name} — pages drawn for this topic on a ready-made look ({look}). A page with a function here is yours; the look
composes the others. Take a page out by deleting its function; add `def cover(s, w, k)` to draw the cover too
(k.cover(s, title=w["title"], subtitle=w["subtitle"]) sets the look's own one and returns {{"rects": {{field: (x, y, w, h)}}}}).

WHAT IS THE ONE THING the steps happen to, that a stranger would recognise? Look up its real shape. Draw it in thing(), in its
own units and in the look's colours, with the parts, joints and edges that make it this thing and no other. thing(0) is the thing
in step 1, thing(1) in step 2, and so on: each picture shows what THAT step does to it, so a reader could put the words back
under the right one.
"""
import scene as sc                 # a World is drawn once in the thing's own units; shoot() is a camera, and cuts at its edge


def thing(step, k):
    """The thing as step 0, 1, 2 ... leaves it."""
    ink, lead = k.color("ink"), k.color("accents", 0)           # the look's own colours; k.blocks(3) gives soft fills
    w = sc.World()
    # w.poly("hull", [(x, y), ...], fill=lead, line=ink) · w.rect("deck", x, y, wide, high, fill=lead) ·
    # w.disc("sun", left, top, across, fill=lead) · w.line("rope", [(x, y), ...], ink, width_pt=1.5). y runs down, keys are unique,
    # a rounded or turned part is a poly
    raise NotImplementedError("draw the thing the steps happen to")


def steps(s, w, k):
    x, y, wide, high = k.frame(s, title=w["title"])
    n, gap, words = len(w["items"]), .3, 1.45
    each, tall = (wide - gap * (n - 1)) / n, high - words
    states = [thing(i, k) for i in range(n)]
    camera = sc.fit(states, (each, tall))                       # one camera for all, so the states compare
    for i, (head, line) in enumerate(w["items"]):
        left = x + i * (each + gap)
        states[i].shoot(s, window=(left, y, each, tall), **camera)
        k.text(s, left, y + tall + .12, each, .5, head, 20, None, True)
        k.text(s, left, y + tall + .62, each, words - .7, line, 14, k.color("mute"))
'''


SCAFFOLD_FORM = '''"""{name}: a form of its own for the structured option of this deck, started from the ready form `{like}`.

THE IDEA, before any code. Write the three answers here, in place of the questions:
1. HOW DO THE PARTS OF THIS DECK RELATE? One sentence. They go round (a year, a routine), narrow down (a selection), face each other
   (for and against, before and after), run side by side (who does what, handed over), lie in layers (a stack, a hierarchy), follow a
   day or a road (a journey), fill a calendar, spread over a map. If the user described their pages, that description is the answer.
2. WHICH ONE SHAPE SAYS THAT with the words covered? A ring, a funnel, two facing fields, lanes, layers, a line with stations.
   On the cover it stands large and says something: each part carries its icon, its number or its name, or the shape is in the strong
   colour. Pale and empty it is only an outline. On EVERY page it stays small, in one place (beside the title, along an edge), drawn by page()
   itself, and does a job: it holds the title, lists the sections, or lights the part this page is about; unlit in a corner it is
   an ornament. On the steps page the steps stand ON it, large: round the ring, down the funnel, across the lanes. A shape that only
   the cover has is a decoration of the cover. Points that do not relate that way (three reasons, two limits) stand side by side as
   usual: on the shape they would claim an order they do not have. Steps that are only a list of things to do are the same case.
3. WHERE DOES THE EYE GO on the points page and on the steps page: first, second, third?

WHAT MAKES IT LOOK FINISHED (all thirteen ready forms keep to this):
- few edges: everything on a page starts at one of two to five left edges, gaps between equals are equal (0.16 * u or more: less reads as
  a slip), margins are the same all round, and nothing but the shape itself goes nearer the foot than 0.5 * u
- one strong field (`self.deep`, the user's colour, or `self.solid`, or `self.lead["fill"]`) and the rest quiet; a point keeps its colour, `self.kinds[i]`,
  from page to page; steps share the lead colour, `self.tone(i, n)`
- the room is used: the items fill what page() returns, up to its foot; few items stand larger, not in a corner; a tall block with two
  lines at its top is not filled: make it as high as its words (self.pair_h(w, item, z)), or put them in its middle, larger
- the title is the largest thing on a page of words, at the same place on every page
- nothing decorates: a line parts two things, a shape says a relation, a colour names a kind. If it does none of these, take it out

WHAT THE USER SEES of it before choosing: the cover, points, steps (and the chart) with the words of words.json. The shape must be in
these, not kept for a page you add later. Every count is tried, 2 to 4 points and 3 to 5 steps, with longer words, because the deck
will bring them: a form of two halves takes four points as two rows, or hands them to `super().points(page)`. A page may carry
words of this form's own beside `items` (a "takeaway", "lanes"): read them with page.get(...), and draw the page without them too.

SIX SHAPES ARE READY, for any count, page size and language; use them, or draw one that says it better:
  self.relation(page, "ring")                        a whole page of this form with the items on the shape, sized and filled: the body of
                                                     steps() is `return self.relation(page, "ring")`. Also "funnel", "layers", "road", "lanes", "sides"
  spots = self.figure(s, "ring", x, y, w, h, n, page)    the shape alone, n parts, each with the item's icon or number: for the cover, large
  self.crest(title, "ring", at, gap)                 the whole of page(): `return self.crest(title, "ring", at, gap)` sets the title, and the same
                                                     shape small at the end of its line with the part this page is about lit. It has one part
                                                     for each section, so the parts of the shape are the sections: give each page its "nav"
                                                     in words.json, and set k.sections in the deck. Another place for it: self.figure(..., lit=self.lit(at))
What is left to you is what makes this deck its own: the cover, where the title and the shape stand on every page, the points.

THE KIT. Lengths are inches: write them as shares of W and H or as n * u (u is 1 inch on a page 7.5 inches high), so any page size works.
Type sizes are points on that same page; the kit scales them with u (and a page that is too full scales u down).
  s, m, W, H, u = self.new(title)                    a new slide; m is the side margin
  y2 = self.put(s, x, y, w, words, size, color=None, bold=False, face=None, align=None)      words at a measured height; returns the y under them
  self.mid(s, x, y, w, h, words, size, color=None, bold=True, align=None)            one text, centred in its height
  self.pair(s, x, y, w, h, (head, line), z, ink, soft=None, align=None, at=.5, row=())      a head and its line as one block; at: 0 top, 1 foot;
                                                     row=page["items"] makes the heads of a row start at one height
  z = self.size(w, h, page["items"], big=26)         the (head, line) sizes at which EVERY item fits w x h: always ask, never guess
  size = self.heading(w, words, (32, 28, 24), rows=2, h=99)      the size of a title; self.fit(w, h, lines, big, bold) of other lines
  self.tall_as(w, words, size, bold)                 how high words will stand
  self.block(s, x, y, w, h, colour)  self.fill(...)  a rounded, a square field;  self.shape(s, [(x, y), ...], colour)  any straight-edged one
  self.disc(s, cx, cy, r, colour, "why it lies under or over other things")   self.arc(s, cx, cy, r, thick, from_degrees, to_degrees, colour)
                                                     a block, field, shape or mark that lies across another one on purpose takes why="..." too;
  spots = self.ring(s, cx, cy, r, thick, [colour, ...])      a ring with one part per colour, clockwise from the top; returns the middle of
                                                     each part, where its number or icon stands. Large for the steps, small in page()
  self.to_the_foot(s)                                right after self.new, on every page where a band or a column runs to the foot
  self.hair(s, x, y, w)  self.hair(s, x, y, 0, h=h)  a dividing line across, down;   self.link(s, x, y, pitch, d, n, colour, down=False)
  self.mark(s, x, y, d, page, i, self.kinds[i]["disc"])      the item's icon on a disc, or its number;   self.number(s, x, y, d, i, colour)
  self.graph(s, x, y, w, h, page, source)            the chart
  colours   self.deep with "FFFFFF" on it: the user's own colour, or its dark tone where white words could not stand on that
            self.band the same for a bar, a panel or a whole page: on a dark page a bright colour gives way to a quiet tone there
            self.kinds[i]["fill"] with self.on on it · self.lead["fill"], ["field"], ["wash"] with self.on · self.solid with "FFFFFF" and
            self.glow · self.strong for coloured words on the page · self.sch["panel"], ["line"], ["muted"] · self.dk.MUTE, self.dk.DEEP
  align     self.dk.PP_ALIGN.CENTER, always for words in a disc or on a part of the shape;      bold headings take face=self.head
  self.wide is False on an upright page: compose it again there (or `return super().points(page)`), never squeeze columns
Read `class {pages}` in scripts/structured_pages.py first: these same calls, finished, in about eighty lines.
Do not set words in a size smaller than size() gives, or catch its faults: a page that is too full is printed, and wants fewer words.
"""
import structured_pages as sp


class Form(sp.FORMS["{like}"][0]):              # what you do not write below stays as in `{like}`, as far as it can stand in your page()
    fits = "which decks this form is for, in one line"

    def page(self, title, at=0, gap=0.3):
        """The frame every page stands in: the shape that stays, then the title. Returns (slide, x, y, w, h): the room left.
        `at` is the page's section by name: self.lit(at) is its place in self.sections. Every page calls this first."""
        raise NotImplementedError("page: the shape that stays, and the title")      # or: return self.crest(title, "ring", at, gap)

    def cover(self, words):                     # words["title"], words["subtitle"], words["points"]["items"]
        raise NotImplementedError("cover: the shape at full size")

    def points(self, page):                     # 2 to 4 of page["items"] = [[head, line], ...], of equal weight
        s, x, y, w, h = self.page(page["title"], self.section(page, 4))
        raise NotImplementedError("points: things side by side, as this form holds them, each with its icon (self.mark)")

    def steps(self, page):                      # 3 to 5 of page["items"], in order
        s, x, y, w, h = self.page(page["title"], self.section(page, 5))
        raise NotImplementedError("steps: things in order, ON this form's shape")      # or: return self.relation(page, "ring") and no more.
                                                # In the deck k.steps then says that they relate that way; a list of things to do is k.points

    # chart(page, source), compare(page) and the pages you add later stand in the frame page() draws; write chart() only if it needs more
'''


def start(folder, name, look=None, like=None):
    folder.mkdir(parents=True, exist_ok=True)
    stem = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_") or "drawn"
    path = folder / (stem + ".py")
    if path.exists():
        print("[options] {} already exists — not overwritten".format(path))
        return 2
    listed = folder / "directions.json"
    try:
        ds = json.loads(listed.read_text(encoding="utf-8")) if listed.exists() else []
        assert isinstance(ds, list)
    except (OSError, ValueError, AssertionError):
        print("[options] {} is not a list of directions; mend it first".format(listed))
        return 2
    if look:
        filled, wrong = complete([{"vl": look, "name": name, "draw": path.name, "rationale": ""}])
        if wrong:
            print("[options] " + wrong[0])
            return 2
        path.write_text(SCAFFOLD_ON.format(name=name, look=look), encoding="utf-8")
        ds += filled
    elif like:
        if like not in structured_pages.FORMS:
            print("[options] no form is called {!r}. There are: {}".format(like, ", ".join(structured_pages.FORMS)))
            return 2
        pages, cover, skeleton = structured_pages.FORMS[like]
        path.write_text(SCAFFOLD_FORM.format(name=name, like=like, pages="Structured" if like == "cards" else pages.__name__), encoding="utf-8")
        ds.append({"name": name, "form": path.name, "rationale": "", "accent": "#2E7C93", "cover": cover, "skeleton": skeleton})
    else:
        path.write_text(SCAFFOLD.format(name=name), encoding="utf-8")
        ds.append({"name": name, "draw": path.name, "rationale": "", "bg": "#F5F4EF", "ink": "#1E2A30", "accent": "#2E7C93",
                   "font_display": "Arial", "font_body": "Arial", "cover": "low-left", "skeleton": "full-bleed"})
    listed.write_text(json.dumps(ds, ensure_ascii=False, indent=1), encoding="utf-8")
    said = ("[options] wrote {file} and listed it in {listed}\n  1. {do}\n  2. in {listed} say in `rationale` what it is, in "
            "the user's language{colours}; add the other options ({{\"vl\": \"<name>\"}} or {{\"dna\": \"<name>\"}} is enough for a "
            "ready-made one)\n  3. write {words}, if it is not there yet (its shape: --help)\nNEXT: python3 {me} {folder} --images "
            "<photos|illustrations|none>")
    print(said.format(do="answer its three questions, then write its page, cover, points and steps" if like else "draw its pages",
                      file=path, listed=listed.name, words=folder / "words.json", me=Path(__file__).resolve(), folder=folder,
                      colours="" if look else ', set the user\'s `accent`, the page\'s `bg`, and `cover` (centred | low-left | split-vertical | full-bleed-type) and '
                              "`skeleton` (statement | split | island | band | rail | dashboard | full-bleed | gallery) to where YOUR pages put their ink"
                      if like else ", and make the colours the drawing's own"))
    return 0


def forms():
    """What --forms prints."""
    print('The ready forms of a structured option: "form" in directions.json. Same colours, type and icons; each puts things in other places.\n')
    for name, (pages, _cover, _skeleton) in structured_pages.FORMS.items():
        print("  {:<10} {}".format(name, pages.fits))
    print("""
CHOOSE IN THIS ORDER
1. Did the user say how their pages are built (a column at the right, a strip at the foot, two halves)? That is the form: write it (below).
2. Say in one sentence how the parts of the WHOLE deck relate, in the user's own words for it, and find that relation here:
     they are equal, or simply different sections   any line above: go by how the deck is used (read alone or presented, five pages or
                                                    fifty, who has to decide)
     each rests on the one before, and it ends      stairs
     they hang on one idea                          hub
     a few of them carry one goal                   house
     four sides of one thing                        quad
     they come round again (a day, a routine)       write a form on the shape "ring"
     they narrow down, stage by stage               write a form on the shape "funnel"
     two sides face each other                      write a form on the shape "sides"
     several do their part at once and hand over    write a form on the shape "lanes"
     layers, one inside or on top of another        write a form on the shape "layers"
     a road, a journey                              write a form on the shape "road"
     a place, a calendar, anything else             write a form and draw its shape
   Where it says write one, the nearest ready form would leave out the very thing the deck is about (stairs never come back to their foot).
   The six named shapes are drawn and sized for you (self.figure, self.relation): the form says where they stand.
   A relation that only ONE page has needs no form: k.relation(page, "ring") draws that page in any form.
3. Otherwise take a ready one: a form is not written only to be different.
Put the sentence in `rationale`. `sidebar` and `tabs` also need "nav" in words.json. After the user picks it, the same form builds every
page of the deck: structured_pages.py, top.

A FORM OF YOUR OWN keeps the colours, the icons and the sizing of these; you say where things stand:
  python3 {} _directions --new "<Name>" --like <the nearest form above>""".format(Path(__file__).resolve()))


def main(argv=None):
    ap = argparse.ArgumentParser(description="the direction options as real slides, on one page", epilog=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", nargs="?", help="the deck's _directions folder (directions.json + words.json)")
    ap.add_argument("--forms", action="store_true", help="list the forms of a structured option, each with the deck it is for")
    ap.add_argument("--new", metavar="NAME", help="start a direction drawn for this topic")
    ap.add_argument("--on", metavar="LOOK", help="with --new: draw its pages on this ready-made visual language (e.g. broadsheet)")
    ap.add_argument("--like", metavar="FORM", help="with --new: a form of your own for the structured option, started from this ready one")
    ap.add_argument("--images", choices=("photos", "illustrations", "none"), help="the pictures the deck will carry")
    ap.add_argument("--size", default="13.333x7.5", help="the deck's canvas in inches, WxH (default 13.333x7.5)")
    ap.add_argument("--build", type=int, help=argparse.SUPPRESS)
    ap.add_argument("--out", help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    if a.forms:
        forms()
        return 0
    if not a.folder:
        ap.error("name the deck's _directions folder")
    folder = Path(a.folder)
    m = re.fullmatch(r"([\d.]+)x([\d.]+)", a.size)
    if not m:
        ap.error("--size is WxH in inches, e.g. 13.333x7.5")
    size = (float(m.group(1)), float(m.group(2)))
    if a.new:
        if a.on and a.like:
            ap.error("--on starts pages on a visual language, --like a form of the structured option: name one")
        return start(folder, a.new, a.on, a.like)
    if a.on or a.like:
        ap.error("--on and --like go with --new")
    if a.build is not None:
        build_one(folder, a.build, Path(a.out), size)
        return 0

    import archetypes_html as ah
    import directions_diversity as dd
    import render_deck as rd
    try:
        ds = json.loads((folder / "directions.json").read_text(encoding="utf-8"))
        words = json.loads((folder / "words.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print("[options] cannot read the inputs: {}".format(exc))
        return 1
    ds, wrong = complete(ds)
    bad = word_faults(words)
    for name, faults in (("directions.json", wrong), ("words.json", bad)):
        if faults:
            print("[options] {}:\n  - {}".format(name, "\n  - ".join(faults)))
    if wrong or bad:
        return 2
    (folder / "directions.json").write_text(json.dumps(ds, ensure_ascii=False, indent=1), encoding="utf-8")
    if not rd.find_soffice():
        print("[options] LibreOffice is not installed, so no real pages can be rendered here. Install it, or show "
              "sketches only: python3 {} {} {} — and say why in direction_gate.waived".format(
                  HERE / "archetypes_html.py", folder / "directions.json", folder / "directions.html"))
        return 1

    faults = 0
    built, looks = build_all(folder, size)
    for i, (d, (what, names, notes)) in enumerate(zip(ds, built)):
        d["pages"] = {"made": what, "files": ["pages/" + n for n in names], "faults": notes}
        if i in looks:
            d["pages"]["look"] = looks[i]                       # what the finished deck is held to (check_direction_applied.py)
        if d.get("draw"):
            d["pages"]["drawn"] = True                          # for this topic, on a look of its own or on a ready-made one
        if what == "language" and d["vl"] not in dd.NATIVE_LANGS and not words.get("images"):
            d["pages"]["stand_in"] = True                       # the page says the pictures are not the user's
        print("  {} {} — {}: {}".format(chr(ord("A") + i), d.get("name", "?"), what,
                                        "{} real pages".format(len(names)) if names else "NOT BUILT"))
        for n in notes:
            faults += 1
            print("      ✗ " + n)
        if what == "structured" and not d.get("form"):
            print('      [form] none named, so these are the cards. --forms lists thirteen, and how to write another; if one suits this deck better, set "form"')
    (folder / "directions.json").write_text(json.dumps(ds, ensure_ascii=False, indent=1), encoding="utf-8")
    r = dd.check(ds)
    for text in dd.set_faults(r, ds, a.images):
        faults += 1
        print("  ✗ " + text)
    if len(ds) == 1:
        print("  [one option] right only when the user has NAMED the look: record \"direction_gate\": \"n/a - user supplied the look\" in the design plan. "
              "If they have not, add the other options (three in all) and run this again before you show the page")
    elif a.images is None:
        print("  [pictures] NOT CHECKED — pass --images photos|illustrations|none")
    if dd.none_fits_fault(ds):
        print("  [template] " + dd.none_fits_fault(ds))
    page = folder / "directions.html"
    ah.build_directions_html(ds, str(page), words["title"])
    print("[options] {}".format(page.resolve()))
    if faults:
        print("NEXT: fix the {} ✗ above and run this again before you show the page".format(faults))
        return 2
    drawn = ("  - would a stranger name the thing with the words covered? If it could be any box, draw its parts\n"
             "  - does each step's picture show what that step does?\n") if any(d.get("draw") for d in ds) else ""
    print("NEXT: LOOK at every page in {} at full size. The checks above cannot see a drawing. Mend what you find, and run this "
          "again:\n{}  - does a line cross a part or a word it is not about? is "
          "anything cut in half, adrift, or lost in an empty page?\n  - is every word and figure the user's, and does the chart's "
          "takeaway agree with its numbers?\nThen give the user this link: {}\nThe pick is built at the size drawn here: "
          "dk.blank_deck({:g}, {:g})".format((folder / "pages").resolve(), drawn, page.resolve().as_uri(), *size))
    return 0


try:                                            # console safety: a legacy code page degrades a tick, never the report
    from _console import safe_stdio
    safe_stdio()
except Exception:
    pass

if __name__ == "__main__":
    raise SystemExit(main())
