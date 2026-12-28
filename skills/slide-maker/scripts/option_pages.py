#!/usr/bin/env python3
"""The options the user picks from, as REAL slides: the same pages, in the user's own words, once per direction.

    python3 option_pages.py _directions --new "Tide gauge"     # start a direction DRAWN for this topic
    python3 option_pages.py _directions --new "Front page" --on broadsheet     # ... or draw pages of it on a ready-made look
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
             steps, the chart with its message beside it. `accent` is all it needs. Keep one in every set.
  plain      a preset ("dna"): quiet pages in its register. Nothing to write. Only when the user asks for that register
             (minimal, dark business, terminal ...), as a fourth option.
Three options in all: the drawn one, the language that fits (or the second drawn one), the structured one.

The folder holds two files. `directions.json`, the options in the order they are shown (a ready-made one needs only its name):

    [{"name": "Tide gauge", "draw": "tide_gauge.py", "rationale": "...", "bg": "#F6F5F0", "ink": "#1F2E35",
      "accent": "#2E7C93", "font_display": "Arial", "font_body": "Arial", "cover": "low-left", "skeleton": "full-bleed"},
     {"vl": "broadsheet"},
     {"name": "Structured", "rationale": "...", "accent": "#2E7C93"}]     any of the fields above may be set too

and `words.json`, the words every option shares:

    {"title": "...", "subtitle": "...",
     "points": {"title": "...", "items": [["head", "one line"], ...],                        2-4 of them
                "icons": ["tabler:ship", ...]},                                              one per item (tabler.io/icons)
     "steps":  {"title": "...", "items": [["head", "one line"], ...]},                       3-5 of them; "icons" optional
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
SMALL_DRAWING = .20                      # finished ones cover 31-100 % of a page; the ones that read as clip art, 6-17 %
STRUCTURED = {"bg": "#FFFFFF", "ink": "#1E2A33", "mute": "#5B6770", "font_display": "Arial", "font_body": "Arial",
              "cover": "split-vertical", "skeleton": "rail", "density": "moderate"}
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
            elif kind(d) == "structured":
                d = dict(STRUCTURED, **d)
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


def _script(words):
    import deckkit as dk
    return "han" if dk.script_of(words["title"] + words["points"]["title"]) == "han" else None


def _value_fmt(page):
    """Whole numbers of a thousand and more carry their separator, as they do in the user's own sentences beside them."""
    vals = [v for _n, vs in page["series"] for v in vs]
    return "#,##0" if all(float(v).is_integer() for v in vals) and max(map(abs, vals)) >= 1000 else None


def _source(words):
    c = words["chart"]
    return SAMPLE_NOTE[_script(words)] if c.get("sample") else str(c["source"])


def kind(d):
    return "language" if d.get("vl") else "drawn" if d.get("draw") else "plain" if d.get("dna") else "structured"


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

    even = False                                                 # body text broken by hand too: no lone last word in a narrow card

    def put(self, s, x, y, w, words, size, color=None, bold=False, face=None, align=None, h=None):
        dk, size, face, head = self.dk, size * self.u, face or self.dk.FONT, face == self.head
        if any(c.isdigit() for c in words):
            face = dk.numeral_face(face, fallback=face)          # figures stand on one line: never old-style
        lines = [words]
        if bold or self.even:                                    # a heading breaks between its words, and evenly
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
                        legend=len(page["series"]) > 1, smooth=False, value_fmt=_value_fmt(page),
                        dark=dk.GROUND is not None and dk.contrast_ratio(dk.GROUND, dk.WHITE) > 7)
        if side:
            self.aside(s, x + w - side, top + 0.2 * u, side, say)
        elif low:
            self.aside(s, x, y + h - foot - low + 0.2 * u, w, say)
        self.put(s, x, y + h - 0.28 * u, w, source, 12, dk.MUTE)


    def aside(self, s, x, y, w, say):
        if self.wide:
            self.rule(s, x, y, w, self.accent, 0.03)
            y += 0.16 * self.u
        self.put(s, x, y, w, say, 22, bold=True, face=self.head)


class _Structured(_Plain):
    """The deck most people expect: one soft block per kind of thing, one icon family, a process that reads as one, the
    chart's message beside it. The colours are the default scheme of a deck built from nothing (palette_audit.scheme):
    a neutral ground, the lead for the subject, a pale hue per kind that the thing keeps from page to page."""

    even = True

    def __init__(self, prs, d, words, icons):
        import palette_audit as pa
        super().__init__(prs, d, words)
        n, lead = len(words["points"]["items"]), _hex(d.get("accent"), "2E6F8E")
        hues, used = [], [pa._hue(lead)[0]]
        for c in [_hex(a, lead) for a in d.get("accents") or []] + [pa._oklch(.6, .12, h) for h in (80, 250, 20, 150, 300, 200)]:
            h, chroma = pa._hue(c)
            if chroma >= .03 and all(abs((h - o + 180) % 360 - 180) >= 38 for o in used):
                hues.append(c)
                used.append(h)
        sch = pa.scheme([lead] + hues[:n])
        self.lead, self.kinds, self.on = sch["lead"], sch["kinds"], sch["ink"]
        self.names, self.icons = [i[0] for i in words["points"]["items"]], icons

    def block(self, s, x, y, w, h, fill, round=True):
        self.dk.box(s, x, y, w, h, fill=fill, round=round, r=0.14 * self.u if round else None)

    def mark(self, s, x, y, size, page, i, colour):
        """The item's icon on a disc of its own colour; its number where the words come without icons."""
        png = (self.icons.get(page) or {}).get(i)
        if png:
            self.dk.icon_tile(s, x, y, size, str(png), fill=colour, glyph="FFFFFF")
        else:
            self.dk.disc(s, x, y, size, fill=colour)
            pt = 32 * size / self.u
            self.put(s, x, y + size / 2 - pt * 0.0115 * self.u, size, str(i + 1), pt, "FFFFFF", True, self.head, self.dk.PP_ALIGN.CENTER)

    def tall_as(self, w, words, size, bold=False):
        import line_words
        dk, face = self.dk, self.head if bold else self.dk.FONT
        lines = line_words.fit(words, w - dk.TEXT_INSET_LR, size * self.u, face, dk.EADISPLAY if bold else None, bold)
        return sum(dk.measure_text([(ln, bold)], w, size * self.u, font=face) for ln in lines) + 0.06

    def head_size(self, room, page):
        """The largest size at which every head of a row stands on one line; 22 where none does."""
        return next((z for z in (25, 23, 22, 21) if all(self.tall_as(room, a, z, True) < 1.5 * self.tall_as(99, a, z, True)
                                                        for a, _b in page["items"])), 22)

    def cover(self, words):
        dk, u, W, H = self.dk, self.u, self.W, self.H
        s, n = dk.add_slide(self.prs), len(self.names)
        m, strip = 0.075 * W, not self.wide or (self.d.get("cover") in ("centred", "full-bleed-type"))
        side = 0 if strip else 0.36 * W                         # what the talk holds, in the colours it keeps
        low = (0.44 if not self.wide else 0.30) * H if strip else 0
        mid = dk.PP_ALIGN.CENTER if strip and self.wide else None
        tw = W - side - 2 * m
        size = 50 if self.tall_as(tw, words["title"], 50, True) < 2.6 * u else 40
        th, sh = self.tall_as(tw, words["title"], size, True), self.tall_as(tw, words["subtitle"], 20)
        top = (H - low - th - sh - 0.3 * u) / 2 + 0.1 * u
        self.rule(s, (W - 0.9 * u) / 2 if mid is not None else m, top - 0.34 * u, 0.9 * u, self.accent, 0.06)
        b = self.put(s, m, top, tw, words["title"], size, bold=True, face=self.head, align=mid)
        self.put(s, m, b + 0.3 * u, tw, words["subtitle"], 20, dk.MUTE, align=mid)
        for i, (name, k) in enumerate(zip(self.names, self.kinds)):
            if strip and self.wide:
                bx, by, bw, bh = i * W / n, H - low, W / n, low
            else:
                bw, bh = side or W, (low or H) / n
                bx, by = W - bw, H - (n - i) * bh
            self.block(s, bx, by, bw, bh, k["fill"], round=False)
            d = min(0.95 * u, 0.56 * bh)
            ix = bx + (0.45 * u if self.wide else m)
            self.mark(s, ix, by + (bh - d) / 2, d, "points", i, k["disc"])
            room = bx + bw - ix - d - 0.45 * u
            self.put(s, ix + d + 0.2 * u, by + (bh - self.tall_as(room, name, 22, True)) / 2, room, name, 22, self.on, True, self.head)

    def points(self, page):
        u = self.u
        s, x, y, w, h = self.slide("content", 1)
        top, n = self.title(s, x, y, w, page["title"]) + 0.1 * u, len(page["items"])
        gap, pad, d = 0.28 * u, 0.36 * u, (1.3 if self.wide else 1.05) * u
        if self.wide:
            bw = (w - gap * (n - 1)) / n
            room = bw - 2 * pad
            size = self.head_size(room, page)
            heads = max(self.tall_as(room, a, size, True) for a, _b in page["items"])
            lines = max(self.tall_as(room, b, 18) for _a, b in page["items"])
            bh = max(pad + d + 0.4 * u + heads + 0.1 * u + lines + pad, 0.86 * (y + h - top))
            for i, ((head, line), k) in enumerate(zip(page["items"], self.kinds)):
                bx, ty = x + i * (bw + gap), top + bh - pad - lines - 0.1 * u - heads
                self.block(s, bx, top, bw, bh, k["fill"])
                self.mark(s, bx + pad, top + pad, d, "points", i, k["disc"])
                self.put(s, bx + pad, ty, room, head, size, self.on, True, self.head)
                self.put(s, bx + pad, ty + heads + 0.1 * u, room, line, 18, self.on)
        else:
            bh = min((y + h - top - gap * (n - 1)) / n, 2.4 * u)
            for i, ((head, line), k) in enumerate(zip(page["items"], self.kinds)):
                by, room = top + i * (bh + gap), w - 2 * pad - d - 0.3 * u
                a, b = self.tall_as(room, head, 23, True), self.tall_as(room, line, 18)
                self.block(s, x, by, w, bh, k["fill"])
                self.mark(s, x + pad, by + (bh - d) / 2, d, "points", i, k["disc"])
                ty = by + (bh - a - b - 0.06 * u) / 2
                self.put(s, x + pad + d + 0.3 * u, ty, room, head, 23, self.on, True, self.head)
                self.put(s, x + pad + d + 0.3 * u, ty + a + 0.06 * u, room, line, 18, self.on)

    def steps(self, page):
        from pptx.enum.shapes import MSO_SHAPE
        from pptx.util import Inches
        dk, u = self.dk, self.u
        s, x, y, w, h = self.slide("content", 2)
        top, n = self.title(s, x, y, w, page["title"]) + 0.1 * u, len(page["items"])

        def tone(i):                                            # the lead gathers strength towards the last step
            return dk._blend(dk._as_rgb(self.lead["field"]), dk._as_rgb(self.lead["fill"]), i / (n - 1.0))
        if self.wide:
            tall, bw = 1.5 * u, w / n
            room = bw - 0.4 * u
            size = self.head_size(room, page)
            below = max(self.tall_as(room, a, size, True) + self.tall_as(room, b, 18) for a, b in page["items"]) + 0.46 * u
            yy = top + max(0, 0.42 * (y + h - top - tall - below))
            for i, (head, line) in enumerate(page["items"]):
                bx = x + i * bw
                c = dk._flat(s.shapes.add_shape(MSO_SHAPE.CHEVRON if i else MSO_SHAPE.PENTAGON, Inches(bx - (0.30 * u if i else 0)),
                                                Inches(yy), Inches(bw + (0.24 * u if i else -0.06 * u)), Inches(tall)))
                c.adjustments[0] = 0.24
                c.fill.solid()
                c.fill.fore_color.rgb = tone(i)
                c.line.fill.background()
                has = (self.icons.get("steps") or {}).get(i)
                self.put(s, bx + 0.22 * u, yy + tall / 2 - 0.42 * u, 0.7 * u, str(i + 1), 40, self.on, True, self.head)
                if has:
                    self.mark(s, bx + bw - 1.42 * u, yy + tall / 2 - 0.42 * u, 0.84 * u, "steps", i, self.lead["text"])
                b = self.put(s, bx + 0.12 * u, yy + tall + 0.34 * u, room, head, size, bold=True, face=self.head)
                self.put(s, bx + 0.12 * u, b + 0.1 * u, room, line, 18, dk.MUTE)
        else:
            gap, d = 0.42 * u, 0.9 * u
            bh = min((y + h - top - gap * (n - 1)) / n, 1.9 * u)
            for i, (head, line) in enumerate(page["items"]):
                by, room = top + i * (bh + gap), w - d - 0.95 * u
                a, b = self.tall_as(room, head, 22, True), self.tall_as(room, line, 17)
                self.block(s, x, by, w, bh, tone(i))
                self.mark(s, x + 0.3 * u, by + (bh - d) / 2, d, "steps", i, self.lead["text"])
                self.put(s, x + d + 0.6 * u, by + (bh - a - b) / 2, room, head, 22, self.on, True, self.head)
                self.put(s, x + d + 0.6 * u, by + (bh - a - b) / 2 + a, room, line, 17, self.on)
                if i < n - 1:
                    dk.arrow(s, x + 0.3 * u + d / 2 - 0.13 * u, by + bh + 0.08 * u, 0.26 * u, gap - 0.16 * u, dk._as_rgb(self.lead["mark"]), "down")

    def aside(self, s, x, y, w, say):
        pad = 0.26 * self.u
        self.block(s, x, y, w, self.tall_as(w - 2 * pad, say, 22, True) + 2 * pad, self.lead["wash"])
        self.put(s, x + pad, y + pad, w - 2 * pad, say, 22, self.lead["text"], True, self.head)


def _icons(words, out):
    """({page: {item: png}}, faults). A name the library does not have is a fault; no network is not: the numbers stand in."""
    import urllib.error
    from icons import icon_png
    got, bad = {}, []
    for page in ("points", "steps"):
        names = words[page].get("icons")
        if names is None and page == "points":
            bad.append('words.json: `points` has no "icons". Name one per item from one family ("tabler:ship"; the names are on '
                       'tabler.io/icons), or write "icons": [] if the user wants none')
        elif names and len(names) != len(words[page]["items"]):
            bad.append("words.json: `{}` has {} icons for {} items".format(page, len(names), len(words[page]["items"])))
            continue
        for i, name in enumerate(names or []):
            try:
                got.setdefault(page, {})[i] = icon_png(str(name), str(out / "{}-{}.png".format(page, i + 1)), color="FFFFFF", px=320)
            except ValueError as e:
                bad.append(str(e))
            except RuntimeError as e:
                if isinstance(e.__cause__, urllib.error.HTTPError) and e.__cause__.code == 404:
                    bad.append("no icon is called {}: look its name up on the library's site (tabler.io/icons)".format(name))
                else:
                    print("[options] {}: the icon could not be fetched, so the number stands there ({})".format(name, str(e)[:90]))
        if len(got.get(page, {})) not in (0, len(words[page]["items"])):
            got.pop(page)                                       # half a row of icons reads as a mistake
    return got, bad


def build_structured(prs, d, words, out):
    icons, bad = _icons(words, out)
    build_plain(prs, d, words, page=_Structured(prs, d, words, icons))
    return bad


def build_plain(prs, d, words, folder=None, page=None):
    p = page or _Plain(prs, d, words)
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
                                   source=_source(words), value_fmt=_value_fmt(c))}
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
            "chart": dict(words.get("chart") or {}, source=_source(words) if words.get("chart") else "")}


def build_drawn(prs, d, words, folder):
    import deckkit as dk
    mod = load_drawing(folder, d)
    missing = [p for p in pages_of(words) if not callable(getattr(mod, p, None))]
    if missing:
        raise SystemExit("{} has no {}(): draw every page, or give the option a ready-made look (\"vl\": \"<name>\"), which composes "
                         "the pages you leave out".format(d["draw"], "(), ".join(missing)))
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


# ── build one option (its own process) ────────────────────────────────────────────────────────────────────────
def build_one(folder, index, out, size):
    import deckkit as dk
    d = json.loads((folder / "directions.json").read_text(encoding="utf-8"))[index]
    words = json.loads((folder / "words.json").read_text(encoding="utf-8"))
    prs, what, notes = dk.blank_deck(*size), kind(d), []
    if what == "structured":
        notes += build_structured(prs, d, words, out)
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
    # w.poly("hull", [(x, y), ...], fill="RRGGBB", line="RRGGBB") · w.rect · w.disc · w.line — y runs down, keys are unique,
    # bleed=True for what runs off the page (ground, water, sky). Then, as large as a window allows:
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
    # w.poly("hull", [(x, y), ...], fill=lead, line=ink) · w.rect · w.disc · w.line — y runs down, keys are unique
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


def start(folder, name, look=None):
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
    else:
        path.write_text(SCAFFOLD.format(name=name), encoding="utf-8")
        ds.append({"name": name, "draw": path.name, "rationale": "", "bg": "#F5F4EF", "ink": "#1E2A30", "accent": "#2E7C93",
                   "font_display": "Arial", "font_body": "Arial", "cover": "low-left", "skeleton": "full-bleed"})
    listed.write_text(json.dumps(ds, ensure_ascii=False, indent=1), encoding="utf-8")
    said = ("[options] wrote {file} and listed it in {listed}\n  1. draw its pages\n  2. in {listed} say in `rationale` what it is, in "
            "the user's language{colours}; add the other options ({{\"vl\": \"<name>\"}} or {{\"dna\": \"<name>\"}} is enough for a "
            "ready-made one)\n  3. write {words}, if it is not there yet (its shape: --help)\nNEXT: python3 {me} {folder} --images "
            "<photos|illustrations|none>")
    print(said.format(file=path, listed=listed.name, words=folder / "words.json", me=Path(__file__).resolve(), folder=folder,
                      colours="" if look else ", and make the colours the drawing's own"))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="the direction options as real slides, on one page", epilog=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", help="the deck's _directions folder (directions.json + words.json)")
    ap.add_argument("--new", metavar="NAME", help="start a direction drawn for this topic")
    ap.add_argument("--on", metavar="LOOK", help="with --new: draw its pages on this ready-made visual language (e.g. broadsheet)")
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
        return start(folder, a.new, a.on)
    if a.on:
        ap.error("--on goes with --new")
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
        if d.get("draw"):
            d["pages"]["drawn"] = True                          # for this topic, on a look of its own or on a ready-made one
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
    if len(ds) == 1:
        print("  [one option] right only when the user has NAMED the look: record \"direction_gate\": \"n/a - user supplied the look\". "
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
    print("NEXT: LOOK at every page in {} at full size. The checks above cannot see a drawing. Mend what you find, and run this "
          "again:\n  - would a stranger name the thing with the words covered? If it could be any box, draw its parts\n"
          "  - does each step's picture show what that step does?\n  - does a line cross a part or a word it is not about? is "
          "anything cut in half, adrift, or lost in an empty page?\n  - is every word and figure the user's, and does the chart's "
          "takeaway agree with its numbers?\nThen give the user this link: {}".format(
              (folder / "pages").resolve(), page.resolve().as_uri()))
    return 0


try:                                            # console safety: a legacy code page degrades a tick, never the report
    from _console import safe_stdio
    safe_stdio()
except Exception:
    pass

if __name__ == "__main__":
    raise SystemExit(main())
