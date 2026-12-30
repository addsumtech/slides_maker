#!/usr/bin/env python3
"""The pages of a STRUCTURED deck (soft blocks, icons, numbered steps, the chart with its message) in thirteen forms, and of a
quiet preset.

    python3 option_pages.py --forms                            # the forms, each with the deck it is for

WHY. The structured option had one skeleton: whatever the deck was for, its three sample pages were a row of cards, a row of
chevrons and a chart. Classic business decks do not differ in colour, they differ in where things stand: a contents rail for a
long course, a title bar and a conclusion strip for a report to the leadership, a ruled page for a board. Each form below is one
of those skeletons, found again and again in published guides and template libraries (2026-12-28), and lays out the same words in
its own way. Colours, faces and icons are shared, so a form never changes what a hue means. They are a start, not the limit: a deck
whose parts relate in another way gets a form of its own, a `class Form` built on one of these in a file beside directions.json, which has all of
this and says only where things stand (option_pages.py _directions --new "<Name>" --like <form> writes the start of one).

IN THE DECK ITSELF, after the user picked one, the same code keeps the look on every page. `use` returns the form; each call on it
adds one slide:

    import structured_pages as sp
    k = sp.use(direction, prs, words)                    # an entry of directions.json, dk.blank_deck(w, h), words.json. A form of your
                                                         # own is looked for beside this build script (or in folder=...)
    k.sections = ["Rules", "The round", "Who to ask"]    # `sidebar`, `tabs` and a form of your own that shows where we are: every section,
                                                         # set before the cover; each page's "nav" is one of them, or nothing is lit
    k.titles = ["Three rules", "The morning round"]      # `table`: the pages its cover lists
    k.cover(words)                                       # some covers also show the heads of words["points"]
    k.points(page)                                       # 2-4 things side by side: rules, reasons, findings, limits, risks, requests
    k.steps(page)                                        # 3-5 things in order
    k.chart(page, sp.source_line(words, page))           # figures, with their source, or the note that they are a sample
    k.compare(page)                                      # options, or before and after, against the same criteria, in one table
    k.relation(page, "ring")                             # items ON the shape that says how they relate. "ring": they come round again. "funnel":
                                                         # they narrow down. "layers": one inside another, innermost first. "road": a journey.
                                                         # "lanes": one lane each, "sides": two sides face each other (see `relation`)
    k.cover(dict(words, title="Thank you", subtitle="..."))      # a last page that answers the first

MOST PAGES ARE ONE OF THESE: call them as often as the deck needs, each time with that page's own words, in the shape words.json has:
{"title": ..., "nav": its section, "items": [[head, line], ...], "icons": ["tabler:door", ...]}. Icons are fetched by name. A line may be "".
EACH PAGE SIZES ITSELF to the deck's page (wide, 4:3, square, portrait) and faces: it is tried on a page of its own, checked for room as the
finished deck will be, and drawn at the largest size at which every word has its place. When none does, or a word is too long for its place,
the call prints which page and why, and keeps it in `k.tight`: shorten that page's lines or make it two pages, and leave the sizes alone.
A page you compose yourself, in a form of your own or for this deck, is looked at for the opposite too: blocks half empty, a shape with
nothing on it, an empty band (`k.thin`). Mend those in the drawing, not with more words.

compare takes {"title": ..., "nav": ..., "columns": ["Repair", "Heat pump"], "rows": [["Cost now", "Lower", "Higher"], ...],
"pick": "Heat pump", "takeaway": ...}. Anything else (a conclusion, a quotation, a picture, a diagram this deck needs) takes the frame and fills the room it returns:

    def conclusion(p):
        s, x, y, w, h = k.page(p["title"], at="Results")
        b = k.put(s, x, y + 0.3 * k.u, w, p["say"], 48, bold=True, face=k.head)                       # returns the y under the words
        k.put(s, x, b + 0.3 * k.u, w, p["because"], 24)
    k.fitted(conclusion, {"title": "Conclusion", "say": "Even light first, then more light", "because": "What it rests on, in one sentence."})
                                                         # fitted: tried and sized like the pages above; write lengths as n * k.u
    # k.block(s, x, y, w, h, k.kinds[0]["fill"]) is a soft block, k.pair(s, x, y, w, h, (head, line), (28, 20), k.on) words on it,
    # k.fill(s, x, y, w, h, k.solid) a dark field for white words; k.lead["fill"] and k.lead["field"] are the lead colour, strong and pale
"""
import contextlib
import functools
import importlib.util
import io
import json
import math
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

SAMPLE_NOTE = {"han": "示意数据，不是真实数字", "kana": "サンプルデータ（実際の数値ではありません）", "hangul": "예시 데이터이며 실제 수치가 아닙니다", None: "Sample data, not real figures"}

STRUCTURED = {"bg": "#FFFFFF", "ink": "#1E2A33", "mute": "#5B6770", "font_display": "Arial", "font_body": "Arial",
              "cover": "split-vertical", "skeleton": "rail", "density": "moderate"}


def fetch_icons(names, n, folder, stem):
    """(one white picture per item, faults). A name the library does not have is a fault; no network is not: the numbers stand in."""
    import urllib.error
    from icons import icon_png
    if len(names) != n:
        return [], ["{} icons for {} items".format(len(names), n)]
    got, bad = [], []
    for i, name in enumerate(names):
        try:
            got.append(icon_png(str(name), str(Path(folder) / "{}-{}.png".format(stem, i + 1)), color="FFFFFF", px=320))
        except ValueError as e:
            bad.append(str(e))
        except RuntimeError as e:
            if isinstance(e.__cause__, urllib.error.HTTPError) and e.__cause__.code == 404:
                bad.append("no icon is called {}: look its name up on the library's site (tabler.io/icons)".format(name))
            else:
                print("[options] {}: the icon could not be fetched, so the number stands there ({})".format(name, str(e)[:90]))
    return got if len(got) == n else [], bad                    # half a row of icons reads as a mistake


def value_fmt(page):
    """Whole numbers of a thousand and more carry their separator, as they do in the user's own sentences beside them. Sample values that
    are all alike stand for figures to come, and print as a dash: made-up bars of unequal length answered the very question the
    meeting was called for (a quarterly review, 2026-12-30)."""
    vals = [v for _n, vs in page["series"] for v in vs]
    if page.get("sample") and len(set(vals)) == 1:
        return '"\u2013"'
    return "#,##0" if all(float(v).is_integer() for v in vals) and max(map(abs, vals)) >= 1000 else None


def source_line(words, page=None):
    """The line under the chart, or under another chart `page`. `"sample"` may be the note itself, for a deck in another language than
    those above."""
    import deckkit as dk
    c = page or words["chart"]
    if not c.get("sample"):
        return str(c["source"])
    return c["sample"] if isinstance(c["sample"], str) else SAMPLE_NOTE[dk.script_of(words["title"] + words["points"]["title"])]


# ── plain options: a preset, or a palette and a pair of faces ─────────────────────────────────────────────────
def _hex(v, fallback):
    v = str(v or "").strip().lstrip("#")
    return v.upper() if re.fullmatch(r"[0-9a-fA-F]{6}", v) else fallback


def _family(stack):
    return str(stack or "Arial").split(",")[0].strip().strip("'\"") or "Arial"


def ea(stack, words):
    """The East-Asian face that goes with a Latin one here: serif with serif, sans with sans. None for a Latin deck."""
    import deckkit as dk
    import directions_diversity as dd
    script = dk.script_of(words["title"] + words["points"]["title"])
    if not script or sys.platform.startswith("linux"):
        return dk.EA_LINUX.get(script) if script else None
    return dk.EA_FACES[script]["serif" if dd._face_class(stack) == "serif" else "sans"][
        "win" if sys.platform.startswith("win") else "mac"]


def chart_form(page):
    """(categories, series, kind): columns up to eight; more than that a line where they are points of one scale (dates, amounts), else
    bars, which leave each name a row of its own. A bar chart draws its first category at the bottom, so it is given them backwards."""
    import deckkit as dk
    cats, series = list(page["categories"]), [(n, list(v)) for n, v in page["series"]]
    if len(cats) <= 8:
        return cats, series, "column"
    if dk.on_one_scale(cats):
        return cats, series, "line"
    return cats[::-1], [(n, v[::-1]) for n, v in series], "bar"


class Plain:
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
                           eafont=ea(d.get("font_body"), words), eadisplay=ea(d.get("font_display"), words))
            dk.set_ground(_hex(d.get("bg"), "FFFFFF"))
        self.accent = dk.ACCENTS[0]
        self.head = dk.DISPLAY or dk.FONT
        self.night = dk.contrast_ratio(dk.DEEP, "000000") > dk.contrast_ratio(dk.GROUND or dk._as_rgb(dk.WHITE), "000000")      # light words on a darker page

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
        c = self.dk.box(s, x, y, w, thick * self.u, fill=self.dk.MUTE if color is None else color)
        self.dk.decorative(c, "a line that sets parts apart: position and space already do")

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

    def moment(self, page):
        """One thing said large, and at most a line under it: an award, a draw, a reveal, a question to the room."""
        u, line, mid = self.u, str(page.get("line") or ""), self.dk.PP_ALIGN.CENTER
        s, x, y, w, h = self.slide("content", 1)
        ink, soft = self.moment_ground(s)
        size = self.moment_size(0.94 * w, 0.62 * h, page["title"])
        th = self.dk.measure_text([(page["title"], True)], 0.94 * w, size * u, font=self.head)
        lh = self.dk.measure_text([(line, False)], 0.8 * w, 26 * u, font=self.dk.FONT) + 0.3 * u if line else 0
        b = self.put(s, x + 0.03 * w, y + (h - th - lh) / 2, 0.94 * w, page["title"], size, ink, True, self.head, mid)
        if line:
            self.put(s, x + 0.1 * w, b + 0.3 * u, 0.8 * w, line, 26, soft, align=mid)

    def moment_ground(self, s):
        """What a page of one thing stands on, and the colours of its words: the page of every day, words in the accent."""
        return self.accent if self.dk.contrast_ratio(self.accent, self.dk.GROUND or self.dk._as_rgb(self.dk.WHITE)) >= 3 else None, None

    def moment_size(self, w, h, words):
        """The largest size at which it stands in the room on two lines at most, no word cut."""
        dk = self.dk
        longest = max(re.split(r"\s+", words), key=len)
        return next((z for z in range(120, 44, -4) if dk.measure_text([(words, True)], w, z * self.u, font=self.head) <= min(h, 2.9 * z * self.u / 72)
                     and (dk.script_of(longest) or dk.measure_text([(longest, True)], w, z * self.u, font=self.head) < 1.9 * z * self.u / 72)), 44)

    def title(self, s, x, y, w, words):
        return self.put(s, x, y, w, words, 32, bold=True, face=self.head) + 0.3 * self.u

    def page(self, title, at=0, gap=0.3):
        """A page with its title and nothing else yet: (slide, x, y, w, h) of the room left. `at`: the section it is in, by name."""
        s, x, y, w, h = self.slide("content", at)
        top = self.title(s, x, y, w, title) + (gap - 0.3) * self.u
        return s, x, top, w, y + h - top

    def points(self, page):
        u = self.u
        s, x, top, w, h = self.page(page["title"], 1)
        n = len(page["items"])
        row = min(h / n, 1.8 * u if self.wide else 9)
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
        s, x, top, w, h = self.page(page["title"], 2)
        n, d = len(page["items"]), 0.24 * u
        if self.wide:
            pitch, yy = w / n, top + 0.3 * h
            self.rule(s, x, yy - 0.006 * u, w - pitch + d, self.accent, 0.02)
            for i, (head, line) in enumerate(page["items"]):
                dk.disc(s, x + i * pitch, yy - d / 2, d, fill=self.accent)
                b = self.put(s, x + i * pitch, yy + 0.4 * u, pitch - 0.35 * u, head, 26, bold=True, face=self.head)
                self.put(s, x + i * pitch, b + 0.12 * u, pitch - 0.35 * u, line, 19, dk.MUTE)
        else:
            pitch = h / n
            dk.box(s, x + d / 2 - 0.01 * u, top + d / 2, 0.02 * u, pitch * (n - 1), fill=self.accent)
            for i, (head, line) in enumerate(page["items"]):
                dk.disc(s, x, top + i * pitch, d, fill=self.accent)
                b = self.put(s, x + 0.6 * u, top + i * pitch - 0.08 * u, w - 0.6 * u, head, 22, bold=True, face=self.head)
                self.put(s, x + 0.6 * u, b + 0.05 * u, w - 0.6 * u, line, 17, dk.MUTE)

    def chart(self, page, source):
        dk, u = self.dk, self.u
        s, x, top, w, h = self.page(page["title"], 3)
        foot = 0.42 * u
        say = str(page.get("takeaway") or "")
        side = 0.26 * w if say and self.wide else 0
        low = max(1.2 * u, self.aside_h(w, say) + 0.3 * u) if say and not self.wide else 0
        cats, series, kind = chart_form(page)
        dk.native_chart(s, x - 0.08 * u, top, w - side - (0.3 * u if side else 0), h - foot - low, cats, series, kind=kind,
                        legend=len(page["series"]) > 1, smooth=False, value_fmt=value_fmt(page), palette=self.series(),
                        dark=self.night)
        if side:
            self.aside(s, x + w - side, top + 0.2 * u, side, say)
        elif low:
            self.aside(s, x, top + h - foot - low + 0.2 * u, w, say)
        self.put(s, x, top + h - 0.28 * u, w, source, 12, dk.MUTE)

    def aside(self, s, x, y, w, say):
        if self.wide:
            self.rule(s, x, y, w, self.accent, 0.03)
            y += 0.16 * self.u
        self.put(s, x, y, w, say, 22, bold=True, face=self.head)

    def aside_h(self, w, say):
        """How tall the message under a chart is."""
        return self.dk.measure_text([(say, True)], w, 22 * self.u, font=self.head)

    def series(self):
        return None                                              # the palette set for the deck


class Structured(Plain):
    """The deck most people expect: one soft block per kind of thing, one icon family, a process that reads as one, the
    chart's message beside it. The colours are the default scheme of a deck built from nothing (palette_audit.scheme):
    a neutral ground, the lead for the subject, a pale hue per kind that the thing keeps from page to page."""

    even = True

    def __init__(self, prs, d, words):
        import palette_audit as pa
        super().__init__(prs, d, words)
        lead = _hex(d.get("accent"), "2E6F8E")
        hues, used = [], [pa._hue(lead)[0]]
        for apart in (38, 25, 12):                               # four kinds of thing on every page; closer hues only when short
            for c in [_hex(a, lead) for a in d.get("accents") or []] + [pa._oklch(.6, .12, h) for h in (80, 250, 20, 150, 300, 200)]:
                h, chroma = pa._hue(c)
                if chroma >= .03 and all(abs((h - o + 180) % 360 - 180) >= apart for o in used):
                    hues.append(c)
                    used.append(h)
        sch = pa.scheme([lead] + hues[:4])
        self.lead, self.kinds, self.on, self.known = sch["lead"], sch["kinds"], sch["ink"], {}
        # a band with white words on it: the user's own colour as it is, where it is dark enough and parts from the page; else its dark tone
        dk, own = self.dk, self.dk._as_rgb(lead)
        fits = dk.contrast_ratio(own, dk._as_rgb("FFFFFF")) >= 4.5 and dk.contrast_ratio(own, dk.GROUND or dk._as_rgb(dk.WHITE)) >= 3
        self.sch, self.deep = sch, lead if fits else sch["lead"]["text"]
        pages = [words[p] for p in ("points", "steps", "chart") if words.get(p)]
        self.titles = [p["title"] for p in pages]
        self.sections, self.fetched = [str(p.get("nav") or p["title"]) for p in pages], {}

    def section(self, page, most=0):
        """The section a page belongs to: its `nav`, or its title where the sections are the titles. Refuses more items than fit."""
        n = len(page.get("items") or [])
        if most and not 2 <= n <= most:
            raise ValueError("{!r} has {} items; a {} page takes 2 to {}. Split it, or draw it in the room page() returns".format(
                page["title"], n, "points" if most == 4 else "steps", most))
        return page.get("nav") or (page["title"] if page["title"] in self.sections else 0)

    def lit(self, at):
        """The place of a section (its name, or 1, 2, 3 ...) in the list that `sidebar` and `tabs` print."""
        if isinstance(at, str) and at not in self.sections:
            raise ValueError("there is no section {!r}: set k.sections to every section of the deck, in order, before the cover. Now: {}".format(at, self.sections))
        return self.sections.index(at) if isinstance(at, str) else at - 1

    def pngs(self, page):
        """The page's icons as white pictures: the ones it brings (`pngs`), else the ones it names (`icons`); [] where numbers stand."""
        if "pngs" in page or not page.get("icons"):
            return page.get("pngs") or []
        names = tuple(page["icons"])
        if names not in self.fetched:
            got, bad = fetch_icons(names, len(page["items"]), tempfile.mkdtemp(), "icon")
            if bad:
                raise ValueError("{!r}: {}".format(page["title"], "; ".join(bad)))
            self.fetched[names] = got
        return self.fetched[names]

    def moment_ground(self, s):
        self.ground(s, self.band)                                # the user's own colour from edge to edge: the one page that is all of it
        ink = "FFFFFF" if self.dk.contrast_ratio(self.dk._as_rgb(self.band), "FFFFFF") >= 4.5 else self.dk.DEEP
        return ink, ink

    def to_the_foot(self, s):
        self.dk.design_intent(s, envelope="bleed", reason="the fields of colour that say what the talk holds run off the foot of the page")

    def block(self, s, x, y, w, h, fill, round=True, why=None):
        c = self.dk.box(s, x, y, w, h, fill=fill, round=round, r=0.14 * self.u if round else None)
        if why:
            self.dk.overlap_intent(c, why)

    spot = None                                                  # on a dark page: a bright accent as it is, for what would else be a brown disc

    def spotted(self, colour):
        """(the colour a small shape takes, the colour of what stands in it): white on a dark or middle tone, the dark ink on a bright one."""
        colour = self.spot if self.spot and colour == self.deep else colour
        return colour, self.on if colour and colour == self.spot else "FFFFFF"

    def inked(self, png, colour):
        """An icon's white picture, in another colour."""
        if (png, colour) not in self.fetched:
            from PIL import Image
            shape = Image.open(png).convert("RGBA").getchannel("A")
            icon = Image.new("RGBA", shape.size, "#" + colour)
            icon.putalpha(shape)
            self.fetched[png, colour] = str(Path(tempfile.mkdtemp()) / Path(png).name)
            icon.save(self.fetched[png, colour])
        return self.fetched[png, colour]

    def mark(self, s, x, y, size, page, i, colour, why=None, ink=None):
        """The item's icon on a disc of its own colour; its number where the words come without icons. `why`, where it stands across
        the edge of something: what it says there. No disc where `colour` is None: it stands on a strong field, in `ink` (white without it)."""
        png, before = (self.pngs(page) or [None] * (i + 1))[i], len(s.shapes)
        colour, ink = (colour, ink) if ink else self.spotted(colour)
        if png and ink != "FFFFFF":
            png = self.inked(str(png), ink)
        if png and colour is None:
            self.dk.icon(s, str(png), x + 0.24 * size, y + 0.24 * size, 0.52 * size, alt="")
        elif png:
            self.dk.icon_tile(s, x, y, size, str(png), fill=colour, glyph=ink, alt="")
        else:
            if colour is not None:
                self.dk.disc(s, x, y, size, fill=colour)
            pt = max(32 * size, 14.5) / self.u                    # white on a mid tone reads from 14 points bold up
            self.put(s, x, y + size / 2 - pt * 0.0115 * self.u, size, str(i + 1), pt, ink, True, self.head, self.dk.PP_ALIGN.CENTER)
        for c in list(s.shapes)[before:] if why else ():
            self.dk.overlap_intent(c, why)

    def set_as(self, w, words, size, bold=False):
        """(the lines words break into, how high they stand). Sizes are found by trying, so the same words are asked for many times."""
        dk, face = self.dk, self.head if bold else self.dk.FONT
        key = w, words, size * self.u, bold, face, dk.EADISPLAY
        if key not in self.known:
            import line_words
            lines = line_words.fit(words, w - dk.TEXT_INSET_LR, size * self.u, face, dk.EADISPLAY if bold else None, bold)
            self.known[key] = lines, sum(dk.measure_text([(ln, bold)], w, size * self.u, font=face) for ln in lines) + 0.06
        return self.known[key]

    def tall_as(self, w, words, size, bold=False):
        return self.set_as(w, words, size, bold)[1]

    def cuts(self, w, words, size, bold=False):
        """The words that do not stand on one line of this width: the line would break inside them."""
        return [one for one in re.split(r"[\s-]+", words) if len(one) > 6 and not self.dk.script_of(one)
                and self.tall_as(0.97 * w, one, size, bold) > 1.5 * self.tall_as(99, "x", size, bold)]   # a renderer may set it a hair wider

    def usual(self, z, w, h, items):
        """The usual (head, line) sizes of a card; where an item does not fit its room, the largest that do."""
        return z if all(self.tall_as(w, a, z[0], True) + self.tall_as(w, b, z[1]) <= h for a, b in items) else self.size(w, h, items, 22)

    def head_size(self, room, page):
        """The largest size at which every head of a row stands on one line; 22 where none does."""
        return next((z for z in (25, 23, 22, 21) if all(self.tall_as(room, a, z, True) < 1.5 * self.tall_as(99, a, z, True)
                                                        for a, _b in page["items"])), 22)

    def new(self, title):
        s = self.dk.add_slide(self.prs)
        self.due = s, title
        return s, 0.075 * self.W, self.W, self.H, self.u

    def title(self, s, x, y, w, words):
        self.due = s, words
        z = 32 if self.tall_as(w, words, 32, True) < 2.4 * self.tall_as(99, "x", 32, True) and not self.cuts(w, words, 32, True) else self.heading(w, words, (28, 26, 24))
        return self.put(s, x, y, w, words, z, bold=True, face=self.head) + 0.3 * self.u

    due, cut = (None, None), []                                   # the words that wait for their title box; words cut in two so far

    def put(self, s, x, y, w, words, *a, **kw):
        """As in Plain; and the words a page was opened with become its real title (the outline, the slide list, a screen reader),
        read before any other text, wherever the form sets them."""
        b = super().put(s, x, y, w, words, *a, **kw)
        bold = kw.get("bold", len(a) > 2 and a[2])
        self.cut += self.cuts(w, words, a[0], bold)
        if self.due[0] is s and self.due[1] == words:
            self.due, dk = (None, None), self.dk
            sh = s.shapes[-1]
            layout = next((k for k in self.prs.slide_layouts if k.name == "Title Only"), None)
            if layout is not None and s.slide_layout.name == "Blank":
                dk._as_title(s, sh, layout)
                under = lambda o: o.left < sh.left + sh.width and sh.left < o.left + o.width and o.top < sh.top + sh.height and sh.top < o.top + o.height
                for o in reversed(list(s.shapes)[:-1]):
                    if under(o):
                        break
                    o._element.addprevious(sh._element)
        return b

    def cover(self, words):
        dk, u, W, H = self.dk, self.u, self.W, self.H
        names = [i[0] for i in words["points"]["items"]]
        s, n = self.new(words["title"])[0], len(names)
        m, strip = 0.075 * W, not self.wide or (self.d.get("cover") in ("centred", "full-bleed-type"))
        self.to_the_foot(s)
        side = 0 if strip else 0.36 * W                         # what the talk holds, in the colours it keeps
        low = (0.44 if not self.wide else 0.30) * H if strip else 0
        mid = dk.PP_ALIGN.CENTER if strip and self.wide else None
        tw = W - side - 2 * m
        sh = self.tall_as(tw, words["subtitle"], 20)
        size = next((z for z in (50, 40, 36, 32, 28, 26, 24, 22, 20) if not self.cuts(tw, words["title"], z, True)
                     and self.tall_as(tw, words["title"], z, True) < min(2.6 * u if z == 50 else 99, H - low - sh - 1.4 * u)), 28)
        th = self.tall_as(tw, words["title"], size, True)
        top = (H - low - th - sh - 0.3 * u) / 2 + 0.1 * u
        self.rule(s, (W - 0.9 * u) / 2 if mid is not None else m, top - 0.34 * u, 0.9 * u, self.accent, 0.06)
        b = self.put(s, m, top, tw, words["title"], size, bold=True, face=self.head, align=mid)
        self.put(s, m, b + 0.3 * u, tw, words["subtitle"], 20, dk.MUTE, align=mid)
        bw, bh = (W / n, low) if strip and self.wide else (side or W, (low or H) / n)
        d, inset = min(0.95 * u, 0.56 * bh), 0.45 * u if self.wide else m
        room = bw - inset - d - 0.45 * u
        z = self.size(room, bh - 0.2 * u, [(name, "") for name in names], 22, 3)[0]
        for i, (name, k) in enumerate(zip(names, self.kinds)):
            bx, by = (i * bw, H - low) if strip and self.wide else (W - bw, H - (n - i) * bh)
            self.block(s, bx, by, bw, bh, k["fill"], round=False)
            self.mark(s, bx + inset, by + (bh - d) / 2, d, words["points"], i, k["disc"])
            self.put(s, bx + inset + d + 0.2 * u, by + (bh - self.tall_as(room, name, z, True)) / 2, room, name, z, self.on, True, self.head)

    under = asked = False

    def across(self):
        """Side by side, or one under the other? By the page; in a form the agent wrote, whose page() may leave less room, fitted() tries both."""
        self.asked = True
        return self.wide and not self.under

    def points(self, page):
        u = self.u
        s, x, top, w, h = self.page(page["title"], self.section(page, 4), 0.4)
        n = len(page["items"])
        across = self.across()
        gap, pad, d = 0.28 * u, 0.36 * u, (1.3 if across else 1.05) * u
        if across:
            bw = (w - gap * (n - 1)) / n
            room = bw - 2 * pad
            size = self.head_size(room, page)
            heads = max(self.tall_as(room, a, size, True) for a, _b in page["items"])
            lines = max(self.tall_as(room, b, 18) for _a, b in page["items"])
            bh = max(pad + d + 0.4 * u + heads + 0.1 * u + lines + pad, 0.86 * h)
            for i, ((head, line), k) in enumerate(zip(page["items"], self.kinds)):
                bx, ty = x + i * (bw + gap), top + bh - pad - lines - 0.1 * u - heads
                self.block(s, bx, top, bw, bh, k["fill"])
                self.mark(s, bx + pad, top + pad, d, page, i, k["disc"])
                self.put(s, bx + pad, ty, room, head, size, self.on, True, self.head)
                self.put(s, bx + pad, ty + heads + 0.1 * u, room, line, 18, self.on)
        else:
            each = (h - gap * (n - 1)) / n                       # few things: taller cards, a larger mark and larger words, down to the foot
            d = min(1.05 * u * max(1, each / (2.6 * u)), 1.5 * u, 0.84 * each)
            room = w - 2 * pad - d - 0.3 * u
            z = self.size(room, each - 0.66 * u, page["items"], 28) if each > 2.6 * u else self.usual((23, 18), room, each - 0.3 * u, page["items"])
            most = max(self.tall_as(room, a, z[0], True) + self.tall_as(room, b, z[1]) for a, b in page["items"]) + 0.66 * u
            bh = min(each, max(4.7 * u, most))
            for i, ((head, line), k) in enumerate(zip(page["items"], self.kinds)):
                by = top + i * (bh + gap)
                a, b = self.tall_as(room, head, z[0], True), self.tall_as(room, line, z[1])
                self.block(s, x, by, w, bh, k["fill"])
                self.mark(s, x + pad, by + (bh - d) / 2, d, page, i, k["disc"])
                ty = by + (bh - a - b - 0.06 * u) / 2
                self.put(s, x + pad + d + 0.3 * u, ty, room, head, z[0], self.on, True, self.head)
                self.put(s, x + pad + d + 0.3 * u, ty + a + 0.06 * u, room, line, z[1], self.on)

    def steps(self, page):
        from pptx.enum.shapes import MSO_SHAPE
        from pptx.util import Inches
        dk, u = self.dk, self.u
        s, x, top, w, h = self.page(page["title"], self.section(page, 5), 0.4)
        n = len(page["items"])

        def tone(i):                                            # the lead gathers strength towards the last step
            return dk._blend(dk._as_rgb(self.lead["field"]), dk._as_rgb(self.lead["fill"]), i / (n - 1.0))
        if self.across():
            tall, bw = 1.5 * u, w / n
            room = bw - 0.4 * u
            size = self.head_size(room, page)
            below = max(self.tall_as(room, a, size, True) + self.tall_as(room, b, 18) for a, b in page["items"]) + 0.46 * u
            yy = top + max(0, 0.42 * (h - tall - below))
            for i, (head, line) in enumerate(page["items"]):
                bx = x + i * bw
                c = dk._flat(s.shapes.add_shape(MSO_SHAPE.CHEVRON if i else MSO_SHAPE.PENTAGON, Inches(bx - (0.30 * u if i else 0)),
                                                Inches(yy), Inches(bw + (0.24 * u if i else -0.06 * u)), Inches(tall)))
                c.adjustments[0] = 0.24
                c.fill.solid()
                c.fill.fore_color.rgb = tone(i)
                c.line.fill.background()
                dk.overlap_intent(c, "a chevron fits into the one before it")
                has = self.pngs(page)
                self.put(s, bx + 0.22 * u, yy + tall / 2 - 0.42 * u, 0.7 * u, str(i + 1), 40, self.on, True, self.head)
                if has:
                    self.mark(s, bx + bw - 1.42 * u, yy + tall / 2 - 0.42 * u, 0.84 * u, page, i, self.lead["text"])
                b = self.put(s, bx + 0.12 * u, yy + tall + 0.34 * u, room, head, size, bold=True, face=self.head)
                self.put(s, bx + 0.12 * u, b + 0.1 * u, room, line, 18, dk.MUTE)
        else:
            gap = min(0.42 * u, 0.27 * h / n)
            each = (h - gap * (n - 1)) / n
            d, bh = min(0.9 * u, 0.84 * each), min(each, 3.4 * u)
            room = w - d - 0.95 * u
            z = self.size(room, bh - 0.5 * u, page["items"], 28) if each > 1.9 * u else self.usual((22, 17), room, bh - max(0.24 * u, 0.18), page["items"])
            for i, (head, line) in enumerate(page["items"]):
                by = top + i * (bh + gap)
                a, b = self.tall_as(room, head, z[0], True), self.tall_as(room, line, z[1])
                self.block(s, x, by, w, bh, tone(i))
                self.mark(s, x + 0.3 * u, by + (bh - d) / 2, d, page, i, self.lead["text"])
                self.put(s, x + d + 0.6 * u, by + (bh - a - b) / 2, room, head, z[0], self.on, True, self.head)
                self.put(s, x + d + 0.6 * u, by + (bh - a - b) / 2 + a, room, line, z[1], self.on)
                if i < n - 1:
                    dk.arrow(s, x + 0.3 * u + d / 2 - 0.13 * u, by + bh + 0.19 * gap, 0.26 * u, 0.62 * gap, dk._as_rgb(self.lead["mark"]), "down")

    def series(self):
        """The chart's colours: the accent, then the ink; where a dark accent is hardly told from the ink, the lead's pale tone instead."""
        dk = self.dk
        if dk.contrast_ratio(dk._as_rgb(self.accent), dk._as_rgb(self.on)) > 2:
            return None
        return [self.accent, dk._as_rgb(self.lead["fill"]), dk.MUTE] + [dk._as_rgb(k["disc"]) for k in self.kinds]

    def aside_h(self, w, say):
        pad = 0.26 * self.u
        return self.tall_as(w - 2 * pad, say, self.heading(w - 2 * pad, say, (22, 20, 18), 8), True) + 2 * pad

    def aside(self, s, x, y, w, say):
        pad = 0.26 * self.u
        z = self.heading(w - 2 * pad, say, (22, 20, 18), 8)
        self.block(s, x, y, w, self.tall_as(w - 2 * pad, say, z, True) + 2 * pad, self.lead["wash"])
        self.put(s, x + pad, y + pad, w - 2 * pad, say, z, self.lead["text"], True, self.head)


ROOM = ("CHIP/LABEL TOO SMALL", "FOOTER", "OCCLUSION", "OVERFLOW", "OVERLAP", "RULE THROUGH TEXT", "TEXT COLLISION", "TEXT PADDING")


def findings(prs):
    """What the finished deck's own check finds on the pages of `prs`: [{"slide": n, "text": ...}, ...]."""
    import lint_deck
    with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
        prs.save(tmp + "/page.pptx")
        lint_deck.lint(tmp + "/page.pptx", json_out=tmp + "/said.json", notes_ok=True)
        return json.loads(Path(tmp, "said.json").read_text(encoding="utf-8"))["findings"]


def faults(prs):
    """Those of them that are faults of room, the kind a smaller scale can heal."""
    return [f["text"] for f in findings(prs) if f["text"].startswith(ROOM)]


def bare_band(slide, size):
    """(share, "rows" or "columns") of the widest band of a page with nothing in it. The thirteen forms leave a quarter of the height
    and a sixteenth of the width at most, on any page but the cover."""
    boxes = [[v / 914400.0 for v in (x.left, x.top, x.left + x.width, x.top + x.height)] for x in slide.shapes]
    boxes = [b for b in boxes if (b[2] - b[0]) * (b[3] - b[1]) < .9 * size[0] * size[1]]
    bands = []
    for side, name in ((1, "height"), (0, "width")):
        at = 0.0
        for a, b in sorted((b[side], b[side + 2]) for b in boxes) + [(size[side], 0)]:
            bands.append(((a - at) / size[side], name))
            at = max(at, b)
    return max(bands, key=lambda b: b[0] / (.27 if b[1] == "height" else .15))


def hollow_row(slide, size):
    """How much of its height the fullest of a row of equal, tall blocks leaves bare in one piece. The thirteen forms: a third."""
    def at(x):
        return [v / 914400.0 for v in (x.left, x.top, x.left + x.width, x.top + x.height)]

    def filled(x):
        return getattr(getattr(x, "fill", None), "type", None) == 1
    rows, near = {}, .05
    for x in slide.shapes:
        b = at(x)
        if filled(x) and b[3] - b[1] > .3 * size[1]:
            held = [c for c in (at(y) for y in slide.shapes if y.shape_id != x.shape_id)
                    if c[0] > b[0] - near and c[1] > b[1] - near and c[2] < b[2] + near and c[3] < b[3] + near]
            if held:
                bare = max(min(c[1] for c in held) - b[1], b[3] - max(c[3] for c in held)) / (b[3] - b[1])
                rows.setdefault((round(b[1], 1), round(b[3], 1)), []).append(bare)
    return max([min(r) for r in rows.values() if len(r) > 2] or [0])


def idle(slide, size):
    """The share of an inner page taken by shapes that carry no word, number or icon. The thirteen forms: 3% at most."""
    said = [y for y in slide.shapes if not hasattr(y, "fill") or y.has_text_frame and y.text_frame.text.strip()]
    total = 0
    for x in slide.shapes:
        area = x.width * x.height / 914400.0 ** 2 / (size[0] * size[1])
        if (getattr(getattr(x, "fill", None), "type", None) == 1 and x not in said and area < .9 and min(x.width, x.height) > 91440
                and not any(x.left <= y.left + y.width / 2 <= x.left + x.width and x.top <= y.top + y.height / 2 <= x.top + x.height for y in said)):
            total += area
    return total


def empty(slide, size, items=True):
    """What says that an inner page is not filled: [text, ...]. `items`: it holds a row or a list of things, so it has a room to fill; a page
    that says one thing large may leave most of itself white."""
    out = []
    if (bare := hollow_row(slide, size)) > .45:
        out.append("its blocks are {:.0%} empty. Make them as high as their words need (self.pair_h), or set the words larger or in "
                   "the middle of them".format(bare))
    if (share := idle(slide, size)) > .1:
        out.append("{:.0%} of the page is a shape with nothing on it, and the words stand beside it. Set each item's number or icon on its "
                   "part, or, where these items do not relate that way, leave the shape out and give them the room".format(share))
    share, side = bare_band(slide, size)
    if items and share > (.27 if side == "height" else .15):
        out.append("{:.0%} of the page's {} is one empty band. Let the items fill the room page() returns, or set them larger".format(share, side))
    return out


# ── the forms ─────────────────────────────────────────────────────────────────────────────────────────────────
class _Form(Structured):
    """What the forms share: words that take the largest size their room allows, set as one block."""

    def __init__(self, prs, d, words):
        super().__init__(prs, d, words)
        dk, self.tight, self.thin = self.dk, [], []
        ground, ink = dk.GROUND or dk._as_rgb(dk.WHITE), dk._as_rgb(self.on)
        self.solid, self.strong = self.on, self.deep             # a strong field with white words on it; words in the lead's colour
        self.glow, self.floor, self.tray = self.lead["fill"], self.sch["context"], "FFFFFF"     # coloured words on that field; under the tiles; under a chart
        if dk.contrast_ratio(dk._as_rgb(self.deep), dk.WHITE) >= 7:                             # the user's colour is itself a dark one
            self.solid, self.glow = self.deep, self.lead["field"]
        self.band = None                                         # a large field: the user's colour, unless that would be a brown
        if self.night:                                           # a dark deck: its fields are lighter than the page, not darker
            self.solid, self.strong, self.glow = self.deep, dk._ink_reaching(self.lead["fill"], ground), self.lead["field"]
            self.floor, self.tray = ground, dk._blend(ground, dk._as_rgb(dk.WHITE), 0.08)
            if dk.contrast_ratio(self.accent, dk.WHITE) < 3:     # a bright accent, dark enough for white words, is a brown: it lights the words instead
                pole, share = ("FFFFFF", 0.12) if dk.contrast_ratio(ground, dk.WHITE) > 7 else ("000000", 0.25)
                self.solid = self.band = str(dk._blend(ground, dk._as_rgb(pole), share))
                self.glow = self.lead["fill"]
                self.spot = max((str(self.accent), self.lead["fill"]), key=lambda c: min(3, dk.contrast_ratio(dk._as_rgb(c), ground)))
        elif dk.contrast_ratio(ground, dk.WHITE) > 1.03:         # a tinted page: the quiet fields are cut from its own tone
            self.sch = {**self.sch, "panel": dk._blend(ground, ink, 0.05), "context": dk._blend(ground, ink, 0.11), "line": dk._blend(ground, ink, 0.16),
                        "muted": dk._blend(dk._as_rgb(self.sch["muted"]), ink, 0.25)}
            self.floor = self.sch["context"]
            self.sch["muted"], self.strong = (dk._ink_reaching(c, self.sch["panel"]) for c in (self.sch["muted"], self.strong))
            self.deep = dk._ink_reaching(self.deep, self.sch["panel"], 3.0)
        self.band = self.band or self.deep

    # (title and furniture, content): the content goes smaller first, so that the frame stays the same from page to page
    SCALES = (1, 1), (1, .94), (1, .88), (1, .82), (.88, .82), (.88, .76), (.76, .76)

    def fitted(self, draw, words, *a):
        """Draw a page at the largest scale at which every word has its room, judged on a trial page by the check the finished deck
        goes through. A wide face, long words, a narrow page: each takes what a fixed size had left. A page that is still too full,
        or fits only when small, is named in `tight` and printed."""
        if "page" in vars(self):                                 # a form's own steps() calls relation(): that page is being tried already
            return draw(words, *a)
        self.under = self.asked = False
        best, full = self.tried(draw, words, *a)
        if own(self.d) and self.asked and self.wide and (best[0] or best[1] != self.SCALES[0]):  # too tight side by side: one under the other?
            self.under = True
            other, _full = self.tried(draw, words, *a)
            if (-other[0], other[4]) > (-best[0], best[4]):
                best = other
            else:
                self.under = False
        self.at_scale(best[1], draw, words, *a)
        if best[3] and not best[2] and all(re.match(r"OVERLAP .*'' x .*'' —", t) for t in best[3]):
            self.tight.append("{!r}: two shapes without words lie across each other at every size ({}). Move one, or say what it does there: "
                              "why=\"...\" in the call that draws it".format(words["title"], best[3][0].split("  ")[0].lower()))
            print("structured_pages: " + self.tight[-1])
        elif own(self.d) and full and all(t.startswith("FOOTER") for t in full) and (best[0] or best[1][1] < .8):
            self.tight.append("{!r}: words stand in the margin at the foot. A band or a column that runs to the foot is declared with "
                              "self.to_the_foot(s) right after self.new; other words end 0.5 * u above it".format(words["title"]))
            print("structured_pages: " + self.tight[-1])
        elif best[0] or best[1][1] < .8:
            self.tight.append("{!r} holds more words than this page has room for: they {}. Shorten its lines, or make it two pages".format(
                words["title"], "do not fit at any readable size" if best[0] else "fit only at {:.0%} of the usual size".format(best[1][1]))
                if not best[2] else "{!r}: {} too long for its place in this form and would be cut in two. Use a shorter word, or another form".format(
                words["title"], ", ".join(map(repr, dict.fromkeys(best[2]))) + (" is" if len(set(best[2])) == 1 else " are")))
            print("structured_pages: " + self.tight[-1])
        elif getattr(draw, "__module__", __name__) != __name__ and getattr(draw, "__name__", "") != "cover":
            for text in empty(list(self.prs.slides)[-1], (self.W, self.H), bool(words.get("items"))):       # a page the agent composed
                self.thin.append("{!r}: {}".format(words["title"], text))
                print("structured_pages: " + self.thin[-1])

    def tried(self, draw, words, *a):
        """(how many faults, the scale, words cut in two, the faults, the smallest type) of the best trial of a page, and what is wrong at the usual size."""
        prs, best, full = self.prs, None, None
        try:
            for scale in self.SCALES:
                self.prs = self.dk.blank_deck(self.W, self.H)
                self.cut = []
                self.at_scale(scale, draw, words, *a)
                said = faults(self.prs)
                n, full = len(said) + len(self.cut), said if full is None else full
                if best is None or n < best[0]:
                    best = n, scale, self.cut, said, min((r.font.size.pt for q in list(self.prs.slides)[-1].shapes if q.has_text_frame
                                                          for p in q.text_frame.paragraphs for r in p.runs if r.font.size), default=0)
                if not n:
                    break
        finally:
            self.prs = prs
        return best, full

    def at_scale(self, scale, draw, *a):
        u = self.u

        def page(*b, **kw):
            now, self.u = self.u, u * scale[0]
            try:
                return type(self).page(self, *b, **kw)
            finally:
                self.u = now
        self.page, self.u = page, u * scale[1]
        try:
            draw(*a)
        finally:
            self.u = u
            del self.page

    def pair_h(self, w, item, size):
        head, line = item
        return self.tall_as(w, head, size[0], True) + (0.08 * self.u + self.tall_as(w, line, size[1]) if line else 0)

    def size(self, w, h, items, big=26, rows=2):
        """(head, line): the largest pair at which every item fits its room and no word is cut. One line a head while that
        leaves it 22 points; else `rows` lines, and one or two more before a head goes under 20."""
        def fits(z, most):
            one = self.tall_as(99, "x", z[0], True)
            return all(self.pair_h(w, i, z) <= h and self.tall_as(w, i[0], z[0], True) < (most + .4) * one
                       and self.whole(w, i[0], z[0]) and not self.cuts(w, i[1], z[1]) for i in items)
        ladder = [z for z in ((40, 22), (34, 21), (30, 20), (28, 20), (26, 19), (24, 18), (22, 18), (20, 17), (18, 16), (16, 14)) if z[0] <= big]
        good = [(next((z for z in ladder if fits(z, most)), ladder[-1]), least) for most, least in ((1, 22), (rows, 20), (rows + 1, 20), (rows + 2, 20))]
        return next((z for z, least in good if z[0] >= least), max(good)[0])

    def fit(self, w, h, lines, big, bold=False):
        """The largest size, up to `big`, at which every one of `lines` stands in w x h. In a form the agent wrote a long word has its room in
        bold too: they are often set so without saying it here, and one word cut in two would shrink the whole page."""
        wide = bold or own(self.d)
        return next((z for z in range(big, 14, -1) if all(self.tall_as(w, b, z, bold) <= h and not self.cuts(w, b, z, wide) for b in lines)), 14)

    def pair(self, s, x, y, w, h, item, size, ink=None, soft=None, align=None, at=0.5, row=()):
        """A head and its line as one block; `at` 0 top, .5 middle, 1 foot of the room. `row`: the items that stand beside it,
        so that all their heads start at one height."""
        head, line = item
        y += max(0, h - max(self.pair_h(w, i, size) for i in [item, *row])) * at
        b = self.put(s, x, y, w, head, size[0], ink, True, self.head, align)
        if line:
            self.put(s, x, b + 0.08 * self.u, w, line, size[1], ink if soft is None else soft, align=align)

    def mid(self, s, x, y, w, h, words, size, color=None, bold=True, align=None):
        self.put(s, x, y + (h - self.tall_as(w, words, size, bold)) / 2, w, words, size, color, bold, self.head if bold else None, align)

    def wide_as(self, words, size):
        """How wide a line of bold words is, in inches."""
        import display_type as dt
        return dt.line_width(words, size * self.u, self.dk.FONT, self.dk.EAFONT, True)

    def whole(self, w, words, size, even=False):
        """Does a heading break only between its words? `even`: and leave no short line before a long one."""
        import line_words
        at, lines = 0, self.set_as(w, words, size, True)[0]
        if len(lines) == 1 and self.dk.script_of(words) == "kana" and self.wide_as(words, size) > w:
            return False                                         # no line of whole words is this narrow
        for ln in lines[:-1]:
            at = words.index(ln, at) + len(ln)
            at += len(words[at:]) - len(words[at:].lstrip())
            if line_words.cut_cost(words, at) > 1 or even and ln[-1].isalnum() and len(ln) < 0.45 * max(map(len, lines)):
                return False
        return not self.cuts(w, words, size, True)

    def heading(self, w, words, sizes=(32, 28, 24), rows=2, h=99):
        """The largest of `sizes` at which a title stands in `rows` lines and in `h`; one step or two smaller where that keeps
        a Chinese or Japanese word whole and its lines of a like length, or a title that may take two lines on one; and as small as
        20 where a long word would be cut in two at all of them."""
        def fits(z, most=rows):
            tall = self.tall_as(w, words, z, True)
            return tall <= h and tall < (most + .4) * self.tall_as(99, "x", z, True)

        good = [z for z in (*sizes, *range(sizes[-1] - 2, 19, -2)) if not self.cuts(w, words, z, True) and fits(z)]
        good = [z for z in good if z in sizes] or good or [z for z in sizes if fits(z)] or [sizes[-1]]
        near = [z for z in good if z >= 0.75 * good[0]]
        return next((z for z in near if rows <= 2 and fits(z, 1)), next((z for z in near if self.whole(w, words, z, True)), good[0]))

    def graph(self, s, x, y, w, h, page, source):
        """The chart in a rectangle, its source line under it."""
        dk, u = self.dk, self.u
        cats, series, kind = chart_form(page)
        dk.native_chart(s, x - 0.08 * u, y, w + 0.08 * u, h - 0.42 * u, cats, series, kind=kind, legend=len(series) > 1, smooth=False,
                        value_fmt=value_fmt(page), palette=self.series(), dark=self.night)
        self.put(s, x, y + h - 0.28 * u, w, source, 12, dk.MUTE)

    def compare(self, page):
        """Options held against the same criteria, in one table that can be edited: page["columns"], the 2-4 options; page["rows"],
        2-7 of [criterion, one entry per option]; page["pick"], the name of the one you recommend, if you do."""
        dk, u, cols, rows = self.dk, self.u, list(page["columns"]), [list(r) for r in page["rows"]]
        if not (2 <= len(cols) <= 4 and 2 <= len(rows) <= 7 and all(len(r) == len(cols) + 1 for r in rows)) or page.get("pick", cols[0]) not in cols:
            raise ValueError("{!r}: compare takes 2-4 columns, 2-7 rows of [criterion, one entry per column], and a pick that is one of the "
                             "columns".format(page["title"]))
        s, x, y, w, h = self.page(page["title"], self.section(page))
        say, cells, inset = str(page.get("takeaway") or ""), [[""] + cols] + rows, 14 / 72.0 - dk.TEXT_INSET_LR
        foot = self.tall_as(w, say, 22, True) + 0.3 * u if say else 0

        def lay(z, share, most=9):
            """(widths, heights, whether every cell stands in them in `most` lines, without a cut word)"""
            wide = [share * w] + [(1 - share) * w / len(cols)] * len(cols)
            each = [[self.tall_as(wide[j] - inset, c, z, True) for j, c in enumerate(r)] for r in cells]
            tall, one = [max(r) + 0.16 * u for r in each], self.tall_as(99, "x", z, True)
            return wide, tall, (sum(tall) <= h - foot and max(map(max, each)) < (most + .4) * one
                                and all(self.whole(wide[j] - inset, c, z) for r in cells for j, c in enumerate(r) if c))
        cap = (0.95 if self.wide else 1.5) * u
        tries = [(z, share, 1) for z in (24, 22, 20, 18) for share in (0.24, 0.3, 0.36)]
        tries += [(z, share, 9) for z in (22, 20, 18, 16, 14) for share in (0.24, 0.3, 0.36)]
        z, share, _most = next((t for t in tries if lay(*t)[2]), (14, 0.24, 9))
        wide, tall, _ok = lay(z, share)
        spare = max(0, h - foot - sum(tall)) / len(cells)
        tall = [max(n, min(cap, n + spare)) for n in tall]
        dk.table(s, x, y, w, cells, col_w=wide, size=z * u, row_h=0.3 * u, head_c=dk.DEEP, body_c=dk.DEEP,
                 rule_c=dk._as_rgb(self.sch["line"]))
        table = s.shapes[-1].table
        for i, r in enumerate(table.rows):
            r.height = dk.Inches(tall[i])
            for j, cell in enumerate(r.cells):
                chosen = j and cols[j - 1] == page.get("pick")
                if chosen:
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = dk._as_rgb(self.lead["field"])
                for run in (q for p in cell.text_frame.paragraphs for q in p.runs):
                    run.font.bold = bool(i == 0 or j == 0 or chosen)
                    if chosen:
                        run.font.color.rgb = dk._as_rgb(self.on)
                if i and i < len(cells) - 1:
                    dk._cell_rules(cell, bottom=(dk._as_rgb(self.sch["line"]), 0.8))
        if say:
            self.put(s, x, y + sum(tall) + 0.3 * u, w, say, 22, self.strong, True, self.head)

    def fill(self, s, x, y, w, h, colour, why=None):
        self.block(s, x, y, w, h, colour, round=False, why=why)

    def hair(self, s, x, y, w, colour=None, h=None):
        """A dividing line, across, or down where it has a height."""
        c = self.dk.box(s, x, y, w if h is None else 0.014 * self.u, 0.014 * self.u if h is None else h, fill=colour or self.sch["line"])
        return self.dk.decorative(c, "a dividing line: the space on both sides already sets the parts apart")

    def disc(self, s, cx, cy, r, colour, why, **kw):
        """A disc other things sit on or that runs off the page, said to the checks as what it is."""
        if max(r - cx, r - cy, cx + r - self.W, cy + r - self.H) > self.dk.BLEED_MAX_IN:
            # A whole circle that far off the page opens in PowerPoint as a drawing larger than the slide: only what is on the page.
            return self.shape(s, [(cx + r * math.sin(math.radians(a)), cy - r * math.cos(math.radians(a))) for a in range(360)], colour, why)
        d = self.dk.overlap_intent(self.dk.disc(s, cx - r, cy - r, 2 * r, fill=colour, **kw), why)
        if cx - r < 0 or cy - r < 0 or cx + r > self.W or cy + r > self.H:
            self.dk.bleed_intent(d, why)

    def shape(self, s, pts, colour, why=None):
        """A straight-edged shape through `pts`, [(x, y), ...] in inches: a roof, an arrow, a layer of a pyramid. `why` tells the checks
        what stands on it or reaches into it, where something does."""
        import native_art as na
        c = na.poly(s, pts, fill=colour)
        return self.dk.overlap_intent(c, why) if why else c

    def arc(self, s, cx, cy, r, thick, start, end, colour):
        """A piece of a ring, from `start` to `end` in degrees clockwise from the top: a part of a cycle, a gauge, a share."""
        n = max(2, int(abs(end - start) / 4))
        at = [math.radians(start + (end - start) * i / n) for i in range(n + 1)]
        return self.shape(s, [(cx + r * math.sin(a), cy - r * math.cos(a)) for a in at]
                          + [(cx + (r - thick) * math.sin(a), cy - (r - thick) * math.cos(a)) for a in reversed(at)], colour, "a piece of a ring: words stand inside the ring")

    def ring(self, s, cx, cy, r, thick, colours):
        """A ring in as many equal parts as there are colours, the first one from the top, clockwise. Returns the middle of each part,
        [(x, y), ...]: where its number or icon stands."""
        n, gap = len(colours), min(5.0, 5.0 * self.u / r)            # degrees: a small ring needs a wider gap to be read as parts
        spots = [(cx + (r - thick / 2) * math.sin(a), cy - (r - thick / 2) * math.cos(a)) for a in (2 * math.pi * (i + .5) / n for i in range(n))]
        for i, c in enumerate(colours):
            self.arc(s, cx, cy, r, thick, 360 * i / n + gap / 2, 360 * (i + 1) / n - gap / 2, c)
        return spots

    def link(self, s, x, y, pitch, d, n, colour, thick=0.05, down=False):
        """The line that joins n discs of diameter d, `pitch` apart, drawn between them."""
        for i in range(n - 1):
            a, w = i * pitch + d, pitch - d
            c = self.dk.box(s, *((x + d / 2 - thick * self.u / 2, y + a, thick * self.u, w) if down else (x + a, y + d / 2 - thick * self.u / 2, w, thick * self.u)), fill=colour)
            self.dk.decorative(c, "a line between numbered steps: the numbers already say the order")

    def ground(self, s, colour):
        self.dk.slide_background(s, colour)

    def tone(self, i, n):
        """The lead, gathering strength from the first of `n` to the last."""
        return self.dk._blend(self.dk._as_rgb(self.lead["field"]), self.dk._as_rgb(self.lead["fill"]), i / max(1.0, n - 1.0))

    def number(self, s, x, y, d, i, colour):
        colour, ink = self.spotted(colour)
        self.dk.disc(s, x, y, d, fill=colour)
        pt = 32 * d / self.u
        self.put(s, x, y + d / 2 - pt * 0.0115 * self.u, d, str(i + 1), pt, ink, True, self.head, self.dk.PP_ALIGN.CENTER)

    # ── the six relations no ready form says ─────────────────────────────────────────────────────────────────
    RELATIONS = ("ring", "funnel", "sides", "lanes", "layers", "road")
    PART = "a part of the {}: what stands on it belongs to it"
    large = None                                                 # while relation() draws its page: the shape that stands there large

    def figure(self, s, kind, x, y, w, h, n, page=None, lit=None):
        """The shape of a relation, without words, filling x, y, w, h: large on a cover or a page, small beside a title. `n` parts. `page`: its
        items' icons, or their numbers, stand on the parts. `lit`: the one part that is strong, where the shape says which part a page is
        about; the parts then carry numbers. Returns where the middle of each part is, [(x, y), ...]."""
        dk, u = self.dk, self.u
        pale, deep = dk._as_rgb(self.lead["field"]), dk._as_rgb(self.spot or self.deep)

        tones = {}

        def ink(i, grow=1.0, dim=1.0):                           # strong, or gathering strength from part to part; pale beside the one that is lit
            tones[i] = dk._blend(pale, deep, grow) if lit is None else deep if lit == i else dk._blend(pale, dk._as_rgb(self.lead["fill"]), dim)
            return tones[i]
        why, spots, d = self.PART.format(kind), [], 0
        if kind == "ring":
            r = min(w, h) / 2
            thick, cx, cy = 0.36 * r, x + w / 2, y + h / 2
            mid, tip = r - thick / 2, math.degrees(0.42 * thick / (r - thick / 2))
            gap, d = min(6.0, 5.0 * u / r), 0.86 * thick

            def at(radius, degrees):
                a = math.radians(degrees)
                return cx + radius * math.sin(a), cy - radius * math.cos(a)
            for i in range(n):                                   # each part points to the next one
                turn = 360.0 / n                                  # an odd ring is turned a little: no part lies at the very foot, between left and right
                a, b = turn * (i - n % 2 / 4) + gap / 2 - tip / 2, turn * (i + 1 - n % 2 / 4) - gap / 2 - tip / 2
                k = max(3, int((b - a) / 3))
                arc = [a + (b - a) * j / k for j in range(k + 1)]
                self.shape(s, [at(r, t) for t in arc] + [at(mid, b + tip)] + [at(r - thick, t) for t in reversed(arc)] + [at(mid, a + tip)], ink(i), why)
                spots.append(at(mid, (a + b + tip) / 2))
        elif kind == "funnel":
            g, taper = min(0.09 * h, 0.12 * u), self.taper(w, h)
            bh = (h - g * (n - 1)) / n
            d = 0.72 * bh
            for i in range(n):
                a, b = (w * (1 - taper * (i + e) / n) for e in (0, 1))
                self.shape(s, [(x + (w - a) / 2, y + i * (bh + g)), (x + (w + a) / 2, y + i * (bh + g)), (x + (w + b) / 2, y + i * (bh + g) + bh),
                               (x + (w - b) / 2, y + i * (bh + g) + bh)], ink(i, 0.12 + 0.88 * i / max(1, n - 1)), why)
                spots.append((x + w / 2, y + i * (bh + g) + bh / 2))
        elif kind == "sides":
            g = min(0.04 * w, 0.14 * u)
            d = 0.4 * min(w / 2, h)
            for i in range(2):
                self.fill(s, x + i * (w + g) / 2, y, (w - g) / 2, h, deep if lit in (None, i) else self.lead["fill"], why)
                spots.append((x + i * (w + g) / 2 + (w - g) / 4, y + h / 2))
        elif kind == "lanes":
            g = min(0.07 * h, 0.12 * u)
            bh = (h - g * (n - 1)) / n
            d = 0.66 * min(bh, w / n)
            for i in range(n):                                   # each lane acts in its turn, and hands over to the next
                self.fill(s, x, y + i * (bh + g), w, bh, self.lead["field"], why)
                self.fill(s, x + i * w / n, y + i * (bh + g), w / n, bh, ink(i), why)
                spots.append((x + (i + 0.5) * w / n, y + i * (bh + g) + bh / 2))
        elif kind == "layers":
            full = min(w, h)
            cx, top = x + w / 2, y + (h - full) / 2
            d = 0.62 * full / n
            for i in reversed(range(n)):                         # the first item is the innermost; all touch at the top, so each layer shows
                r = full * (i + 1) / n / 2
                self.disc(s, cx, top + r, r, ink(i, 1 if i == 0 else 0.1 + 0.35 * (n - 1 - i) / max(1, n - 2), 1 - 0.9 * i / max(1, n - 1)),
                          why)
                spots.insert(0, (cx, top + full * (i + 0.5) / n))
        elif kind == "road":
            swing, k = min(0.5 * h - min(0.17 * h, 0.4 * u), 0.45 * w / n), 8 * n        # a road bends; it does not zigzag
            thick = min(0.16 * h, 0.2 * u)
            line = [(x + w * j / k, y + h / 2 - swing * 0.62 * math.sin(math.pi * n * j / k)) for j in range(k + 1)]
            edge = []
            for j, (a, b) in enumerate(line):
                (p, q), (v, z) = line[max(0, j - 1)], line[min(k, j + 1)]
                long = math.hypot(v - p, z - q)
                edge.append(((z - q) / long * thick / 2, (v - p) / long * thick / 2))
            self.shape(s, [(a + e, b - f) for (a, b), (e, f) in zip(line, edge)] + [(a - e, b + f) for (a, b), (e, f) in reversed(list(zip(line, edge)))],
                       self.lead["fill"] if lit is None else self.lead["field"], why)
            d = min(0.34 * h, 0.8 * u)
            spots = [line[8 * i + 4] for i in range(n)]
            for i, (a, b) in enumerate(spots):
                self.disc(s, a, b, d / 2, ink(i), why)
        else:
            raise ValueError("no relation is called {!r}: {}".format(kind, ", ".join(self.RELATIONS)))
        for i, (a, b) in enumerate(spots if page and kind != "sides" else []):
            dark = dk.contrast_ratio(tones[i], dk.WHITE) >= 3    # white stands on the part itself; on a pale one it needs a disc
            if lit is None:
                self.mark(s, a - d / 2, b - d / 2, d, page, i, None if dark or self.spot else self.deep, why, self.on if self.spot else None)
            else:
                self.mid(s, a - d / 2, b - d / 2, d, d, str(i + 1), max(32 * d, 14.5) / u, "FFFFFF" if dark else self.on, align=dk.PP_ALIGN.CENTER)
        return spots

    def crest(self, title, kind, at=0, gap=0.3):
        """A whole page() in one line: the title, and at the right end of its line the shape, small, with the part this page is about lit. It has
        one part for each of self.sections, so name those as the parts of the shape are named. No small shape on a page without a section,
        nor on a page of relation() that carries the same one large. Returns what page() returns."""
        s, m, W, H, u = self.new(title)
        d = 0.95 * u
        dw = d * (1.6 if kind in ("lanes", "sides", "road") else 1)
        tw = W - 2 * m - dw - 0.4 * u
        z = self.heading(tw, title, (32, 28, 24))
        th = self.tall_as(tw, title, z, True)
        band, top = max(d, th), 0.5 * u
        self.put(s, m, top + (band - th) / 2, tw, title, z, bold=True, face=self.head)
        if at and self.large != kind:
            self.figure(s, kind, W - m - dw, top + (band - d) / 2, dw, d, len(self.sections), lit=self.lit(at))
        y = top + band + gap * u
        return s, m, y, W - 2 * m, H - y - 0.6 * u

    def taper(self, w, h):                                       # how much of its width a funnel loses on the way down: less where words stand in a narrow one
        return 0.56 if w > h else 0.4

    def relation(self, page, kind="ring"):
        """A page whose items stand on the shape that says how they relate; it fills the page and sizes itself. kind, and what an item is there:
        "ring" they come round again · "funnel" they narrow down · "layers" one inside another, the innermost first · "road" stations in order
        "lanes" one lane each, several at work at once: "stages": [name, ...] and "cells": [[what lane 1 does in stage 1, ...], ...] fill the
        grid; without them each item acts in its turn · "sides" two sides face each other: "sides": [name, name], and an item is
        [what the one side says, what the other says]."""
        self.large = kind
        s, x, y, w, h = self.page(page["title"], self.section(page, 5), 0.35)
        self.large = None
        dk, u, items, n, c = self.dk, self.u, page["items"], len(page["items"]), self.dk.PP_ALIGN.CENTER
        across, air = w > 1.25 * h, max(0.36 * u, 0.26)          # by the room, not the page: beside a column of titles a wide page has a tall one

        def rows(x, y, w, h, which, d=0, z=None, align=None):    # some of the items, one above the other
            row, off = h / len(which), d + 0.28 * u * bool(d)
            z = z or self.size(w - off, row - 0.12 * u, items, 28)
            for j, i in enumerate(which):
                if d:
                    self.mark(s, x, y + j * row + (row - d) / 2, d, page, i, self.deep)
                self.pair(s, x + off, y + j * row, w - off, row, items[i], z, dk.DEEP, dk.MUTE, align=align)
        if kind in ("ring", "layers") and not across:            # the shape above, its items in a list under it
            for share in (0.42, 0.36, 0.3)[:3 if kind == "ring" else 2]:      # the shape gives way before the words get small
                side = min(w, share * h)
                row = (h - side - 0.3 * u) / n
                d = min(0.7 * u, 0.6 * row)
                z = self.size(w - d - 0.28 * u, row - 0.12 * u, items, 28)
                if z[1] > 16:
                    break
            self.figure(s, kind, x + (w - side) / 2, y, side, side, n, page)
            return rows(x, y + side + 0.3 * u, w, row * n, range(n), d, z)
        if kind == "ring":                                       # the words stand beside the part they are about: to the right, and back up on the left
            side = min(h, 0.42 * w)
            ww, left = (w - side) / 2 - 0.3 * u, x + (w - side) / 2
            self.figure(s, kind, left, y + (h - side) / 2, side, side, n, page)
            half = (n + 1) // 2
            z = self.size(ww, h / half - 0.12 * u, items, 28)
            rows(left + side + 0.3 * u, y, ww, h, range(half), z=z)
            return rows(x, y, ww, h, range(n - 1, half - 1, -1), z=z, align=dk.PP_ALIGN.RIGHT)
        if kind == "layers":
            side, thin = min(h, 0.42 * w), 0.009 * u
            at = x + side + 0.7 * u
            for i, (a, b) in enumerate(self.figure(s, kind, x, y + (h - side) / 2, side, side, n, page)):       # a line leads from each crescent to its words
                a, to = a + 0.36 * side / n, y + (i + 0.5) * h / n
                self.shape(s, [(a, b - thin), (at - 0.15 * u, to - thin), (at - 0.15 * u, to + thin), (a, b + thin)], self.spot or self.deep, "it leads from the layer to its words")
            return rows(at, y, x + w - at, h, range(n))
        if kind == "funnel":
            g = min(0.09 * h, 0.12 * u)
            bh, said = (h - g * (n - 1)) / n, any(b for _a, b in items)
            bw = 0.52 * w if said and across else w
            spots = self.figure(s, kind, x, y, bw, h, n)
            taper = self.taper(bw, h)
            least = bw * (1 - taper + 0.5 * taper / n) - 0.4 * u          # the width half way down the lowest part
            inside = [(a, "") for a, _b in items] if across else items
            z = self.size(least, bh - air, inside, 28)
            grow = [self.dk._blend(dk._as_rgb(self.lead["field"]), dk._as_rgb(self.spot or self.deep), 0.12 + 0.88 * i / max(1, n - 1)) for i in range(n)]
            low = self.fit(w - bw - 0.6 * u, bh - 0.1 * u, [b for _a, b in items], 20) if bw < w else 0
            for i, (a, b) in enumerate(spots):
                on = max("FFFFFF", self.on, key=lambda c: dk.contrast_ratio(grow[i], dk._as_rgb(c)))
                self.pair(s, a - least / 2, b - bh / 2, least, bh, inside[i], z, on, align=c)
                if low:
                    half = bw * (1 - taper * (i + 0.5) / n) / 2
                    self.hair(s, a + half + 0.12 * u, b, x + bw + 0.45 * u - a - half - 0.12 * u)
                    self.mid(s, x + bw + 0.6 * u, b - bh / 2, w - bw - 0.6 * u, bh, items[i][1], low, bold=False)
            return
        if kind == "road" and across:
            band = 0.34 * h
            spots = self.figure(s, kind, x, y + (h - band) / 2, w, band, n, page)
            pitch, room = w / n, (h - band) / 2 - 0.05 * u
            cw = min(1.7 * pitch, w) - 0.3 * u
            z = self.size(cw, room, items, 28)
            for i, (a, _b) in enumerate(spots):                   # above the road where it rises, under it where it falls
                left = min(max(a - cw / 2, x), x + w - cw)
                self.pair(s, left, y if i % 2 == 0 else y + h - room, cw, room, items[i], z, dk.DEEP, dk.MUTE, align=c, at=1 if i % 2 == 0 else 0)
            return
        if kind == "road":                                       # upright: the road runs down the page
            d = min(0.9 * u, 0.5 * h / n)
            self.fill(s, x + d / 2 - 0.09 * u, y + h / n / 2, 0.18 * u, h * (n - 1) / n, self.lead["fill"], "the road its stations stand on")
            z = self.size(w - d - 0.4 * u, h / n - 0.3 * u, items, 28)
            for i, item in enumerate(items):
                self.mark(s, x, y + (i + 0.5) * h / n - d / 2, d, page, i, self.deep, "a station stands on the road")
                self.pair(s, x + d + 0.4 * u, y + i * h / n, w - d - 0.4 * u, h / n, item, z, dk.DEEP, dk.MUTE)
            return
        if kind == "sides":
            if len(page.get("sides") or []) != 2:
                raise ValueError('{!r}: name the two sides, "sides": ["For", "Against"]; an item is [what the one says, what the other says]'.format(page["title"]))
            g = 0.16 * u
            cw, z = (w - g) / 2, self.heading((w - g) / 2 - 0.5 * u, max(page["sides"], key=len), (26, 24, 22, 20), 2)
            top = max(self.tall_as(cw - 0.5 * u, a, z, True) for a in page["sides"]) + 0.36 * u
            row = (h - top) / n
            low = self.fit(cw - 0.7 * u, row - air, [a for i in items for a in i], 24)
            for i, name in enumerate(page["sides"]):             # two equal fields: the page takes no side
                left = x + i * (cw + g)
                colour, on = self.spotted(self.deep)
                self.fill(s, left, y, cw, top, colour)
                self.mid(s, left + 0.25 * u, y, cw - 0.5 * u, top, name, z, on, align=c)
                self.fill(s, left, y + top, cw, h - top, self.sch["panel"])
                for j, item in enumerate(items):
                    if j:
                        self.hair(s, left + 0.35 * u, y + top + j * row, cw - 0.7 * u)
                    self.mid(s, left + 0.35 * u, y + top + j * row, cw - 0.7 * u, row, item[i], low, self.on, False, c)
            return
        if kind != "lanes":
            return self.figure(s, kind, x, y, w, h, n)           # names the relations there are
        stages, cells = page.get("stages") or [], page.get("cells") or []
        m = len(stages) or n
        if bool(stages) != bool(cells) or cells and (len(cells) != n or any(len(r) != m for r in cells)):
            raise ValueError("{!r}: `stages` and `cells` go together: one row of cells for each of its {} items, one entry in it for each stage".format(page["title"], n))
        name = next((e * w for e in (0.24, 0.3) if all(self.whole(e * w - 0.4 * u, a, 20) for a, _b in items)), 0.36 * w)
        g, name = 0.1 * u, name if across else 0                 # a tall room: the names stand over the cells, or with the words of the turn
        cw = (w - name) / m
        zs = self.fit(cw - 0.2 * u, 0.9 * u, stages, 18) if stages else 0
        top = max(self.tall_as(cw - 0.2 * u, a, zs, True) for a in stages) + 0.12 * u if stages else 0
        bh = (h - top - g * (n - 1)) / n
        label = items if cells else [(a, "") for a, _b in items]
        z = self.size((name or w) - 0.4 * u, bh - air if name else 0.4 * bh, label, 24)
        over = 0 if name or not cells else max(self.pair_h(w - 0.4 * u, i, z) for i in label) + 0.16 * u
        bar = min(cw, (1.3 if across else 0.9) * u)              # a turn; its words stand in the longer free part of its lane
        free = [max(((w - name - (i + 1) * bar, (i + 1) * bar), (i * bar, 0))) for i in range(n)]
        if cells:
            low = self.fit(cw - 0.24 * u, bh - over - air, [a for r in cells for a in r], 20)
        else:
            low = min(self.fit(wide - 0.5 * u, bh - air, [b], 24) for (wide, _at), (_a, b) in zip(free, items))
            both = min(self.size(wide - 0.5 * u, bh - air, [i], 24) for (wide, _at), i in zip(free, items))
        for j, a in enumerate(stages):
            self.mid(s, x + name + j * cw + 0.1 * u, y, cw - 0.2 * u, top - 0.12 * u, a, zs, self.strong, align=c)
        for i in range(n):
            lane, k = y + top + i * (bh + g), self.kinds[i % len(self.kinds)]
            self.fill(s, x, lane, w, bh, k["fill"], "a lane runs through every stage")
            if name or cells:
                self.pair(s, x + 0.25 * u, lane, (name or w) - 0.4 * u, over or bh, label[i], z, self.on)
            for j, a in enumerate(cells[i] if cells else []):
                left = x + name + j * cw
                if j or name:
                    self.hair(s, left, lane + over, 0, dk.GROUND or "FFFFFF", bh - over)
                if a:
                    self.mid(s, left + 0.12 * u, lane + over, cw - 0.24 * u, bh - over, a, low, self.on, False, c)
            if not cells:
                left, d = x + name + i * bar, 0.72 * min(bar, bh)
                self.fill(s, left, lane, bar, bh, self.spot or self.deep, "the turn of this lane")
                self.mark(s, left + (bar - d) / 2, lane + (bh - d) / 2, d, page, i, None, "it belongs to this turn", self.on if self.spot else None)
                (wide, at), side = free[i], None if free[i][1] else self.dk.PP_ALIGN.RIGHT
                if name:
                    self.mid(s, x + name + at + 0.25 * u, lane, wide - 0.5 * u, bh, items[i][1], low, self.on, False, side)
                else:
                    self.pair(s, x + at + 0.25 * u, lane, wide - 0.5 * u, bh, items[i], both, self.on, align=side)


def in_its_frame(draw):
    """For a page that can only stand in the frame of its own form. A form the agent builds on that one, with another page(), gets the plain
    page there: it stands in any frame."""
    @functools.wraps(draw)
    def either(self, page, *a):
        ready = type(self).page.__module__ == __name__
        return (draw if ready else getattr(_Cards, draw.__name__))(self, page, *a)
    return either


class _Brief(_Form):
    fits = "a board or steering decision, a readout that is read without its presenter: one claim per page, much white, no boxes"

    def cover(self, words):
        s, m, W, H, u = self.new(words["title"])
        tw = (0.74 if self.wide else 0.85) * W
        self.rule(s, m, 1.15 * u, 0.9 * u, self.accent, 0.07)
        self.put(s, m, 1.5 * u, tw, words["title"], self.heading(tw, words["title"], (50, 44, 38), 3), bold=True, face=self.head)
        self.hair(s, m, H - 1.65 * u, W - 2 * m, self.dk.MUTE)
        self.put(s, m, H - 1.4 * u, W - 2 * m, words["subtitle"], 20, self.dk.MUTE)

    def page(self, title, at=0, gap=0.3):
        s, x, y, w, h = super().page(title, at, 0.24)
        self.hair(s, x, y, w, self.dk.MUTE)
        return s, x, y + 0.34 * self.u, w, h - 0.34 * self.u

    def points(self, page):
        if not self.wide:
            return super().points(page)
        u, n = self.u, len(page["items"])
        s, x, y, w, h = self.page(page["title"], self.section(page, 4))
        gap, d = 0.7 * u, 1.0 * u
        cw = (w - gap * (n - 1)) / n
        z = self.size(cw, h - d - 1.0 * u, page["items"], 28)
        head = max(self.tall_as(cw, a, z[0], True) for a, _b in page["items"])
        for i, ((a, b), k) in enumerate(zip(page["items"], self.kinds)):
            cx = x + i * (cw + gap)
            if i:
                self.hair(s, cx - gap / 2, y + 0.1 * u, 0, h=h - 0.2 * u)
            self.mark(s, cx, y + 0.2 * u, d, page, i, k["disc"])
            ty = y + d + 0.55 * u
            self.put(s, cx, ty + head - self.tall_as(cw, a, z[0], True), cw, a, z[0], bold=True, face=self.head)
            self.rule(s, cx, ty + head + 0.14 * u, cw, k["mark"], 0.035)
            self.put(s, cx, ty + head + 0.34 * u, cw, b, z[1] + 1)

    def steps(self, page):
        if not self.wide:
            return super().steps(page)
        from pptx.enum.shapes import MSO_SHAPE
        from pptx.util import Inches
        dk, u, n = self.dk, self.u, len(page["items"])
        s, x, y, w, h = self.page(page["title"], self.section(page, 5))
        row, lw = min(h / n, 1.35 * u), 0.42 * w
        z = self.size(lw - 1.5 * u, row - 0.42 * u, [(a, "") for a, _b in page["items"]], 24)
        bz = self.fit(w - lw - 0.35 * u, row - 0.16 * u, [b for _a, b in page["items"]], 20)
        for i, (a, b) in enumerate(page["items"]):
            yy = y + i * row
            c = dk._flat(s.shapes.add_shape(MSO_SHAPE.PENTAGON, Inches(x), Inches(yy + 0.08 * u), Inches(lw), Inches(row - 0.16 * u)))
            c.adjustments[0] = 0.28
            c.fill.solid()
            c.fill.fore_color.rgb = self.tone(i, n)
            c.line.fill.background()
            self.mid(s, x + 0.2 * u, yy, 0.6 * u, row, str(i + 1), 30, self.on)
            self.mid(s, x + 0.85 * u, yy, lw - 1.5 * u, row, a, z[0], self.on)
            self.mid(s, x + lw + 0.35 * u, yy, w - lw - 0.35 * u, row, b, bz, None, False)
            if i < n - 1:
                self.hair(s, x + lw + 0.35 * u, yy + row, w - lw - 0.35 * u)

    def aside(self, s, x, y, w, say):
        if not self.wide:
            return super().aside(s, x, y, w, say)
        z = self.heading(w - 0.3 * self.u, say, (26, 24, 22), 8)
        self.dk.box(s, x, y, 0.07 * self.u, self.tall_as(w - 0.3 * self.u, say, z, True), fill=self.lead["mark"])
        self.put(s, x + 0.25 * self.u, y, w - 0.25 * self.u, say, z, bold=True, face=self.head)


class _Report(_Form):
    fits = "a work, quarterly or annual report to the leadership; public bodies: a title bar on every page, the conclusion in a strip at its foot"

    def cover(self, words):
        s, m, W, H, u = self.new(words["title"])
        c, tw = self.dk.PP_ALIGN.CENTER, W - 2 * m
        top, tall = 0.27 * H, 0.38 * H if self.wide else 0.3 * H
        self.fill(s, 0, top, W, tall, self.band)
        self.rule(s, 0, top + tall, W, self.lead["fill"], 0.14)
        self.mid(s, m, top, tw, tall, words["title"], self.heading(tw, words["title"], (50, 44, 38), 2 if self.wide else 3), "FFFFFF", align=c)
        self.put(s, m, top + tall + 0.6 * u, tw, words["subtitle"], 22, self.dk.MUTE, align=c)

    def page(self, title, at=0, gap=0.3):
        s, m, W, H, u = self.new(title)
        z = self.heading(W - 2 * m, title, (30, 26, 24, 22), 1 if self.wide else 2)
        bar = max((1.2 if self.wide else 1.5) * u, self.tall_as(W - 2 * m, title, z, True) + 0.44 * u)
        self.fill(s, 0, 0, W, bar, self.band)
        self.rule(s, 0, bar, W, self.lead["fill"], 0.07)
        self.mid(s, m, 0, W - 2 * m, bar, title, z, "FFFFFF")
        return s, m, bar + 0.5 * u, W - 2 * m, H - bar - 1.0 * u

    def points(self, page):
        if not self.wide:
            return super().points(page)
        u, n, c = self.u, len(page["items"]), self.dk.PP_ALIGN.CENTER
        s, x, y, w, h = self.page(page["title"], self.section(page, 4))
        gap, d = 0.3 * u, 1.5 * u
        bw = (w - gap * (n - 1)) / n
        z = self.size(bw - 0.4 * u, 1.2 * u, [(a, "") for a, _b in page["items"]], 24)[0]
        bar = max(1.0 * u, max(self.tall_as(bw - 0.4 * u, a, z, True) for a, _b in page["items"]) + max(0.36 * u, 0.3))
        bz = self.fit(bw - 0.6 * u, h - bar - d - 0.7 * u, [b for _a, b in page["items"]], 19)
        t = max(self.tall_as(bw - 0.6 * u, b, bz) for _a, b in page["items"])
        top = y + bar + (h - bar - d - 0.4 * u - t) / 2
        for i, ((a, b), k) in enumerate(zip(page["items"], self.kinds)):
            bx = x + i * (bw + gap)
            self.fill(s, bx, y, bw, h, self.sch["panel"])
            self.fill(s, bx, y, bw, bar, k["fill"])
            self.mid(s, bx + 0.2 * u, y, bw - 0.4 * u, bar, a, z, self.on, align=c)
            self.mark(s, bx + (bw - d) / 2, top, d, page, i, k["disc"])
            self.put(s, bx + 0.3 * u, top + d + 0.4 * u, bw - 0.6 * u, b, bz, self.on, align=c)

    def steps(self, page):
        if not self.wide:
            return super().steps(page)
        dk, u, n, c = self.dk, self.u, len(page["items"]), self.dk.PP_ALIGN.CENTER
        s, x, y, w, h = self.page(page["title"], self.section(page, 5))
        gap, d = 0.3 * u, 0.95 * u
        bw = (w - gap * (n - 1)) / n
        z = self.size(bw - 0.4 * u, h - d - 0.9 * u, page["items"], 24)
        self.link(s, x + (bw - d) / 2, y, bw + gap, d, n, self.lead["fill"])
        by = y + d + 0.35 * u
        for i, item in enumerate(page["items"]):
            bx = x + i * (bw + gap)
            self.number(s, bx + (bw - d) / 2, y, d, i, self.deep)
            self.fill(s, bx, by, bw, y + h - by, self.sch["panel"])
            self.rule(s, bx, by, bw, self.lead["fill"], 0.07)
            self.pair(s, bx + 0.2 * u, by, bw - 0.4 * u, y + h - by, item, z, self.on, align=c, row=page["items"])

    def chart(self, page, source):
        u, say = self.u, str(page.get("takeaway") or "")
        s, x, y, w, h = self.page(page["title"], self.section(page))
        strip = max(0.9 * u, self.tall_as(w - 0.8 * u, say, 22, True) + 0.4 * u) if say else 0
        self.graph(s, x, y - 0.1 * u, w, h - strip - (0.15 * u if say else 0) + 0.1 * u, page, source)
        if say:
            self.fill(s, x, y + h - strip + 0.1 * u, w, strip, self.lead["field"])
            self.fill(s, x, y + h - strip + 0.1 * u, 0.12 * u, strip, self.deep)
            self.mid(s, x + 0.4 * u, y + h - strip + 0.1 * u, w - 0.8 * u, strip, say, 22, self.on)


class _Sidebar(_Form):
    fits = "a course, a training, a handbook, any long deck: the contents stay in sight on every page, the current one lit"
    needs_nav = True

    def section_name(self, s, *a):
        """A name in the contents. It may read the same as the page's title ("Conclusion"), and is not that title."""
        due, self.due = self.due, (None, None)
        self.mid(s, *a)
        self.due = due

    def cover(self, words):
        if not self.wide:
            return super().cover(words)
        s, m, W, H, u = self.new(words["title"])
        side, n = 0.36 * W, len(self.sections)
        self.fill(s, 0, 0, side, H, self.solid)
        row = min(1.15 * u, 0.8 * H / n)
        top = (H - n * row) / 2
        for i, name in enumerate(self.sections):
            self.mid(s, 0.55 * u, top + i * row, 0.7 * u, row, str(i + 1), 26, self.glow)
            self.section_name(s, 1.3 * u, top + i * row, side - 1.7 * u, row, name, 22, "FFFFFF")
            if i:
                self.hair(s, 0.6 * u, top + i * row, side - 1.2 * u, self.sch["ink_soft"])
        x, tw = side + 0.8 * u, W - side - 1.6 * u
        z = self.heading(tw, words["title"], (50, 44, 38), 4)
        t = self.tall_as(tw, words["title"], z, True)
        b = self.put(s, x, (H - t) / 2 - 0.4 * u, tw, words["title"], z, bold=True, face=self.head)
        self.put(s, x, b + 0.3 * u, tw, words["subtitle"], 20, self.dk.MUTE)

    def page(self, title, at=0, gap=0.3):
        s, m, W, H, u = self.new(title)
        n = len(self.sections)
        if not self.wide:
            return self.strip(s, title, at, self.sch["panel"], self.dk.MUTE)
        side, now = 0.225 * W, self.lit(at)
        self.fill(s, 0, 0, side, H, self.sch["panel"])
        row = min(0.95 * u, 0.84 * H / n)
        for i, name in enumerate(self.sections):
            yy, on = 0.62 * u + i * row, i == now
            if on:
                self.fill(s, 0, yy, side, row, self.lead["fill"])
            self.section_name(s, 0.4 * u, yy, side - 0.6 * u, row, name, 17, self.on if on else self.sch["muted"], on)
        x, w = side + 0.65 * u, W - side - 1.3 * u
        top = self.put(s, x, 0.62 * u, w, title, self.heading(w, title), bold=True, face=self.head) + 0.4 * u
        return s, x, top, w, H - top - 0.62 * u

    def strip(self, s, title, at, ground, quiet):
        """The sections in one row along the top edge, the current one lit."""
        m, W, H, u, n = 0.075 * self.W, self.W, self.H, self.u, len(self.sections)
        tall, cw, now = 0.62 * u, (W - 2 * m) / n, self.lit(at)
        self.fill(s, 0, 0, W, tall, ground)
        z = next((z for z in (16, 14, 12) if all(self.tall_as(cw - 0.2 * u, a, z, True) < 1.5 * self.tall_as(99, a, z, True) for a in self.sections)), 12)
        for i, name in enumerate(self.sections):
            on = i == now
            if on:
                self.fill(s, m + i * cw, 0, cw, tall, self.lead["fill"])
            self.section_name(s, m + i * cw + 0.1 * u, 0, cw - 0.2 * u, tall, name, z, self.on if on else quiet, on, self.dk.PP_ALIGN.CENTER)
        top = self.put(s, m, tall + 0.45 * u, W - 2 * m, title, self.heading(W - 2 * m, title), bold=True, face=self.head) + 0.35 * u
        return s, m, top, W - 2 * m, H - top - 0.6 * u

    def points(self, page):
        if not self.wide:
            return super().points(page)
        u, n = self.u, len(page["items"])
        s, x, y, w, h = self.page(page["title"], self.section(page, 4))
        gap = 0.22 * u
        bh = (h - gap * (n - 1)) / n
        d = min(1.15 * u, 0.62 * bh)
        z = self.size(w - d - 1.1 * u, bh - max(0.24 * u, 0.18), page["items"])
        for i, (item, k) in enumerate(zip(page["items"], self.kinds)):
            by = y + i * (bh + gap)
            self.block(s, x, by, w, bh, k["fill"])
            self.mark(s, x + 0.35 * u, by + (bh - d) / 2, d, page, i, k["disc"])
            self.pair(s, x + d + 0.75 * u, by, w - d - 1.1 * u, bh, item, z, self.on)

    def steps(self, page):
        if not self.wide:
            return super().steps(page)
        u, n = self.u, len(page["items"])
        s, x, y, w, h = self.page(page["title"], self.section(page, 5))
        row, d = h / n, 0.72 * self.u
        z = self.size(w - d - 0.5 * u, row - 0.05 * u, page["items"], 24)
        self.link(s, x, y + (row - d) / 2, row, d, n, self.lead["fill"], 0.06, down=True)
        for i, item in enumerate(page["items"]):
            self.number(s, x, y + i * row + (row - d) / 2, d, i, self.deep)
            self.pair(s, x + d + 0.45 * u, y + i * row, w - d - 0.5 * u, row, item, z, soft=self.dk.MUTE)

    def chart(self, page, source):
        u, say = self.u, str(page.get("takeaway") or "")
        s, x, y, w, h = self.page(page["title"], self.section(page))
        t = self.tall_as(w - 0.7 * u, say, 22, True) + 0.44 * u if say else 0
        self.graph(s, x, y, w, h - t - (0.2 * u if say else 0), page, source)
        if say:
            self.block(s, x, y + h - t, w, t, self.lead["wash"])
            self.mid(s, x + 0.35 * u, y + h - t, w - 0.7 * u, t, say, 22, self.deep)


class _Tabs(_Sidebar):
    fits = "a thesis defence, a conference or journal-club talk with fixed parts: the parts run along the top, the page says a finding and shows it"

    def cover(self, words):
        s, m, W, H, u = self.new(words["title"])
        c, tw, band = self.dk.PP_ALIGN.CENTER, W - 2.6 * m, 0.9 * u
        self.fill(s, 0, 0, W, 0.42 * u, self.solid)
        self.fill(s, 0, H - band, W, band, self.solid)
        self.to_the_foot(s)
        n, cw = len(self.sections), (W - 2 * m) / len(self.sections)
        for i, name in enumerate(self.sections):
            self.section_name(s, m + i * cw + 0.1 * u, H - band, cw - 0.2 * u, band, name, 17 if self.wide else 16, "FFFFFF", False, c)
        z = self.heading(tw, words["title"], (48, 42, 36), 3)
        t = self.tall_as(tw, words["title"], z, True)
        top = (H - band + 0.42 * u - t - 1.1 * u) / 2
        b = self.put(s, 1.3 * m, top, tw, words["title"], z, bold=True, face=self.head, align=c)
        self.rule(s, W / 2 - 0.7 * u, b + 0.3 * u, 1.4 * u, self.accent, 0.06)
        self.put(s, 1.3 * m, b + 0.6 * u, tw, words["subtitle"], 20, self.dk.MUTE, align=c)

    def page(self, title, at=0, gap=0.3):
        return self.strip(self.new(title)[0], title, at, self.solid, "FFFFFF" if self.solid == self.deep else "DDE3E8")

    def points(self, page):
        if not self.wide:
            return Structured.points(self, page)
        u, n = self.u, len(page["items"])
        s, x, y, w, h = self.page(page["title"], self.section(page, 4))
        gap = 0.18 * u
        bh, lw = (h - gap * (n - 1)) / n, 0.40 * w
        d = min(0.95 * u, 0.6 * bh)
        z = self.size(lw - d - 0.9 * u, bh - 0.2 * u, [(a, "") for a, _b in page["items"]], 26)[0]
        bz = self.fit(w - lw - 0.8 * u, bh - 0.2 * u, [b for _a, b in page["items"]], 20)
        for i, ((a, b), k) in enumerate(zip(page["items"], self.kinds)):
            by = y + i * (bh + gap)
            self.fill(s, x, by, lw, bh, k["fill"])
            self.fill(s, x + lw, by, w - lw, bh, self.sch["panel"])
            self.mark(s, x + 0.35 * u, by + (bh - d) / 2, d, page, i, k["disc"])
            self.mid(s, x + d + 0.6 * u, by, lw - d - 0.8 * u, bh, a, z, self.on)
            self.mid(s, x + lw + 0.4 * u, by, w - lw - 0.8 * u, bh, b, bz, self.on, False)

    def steps(self, page):
        if not self.wide:
            return Structured.steps(self, page)
        dk, u, n = self.dk, self.u, len(page["items"])
        s, x, y, w, h = self.page(page["title"], self.section(page, 5))
        gap = min(0.62 * u, 0.055 * self.W)
        bw = (w - gap * (n - 1)) / n
        z = self.size(bw - 0.4 * u, 0.62 * h - 1.0 * u, page["items"], 24)
        bh = max(self.pair_h(bw - 0.4 * u, i, z) for i in page["items"]) + 1.35 * u
        by = y + max(0, 0.42 * (h - bh))
        for i, item in enumerate(page["items"]):
            bx = x + i * (bw + gap)
            dk.box(s, bx, by, bw, bh, fill="FFFFFF", line=self.lead["mark"], line_w=1.75, round=True, r=0.12 * u)
            self.number(s, bx + 0.2 * u, by + 0.22 * u, 0.62 * u, i, self.deep)
            self.pair(s, bx + 0.2 * u, by + 1.05 * u, bw - 0.4 * u, bh - 1.2 * u, item, z, self.on, at=0)
            if i < n - 1:
                dk.arrow(s, bx + bw + 0.12 * gap, by + bh / 2 - 0.17 * u, 0.76 * gap, 0.34 * u, dk._as_rgb(self.lead["mark"]), "right")

    def chart(self, page, source):
        u, say = self.u, str(page.get("takeaway") or "")
        s, x, y, w, h = self.page(page["title"], self.section(page))
        b = self.put(s, x, y - 0.12 * u, w, say, 22, self.strong, True, self.head) + 0.15 * u if say else y
        self.graph(s, x, b, w, y + h - b, page, source)


class _Table(_Form):
    fits = "a status review, a tracking or compliance report, options held against the same criteria: everything in ruled rows, the figures printed beside the chart"

    def cover(self, words):
        s, m, W, H, u = self.new(words["title"])
        tw, n = 0.8 * W - m, len(self.titles)
        lines = max(self.tall_as(W - 2 * m - 1.3 * u, a, 20 if self.wide else 18) for a in self.titles) + 0.16 * u
        row = max(min(0.95 * u, (H - 4.1 * u) / n), lines)
        top = H - 0.75 * u - n * row
        z = self.heading(tw, words["title"], (48, 42, 36, 30), 2 if self.wide else 4, top - self.tall_as(tw, words["subtitle"], 20) - 1.45 * u)
        b = self.put(s, m, 0.95 * u, tw, words["title"], z, bold=True, face=self.head)
        self.put(s, m, b + 0.25 * u, tw, words["subtitle"], 20, self.dk.MUTE)
        self.rule(s, m, top, W - 2 * m, self.dk.DEEP, 0.045)
        for i, name in enumerate(self.titles):
            self.mid(s, m + 0.1 * u, top + i * row, 0.9 * u, row, "{:02d}".format(i + 1), 22, self.strong)
            self.mid(s, m + 1.2 * u, top + i * row, W - 2 * m - 1.3 * u, row, name, 20 if self.wide else 18, None, False)
            self.hair(s, m, top + (i + 1) * row, W - 2 * m)

    def page(self, title, at=0, gap=0.3):
        s, x, y, w, h = super().page(title, at, 0.28)
        self.rule(s, x, y, w, self.dk.DEEP, 0.045)
        clear = 0.045 * self.u if self.wide or not gap else 0.25 * self.u
        return s, x, y + clear, w, h - clear

    def points(self, page):
        u, n = self.u, len(page["items"])
        s, x, y, w, h = self.page(page["title"], self.section(page, 4), 0)
        d, lw = min((0.85 if self.wide else 1.1) * u, 0.6 * h / n), 0.31 * w
        most = 0 if self.wide else max(self.tall_as(w - d - 0.75 * u, a, 24, True) + self.tall_as(w - d - 0.75 * u, b, 20) for a, b in page["items"]) + 0.5 * u
        row = min(h / n, max(2.1 * u if self.wide else 4.9 * u, most))
        z = self.size(lw - 0.2 * u, row - 0.2 * u, [(a, "") for a, _b in page["items"]], 24)[0]
        bz = self.fit(x + w - (x + d + 0.55 * u) - lw - 0.2 * u, row - 0.2 * u, [b for _a, b in page["items"]], 20)
        both = self.size(w - d - 0.75 * u, row - 0.2 * u, page["items"], 24 if row < 2.6 * u else 28)
        for i, ((a, b), k) in enumerate(zip(page["items"], self.kinds)):
            yy, cx, ink = y + i * row, x + d + 0.55 * u, None if i % 2 else self.on
            if i % 2 == 0:
                self.fill(s, x, yy, w, row, self.sch["panel"])
            self.mark(s, x + 0.2 * u, yy + (row - d) / 2, d, page, i, k["disc"])
            if self.wide:
                self.mid(s, cx, yy, lw - 0.2 * u, row, a, z, ink)
                self.mid(s, cx + lw, yy, x + w - cx - lw - 0.2 * u, row, b, bz, ink, False)
            else:
                self.pair(s, cx, yy, w - d - 0.75 * u, row, (a, b), both, ink)
            self.hair(s, x, yy + row, w)

    def steps(self, page):
        if not self.wide:
            return super().steps(page)
        u, n = self.u, len(page["items"])
        s, x, y, w, h = self.page(page["title"], self.section(page, 5))
        cw, bar = w / n, 0.95 * u
        z = self.size(cw - 0.5 * u, h - bar - 0.8 * u, page["items"], 24)
        head = max(self.tall_as(cw - 0.5 * u, a, z[0], True) for a, _b in page["items"]) + 0.5 * u
        body = min(h, bar + head + max(self.tall_as(cw - 0.5 * u, b, z[1] + 1) for _a, b in page["items"]) + 1.5 * u)
        self.fill(s, x, y, w, bar, self.band)
        self.fill(s, x, y + bar, w, head, self.sch["panel"])
        for i, (a, b) in enumerate(page["items"]):
            cx = x + i * cw
            self.mid(s, cx + 0.25 * u, y, cw - 0.5 * u, bar, str(i + 1), 30, "FFFFFF")
            self.mid(s, cx + 0.25 * u, y + bar, cw - 0.4 * u, head, a, z[0], self.on)
            self.put(s, cx + 0.25 * u, y + bar + head + 0.28 * u, cw - 0.5 * u, b, z[1] + 1)
            if i:
                self.dk.overlap_intent(self.hair(s, cx, y + bar, 0, h=body - bar), "the column's edge runs through its head and its words")
        self.rule(s, x, y + body, w, self.dk.DEEP, 0.03)

    def chart(self, page, source):
        u, say, dk = self.u, str(page.get("takeaway") or ""), self.dk
        cats, series = page["categories"], page["series"]
        if not self.wide or len(cats) > 8 or len(series) > 3:
            return super().chart(page, source)
        s, x, y, w, h = self.page(page["title"], self.section(page))
        tw = min(0.42, 0.2 + 0.09 * len(series)) * w
        self.graph(s, x, y + 0.2 * u, w - tw - 0.4 * u, h - 0.2 * u, page, source)
        tx, fmt = x + w - tw, value_fmt(page)
        low = self.tall_as(tw - 0.4 * u, say, 20, True) + 0.4 * u if say else 0
        row = min(0.5 * u, (h - 0.4 * u - low) / (len(cats) + 1))
        first = min(0.42 * tw, max(0.9 * u, max(self.wide_as(str(c), 15) for c in cats) + 0.25 * u))
        rows = [[""] + [str(name) for name, _v in series]] + [
            [str(c)] + ["–" if v[i] is None else format(v[i], ",.0f") if fmt else dk._fmt_value("{:g}", v[i]) for _n, v in series] for i, c in enumerate(cats)]
        z = next((z for z in (15, 14, 12) if all(self.wide_as(str(n), z) < (tw - first) / len(series) - 0.25 * u for n, _v in series)), 11)
        dk.table(s, tx, y + 0.2 * u, tw, rows, col_w=[first] + [(tw - first) / len(series)] * len(series), numeric_cols=range(1, len(series) + 1),
                 size=z * u, row_h=row, head_c=dk.DEEP, body_c=dk.DEEP, rule_c=dk._as_rgb(self.sch["line"]))
        if say:
            self.fill(s, tx, y + h - low, tw, low, self.lead["field"])
            self.mid(s, tx + 0.2 * u, y + h - low, tw - 0.4 * u, low, say, 20, self.on)


class _Bento(_Form):
    fits = "a product update, a launch, a roadmap, a team's highlights: tiles of unequal size, the claim in the one strong tile"

    def tiles(self, title):
        s, _m, W, H, u = self.new(title)
        self.ground(s, self.floor)
        return s, 0.42 * u, 0.2 * u, W, H, u

    def tile(self, s, x, y, w, h, fill="FFFFFF"):
        self.dk.box(s, x, y, w, h, fill=fill, round=True, r=0.24 * self.u)

    def claim(self, s, x, y, w, h, words, sizes=(40, 36, 32, 28, 24)):
        self.tile(s, x, y, w, h, self.lead["fill"])
        p = 0.42 * self.u
        self.mid(s, x + p, y, w - 2 * p, h, words, self.heading(w - 2 * p, words, sizes, 4, h - 0.5 * self.u), self.on)

    def item(self, s, x, y, w, h, page, i, z, row=()):
        """The mark at the head of the tile, the words at its foot; beside each other in a low tile."""
        u, p, k = self.u, 0.36 * self.u, self.kinds[i]
        self.tile(s, x, y, w, h, k["fill"])
        d, left = min((1.1 if h < 4.5 * u else 1.9) * u, h - 2 * p, 0.46 * w), h - 2 * p - 0.2 * u - self.pair_h(w - 2 * p, page["items"][i], z)
        if left >= min(d, 0.62 * u if w < 4 * u else d):
            d = min(d, left)
            self.mark(s, x + p, y + p, d, page, i, k["disc"])
            self.pair(s, x + p, y + p, w - 2 * p, h - 2 * p, page["items"][i], z, self.on, at=1, row=row)
        else:
            d = min(d if self.wide else min(1.1 * u, 0.62 * h), max(0.6 * u, w - 2 * p - 2.2 * u))      # a narrow tile: the words before the mark
            self.mark(s, x + p, y + (h - d) / 2, d, page, i, k["disc"])
            self.pair(s, x + p + d + 0.25 * u, y, w - 2 * p - d - 0.25 * u, h, page["items"][i], z, self.on)

    def cover(self, words):
        s, m, g, W, H, u = self.tiles(words["title"])
        page = words["points"]
        n, low = len(page["items"]), (0.27 if self.wide else 0.42) * H
        self.tile(s, m, m, W - 2 * m, H - 2 * m - g - low, self.lead["fill"])
        x, tw, room = m + 0.6 * u, W - 2 * m - 1.2 * u, H - 2 * m - g - low
        t = self.tall_as(tw, words["subtitle"], 22)
        z = self.heading(tw, words["title"], (60, 54, 48, 42, 36), 2 if self.wide else 4, room - t - 1.2 * u)
        self.put(s, x, m + 0.55 * u, tw, words["title"], z, self.on, True, self.head)
        self.put(s, x, m + room - 0.42 * u - t, tw, words["subtitle"], 22, self.on)
        cols = n if self.wide else 1
        tall, wide = (low - g * (n - 1)) / n if cols == 1 else low, (W - 2 * m - g * (cols - 1)) / cols
        for i, (a, _b) in enumerate(page["items"]):
            bx, by = m + (i * (wide + g) if cols > 1 else 0), H - m - low + (0 if cols > 1 else i * (tall + g))
            self.tile(s, bx, by, wide, tall, self.kinds[i]["fill"])
            d = min(0.9 * u, 0.6 * tall)
            self.mark(s, bx + 0.28 * u, by + (tall - d) / 2, d, page, i, self.kinds[i]["disc"])
            room = wide - d - 0.62 * u
            self.mid(s, bx + d + 0.46 * u, by, room, tall, a, self.size(room, tall, [(q, "") for q, _r in page["items"]], 24, 3)[0], self.on)

    def page(self, title, at=0, gap=0.3):
        s, m, g, W, H, u = self.tiles(title)
        z = self.heading(W - 2 * m - 0.9 * u, title, (32, 28, 24), 2)
        t = self.tall_as(W - 2 * m - 0.9 * u, title, z, True) + 0.6 * u
        self.claim(s, m, m, W - 2 * m, t, title, (z,))
        return s, m, m + t + g, W - 2 * m, H - 2 * m - t - g

    @in_its_frame
    def points(self, page):
        s, m, g, W, H, u = self.tiles(page["title"])
        n, w, h = len(page["items"]), W - 2 * m, H - 2 * m
        if self.wide:
            lw, top, half = 0.64 * w, 0.42 * h, (0.64 * w - g) / 2
            rx, rw, low, by = m + lw + g, w - lw - g, h - top - g, m + top + g
            cells = {2: [(m, by, lw, low), (rx, m, rw, h)], 3: [(m, by, half, low), (m + half + g, by, half, low), (rx, m, rw, h)],
                     4: [(m, by, half, low), (m + half + g, by, half, low), (rx, m, rw, top), (rx, by, rw, low)]}[n]
            self.claim(s, m, m, lw, top, page["title"])
        else:
            top = 0.2 * h
            each = (h - top - g * n) / n
            cells = [(m, m + top + g + i * (each + g), w, each) for i in range(n)]
            self.claim(s, m, m, w, top, page["title"])
        sides = [(c[2] - 0.72 * u, c[3] - 0.72 * u) if self.wide or c[3] > 2.4 * u else         # a low tile: the words beside the mark
                 (c[2] - 0.97 * u - min(1.1 * u, 0.62 * c[3]), c[3] - 0.3 * u) for c in cells]
        z = min(self.size(a, b - 1.3 * u if b > 2.6 * u else b, [i]) for (a, b), i in zip(sides, page["items"]))
        for i, c in enumerate(cells):
            foot = [j for j, o in enumerate(cells) if self.wide and o[1] + o[3] == c[1] + c[3] and o[2] <= c[2] + 0.5 * u]
            self.item(s, *c, page, i, z, [page["items"][j] for j in foot])

    @in_its_frame
    def steps(self, page):
        s, m, g, W, H, u = self.tiles(page["title"])
        n, w, h = len(page["items"]), W - 2 * m, H - 2 * m
        lw, top = (0.33 * w, 0) if self.wide else (w, 0.18 * h)
        self.claim(s, m, m, lw, top or h, page["title"], (36, 32, 28, 24))
        x, rw, y = (m + lw + g, w - lw - g, m) if self.wide else (m, w, m + top + g)
        each = (h - (y - m) - g * (n - 1)) / n
        z = self.size(rw - 2.1 * u, each - 0.2 * u, page["items"])
        for i, item in enumerate(page["items"]):
            yy = y + i * (each + g)
            self.tile(s, x, yy, rw, each)
            self.mid(s, x + 0.4 * u, yy, 1.1 * u, each, str(i + 1), 54 if each > 1.5 * u else 40, self.deep)
            self.pair(s, x + 1.6 * u, yy, rw - 2.0 * u, each, item, z, self.on)

    @in_its_frame
    def chart(self, page, source):
        s, m, g, W, H, u = self.tiles(page["title"])
        w, h, say = W - 2 * m, H - 2 * m, str(page.get("takeaway") or "")
        lw, top = (0.68 * w, 0.24 * h) if self.wide else (w, 0.16 * h)
        low = 0 if self.wide or not say else 0.18 * h
        lw = lw if say or not self.wide else w
        self.claim(s, m, m, lw, top, page["title"], (32, 28, 24))
        self.tile(s, m, m + top + g, lw, h - top - g - (low + g if low else 0), self.tray)
        self.graph(s, m + 0.35 * u, m + top + g + 0.25 * u, lw - 0.7 * u, h - top - g - (low + g if low else 0) - 0.45 * u, page, source)
        if say:
            bx, by, bw, bh = (m + lw + g, m, w - lw - g, h) if self.wide else (m, m + h - low, w, low)
            self.tile(s, bx, by, bw, bh, self.solid)
            self.mid(s, bx + 0.4 * u, by, bw - 0.8 * u, bh, say, self.heading(bw - 0.8 * u, say, (32, 28, 24, 22), 6, bh - 0.6 * u), "FFFFFF")


class _Quad(_Form):
    fits = "a one-page project brief, a funding or research proposal, a SWOT: four fields in one view, read in any order"

    def cells(self, n):
        """The page as a grid of n fields, edge to edge."""
        g, m, cols = 0.12 * self.u, 0.42 * self.u, (3 if n > 4 and self.wide else 2)
        rows = -(-n // cols)
        cw, ch = (self.W - 2 * m - g * (cols - 1)) / cols, (self.H - 2 * m - g * (rows - 1)) / rows
        return [(m + (i % cols) * (cw + g), m + (i // cols) * (ch + g), cw, ch) for i in range(n)]

    def cover(self, words):
        s, _m, W, H, u = self.new(words["title"])
        page = words["points"]
        n, c = len(page["items"]), self.dk.PP_ALIGN.CENTER
        fills = ([k["fill"] for k in self.kinds[:n]] + [self.lead["fill"], self.lead["field"]])[:4]
        w, h = (0.66 * W, 0.5 * H) if self.wide else (0.8 * W, 0.36 * H)
        x, y, d = (W - w) / 2, (H - h) / 2, 1.0 * u
        for i, f in enumerate(fills):
            qx, qy = i % 2 * W / 2, i // 2 * H / 2
            self.fill(s, qx, qy, W / 2, H / 2, f)
            if i < n and (self.pngs(page) or [None] * n)[i]:
                self.mark(s, qx + (W / 2 - d) / 2, (y - d) / 2 if i < 2 else y + h + (H - y - h - d) / 2, d, page, i, self.kinds[i]["disc"])
        self.dk.overlap_intent(self.dk.box(s, x, y, w, h, fill="FFFFFF"), "the title stands where the four fields meet")
        tw = w - 1.0 * u
        z = self.heading(tw, words["title"], (46, 40, 34), 3, h - 1.3 * u)
        t, b = self.tall_as(tw, words["title"], z, True), self.tall_as(tw, words["subtitle"], 20)
        top = y + (h - t - b - 0.22 * u) / 2
        self.put(s, x + 0.5 * u, top, tw, words["title"], z, self.on, True, self.head, c)
        self.put(s, x + 0.5 * u, top + t + 0.22 * u, tw, words["subtitle"], 20, self.sch["muted"], align=c)

    def grid(self, title, n):
        """(slide, the n fields, whether the title has one of its own): an even count puts the title above, an odd one gives it the first field."""
        u = self.u
        if n % 2:
            s, cells = self.new(title)[0], self.cells(n + 1)
            x, y, w, h = cells[0]
            self.fill(s, x, y, w, h, self.solid)
            self.mid(s, x + 0.45 * u, y, w - 0.9 * u, h, title, self.heading(w - 0.9 * u, title, (36, 32, 28, 24), 4, h - 0.5 * u), "FFFFFF")
            return s, cells[1:]
        s, x, y, w, h = self.page(title)
        g, cols = 0.12 * u, 2 if self.wide or n > 2 else 1
        cw, ch = (w - g * (cols - 1)) / cols, (h - g * (n // cols - 1)) / (n // cols)
        return s, [(x + (i % cols) * (cw + g), y + (i // cols) * (ch + g), cw, ch) for i in range(n)]

    def page(self, title, at=0, gap=0.3):
        s, _m, W, H, u = self.new(title)
        m = 0.42 * u
        top = self.put(s, m, 0.45 * u, W - 2 * m, title, self.heading(W - 2 * m, title), bold=True, face=self.head) + 0.3 * u
        return s, m, top, W - 2 * m, H - top - m

    @in_its_frame
    def points(self, page):
        u = self.u
        s, cells = self.grid(page["title"], len(page["items"]))
        d, above = min(1.15 * u, 0.42 * min(c[3] for c in cells)), cells[0][2] < max(4.4 * u, 0.95 * cells[0][3] if self.wide else 0)
        side, down = (0.4 * u, d + 0.7 * u) if above else (d + 0.75 * u, 0)
        z = self.size(cells[0][2] - side - 0.4 * u, cells[0][3] - down - 0.4 * u, page["items"], 28)
        for i, ((x, y, w, h), item, k) in enumerate(zip(cells, page["items"], self.kinds)):
            self.fill(s, x, y, w, h, k["fill"])
            self.mark(s, x + 0.4 * u, y + (0.4 * u if above else (h - d) / 2), d, page, i, k["disc"])
            self.pair(s, x + side, y + down, w - side - 0.4 * u, h - down - 0.3 * u * above, item, z, self.on, at=1 if above else 0.5,
                      row=page["items"] if above else ())

    def steps(self, page):
        u, n = self.u, len(page["items"])
        s, cells = self.grid(page["title"], n)
        side = cells[0][2] - 2.05 * u if n < 5 and self.wide else cells[0][2] - 0.8 * u
        z = self.size(side, cells[0][3] - (0.5 if n < 5 and self.wide else 1.5) * u, page["items"], 28)
        for i, ((x, y, w, h), item) in enumerate(zip(cells, page["items"])):
            self.fill(s, x, y, w, h, self.sch["panel"])
            if n < 5 and self.wide:
                self.mid(s, x + 0.4 * u, y, 1.2 * u, h, str(i + 1), 66, self.deep)
                self.pair(s, x + 1.65 * u, y, side, h, item, z, self.on)
            else:
                self.put(s, x + 0.4 * u, y + 0.2 * u, 1.2 * u, str(i + 1), 44, self.deep, True, self.head)
                self.pair(s, x + 0.4 * u, y + 1.0 * u, side, h - 1.3 * u, item, z, self.on, at=1, row=page["items"])

    @in_its_frame
    def chart(self, page, source):
        say, u = str(page.get("takeaway") or ""), self.u
        if not self.wide or not say:
            return super().chart(page, source)
        s, m, W, H, u = self.new(page["title"])
        m, g = 0.42 * u, 0.12 * u
        rw = 0.33 * (W - 2 * m)
        rx, lw, ch = W - m - rw, W - 2 * m - rw - g, (H - 2 * m - g) / 2
        for y, words, fill, ink in ((m, page["title"], self.solid, "FFFFFF"), (m + ch + g, say, self.lead["fill"], self.on)):
            self.fill(s, rx, y, rw, ch, fill)
            self.mid(s, rx + 0.35 * u, y, rw - 0.7 * u, ch, words, self.heading(rw - 0.7 * u, words, (30, 28, 26, 24, 22), 5, ch - 0.4 * u), ink)
        self.fill(s, m, m, lw, H - 2 * m, self.sch["panel"] if self.tray == "FFFFFF" else self.tray)
        self.graph(s, m + 0.35 * u, m + 0.35 * u, lw - 0.7 * u, H - 2 * m - 0.6 * u, page, source)


class _Statement(_Form):
    fits = "a stage, a pitch, a big room: few words, very large, whole pages of colour; the presenter says the rest"

    def cover(self, words):
        s, m, W, H, u = self.new(words["title"])
        self.ground(s, self.solid)
        tw = W - 2 * m
        g = (0.35 if self.wide else 0.6) * u
        z = self.heading(tw, words["title"], (80, 72, 64, 56, 48, 42), 3 if self.wide else 5, H - 2.85 * u - g)
        t = self.tall_as(tw, words["title"], z, True)
        self.put(s, m, H - 1.4 * u - g - t, tw, words["title"], z, "FFFFFF", True, self.head)
        self.put(s, m, H - 1.4 * u, tw, words["subtitle"], 24, self.glow)

    def page(self, title, at=0, gap=0.3, ground=None):
        s, m, W, H, u = self.new(title)
        if ground:
            self.ground(s, ground)
        ink = "FFFFFF" if ground else None
        top = self.put(s, m, 0.65 * u, W - 2 * m, title, self.heading(W - 2 * m, title, (40, 36, 32, 28)), ink, True, self.head) + 0.4 * u
        return s, m, top, W - 2 * m, H - top - 0.55 * u

    def points(self, page):
        u, n = self.u, len(page["items"])
        s, x, y, w, h = self.page(page["title"], self.section(page, 4))
        row, d = h / n, min(1.15 * u, 0.68 * h / n)
        tx = x + d + 0.4 * u
        lw = 0.42 * w if self.wide else x + w - tx
        z = self.size(lw, row - 0.1 * u, [(a, b if not self.wide else "") for a, b in page["items"]], 40)
        bz = self.fit(x + w - tx - lw - 0.3 * u, row - 0.3 * u, [b for _a, b in page["items"]], 22)
        for i, ((a, b), k) in enumerate(zip(page["items"], self.kinds)):
            yy = y + i * row
            self.mark(s, x, yy + (row - d) / 2, d, page, i, k["disc"])
            if self.wide:
                self.mid(s, tx, yy, lw, row, a, z[0])
                self.mid(s, tx + lw + 0.3 * u, yy, x + w - tx - lw - 0.3 * u, row, b, bz, None, False)
            else:
                self.pair(s, tx, yy, lw, row, (a, b), z)

    @in_its_frame
    def steps(self, page):
        u, n = self.u, len(page["items"])
        s, x, y, w, h = self.page(page["title"], self.section(page, 5), ground=self.solid)
        soft = next(c for c in (self.sch["context"], "FFFFFF") if c == "FFFFFF" or self.dk.contrast_ratio(self.dk._as_rgb(c), self.dk._as_rgb(self.solid)) >= 4.5)
        if self.wide:
            gap = 0.4 * u
            cw = (w - gap * (n - 1)) / n
            z = self.size(cw, h - 1.9 * u, page["items"], 26)
            tall = 1.9 * u + max(self.pair_h(cw, i, z) for i in page["items"])
            top = y + max(0, 0.5 * (h - tall))
            for i, item in enumerate(page["items"]):
                self.put(s, x + i * (cw + gap), top, cw, str(i + 1), 110 if n < 5 else 96, self.glow, True, self.head)
                self.pair(s, x + i * (cw + gap), top + 1.9 * u, cw, h, item, z, "FFFFFF", soft, at=0)
        else:
            row = h / n
            z, big = self.size(w - 1.6 * u, row - 0.2 * u, page["items"], 30), self.fit(1.5 * u, row, ["8"], 80)
            for i, item in enumerate(page["items"]):
                self.mid(s, x, y + i * row, 1.5 * u, row, str(i + 1), big, self.glow)
                self.pair(s, x + 1.6 * u, y + i * row, w - 1.6 * u, row, item, z, "FFFFFF", soft)

    def aside_h(self, w, say):
        return self.tall_as(w, say, self.heading(w, say, (34, 30, 26, 24), 7), True)

    def aside(self, s, x, y, w, say):
        self.put(s, x, y, w, say, self.heading(w, say, (34, 30, 26, 24), 7), self.strong, True, self.head)


class _Split(_Form):
    fits = "a proposal, a company or service introduction, a portfolio: the claim stands in a coloured panel at the left of every page, the matter at its right"

    def cover(self, words):
        s, m, W, H, u = self.new(words["title"])
        page = words["points"]
        x, y, w, h = (0.62 * W, 0, 0.38 * W, H) if self.wide else (0, 0.55 * H, W, 0.45 * H)
        pw, ph = (0.62 * W, H) if self.wide else (W, 0.55 * H)
        self.fill(s, 0, 0, pw, ph, self.band)
        tw = pw - 1.7 * u
        z = self.heading(tw, words["title"], (54, 48, 42, 36), 4, ph - 2.4 * u)
        t, b = self.tall_as(tw, words["title"], z, True), self.tall_as(tw, words["subtitle"], 20)
        top = (ph - t - b - 0.3 * u) / 2
        self.put(s, 0.85 * u, top, tw, words["title"], z, "FFFFFF", True, self.head)
        self.put(s, 0.85 * u, top + t + 0.3 * u, tw, words["subtitle"], 20, "FFFFFF")
        n = len(page["items"])
        row = min(1.25 * u, 0.86 * h / n)
        top, z = y + (h - n * row) / 2, self.size(w - 1.5 * u, row, [(a, "") for a, _b in page["items"]], 24)[0]
        for i, (a, _b) in enumerate(page["items"]):
            self.mid(s, x + 0.75 * u, top + i * row, w - 1.5 * u, row, a, z)
            if i:
                self.hair(s, x + 0.75 * u, top + i * row, w - 1.5 * u)

    def page(self, title, at=0, gap=0.3):
        s, _m, W, H, u = self.new(title)
        if self.wide:
            self.pane = (0, 0, 0.33 * W, H)
            room = (0.33 * W + 0.7 * u, 0.7 * u, 0.67 * W - 1.4 * u, H - 1.4 * u)
        else:
            self.pane = (0, 0, W, 0.2 * H)
            room = (0.7 * u, 0.2 * H + 0.5 * u, W - 1.4 * u, 0.8 * H - 1.1 * u)
        x, y, w, h = self.pane
        self.fill(s, x, y, w, h, self.band)
        z = self.heading(w - (1.1 if self.wide else 1.4) * u, title, (36, 32, 28, 24), 6, 0.62 * h)
        if self.wide:
            self.put(s, 0.55 * u, 0.7 * u, w - 1.1 * u, title, z, "FFFFFF", True, self.head)
        else:
            self.mid(s, 0.7 * u, y, w - 1.4 * u, h, title, z, "FFFFFF")
        return (s,) + room

    def points(self, page):
        u, n = self.u, len(page["items"])
        s, x, y, w, h = self.page(page["title"], self.section(page, 4))
        row, d = h / n, min(1.25 * u, 0.62 * h / n)
        z = self.size(w - d - 0.5 * u, row - 0.3 * u, page["items"], 28)
        for i, (item, k) in enumerate(zip(page["items"], self.kinds)):
            self.mark(s, x, y + i * row + (row - d) / 2, d, page, i, k["disc"])
            self.pair(s, x + d + 0.45 * u, y + i * row, w - d - 0.5 * u, row, item, z, soft=self.dk.MUTE)
            if i:
                self.hair(s, x, y + i * row, w)

    def steps(self, page):
        u, n = self.u, len(page["items"])
        s, x, y, w, h = self.page(page["title"], self.section(page, 5))
        if n % 2 or not self.wide:                              # an odd number in rows, the number beside its words
            row = h / n
            z = self.size(w - 1.5 * u, row - 0.24 * u, page["items"], 28)
            for i, item in enumerate(page["items"]):
                self.rule(s, x, y + i * row, w, self.lead["mark"], 0.035)
                self.mid(s, x, y + i * row, 1.3 * u, row, str(i + 1), 66 if row > 1.5 * u else 54, self.strong)
                self.pair(s, x + 1.5 * u, y + i * row, w - 1.5 * u, row, item, z, soft=self.dk.MUTE)
            return
        rows, gx = -(-n // 2), 0.6 * u
        cw, row = (w - gx) / 2, h / rows
        z = self.size(cw, row - 1.35 * u, page["items"], 26)
        for i, item in enumerate(page["items"]):
            cx, yy = x + i % 2 * (cw + gx), y + i // 2 * row
            self.rule(s, cx, yy, cw, self.lead["mark"], 0.035)
            self.put(s, cx, yy + 0.12 * u, cw, str(i + 1), 44, self.strong, True, self.head)
            self.pair(s, cx, yy + 0.95 * u, cw, row - 1.1 * u, item, z, soft=self.dk.MUTE, at=0)

    @in_its_frame
    def chart(self, page, source):
        u, say = self.u, str(page.get("takeaway") or "")
        s, x, y, w, h = self.page(page["title"], self.section(page))
        px, _py, pw, ph = self.pane
        if say and self.wide:
            z = self.heading(pw - 1.1 * u, say, (24, 22, 20), 7)
            t = self.tall_as(pw - 1.1 * u, say, z, True)
            self.rule(s, 0.55 * u, ph - 0.95 * u - t, 0.9 * u, self.lead["fill"], 0.045)
            self.put(s, 0.55 * u, ph - 0.7 * u - t, pw - 1.1 * u, say, z, "FFFFFF", True, self.head)
        low = self.tall_as(w, say, 22, True) + 0.3 * u if say and not self.wide else 0
        self.graph(s, x, y, w, h - low, page, source)
        if low:
            self.put(s, x, y + h - low + 0.2 * u, w, say, 22, self.strong, True, self.head)


class _Hub(_Form):
    fits = "one idea and what hangs on it: a platform and its services, a role and its duties, a cause and its effects; parts without an order"

    def cover(self, words):
        s, m, W, H, u = self.new(words["title"])
        page, right = words["points"], self.dk.PP_ALIGN.RIGHT
        if not self.wide:                                        # the disc hangs from the top edge, its parts stand under it
            r, c = 0.72 * W, self.dk.PP_ALIGN.CENTER
            self.disc(s, W / 2, 0.60 * H - r, r, self.solid, "the one idea, cut by the edge of the page")
            tw, n = 0.78 * W, len(page["items"])
            z = self.heading(tw, words["title"], (50, 44, 38, 34), 5, 0.32 * H)
            t, b = self.tall_as(tw, words["title"], z, True), self.tall_as(tw, words["subtitle"], 20)
            top = max(0.6 * u, (0.56 * H - t - b - 0.3 * u) / 2)
            self.put(s, 0.11 * W, top, tw, words["title"], z, "FFFFFF", True, self.head, c)
            self.put(s, 0.11 * W, top + t + 0.3 * u, tw, words["subtitle"], 20, self.glow, align=c)
            row = min(1.3 * u, 0.34 * H / n)
            d = min(0.9 * u, 0.84 * row)
            for i, ((a, _b), k) in enumerate(zip(page["items"], self.kinds)):
                yy = 0.63 * H + i * row
                self.mark(s, 0.16 * W, yy + (row - d) / 2, d, page, i, k["disc"])
                self.mid(s, 0.16 * W + d + 0.3 * u, yy, 0.74 * W - d - 0.3 * u, row, a, 24)
            return
        n, cx, cy, r = len(page["items"]), 0.72 * W, 0.5 * H, min(0.61 * H, 0.42 * W)
        self.disc(s, cx, cy, r, self.solid, "the one idea, cut by the edge of the page; its parts sit on the rim")
        x, row, d = cx - 0.68 * r, min(1.9 * u, 0.84 * H / n), 1.25 * u
        tw = W - x - 0.6 * u
        z = self.heading(tw, words["title"], (50, 44, 38, 34), 4)
        t, b = self.tall_as(tw, words["title"], z, True), self.tall_as(tw, words["subtitle"], 20)
        top = (H - t - b - 0.3 * u) / 2
        self.put(s, x, top, tw, words["title"], z, "FFFFFF", True, self.head)
        self.put(s, x, top + t + 0.3 * u, tw, words["subtitle"], 20, self.glow)
        near = cx - r - d / 2 - 0.25 * u
        zz = self.size(near - 0.5 * u, row - 0.2 * u, [(a, "") for a, _b in page["items"]], 24)[0]
        for i, ((a, _b), k) in enumerate(zip(page["items"], self.kinds)):
            my = cy + (i - (n - 1) / 2.0) * row
            mx = cx - math.sqrt(r * r - (my - cy) ** 2)
            self.mark(s, mx - d / 2, my - d / 2, d, page, i, k["disc"])
            self.mid(s, 0.5 * u, my - row / 2, mx - d / 2 - 0.75 * u, row, a, zz, align=right)

    def page(self, title, at=0, gap=0.3):
        """The claim in a disc cut by the page's edge; what is left of the page belongs to its parts."""
        s, _m, W, H, u = self.new(title)
        c = self.dk.PP_ALIGN.CENTER
        if self.wide:
            self.at = (0.10 * W, 0.5 * H, 0.54 * H)
            cx, cy, r = self.at
            box = (0.5 * u, cy - 0.6 * r, cx + 0.62 * r - 0.5 * u, 1.2 * r)     # clear of the marks on the rim
            room = (cx + r + 0.5 * u, 0.6 * u, W - cx - r - 1.1 * u, H - 1.2 * u)
        else:
            r = 0.62 * W
            low = min(r, 0.35 * H, H - 0.75 * W)                 # how far down the disc comes. On a shorter page it hangs higher and
            if low < r:                                          # is wider: 0.84 of the page at four fifths of its depth, so it holds the title
                r = (0.1764 * W * W + 0.04 * low * low) / (0.4 * low)
            self.at = cx, cy, r = 0.5 * W, low - r, r
            box = (0.066 * W, 0.35 * u, 0.868 * W, 0.62 * low) if low >= 0.62 * W else (0.11 * W, 0.3 * u, 0.78 * W, 0.8 * low - 0.3 * u)
            room = (0.7 * u, low + 0.5 * u, W - 1.4 * u, H - low - 1.1 * u)
        self.disc(s, cx, cy, r, self.solid, "the one idea, cut by the edge of the page; its parts sit on the rim")
        x, y, w, h = box
        self.mid(s, x, y, w, h, title, self.heading(w, title, (34, 30, 28, 26, 24, 22, 20), 6, h), "FFFFFF", align=None if self.wide else c)
        return (s,) + room

    @in_its_frame
    def points(self, page):
        if not self.wide:
            return super().points(page)
        u, n = self.u, len(page["items"])
        s, _x, y, _w, h = self.page(page["title"], self.section(page, 4))
        cx, cy, r = self.at
        row, d = h / n, min(1.3 * u, 0.74 * h / n)
        far = cx + r + d / 2 + 0.35 * u
        z = self.size(self.W - far - 0.7 * u, row - 0.2 * u, page["items"], 28)
        for i, (item, k) in enumerate(zip(page["items"], self.kinds)):
            my = y + (i + 0.5) * row
            mx = cx + math.sqrt(max(0, r * r - (my - cy) ** 2))
            self.mark(s, mx - d / 2, my - d / 2, d, page, i, k["disc"])
            self.pair(s, mx + d / 2 + 0.35 * u, my - row / 2, self.W - mx - d / 2 - 1.05 * u, row, item, z, soft=self.dk.MUTE)

    @in_its_frame
    def steps(self, page):
        if not self.wide:
            return super().steps(page)
        dk, u, n, c = self.dk, self.u, len(page["items"]), self.dk.PP_ALIGN.CENTER
        s, x, y, w, h = Structured.page(self, page["title"], self.section(page, 5), 0.4)
        d = min(w / (n - 0.1 * (n - 1)), 3.4 * u)                # each disc reaches a tenth into the next: a chain
        pitch = 0.9 * d
        x += (w - d - pitch * (n - 1)) / 2
        cw = min(pitch, d) - 0.25 * u
        big = min(34, 14 * d / u)                                # the number, and the head in what it leaves of the disc
        under = max(0.36 * d, 0.13 * d + self.tall_as(d, "1", big, True))
        z = self.size(0.72 * d, min(0.52 * d, 0.88 * d - under), [(a, "") for a, _b in page["items"]], 24)[0]
        bz = self.fit(cw, h - d - 0.3 * u, [b for _a, b in page["items"]], 18)
        low = max(self.tall_as(cw, b, bz) for _a, b in page["items"])
        top = y + max(0, 0.4 * (h - d - 0.3 * u - low))
        for i in range(n):
            self.disc(s, x + i * pitch + d / 2, top + d / 2, d / 2, self.tone(i, n), "each step reaches into the next", line="FFFFFF", line_w=3)
        for i, (a, b) in enumerate(page["items"]):
            bx = x + i * pitch
            self.put(s, bx, top + 0.13 * d, d, str(i + 1), big, self.on, True, self.head, c)
            self.mid(s, bx + 0.14 * d, top + under, 0.72 * d, max(0.8 * d - under, self.tall_as(0.72 * d, a, z, True)), a, z, self.on, align=c)
            self.put(s, bx + (d - cw) / 2, top + d + 0.3 * u, cw, b, bz, dk.MUTE, align=c)

    def chart(self, page, source):
        u, say = self.u, str(page.get("takeaway") or "")
        s, x, y, w, h = self.page(page["title"], self.section(page))
        t = self.tall_as(w, say, 22, True) + 0.3 * u if say else 0
        self.graph(s, x, y, w, h - t, page, source)
        if say:
            self.put(s, x, y + h - t + 0.2 * u, w, say, 22, self.strong, True, self.head)


class _Stairs(_Form):
    fits = "a growth plan, a roadmap, a maturity path, a career review: each block stands on the one before it"

    def cover(self, words):
        s, m, W, H, u = self.new(words["title"])
        page = words["points"]
        n = len(page["items"])
        lo, hi = ((0.17, 0.52) if self.wide else (0.12, 0.34))
        cw, tw = W / n, (0.70 if self.wide else 0.86) * W - m
        most = 0.42 * H if self.wide else 0.4 * H
        if m + tw > (n - 1) * cw + 0.04 * W:                     # the title runs out over the last step: it ends above it
            most = (1 - hi) * H - 1.45 * u
        z = self.heading(tw, words["title"], (50, 44, 38, 34, 30), 3, most)
        b = self.put(s, m, 0.75 * u, tw, words["title"], z, bold=True, face=self.head) + 0.2 * u
        zz = self.size(cw - 0.5 * u, 0.8 * u, [(a, "") for a, _b in page["items"]], 24)[0]
        low, free = max(lo * H, max(self.tall_as(cw - 0.5 * u, a, zz, True) for a, _b in page["items"]) + 0.45 * u), 0.55 * W if self.wide else tw
        for i, ((a, _b), k) in enumerate(zip(page["items"], self.kinds)):
            tall = low + (hi * H - low) * i / (n - 1.0)
            if tall > H - b - 0.9 * u:
                free = min(free, i * cw - m - 0.2 * u)
            self.fill(s, i * cw, H - tall, cw, tall, k["fill"])
            self.put(s, i * cw + 0.3 * u, H - tall + 0.25 * u, cw - 0.5 * u, a, zz, self.on, True, self.head)
        self.put(s, m, b, free, words["subtitle"], 20, self.dk.MUTE)

    def points(self, page):
        u, n = self.u, len(page["items"])
        s, x, y, w, h = self.page(page["title"], self.section(page, 4), 0.4)
        gap, off = 0.14 * u, (0.085 if self.wide else 0.05) * w
        bh = min((h - gap * (n - 1)) / n, (2.3 if self.wide else 4.7) * u)
        d = min((1.0 if bh < 2.6 * u else 1.25) * u, 0.6 * bh)
        z = self.size(w - off * (n - 1) - d - 1.2 * u, bh - max(0.24 * u, 0.18), page["items"], 26 if bh < 2.6 * u else 28)
        for i, (item, k) in enumerate(zip(page["items"], self.kinds)):
            bx, by, bw = x + i * off, y + i * (bh + gap), w - off * (n - 1)
            self.fill(s, bx, by, bw, bh, k["fill"])
            self.mark(s, bx + 0.35 * u, by + (bh - d) / 2, d, page, i, k["disc"])
            self.pair(s, bx + d + 0.75 * u, by, bw - d - 1.1 * u, bh, item, z, self.on)

    def steps(self, page):
        if not self.wide:
            return super().steps(page)
        u, n = self.u, len(page["items"])
        s, x, y, w, h = self.page(page["title"], self.section(page, 5), 0.2)
        cw = w / n
        z = self.size(cw - 0.4 * u, h, page["items"], 24)
        low = 0.95 * u + max(self.pair_h(cw - 0.4 * u, i, z) for i in page["items"]) + 0.3 * u
        low = min(low, h)
        for i, item in enumerate(page["items"]):
            tall = low + (h - low) * i / (n - 1.0)
            bx, by = x + i * cw, y + h - tall
            self.fill(s, bx, by, cw, tall, self.tone(i, n))
            self.put(s, bx + 0.22 * u, by + 0.14 * u, 1.2 * u, str(i + 1), 40, self.on, True, self.head)
            self.pair(s, bx + 0.22 * u, by + 0.95 * u, cw - 0.4 * u, tall, item, z, self.on, at=0)

    def aside(self, s, x, y, w, say):
        if not self.wide:
            return super().aside(s, x, y, w, say)
        u, foot = self.u, 0.91 * self.H - 0.42 * self.u          # the message stands on the floor of the chart
        z = self.heading(w - 0.5 * u, say, (24, 22, 20), 8)
        t = max(self.tall_as(w - 0.5 * u, say, z, True) + 0.6 * u, 0.5 * (foot - y))
        self.fill(s, x, foot - t, w, t, self.lead["fill"])
        self.put(s, x + 0.25 * u, foot - t + 0.3 * u, w - 0.5 * u, say, z, self.on, True, self.head)


class _House(_Form):
    fits = "a strategy, an annual plan, values: one goal carried by a few pillars that stand on one base"

    def roof(self, s, x, y, w, h, colour, flat=0.0):
        """A gable; `flat` is the share of its width the ridge keeps, so that words find room in it."""
        ridge = [(x + w * (1 - flat) / 2, y), (x + w * (1 + flat) / 2, y)] if flat else [(x + w / 2, y)]
        self.shape(s, [(x, y + h)] + ridge + [(x + w, y + h)], colour)

    def cover(self, words):
        s, m, W, H, u = self.new(words["title"])
        page, c = words["points"], self.dk.PP_ALIGN.CENTER
        n, x, w = len(page["items"]), 0.05 * W, 0.90 * W
        eaves, base = (0.25 if self.wide else 0.17) * H, 0.3 * u
        self.roof(s, x, 0.45 * u, w, eaves - 0.45 * u, self.band)
        ix, iw, low = x + 0.05 * w, 0.90 * w, (0.24 if self.wide else 0.3) * H
        room, b, g = H - 0.45 * u - base - low - eaves, self.tall_as(iw, words["subtitle"], 20), (0.15 if self.wide else 0.3) * u
        z = self.heading(iw, words["title"], (48, 42, 36, 32, 28, 26), 2 if self.wide else 4, room - b - g - 0.3 * u)
        t = self.tall_as(iw, words["title"], z, True)
        top = eaves + (room - t - b - g) / 2
        self.put(s, ix, top, iw, words["title"], z, bold=True, face=self.head, align=c)
        self.put(s, ix, top + t + g, iw, words["subtitle"], 20, self.dk.MUTE, align=c)
        gap, by = 0.3 * u, H - 0.45 * u - base - low
        pw = (iw - gap * (n - 1)) / n
        zz = self.size(pw - 0.3 * u, low * 0.8, [(a, "") for a, _b in page["items"]], 24)[0]
        for i, ((a, _b), k) in enumerate(zip(page["items"], self.kinds)):
            self.fill(s, ix + i * (pw + gap), by, pw, low, k["fill"])
            self.mid(s, ix + i * (pw + gap) + 0.15 * u, by, pw - 0.3 * u, low, a, zz, self.on, align=c)
        self.fill(s, x, H - 0.45 * u - base, w, base, self.band)

    def page(self, title, at=0, gap=0.3):
        s, _m, W, H, u = self.new(title)
        x, w, y = 0.05 * W, 0.90 * W, 0.4 * u
        flat = 0.62 if self.wide else 0.7
        tw = (flat + 0.08) * w
        z = self.heading(tw, title, (30, 28, 26, 24, 22), 2 if self.wide else 3)
        tall = max(1.35 * u, self.tall_as(tw, title, z, True) + 0.65 * u)
        self.roof(s, x, y, w, tall, self.band, flat)
        self.mid(s, x + (w - tw) / 2, y + 0.04 * u, tw, tall, title, z, "FFFFFF", align=self.dk.PP_ALIGN.CENTER)
        self.foot = 0.28 * u
        self.fill(s, x, H - 0.4 * u - self.foot, w, self.foot, self.band)
        top = y + tall + 0.2 * u
        return s, x + 0.04 * w, top, 0.92 * w, H - 0.6 * u - self.foot - top

    def points(self, page):
        if not self.wide:
            return super().points(page)
        u, n, c = self.u, len(page["items"]), self.dk.PP_ALIGN.CENTER
        s, x, y, w, h = self.page(page["title"], self.section(page, 4))
        y, h, gap = y - 0.1 * u, h + 0.3 * u, 0.4 * u if n < 4 else 0.3 * u    # from the eaves down to the base
        pw = min((w - gap * (n - 1)) / n, 4.8 * u)
        x += (w - pw * n - gap * (n - 1)) / 2
        d = min(1.35 * u, 0.32 * h)
        z = self.size(pw - 0.5 * u, h - d - 1.0 * u, page["items"], 26)
        for i, (item, k) in enumerate(zip(page["items"], self.kinds)):
            bx = x + i * (pw + gap)
            self.fill(s, bx, y, pw, h, k["fill"])
            self.mark(s, bx + (pw - d) / 2, y + 0.35 * u, d, page, i, k["disc"])
            self.pair(s, bx + 0.25 * u, y + d + 0.55 * u, pw - 0.5 * u, h - d - 0.85 * u, item, z, self.on, align=c, at=0.3, row=page["items"])

    def steps(self, page):
        if not self.wide:
            return super().steps(page)
        dk, u, n, c = self.dk, self.u, len(page["items"]), self.dk.PP_ALIGN.CENTER
        s, x, y, w, h = self.page(page["title"], self.section(page, 5))
        cw, arrow = w / n, 1.0 * u
        z = self.size(cw - 0.4 * u, h - arrow - 0.5 * u, page["items"], 24)
        ay, tip = y + h - arrow - 0.1 * u, 0.45 * u
        self.shape(s, [(x, ay), (x + w - tip, ay), (x + w, ay + arrow / 2), (x + w - tip, ay + arrow), (x, ay + arrow)], self.lead["fill"])
        for i, item in enumerate(page["items"]):
            cx = x + i * cw
            self.mid(s, cx, ay, cw, arrow, str(i + 1), 34, self.on, align=c)
            self.pair(s, cx + 0.2 * u, y, cw - 0.4 * u, ay - y - 0.1 * u, item, z, soft=dk.MUTE, align=c, at=0.6, row=page["items"])
            if i:
                self.hair(s, cx, y + 0.35 * u, 0, h=ay - y - 0.6 * u)

    @in_its_frame
    def chart(self, page, source):
        u, say, c = self.u, str(page.get("takeaway") or ""), self.dk.PP_ALIGN.CENTER
        s, x, y, w, h = self.page(page["title"], self.section(page))
        t = max(0.62 * u, self.tall_as(w, say, 22, True) + 0.36 * u) if say else 0
        self.graph(s, x, y, w, h - (t + 0.1 * u if say else 0), page, source)
        if say:                                                 # what the figures come to is what the house stands on
            self.fill(s, 0.05 * self.W, self.H - 0.4 * u - self.foot - t, 0.90 * self.W, t, self.lead["fill"])
            self.mid(s, x, self.H - 0.4 * u - self.foot - t, w, t, say, 22, self.on, align=c)


class _Cards(_Form):
    fits = "most occasions and a mixed audience: two to four things of equal weight, one soft card each, and a row of chevrons"


# name -> (its pages, where its cover's and its pages' ink sits: the two tokens the options are compared by)
FORMS = {"cards": (_Cards, "split-vertical", "rail"), "brief": (_Brief, "low-left", "rail"), "report": (_Report, "centred", "band"),
         "sidebar": (_Sidebar, "split-vertical", "rail"), "tabs": (_Tabs, "centred", "band"), "table": (_Table, "low-left", "dashboard"),
         "bento": (_Bento, "low-left", "dashboard"), "quad": (_Quad, "centred", "gallery"), "statement": (_Statement, "full-bleed-type", "statement"),
         "split": (_Split, "split-vertical", "split"), "hub": (_Hub, "split-vertical", "island"), "stairs": (_Stairs, "low-left", "band"),
         "house": (_House, "centred", "island")}


Form = _Form                                                      # what a form written for one deck starts from (option_pages.py --new --like)


def own(d):
    """Whether a direction's form is a file the agent wrote for this deck, not one of FORMS."""
    return str(d.get("form") or "").endswith(".py")


def form_class(d, folder=None):
    """The class that draws a direction's pages: one of FORMS, or `Form` in the file its `form` names. That file stands beside
    directions.json: in `folder`, else where the build script is or runs."""
    form = str(d.get("form") or "cards")
    if form in FORMS:
        return FORMS[form][0]
    here = [Path(folder)] if folder else list(dict.fromkeys(p / q for p in (Path.cwd(), Path(sys.argv[0]).resolve().parent) for q in ("", "_directions")))
    path = next((p / form for p in here if own(d) and Path(form).name == form and (p / form).is_file()), None)
    if path is None:
        raise ValueError("there is no form {!r}. Ready ones: {}. One you wrote is a .py file beside directions.json (looked in: {})".format(
            form, ", ".join(FORMS), ", ".join(map(str, here))))
    spec = importlib.util.spec_from_file_location("form_" + re.sub(r"\W", "_", path.stem), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    made = getattr(mod, "Form", None)
    if not (isinstance(made, type) and issubclass(made, _Form)):
        raise ValueError("{} holds no `class Form(sp.Form)`, with `import structured_pages as sp` above it".format(form))
    return made


def legible(d):
    """The direction with `ink` and `mute` that can be read on its `bg`: its own where they can, else ones that do; and an accent that
    parts from a page of the same colour. So a ground is chosen alone."""
    import deckkit as dk
    import palette_audit as pa
    if not _hex(d.get("bg"), ""):
        return d
    bg, d = dk._as_rgb(_hex(d["bg"], "")), dict(d)
    ink = dk._legible_ink(bg, dk._as_rgb("F3F5F7"), dk._as_rgb(STRUCTURED["ink"].lstrip("#")))
    soft = next(c for c in (dk._blend(ink, bg, x) for x in (.3, .2, .1, 0)) if dk.contrast_ratio(c, bg) >= 4.5)
    for name, good in (("ink", ink), ("mute", soft)):
        was = _hex(d.get(name), "")
        if not was or dk.contrast_ratio(dk._as_rgb(was), bg) < 4.5:
            d[name] = "#" + str(good)
            if was and d.get(name) and "#" + was.upper() != STRUCTURED[name]:
                print("structured_pages: `{}` #{} cannot be read on the ground {}; {} stands there instead".format(name, was, d["bg"], d[name]))
    lead = _hex(d.get("accent"), "")
    if lead and dk.contrast_ratio(bg, dk.WHITE) > 1.5 and dk.contrast_ratio(dk._as_rgb(lead), bg) < 1.5:       # the page is the user's colour itself
        hue, chroma = pa._hue(lead)                              # its hue stays, lighter or darker; white words stand on it where they can
        tones = [c for c in (pa._oklch(x / 100, chroma if chroma < .012 else max(chroma, .08), hue) for x in range(16, 97, 2))
                 if dk.contrast_ratio(dk._as_rgb(c), bg) >= 3]
        d["accent"] = "#" + min(tones, key=lambda c: (dk.contrast_ratio(dk._as_rgb(c), dk.WHITE) < 4.5, dk.contrast_ratio(dk._as_rgb(c), bg)))
    return d


def defaults(d):
    """The tokens a structured direction leaves out. A form of one's own says itself where its ink sits: `cover` and `skeleton`."""
    if own(d):
        return legible({**{k: v for k, v in STRUCTURED.items() if k not in ("cover", "skeleton")}, **d})
    _pages, cover, skeleton = FORMS[d.get("form") or "cards"]
    return legible({**STRUCTURED, "cover": cover, "skeleton": skeleton, **d})


def use(d, prs, words, folder=None):
    """The form of a structured direction, ready to add slides to `prs`: .cover, .points, .steps, .chart, .page (see the top).
    `folder`: where the file of a form of your own stands, when it is not beside the build script."""
    k = form_class(d, folder)(prs, legible(d), words)
    for name in ("cover", "moment", "points", "steps", "chart", "compare", "relation"):
        setattr(k, name, functools.partial(k.fitted, getattr(k, name)))
    return k
