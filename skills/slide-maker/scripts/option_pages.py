#!/usr/bin/env python3
"""The options the user picks from, as REAL slides: the same pages, in the user's own words, once per direction.

    python3 option_pages.py _directions --new "Tide gauge"     # start a direction DRAWN for this topic
    python3 option_pages.py _directions --images none          # build every option, check it, write directions.html

WHY. The options page used to draw every direction with one fixed set of HTML boxes, so a look invented for the
topic could show a cover ornament and a colour, never its own points, process or chart page. The user chose between
colourways, and the invented option always looked weaker than the finished deck it would have become (2026-12-24).
Now each option is built as a .pptx, rendered, and shown as it really is:

  drawn      "draw": "<module>.py" in directions.json — cover / points / steps / chart drawn for THIS topic by the
             agent. One or two per set; this is the option at the level of the ready-made templates.
  language   "vl": "<name>" — a ready-made visual language composes the pages. Nothing to write; to show the look at its
             best, add "draw": "<module>.py" with only the pages you draw on it yourself (steps first), each taking the
             kit as a third argument: def steps(s, w, k): x, y, width, height = k.frame(s, title=w["title"])
  plain      a preset ("dna") or a palette-and-type token — quiet, clean pages, built here. Nothing to write.

The folder holds two files. `directions.json`, the options in the order they are shown (a ready-made one needs only its name):

    [{"name": "Tide gauge", "draw": "tide_gauge.py", "rationale": "...", "bg": "#F6F5F0", "ink": "#1F2E35",
      "accent": "#2E7C93", "font_display": "Arial", "font_body": "Arial", "cover": "low-left", "skeleton": "full-bleed"},
     {"vl": "broadsheet"}, {"dna": "swiss"},
     {"name": "Quiet", "rationale": "...", "bg": "#FFFFFF", ... the same fields, no "draw"}]

and `words.json`, the words every option shares:

    {"title": "...", "subtitle": "...",
     "points": {"title": "...", "items": [["head", "one line"], ...]},                       2-4 of them
     "steps":  {"title": "...", "items": [["head", "one line"], ...]},                       3-5 of them
     "chart":  {"title": "...", "categories": [...], "series": [["name", [1, 2]], ...],
                "takeaway": "...", "source": "..."}}

An image-led language also takes "images": ["photo.jpg", ...] beside words.json (the user's pictures; bundled stand-ins
without it). Take the words from the user's request and material. Never invent a number: with no figures yet, leave `chart` out
(three pages), or set "sample": true and the page says itself that its data is made up.

Each option is built in its own process (a palette set for one never reaches the next). directions.json gets a `pages`
record per option, which the hand-off gates read. Exit 0 ready to show · 2 something to fix (each is printed) ·
1 unreadable input or no renderer.
"""
import argparse
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

PAGES = ("cover", "points", "steps", "chart")
SAMPLE_NOTE = {"han": "示意数据，不是真实数字", None: "Sample data, not real figures"}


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
            lost = [k for k in ("name", "bg", "ink", "accent", "font_display", "font_body", "cover", "skeleton") if not d.get(k)]
            if lost:
                bad.append("{} ({}) has no {}".format(who, d.get("name") or "no name", ", ".join(lost)))
        out.append(d)
    return out, bad


def pages_of(words):
    return [p for p in PAGES if p != "chart" or words.get("chart")]


def _script(words):
    import deckkit as dk
    return "han" if dk.script_of(words["title"] + words["points"]["title"]) == "han" else None


def _source(words):
    c = words["chart"]
    return SAMPLE_NOTE[_script(words)] if c.get("sample") else str(c["source"])


def kind(d):
    return "language" if d.get("vl") else "drawn" if d.get("draw") else "plain"


# ── plain options: a preset, or a palette and a pair of faces ─────────────────────────────────────────────────
def _hex(v, fallback):
    v = str(v or "").strip().lstrip("#")
    return v.upper() if re.fullmatch(r"[0-9a-fA-F]{6}", v) else fallback


def _family(stack):
    return str(stack or "Arial").split(",")[0].strip().strip("'\"") or "Arial"


def _ea(stack, words):
    """The East-Asian face that goes with a Latin one here: serif with serif, sans with sans. None for a Latin deck."""
    import deckkit as dk
    import directions_diversity as dd
    script = dk.script_of(words["title"] + words["points"]["title"])
    if not script or sys.platform.startswith("linux"):
        return dk.EA_LINUX.get(script) if script else None
    return dk.EA_FACES[script]["serif" if dd._face_class(stack) == "serif" else "sans"][
        "win" if sys.platform.startswith("win") else "mac"]


class _Plain:
    """Four quiet pages from tokens alone: big type, hairlines and white space. No boxes round the words."""

    def __init__(self, prs, d, words):
        import deckkit as dk
        self.dk, self.prs, self.d = dk, prs, d
        self.W, self.H = prs.slide_width / 914400.0, prs.slide_height / 914400.0
        self.u = min(self.W, self.H) / 7.5                      # type and gaps scale with the short side
        self.wide = self.W > self.H * 1.1
        self.reg = None
        if d.get("dna"):
            import presets
            import register_surface as rs
            presets.apply(d["dna"])
            self.reg = d["dna"] if rs.has(d["dna"]) else None
        else:
            ink, accent = _hex(d.get("ink"), "1A1A1A"), _hex(d.get("accent"), "B0451F")
            more = [_hex(a, accent) for a in (d.get("accents") or [])] or [accent]
            dk.set_palette(deep=ink, slate=_hex(d.get("grey"), ink), mute=_hex(d.get("mute"), "6B6B6B"), blue=accent,
                           teal=accent, magenta=accent, tint=_hex(d.get("light"), "F4F4F4"), accents=more,
                           font=_family(d.get("font_body")), display=_family(d.get("font_display")),
                           eafont=_ea(d.get("font_body"), words), eadisplay=_ea(d.get("font_display"), words))
            dk.set_ground(_hex(d.get("bg"), "FFFFFF"))
        self.accent = dk.ACCENTS[0]
        self.head = dk.DISPLAY or dk.FONT

    def slide(self, role, index):
        s = self.dk.add_slide(self.prs)
        m = 0.075 * self.W
        band = (m, 0.09 * self.H, self.W - 2 * m, 0.82 * self.H)
        if self.reg:
            import register_surface as rs
            band = rs.ground(s, self.reg, role=role, index=index)
        return (s,) + tuple(band)

    def put(self, s, x, y, w, words, size, color=None, bold=False, face=None, align=None, h=None):
        dk, size, face, head = self.dk, size * self.u, face or self.dk.FONT, face == self.head
        if any(c.isdigit() for c in words):
            face = dk.numeral_face(face, fallback=face)          # figures stand on one line: never old-style
        lines = [words]
        if bold:                                                 # a heading breaks between its words, and evenly
            import line_words
            lines = line_words.fit(words, w - dk.TEXT_INSET_LR, size, face, dk.EADISPLAY if head else None, bold)
        need = sum(dk.measure_text([(ln, bold)], w, size, font=face) for ln in lines) + 0.06
        kw = {} if align is None else {"align": align}
        tb = dk.text(s, x, y, w, h or need, [[(ln, size, dk.DEEP if color is None else color, bold, False, face)]
                                        for ln in lines], space_after=0, **kw)
        if head and dk.EADISPLAY:                                # dk.text knows one Chinese face; a heading has its own
            for r in (r for p in tb.text_frame.paragraphs for r in p.runs if dk._has_cjk(r.text)):
                dk._apply_ea(r, dk.EADISPLAY)
        return y + need

    def rule(self, s, x, y, w, color=None, thick=0.012):
        self.dk.box(s, x, y, w, thick * self.u, fill=self.dk.MUTE if color is None else color)

    def cover(self, words):
        dk, u = self.dk, self.u
        s, x, y, w, h = self.slide("cover", 0)
        shape, mid = self.d.get("cover") or "low-left", dk.PP_ALIGN.CENTER
        size = 60 if shape == "full-bleed-type" else 50
        if shape == "split-vertical" and self.wide:
            dk.box(s, 0, 0, self.W * 0.36, self.H, fill=self.accent)
            x, w = self.W * 0.36 + 0.7 * u, self.W * 0.64 - 1.4 * u
        centred = shape in ("centred", "full-bleed-type")
        tw = w if centred else min(w, 10.2 * u)
        th = dk.measure_text([(words["title"], True)], tw, size * u, font=self.head)
        sh = dk.measure_text([(words["subtitle"], False)], tw, 20 * u, font=dk.FONT)
        top = y + h - th - sh - 0.55 * u if shape == "low-left" else y + (h - th - sh - 0.3 * u) / 2
        if shape == "low-left":
            self.rule(s, x, top - 0.32 * u, 0.9 * u, self.accent, 0.06)
        b = self.put(s, x, top, tw, words["title"], size, bold=True, face=self.head, align=mid if centred else None)
        self.put(s, x, b + 0.2 * u, tw, words["subtitle"], 20, dk.MUTE, align=mid if centred else None)

    def title(self, s, x, y, w, words):
        return self.put(s, x, y, w, words, 32, bold=True, face=self.head) + 0.3 * self.u

    def points(self, page):
        u = self.u
        s, x, y, w, h = self.slide("content", 1)
        top, n = self.title(s, x, y, w, page["title"]), len(page["items"])
        row = min((y + h - top) / n, 1.8 * u if self.wide else 9)
        for i, (head, line) in enumerate(page["items"]):
            yy = top + i * row
            self.rule(s, x, yy, w)
            if self.wide:
                self.put(s, x, yy + 0.3 * u, 0.36 * w, head, 28, self.accent, True, self.head)
                self.put(s, x + 0.4 * w, yy + 0.36 * u, 0.6 * w, line, 21)
            else:
                b = self.put(s, x, yy + 0.24 * u, w, head, 24, self.accent, True, self.head)
                self.put(s, x, b + 0.06 * u, w, line, 18)

    def steps(self, page):
        dk, u = self.dk, self.u
        s, x, y, w, h = self.slide("content", 2)
        top, n = self.title(s, x, y, w, page["title"]), len(page["items"])
        d = 0.24 * u
        if self.wide:
            pitch, yy = w / n, top + 0.3 * (y + h - top)
            self.rule(s, x, yy - 0.006 * u, w - pitch + d, self.accent, 0.02)
            for i, (head, line) in enumerate(page["items"]):
                dk.disc(s, x + i * pitch, yy - d / 2, d, fill=self.accent)
                b = self.put(s, x + i * pitch, yy + 0.4 * u, pitch - 0.35 * u, head, 26, bold=True, face=self.head)
                self.put(s, x + i * pitch, b + 0.12 * u, pitch - 0.35 * u, line, 19, dk.MUTE)
        else:
            pitch = (y + h - top) / n
            dk.box(s, x + d / 2 - 0.01 * u, top + d / 2, 0.02 * u, pitch * (n - 1), fill=self.accent)
            for i, (head, line) in enumerate(page["items"]):
                dk.disc(s, x, top + i * pitch, d, fill=self.accent)
                b = self.put(s, x + 0.6 * u, top + i * pitch - 0.08 * u, w - 0.6 * u, head, 22, bold=True, face=self.head)
                self.put(s, x + 0.6 * u, b + 0.05 * u, w - 0.6 * u, line, 17, dk.MUTE)

    def chart(self, page, source):
        dk, u = self.dk, self.u
        s, x, y, w, h = self.slide("content", 3)
        top, foot = self.title(s, x, y, w, page["title"]), 0.42 * u
        say = str(page.get("takeaway") or "")
        side = 0.26 * w if say and self.wide else 0
        low = 1.2 * u if say and not self.wide else 0
        many = len(page["categories"]) > 8
        dk.native_chart(s, x - 0.08 * u, top, w - side - (0.3 * u if side else 0), y + h - foot - low - top,
                        page["categories"], [(n, v) for n, v in page["series"]], kind="line" if many else "column",
                        legend=len(page["series"]) > 1, smooth=False)
        if side:
            self.rule(s, x + w - side, top + 0.2 * u, side, self.accent, 0.03)
            self.put(s, x + w - side, top + 0.36 * u, side, say, 22, bold=True, face=self.head)
        elif low:
            self.put(s, x, y + h - foot - low + 0.2 * u, w, say, 22, bold=True, face=self.head)
        self.put(s, x, y + h - 0.28 * u, w, source, 12, dk.MUTE)


def build_plain(prs, d, words, folder=None):
    p = _Plain(prs, d, words)
    p.cover(words)
    p.points(words["points"])
    p.steps(words["steps"])
    if words.get("chart"):
        p.chart(words["chart"], _source(words))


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
                                   source=_source(words))}
    mod = load_drawing(folder, d) if d.get("draw") else None
    for name in pages_of(words):
        own = getattr(mod, name, None)
        if own:                                                 # a page drawn on the template
            own(k.new_slide(), page_words(words)[name], k)
        else:
            made[name](k.new_slide())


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
            "chart": dict(words.get("chart") or {}, source=_source(words) if words.get("chart") else "")}


def build_drawn(prs, d, words, folder):
    import deckkit as dk
    mod = load_drawing(folder, d)
    missing = [p for p in pages_of(words) if not callable(getattr(mod, p, None))]
    if missing:
        raise SystemExit("{} has no {}() — draw every page".format(d["draw"], "(), ".join(missing)))
    dk.set_palette(eafont=_ea(d.get("font_body"), words), eadisplay=_ea(d.get("font_display"), words))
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


def drawing_marks(slide):
    """(drawn outlines and pictures, small plain shapes) on one slide — what a drawing is made of."""
    outlines = small = 0
    for s in _flat(slide.shapes):
        if s.shape_type == 13 or "custGeom" in s._element.xml:
            outlines += 1
        elif not getattr(s, "has_chart", False) and not (s.has_text_frame and s.text_frame.text.strip()):
            small += 1
    return outlines, small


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


def drawn_faults(pptx, plain_pptx, words):
    """What says the option was NOT drawn for its topic, read from the file (never from a claim)."""
    import composition_probe as cp
    from pptx import Presentation
    slides, names, out = list(Presentation(str(pptx)).slides), pages_of(words), []
    if len(slides) != len(names):
        return ["it built {} slides for {} pages ({})".format(len(slides), len(names), ", ".join(names))]
    bare = []
    for name, s in zip(names, slides):
        outlines, small = drawing_marks(s)
        if not outlines and small < 12:
            bare.append(name)
    if len(bare) > 1 or "cover" in bare:
        out.append("{} carr{} no drawing — only boxes, lines and words. Draw the topic's own object there".format(
            " and ".join(bare), "ies" if len(bare) == 1 else "y"))
    same = [n for i, n in enumerate(names)
            if cp.divergence(cp.signature(pptx, i), cp.signature(plain_pptx, i)) < cp.SAME_COMPOSITION]
    if len(same) > 1:
        out.append("{} are laid out like the plain option — same places, same sizes. Compose them round the "
                   "drawing".format(" and ".join(same)))
    return out + word_losses(slides, words)


# ── build one option (its own process) ────────────────────────────────────────────────────────────────────────
def build_one(folder, index, out, size):
    import deckkit as dk
    d = json.loads((folder / "directions.json").read_text(encoding="utf-8"))[index]
    words = json.loads((folder / "words.json").read_text(encoding="utf-8"))
    prs, what, notes = dk.blank_deck(*size), kind(d), []
    if what == "drawn":
        build_drawn(prs, d, words, folder)
    else:
        (build_language if what == "language" else build_plain)(prs, d, words, folder)
    issues = dk.lint_layout(prs, verbose=False)
    pptx = out / "option.pptx"
    prs.save(str(pptx))
    bad = [i for i in issues or [] if "CRITICAL" in str(i).upper()]
    if d.get("draw"):
        notes += ["layout: " + " ".join(str(i).split())[:220] for i in bad]
        if what == "language":
            notes += word_losses(list(prs.slides), words)
    if what == "drawn":
        ref = dk.blank_deck(*size)
        build_plain(ref, {k: v for k, v in d.items() if k != "dna"}, words)
        ref.save(str(out / "plain.pptx"))
        notes += drawn_faults(pptx, out / "plain.pptx", words)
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
    """Build and render every option. Returns [(kind, [jpg names], [faults])], one per direction."""
    ds = json.loads((folder / "directions.json").read_text(encoding="utf-8"))
    shots = folder / "pages"
    shots.mkdir(exist_ok=True)

    def one(i):
        d, letter = ds[i], chr(ord("A") + i)
        with tempfile.TemporaryDirectory() as tmp:
            r = subprocess.run([sys.executable, str(Path(__file__).resolve()), str(folder), "--build", str(i),
                                "--out", tmp, "--size", "{}x{}".format(*size)], capture_output=True, text=True)
            pptx = Path(tmp) / "option.pptx"
            if r.returncode != 0 or not pptx.exists():
                said = [ln.strip() for ln in (r.stderr or r.stdout).splitlines() if ln.strip()]
                where = [ln for ln in said if ln.startswith("File ") and str(d.get("draw") or "\0") in ln][-1:]
                return kind(d), [], ["it did not build: {}{}".format(
                    said[-1] if said else "no message", " — " + where[0].replace(str(folder.resolve()) + "/", "") if where else "")]
            try:
                names = _shoot(pptx, shots, letter)
            except (RuntimeError, SystemExit) as exc:
                return kind(d), [], [str(exc)]
            notes = json.loads((Path(tmp) / "notes.json").read_text(encoding="utf-8"))
            (shots / (letter + ".pptx")).write_bytes(pptx.read_bytes())
            return kind(d), names, notes

    with ThreadPoolExecutor(4) as pool:
        return list(pool.map(one, range(len(ds))))


# ── start a drawn option ──────────────────────────────────────────────────────────────────────────────────────
SCAFFOLD = '''"""{name} — an option drawn for this topic.

1. WHAT IS THE ONE THING this topic is about, that a stranger would recognise? (a gate, a vine, an engine, a street, a
   ledger). Look up its real shape and proportions. Draw it ONCE, in thing() below, in its own units (metres, millimetres).
2. Each page then lets the thing do that page's work. Decide the four sentences before drawing:
     cover   the thing at its most striking moment, large, running off or filling the page
     points  the thing with each point set ON the part it is about
     steps   the thing in its successive states (the same drawing, a changed argument), not boxes with arrows
     chart   the real numbers, drawn with the thing's own material or beside it at the moment they peak
3. Words go where the drawing leaves room. No cards, no rounded boxes, no row of equal columns.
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
    # w.poly("hull", [(x, y), ...], fill="RRGGBB", line="RRGGBB") · w.rect · w.disc · w.line — y runs down, keys are unique,
    # bleed=True for what runs off the page (ground, water, sky). Then: thing(0.5).shoot(s, cx=.., cy=.., view_w=..)
    raise NotImplementedError("draw the thing this topic is about")


def cover(s, w):                   # w["title"], w["subtitle"]
    raise NotImplementedError("cover: the thing at its most striking")


def points(s, w):                  # w["title"], w["items"] = [[head, line], ...]
    raise NotImplementedError("points: each point on the part it is about")


def steps(s, w):                   # w["title"], w["items"]
    raise NotImplementedError("steps: the thing in its successive states")


def chart(s, w):                   # w["title"], w["categories"], w["series"], w["takeaway"], w["source"]
    raise NotImplementedError("chart: the real numbers in the thing's own material")
'''


def start(folder, name):
    folder.mkdir(parents=True, exist_ok=True)
    stem = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_") or "drawn"
    path = folder / (stem + ".py")
    if path.exists():
        print("[options] {} already exists — not overwritten".format(path))
        return 2
    path.write_text(SCAFFOLD.format(name=name), encoding="utf-8")
    print("[options] wrote {}\n  1. draw its pages\n  2. in {} give this direction \"draw\": \"{}\" beside its tokens "
          "(name, rationale, bg, ink, accent, font_display, font_body, cover, skeleton)\nNEXT: python3 {} {} "
          "--images <photos|illustrations|none>".format(path, folder / "directions.json", path.name,
                                                        Path(__file__).resolve(), folder))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="the direction options as real slides, on one page")
    ap.add_argument("folder", help="the deck's _directions folder (directions.json + words.json)")
    ap.add_argument("--new", metavar="NAME", help="start a direction drawn for this topic")
    ap.add_argument("--images", choices=("photos", "illustrations", "none"), help="the pictures the deck will carry")
    ap.add_argument("--size", default="13.333x7.5", help="the deck's canvas in inches, WxH (default 13.333x7.5)")
    ap.add_argument("--build", type=int, help=argparse.SUPPRESS)
    ap.add_argument("--out", help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    folder = Path(a.folder)
    m = re.fullmatch(r"([\d.]+)x([\d.]+)", a.size)
    if not m:
        ap.error("--size is WxH in inches, e.g. 13.333x7.5")
    size = (float(m.group(1)), float(m.group(2)))
    if a.new:
        return start(folder, a.new)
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
    for i, (d, (what, names, notes)) in enumerate(zip(ds, build_all(folder, size))):
        d["pages"] = {"made": what, "files": ["pages/" + n for n in names], "faults": notes}
        if what == "language" and d["vl"] not in dd.NATIVE_LANGS and not words.get("images"):
            d["pages"]["stand_in"] = True                       # the page says the pictures are not the user's
        print("  {} {} — {}: {}".format(chr(ord("A") + i), d.get("name", "?"), what,
                                        "{} real pages".format(len(names)) if names else "NOT BUILT"))
        for n in notes:
            faults += 1
            print("      ✗ " + n)
    (folder / "directions.json").write_text(json.dumps(ds, ensure_ascii=False, indent=1), encoding="utf-8")
    r = dd.check(ds)
    for text in dd.set_faults(r, ds, a.images):
        faults += 1
        print("  ✗ " + text)
    if a.images is None:
        print("  [pictures] NOT CHECKED — pass --images photos|illustrations|none")
    page = folder / "directions.html"
    ah.build_directions_html(ds, str(page), words["title"])
    print("[options] {}".format(page.resolve()))
    if faults:
        print("NEXT: fix the {} ✗ above and run this again before you show the page".format(faults))
        return 2
    print("NEXT: LOOK at the pages in {} yourself, then give the user this link: {}".format(
        (folder / "pages").resolve(), page.resolve().as_uri()))
    return 0


try:                                            # console safety: a legacy code page degrades a tick, never the report
    from _console import safe_stdio
    safe_stdio()
except Exception:
    pass

if __name__ == "__main__":
    raise SystemExit(main())
