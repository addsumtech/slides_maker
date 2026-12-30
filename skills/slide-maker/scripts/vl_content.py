"""Content pages of a visual language: frame(), chart(), table() and process().

The seven kit pages (cover … closing) carry a deck's words; most of a real deck is figures, and those pages were built by
hand on the bare ground: every language's chart, table and flow came out the same page in another colour (measured on all
30, 2026-12-22). Here each language titles the page, sets the takeaway and the source, and dresses the figure itself.

    s = k.new_slide()
    x, y, w, h = k.frame(s, title="…", takeaway="…", source="…")        # draw your own figure in the rect
    k.chart(k.new_slide(), title="…", categories=[…], series=[("Us", […]), ("Them", […])], lead=0, stat="28.4", takeaway="…")
    k.table(k.new_slide(), title="…", rows=[[head…], [row…], …], lead=1)
    k.process(k.new_slide(), title="…", steps=[("Ask", "one line"), …], lead=2)

`lead` is what the title is about: that series / bar / row / step takes the language's strong colour and the rest stay
quiet. Nothing is emphasised without it. A language overrides any part with @content(lang, page) (vl_native.CONTENT); what
it does not override is drawn here in its own faces, skin and colours."""
from __future__ import annotations

import math
import re

import deckkit as dk
import native_art as na
import register_surface as rs
import visual_languages as vl
import vl_native as vn
import vl_native2 as v2
from vl_native import _run_all, ctx, text_of

HEAD = ("kicker", "title", "stat", "takeaway", "source")
PAGES = {
    "frame": HEAD + ("side", "headline"),
    "chart": HEAD + ("side", "headline", "categories", "series", "kind", "lead", "value_fmt"),
    "table": HEAD + ("side", "headline", "rows", "lead"),
    "process": HEAD + ("side", "headline", "steps", "lead"),
}
SIDES = ("right", "left", "below")
HEADLINES = ("header", "hero", "rail", "none")      # where the title sits: deckkit.headline's kinds, inside the language's page

# the type of a content page, from each language's own faces: a sentence title, not a cover's display line
for _n in vl.LANGS:
    _T = vl.TYPE[_n]
    _t, _num, _hd = _T["title"], _T["number"], _T["item_head"]
    _T.setdefault("page_title", (32, _t[1], _t[2], "ink", False, 22))
    _T.setdefault("page_stat", (64, _num[1], _num[2], "accent", False, 34))
    _T.setdefault("page_take", (19, "body", False, "ink", False, 14))
    _T.setdefault("page_source", (12, "body", False, "mute", False, 10))
    _T.setdefault("step_no", (24, _num[1], _num[2], "accent", False, 16))
    _T.setdefault("step_head", (24, _hd[1], _hd[2], "ink", False, 15))
    _T.setdefault("step_line", (18, "body", False, "ink", False, 12))


# ─────────────────────────────────────────── colours ───────────────────────────────────────────
def lead_colour():
    return dk._as_rgbc(dk.THEME["series"][0])


def ground_colour():
    return dk._as_rgbc(dk.THEME["ground"])


def card_colour():
    return dk._as_rgbc(dk.THEME.get("card") or dk.THEME["ground"])


def wash(t=0.86, base=None, color=None):
    """The lead colour (or `color`) mixed `t` of the way to the surface it lies on: the page's soft block."""
    return dk._blend(color if color is not None else lead_colour(), base if base is not None else ground_colour(), t)


def on_surface(k, surface):
    """Flow colours for words set on `surface`: ink, accent and mute, each moved only as far as reading needs."""
    return dict(ink=str(dk._on_surface(k.color("ink"), surface)), mute=str(dk._on_surface(k.color("mute"), surface)),
                accent=str(dk._on_surface(lead_colour(), surface)))


def foot_of(rects, default):
    return max((v[1] + v[3] for v in rects.values()), default=default)


def line_w(text, size, face, bold=False):
    """The width (in) `text` takes on ONE line: a CJK glyph or a Hangul syllable a full em, the rest measured in `face`.
    A Latin face has no CJK glyphs: read in Times New Roman a Chinese cell came out 22% narrow and broke (2026-12-22)."""
    w, seg = 0.0, ""
    for ch in text + "\0":
        wide = ch != "\0" and (dk._is_wide(ord(ch)) or dk._is_hangul(ord(ch)))
        if wide or ch == "\0":
            w += dk._natural_width_in([(seg, bold)], size, face) if seg else 0.0
            w, seg = w + (size / 72.0 if wide else 0.0), ""
        else:
            seg += ch
    return w


# ─────────────────────────────────────────── the frame ───────────────────────────────────────────
def head(k, slide, f, x, y, w, max_h):
    """Kicker and title from (x, y); returns the y the body may start at."""
    W, H, s, o = ctx(k)
    where, usual = f.get("headline") or "header", vl.TYPE[k.name]["page_title"][0] * s
    items = [("kicker", v2.caps(text_of(f, "kicker")))] if text_of(f, "kicker") else []
    size = usual * (1.0, 0.84, 0.84 if o == "land" else 0.70)[vn.alt()]
    if where == "hero":                                       # the sentence is the picture: one line where a line is still huge
        line = 90.0 * w / v2.ink_w(k, "page_title", text_of(f, "title"), 100)
        size, max_h = usual * (2.7, 2.3, 1.9)[vn.alt()], 0.52 * H
        size = line if 1.9 * usual <= line < size else size
    if where in ("header", "hero"):
        items.append(("page_title", text_of(f, "title")))
    if not items:
        return y
    r, d = v2.flow(k, slide, "content", (x, y, w, max_h), items, start={"page_title": size})
    if where == "hero" and d.sizes["page_title"] < 1.85 * usual:
        raise vl.VLTextOverflow("{}: a hero headline is a few words, two lines at {:.0f}pt — shorten the title or leave it "
                                "in the header".format(k.name, 1.9 * usual))
    d()
    return foot_of(r, y) + 0.30 * s


def paper(k, slide):
    """(x, y, w, h) of the paper a page is written on: inside the sheet, frame or bands the language drew, else the whole
    slide. A picture may run to these edges; the figure's rect keeps the text margins."""
    W, H = ctx(k)[:2]
    x0, y0, x1, y1 = 0.0, 0.0, W, H
    for sh in slide.shapes:
        b = dk._bbox_in(sh)
        if b is None or sh.is_placeholder or (sh.has_text_frame and sh.text_frame.text.strip()):
            continue
        x, y, w, h = b
        if w >= 0.8 * W and h >= 0.7 * H:                     # a sheet or a drawn frame (not ticks or grain spread over it)
            if _scattered(sh):
                continue
            if dk._has_line(sh):                              # inside its line, or a drawing run to the edge covers half of it
                e = sh.line.width / 914400 / 2
                x, y, w, h = x + e, y + e, w - 2 * e, h - 2 * e
            x0, y0, x1, y1 = max(x0, x), max(y0, y), min(x1, x + w), min(y1, y + h)
        elif w >= 0.8 * W and h < 0.12 * H:                   # a band or border along the top or the foot
            y0, y1 = (max(y0, y + h), y1) if y + h < 0.15 * H else (y0, min(y1, y) if y > 0.85 * H else y1)
        elif h >= 0.7 * H and w < 0.1 * W:                    # and along a side
            x0, x1 = (max(x0, x + w), x1) if x + w < 0.15 * W else (x0, min(x1, x) if x > 0.85 * W else x1)
    return x0, y0, x1 - x0, y1 - y0


def _scattered(sh):
    """A freeform made of many small marks (ticks down two sides, wood grain): its box spans the page, no mark in it does."""
    for path in sh._element.xpath(".//a:custGeom/a:pathLst/a:path"):
        rings, U = [], (float(path.get("w")), float(path.get("h")))
        for el in path:
            if el.tag.endswith("moveTo"):
                rings.append([])
            rings[-1] += [(float(pt.get("x")) / U[0], float(pt.get("y")) / U[1]) for pt in el.xpath(".//a:pt")]
        if any(all(max(p[i] for p in r) - min(p[i] for p in r) > 0.9 for i in (0, 1)) for r in rings if r):
            return False
        return len(rings) > 1
    return False


def rail(k, slide, f, rect):
    """The title down the left of the page, the number and the finding at that column's foot; returns the room beside it."""
    W, H, s, o = ctx(k)
    x, y, w, h = rect
    rw, n0, foot = (0.27 if o == "land" else 0.32) * w, len(slide.shapes), y + h
    if take_items(f):
        kw = {"anchor": "bottom", "start": dict(stat_start(k, text_of(f, "stat") or "0", rw, 46 * s), page_take=17 * s)}
        r, d = v2.flow(k, slide, "content", (x, y + 0.5 * h, rw, 0.5 * h), take_items(f), **kw)
        d()
        foot = min(v[1] for v in r.values()) - 0.25 * s
    title, size = text_of(f, "title"), 1.35 * vl.TYPE[k.name]["page_title"][0] * s
    if dk._has_cjk(title):                                    # a narrow column breaks between phrases, not inside a word
        parts = re.findall(r"[^\s，。；：、！？]+[，。；：、！？]*\s*", title)
        for z in (size, 0.9 * size, 0.8 * size):
            if all(v2.ink_w(k, "page_title", p.strip(), z) <= 0.97 * rw for p in parts):
                lines = [""]
                for p in parts:
                    if lines[-1] and v2.ink_w(k, "page_title", (lines[-1] + p).strip(), z) > 0.97 * rw:
                        lines.append("")
                    lines[-1] += p
                title, size = "\n".join(ln.strip() for ln in lines), z
                break
    r, d = v2.flow(k, slide, "content", (x, y, rw, foot - y), [("page_title", title)], start={"page_title": size})
    d()
    tb = v2.last_shape(slide, n0, text_of(f, "title").split()[0])      # its first word: the lines are balanced breaks
    if tb is not None:                                        # a column of the page, not a line at its top
        tb.height = dk.Inches(max(tb.height / 914400.0, foot - y))
    return (x + rw + 0.45 * s, y, w - rw - 0.45 * s, h)


def source_line(k, slide, f, x, bottom, w, *, text=None, ink=None):
    """The source at the page's foot; returns the y the body must end at."""
    W, H, s, o = ctx(k)
    t = text or text_of(f, "source")
    if not t:
        return bottom
    kw = {"mute": ink} if ink else {}
    r, _d = v2.flow(k, slide, "content", (x, 0.0, w, 0.8 * s), [("page_source", t)], **kw)
    hh = foot_of(r, 0.0) - min(v[1] for v in r.values())
    _r, d = v2.flow(k, slide, "content", (x, bottom - hh - 0.02, w, hh + 0.04), [("page_source", t)], **kw)
    d()
    return bottom - hh - 0.22 * s


def take_items(f):
    return [(n, text_of(f, m)) for n, m in (("page_stat", "stat"), ("page_take", "takeaway")) if text_of(f, m)]


def stat_width(k, stat, size):
    """The stat's own width on one line at `size`, in the face it is SET in (a language may set it in a face of its own)."""
    return v2.ink_w(k, "page_stat", stat, size)


def stat_start(k, stat, w, want):
    """flow's start= for the stat: `want` pt, or the largest size that sets it on ONE line of `w` ("4 in 5" broke)."""
    nat = stat_width(k, stat, want)
    return {"page_stat": want * min(1.0, 0.90 * w / nat) if nat > 0 else want}


class NoPictureRoom(vl.VLTextOverflow):
    """The words of a process leave its pictures no row: compose() sets the words smaller before it changes the layout."""


_STEP = [1.0]        # the size a process's words are tried at, of their full one


def step_start(s):
    """flow's start= for a process's words, on a canvas of scale `s`."""
    return {"step_head": 27 * s * _STEP[0], "step_line": 20 * s * _STEP[0]}


def take_side(k, slide, f, col):
    """The number and the sentence beside the figure: on the language's card, or past a hairline where its cards are
    only lines."""
    W, H, s, o = ctx(k)
    x, y, w, h = col
    st = stat_start(k, text_of(f, "stat") or "0", w - 0.55 * s, vl.TYPE[k.name]["page_stat"][0] * s)
    lined = dk._skin("card") in ("hairline", "chalk")
    st["page_take"] = vl.TYPE[k.name]["page_take"][0] * s
    if lined:
        dk._skin_rule(slide, (x, y), (x, y + h), color=dk._on_surface(k.color("mute"), ground_colour(), 3.0), width=1.0,
                      legacy=lambda: na.seg(slide, x, y, x, y + h, k.P["mute"], w=0.75))
        pad = 0.28 * s
        r, d = v2.flow(k, slide, "content", (x + pad, y, w - pad, h), take_items(f), anchor="middle", start=st)
    else:
        surf = wash(0.88, card_colour())
        surf = dk._skin_card(slide, x, y, w, h, fill=surf,
                             legacy=lambda: dk.box(slide, x, y, w, h, fill=surf, round=True, r=0.1))
        pad = 0.26 * s
        r, d = v2.flow(k, slide, "content", (x + pad, y + pad, w - 2 * pad, h - 2 * pad), take_items(f), anchor="middle",
                       start=st, **on_surface(k, surf))
    d()


def strip(k, slide, f, w, big, least):
    """How a takeaway strip `w` wide is set: (the stat's width, whether the sentence goes UNDER the stat, the strip's height
    — measured from the words, never a fixed band: two lines of a long sentence need more than one of a short one)."""
    W, H, s, o = ctx(k)
    stat, take = text_of(f, "stat"), text_of(f, "takeaway")
    sw = stat_width(k, stat, big) * 1.08 + 0.15 * s if stat else 0.0
    stacked = bool(stat and take) and sw > 0.42 * w

    def tall(name, t, ww, z):
        r, _d = v2.flow(k, slide, "content", (0.0, 0.0, ww, 4.0 * s), [(name, t)], anchor="top", start={name: z})
        return r[name][3]
    hs = tall("page_stat", stat, w if stacked or not take else sw, big) if stat else 0.0
    ht = tall("page_take", take, w if stacked or not stat else w - sw - 0.25 * s, vl.TYPE[k.name]["page_take"][0] * s) if take else 0.0
    return sw, stacked, max(least, (hs + ht + 0.06 * s if stacked else max(hs, ht)) + 0.26 * s)


def set_strip(k, slide, f, x, y, w, band, sw, stacked, big, *, right=False, **kw):
    """Set the words `strip` planned: the stat beside the sentence (at the right end with `right`), or over it."""
    W, H, s, o = ctx(k)
    stat, take = text_of(f, "stat"), text_of(f, "takeaway")
    st = dict(stat_start(k, stat, w if stacked or not take else sw, big) if stat else {},
              page_take=vl.TYPE[k.name]["page_take"][0] * s)
    if stacked:
        _r, d = v2.flow(k, slide, "content", (x, y, w, band), take_items(f), anchor="middle", start=st, **kw)
        d()
        return
    if stat:
        ww = sw if take else w
        _r, d = v2.flow(k, slide, "content", (x + w - ww if right else x, y, ww, band), [("page_stat", stat)], anchor="middle",
                        align="r" if right else "l", start=st, **kw)
        d()
    if take:
        gone = sw + 0.25 * s if stat else 0.0
        _r, d = v2.flow(k, slide, "content", (x if right else x + gone, y, w - gone, band), [("page_take", take)],
                        anchor="middle", start=st, **kw)
        d()


def take_below(k, slide, f, x, bottom, w):
    """The number and the sentence as one strip under the figure, on the language's card where it has one; returns the y
    the figure must end at."""
    W, H, s, o = ctx(k)
    lined = dk._skin("card") in ("hairline", "chalk")
    big = (40 if vn.alt() < 2 else 34) * s
    x1, w1, kw = (x, w, {}) if lined else (x + 0.2 * s, w - 0.4 * s, {})
    sw, stacked, band = strip(k, slide, f, w1, big, 0.72 * s)
    y = bottom - band
    if not lined:
        surf = wash(0.88, card_colour())
        surf = dk._skin_card(slide, x, y, w, band, fill=surf,
                             legacy=lambda: dk.box(slide, x, y, w, band, fill=surf, round=True, r=0.08))
        kw = on_surface(k, surf)
    set_strip(k, slide, f, x1, y, w1, band, sw, stacked, big, **kw)
    return y - 0.22 * s


def body(k, slide, f, rect, *, side=None, side_w=0.29, take=take_side, below=take_below, gap=0.42):
    """Split `rect` between the figure and its takeaway; returns the figure's rect."""
    W, H, s, o = ctx(k)
    x, y, w, h = rect
    if not take_items(f):
        return rect
    # one sentence does not fill a column: beside the figure goes a number with its sentence, a sentence alone goes under
    where = f.get("side") or ("below" if not text_of(f, "stat") else side) or ("right" if o == "land" else "below")
    if where == "below" or o != "land":
        b = below(k, slide, f, x, y + h, w)
        return (x, y, w, b - y)
    sw, g = side_w * w, gap * s
    if where == "right":
        take(k, slide, f, (x + w - sw, y, sw, h))
        return (x, y, w - sw - g, h)
    take(k, slide, f, (x, y, sw, h))
    return (x + sw + g, y, w - sw - g, h)


# languages whose ordinary page is a sheet lying ON the ground, and the palette colour of that sheet
_SHEET = {"calendar": "page", "interface": "panel"}


def _frame(k, slide, f, kind):
    """The generic frame: the language's ordinary ground, its title, its takeaway and its source."""
    W, H, s, o = ctx(k)
    x, y, w, h = rs.ground(slide, k.name, role="content", index=v2.page_no(slide) - 1)
    if k.name in _SHEET:
        vl.on_sheet(k.P[_SHEET[k.name]])
    if k.name == "drafting" and o == "land":                  # the source goes beside the title block, not over it
        source_line(k, slide, f, x, H - max(0.55 * s, vl._FOOT), 0.52 * W)
        bottom = y + h + 0.22 * s
    else:
        bottom = source_line(k, slide, f, x, min(y + h, H - vl._FOOT), w)
    y1 = head(k, slide, f, x, y, w, (0.24 if vn.alt() == 0 else 0.34) * H)
    return body(k, slide, f, (x, y1, w, bottom - y1), side=default_side(f, kind))


def default_side(f, kind):
    """Beside a figure that is taller than wide by nature, under one that needs the width."""
    if kind == "table":
        return "below" if max(len(r) for r in f["rows"]) >= 4 else "right"
    if kind == "process":
        return "below"
    if kind == "chart":
        return "below" if len(f["categories"]) * (1 if len(f["series"]) == 1 else len(f["series"])) > 12 else "right"
    return "right"


# ─────────────────────────────────────────── the chart ───────────────────────────────────────────
def draw_chart(k, slide, rect, f, *, label_size=15.0, cat_size=14.0, gap_width=55):
    """A native, editable chart at the page's own type size: values on the marks and no value axis where there are few
    marks, a line named at its end instead of in a legend."""
    from pptx.enum.chart import XL_LABEL_POSITION
    from pptx.util import Pt
    W, H, s, o = ctx(k)
    cats, series, lead = f["categories"], f["series"], f.get("lead")
    kind = f.get("kind") or ("column" if len(cats) <= 8 else "line" if dk.on_one_scale(cats) else "bar")
    if kind == "bar" and not f.get("kind"):                   # the first category is drawn at the bottom: given backwards, it reads down
        cats, series = list(cats)[::-1], [(n_, list(v)[::-1]) for n_, v in series]
        lead = len(cats) - 1 - lead if lead is not None and len(series) == 1 else lead
    many = len(series) > 1
    bars = kind.startswith(("column", "bar"))
    fmt = f.get("value_fmt")
    kw = {}
    if lead is not None:
        kw = {"highlight": lead} if many else ({"emphasize": lead} if kind in ("column", "bar") else {})
    import contextlib, io
    said = io.StringIO()
    with contextlib.redirect_stdout(said):
        ch = dk.native_chart(slide, *rect, cats, series, kind=kind, value_fmt=fmt, smooth=False, **kw)
    for ln in said.getvalue().splitlines():
        if "equal strength" not in ln:                        # that hint is this page's own, below
            print(ln)
    if many and lead is None:
        print("[{}] {}.chart: {} series at equal strength — pass lead=<index of the one the title is about>".format(
            "visual_languages", k.name, len(series)))
    # an axis name or a legend is set as the page's words are: its Latin in the body face (old-style figures in their lining
    # face), its Chinese in the East-Asian one — native_chart sets both in the East-Asian face
    face = k.face("body")
    names = "".join([str(c) for c in cats] + [str(n_) for n_, _v in series])
    face = dk.numeral_face(face, fallback=face) if any(c.isdigit() for c in names) else face
    ch.category_axis.tick_labels.font.name = face
    if ch.has_legend:
        ch.legend.font.name = face
    ch.font.size = Pt(cat_size * s)
    ch.category_axis.tick_labels.font.size = Pt(cat_size * s)
    ch.value_axis.tick_labels.font.size = Pt(max(11.0, 12 * s))
    if ch.has_legend:
        ch.legend.font.size = Pt(cat_size * s)
    plot = ch.plots[0]
    if bars:
        plot.gap_width = gap_width if not many else 45
        if many and "stacked" not in kind:
            plot.overlap = 0
    n_marks = len(cats) * len(series)
    direct = bars and "stacked" not in kind and n_marks <= 12
    nface, size, lead_size = dk.numeral_face(face, fallback=face), label_size * s, label_size * 1.35 * s
    if direct and kind.startswith("column"):
        size, lead_size = _value_sizes(series, fmt, rect[2] * 0.96 / len(cats) / (len(series) + 0.45 if many else 1), size, nface)
        if size is None:
            direct = False
            print("[visual_languages] {}.chart: the values and their unit are wider than the columns are apart, so a value axis "
                  "carries them; kind=\"bar\" has room for them on the marks".format(k.name))
    room = rect[2] * (0.9 if kind.startswith("line") else 0.96)
    if kind.startswith("column") and not direct:              # a value axis takes its numbers' width from the names
        room -= max([line_w(_shown(float(v), fmt), max(11.0, 12 * s), face) for _n, vs in series for v in vs if v is not None] or [0])
    thinned = _flat_labels(k, ch, cats, room, cat_size * s, face, kind)
    if direct:
        ch.value_axis.visible = False
        ch.value_axis.has_major_gridlines = False
        # on the SERIES, not the plot: a label set on one point makes that series ignore the plot's labels
        for i, ser in enumerate(ch.series):
            dl = ser.data_labels
            dl.show_value = True
            dl.position = XL_LABEL_POSITION.OUTSIDE_END
            dl.font.size, dl.font.name = Pt(size), nface
            dl.font.bold = many and i == lead
            dl.font.color.rgb = k.color("ink")
            if fmt:
                dl.number_format, dl.number_format_is_linked = fmt, False
            _one_line(dl._element)
        vals = [float(v) for _n, vs in series for v in vs if v is not None]
        if vals and min(vals) >= 0 and max(vals) > 0:
            ch.value_axis.maximum_scale = max(vals) * 1.12          # room for the label over the tallest mark
        if lead is not None and not many:
            p = ch.series[0].points[lead].data_label
            p.font.size, p.font.bold, p.font.name = Pt(lead_size), True, nface
            p.font.color.rgb = dk._on_surface(lead_colour(), ground_colour())
            p.position = XL_LABEL_POSITION.OUTSIDE_END
            if fmt:                                           # a point's own label starts from "General"
                _point_format(p._dLbl, fmt)
            _one_line(p._dLbl)
    else:
        _few_gridlines(ch, series, kind)
    if not direct and kind.startswith("line") and many and len(series) <= 5:
        ch.has_legend = False
        led = dk.lead_series(len(series), lead) if lead is not None else None
        for i, ser in enumerate(ch.series):
            last = max(j for j, v in enumerate(series[i][1]) if v is not None)
            lab = ser.points[last].data_label
            tf = lab.text_frame
            tf.text = str(series[i][0])
            fr = tf.paragraphs[0].runs[0].font
            fr.size, fr.name = Pt(cat_size * s), face
            fr.bold = i == lead
            col = led[i][1] if led else dk._as_rgbc(dk.theme_series(len(series))[i])
            fr.color.rgb = dk._on_surface(col, ground_colour())
            lab.position = XL_LABEL_POSITION.RIGHT
            _one_line(lab._dLbl)
        slant = 0.71 * max(line_w(str(c), cat_size * s, face) for c in cats) + 0.15 * s if thinned else 0.0
        _part_end_names(ch, series, rect[3], cat_size * s, 0.93 - slant / rect[3] if thinned else 0.82)
        widest = max(line_w(str(n_), cat_size * s, face, True) for n_, _v in series)
        _plot_inset(ch, right=min(0.4, (widest + 0.25 * s) / rect[2]), labels_inside=thinned)
    if bars:
        across = rect[3] if kind.startswith("bar") else rect[2]
        _wear(k, ch, 0.93 * across / len(cats) / ((1 if "stacked" in kind else len(series)) + plot.gap_width / 100.0), kind.startswith("bar"))
    if k.ea_face("body", names):
        _east_asian(ch, k.ea_face("body", names))
    dk.set_alt(slide.shapes[-1], "{}: {}".format(text_of(f, "title"), "; ".join(
        "{} {}".format(n_, ", ".join("{} {}".format(c, v) for c, v in zip(cats, vs))) for n_, vs in series))[:480]
        ) if hasattr(dk, "set_alt") else None
    return ch


# ── the bars in a look's own material: PowerPoint's own fills, so the chart stays a native, editable one. A look that is not
# named keeps plain colour: each was set beside the plain bars and stayed only where it read better (2026-12-30).
def _clr(c):
    return '<a:srgbClr val="{}"/>'.format(dk._as_rgb(c))


def _flat(c):
    return "<a:solidFill>{}</a:solidFill>".format(_clr(c))


def _pattern(name, fg, bg):
    return '<a:pattFill prst="{}"><a:fgClr>{}</a:fgClr><a:bgClr>{}</a:bgClr></a:pattFill>'.format(name, _clr(fg), _clr(bg))


def _fade(top, foot):
    return ('<a:gradFill rotWithShape="1"><a:gsLst><a:gs pos="0">{}</a:gs><a:gs pos="100000">{}</a:gs></a:gsLst>'
            '<a:lin ang="5400000" scaled="0"/></a:gradFill>').format(_clr(top), _clr(foot))


def _drawn(pattern, w):
    """Hatched on the bare page and outlined, as a pen or a burin does it; the lead bar is filled in."""
    def fill(P, g, c, edge, strong, alone):
        q = dk._blend(P["ink"], g, 0.2) if alone and not strong else edge
        return _flat(c) if strong else _pattern(pattern, q, g), q, w
    return fill


def _dotted(pattern, soft):
    """The bar's own colour with dots of its edge colour printed on it, inside the look's heavy line."""
    def fill(P, g, c, edge, strong, alone):
        return _flat(c) if strong else _pattern(pattern, dk._blend(edge, c, soft), c), P["line"], 2.25
    return fill


def _wash(P, g, c, edge, strong, alone):                      # ink that runs out towards the foot
    base = c if strong else dk._blend(P["ink"] if alone else edge, g, 0.35)
    return _fade(base, dk._blend(base, g, 0.35 if strong else 0.70)), None, 0


def _light(P, g, c, edge, strong, alone):                     # light that falls off into the night
    return _fade(dk._blend(c, P["glow"], 0.5) if strong else dk._blend(edge, g, 0.35), dk._blend(edge, g, 0.70 if strong else 0.92)), None, 0


def _slab(P, g, c, edge, strong, alone):                      # cut paper, black or white, shoulder to shoulder
    return _flat(c if strong or not alone else max(("F3F0E8", "141414"), key=lambda q: vl._contrast(q, g))), None, 0


_MATERIAL = {
    "ink": _wash, "starlit": _light, "poster": _slab, "drafting": _drawn("ltUpDiag", 1.0), "chalkboard": _drawn("wdUpDiag", 2.25),
    "broadsheet": _drawn("ltHorz", 0.75), "receipt": _drawn("narVert", 0.75), "comic": _dotted("pct25", 0.0), "pixel": _dotted("smCheck", 0.5),
    "stainedglass": lambda P, g, c, edge, strong, alone: (_flat(c), P["lead"], 3.0),
    "boardgame": lambda P, g, c, edge, strong, alone: (_flat(c), P["line"], 1.25),
    "circuit": lambda P, g, c, edge, strong, alone: (_flat(P["chip"] if alone and not strong else c), edge, 1.75),
}


def _brick(c, thick, along_x):
    """One brick of a bar `thick` inches across, as a PNG whose own size is the brick's: PowerPoint stacks it along the bar, and
    a renderer that tiles a picture at its own size draws the same wall."""
    import io
    from PIL import Image, ImageDraw
    dpi = 200
    n, m = max(2, round(thick * dpi)), round(min(0.5, max(0.3, 0.3 * thick)) * dpi)
    im, e = Image.new("RGB", (n, m), "#" + str(dk._as_rgb(c))), 4
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, n, e - 1), fill="#" + str(dk._blend(c, "FFFFFF", 0.28)))
    d.rectangle((0, m - e, n, m), fill="#" + str(dk._blend(c, "000000", 0.28)))
    buf = io.BytesIO()
    (im.transpose(Image.ROTATE_270) if along_x else im).save(buf, "PNG", dpi=(dpi, dpi))
    buf.seek(0)
    return buf


def _wear(k, ch, thick, along_x):
    """Give the bars of a finished chart the look's material. native_chart outlines a quiet bar in its full hue and a lead one in
    its own colour, which is how the two are told apart here."""
    from pptx.opc.constants import RELATIONSHIP_TYPE as RT
    from pptx.oxml import parse_xml
    from pptx.oxml.ns import nsdecls, qn
    fill = _MATERIAL.get(k.name)
    if fill is None and k.name != "bricks":
        return
    g, sers = str(dk._as_rgb(ground_colour())), list(ch._chartSpace.iter(qn("c:ser")))
    for sp in (sp for ser in sers for sp in ser.xpath("./c:spPr | ./c:dPt/c:spPr")):
        c, edge = (sp.xpath(q)[0] for q in ("./a:solidFill/a:srgbClr/@val", "./a:ln/a:solidFill/a:srgbClr/@val"))
        if fill:
            xml, line, w = fill(k.P, g, c, edge, c == edge, len(sers) == 1)
            if along_x:                                       # a fade runs from the bar's end to its foot, whichever way it lies
                xml = xml.replace('ang="5400000"', 'ang="10800000"')
            if "gradFill" in xml and any(float(v.text) < 0 for v in sp.xpath("ancestor::c:ser/c:val//c:v")):
                xml = _flat(re.search(r'val="(\w{6})"', xml).group(1))      # a bar below the line would fade out at its value
        else:                                                 # a wall of bricks: PowerPoint's own "stack" picture fill
            rid = ch.part.relate_to(ch.part.package.get_or_add_image_part(_brick(c, thick, along_x)), RT.IMAGE)
            xml, line = '<a:blipFill rotWithShape="1"><a:blip r:embed="{}"/><a:stretch><a:fillRect/></a:stretch></a:blipFill>'.format(rid), None
            stack = parse_xml('<c:pictureOptions {}><c:pictureFormat val="stack"/></c:pictureOptions>'.format(nsdecls("c")))
            own = sp.getparent()
            (sp if own.tag == qn("c:dPt") else own.find(qn("c:invertIfNegative"))).addnext(stack)
        for old in sp.xpath("./a:solidFill | ./a:ln"):
            sp.remove(old)
        ln = '<a:ln w="{}">{}</a:ln>'.format(int(w * 12700), _flat(line)) if line is not None else "<a:ln><a:noFill/></a:ln>"
        for i, el in enumerate(list(parse_xml("<c:spPr {}>{}{}</c:spPr>".format(nsdecls("c", "a", "r"), xml, ln)))):
            sp.insert(i, el)
    if k.name == "poster" and len(sers) == 1:
        ch.plots[0].gap_width = 14


def _east_asian(ch, face):
    """Name the East-Asian face beside every Latin one set above: python-pptx writes only the Latin."""
    from pptx.oxml.ns import qn
    for lat in ch._chartSpace.iter(qn("a:latin")):
        if lat.getparent().find(qn("a:ea")) is None:
            ea = lat.makeelement(qn("a:ea"), {"typeface": face})
            lat.addnext(ea)


def _few_gridlines(ch, series, kind):
    """At most five gridlines, on round values (LibreOffice drew eleven under two series of eight)."""
    vals = [float(v) for _n, vs in series for v in vs if v is not None]
    if not vals or min(vals) < 0 or max(vals) <= 0 or "stacked" in kind:
        return
    top = max(vals)
    mag = 10.0 ** math.floor(math.log10(top))
    step = next(m * mag for m in (0.1, 0.2, 0.25, 0.5, 1.0, 2.0, 2.5) if top / (m * mag) <= 5.0)
    ch.value_axis.minimum_scale, ch.value_axis.major_unit = 0, step
    ch.value_axis.maximum_scale = step * math.ceil(top / step - 1e-9)


def _point_format(dlbl, fmt):
    """The number format of ONE point's label (python-pptx has no call for it), in its schema place."""
    from pptx.oxml import parse_xml
    from pptx.oxml.ns import nsdecls, qn
    from xml.sax.saxutils import quoteattr
    for old in dlbl.findall(qn("c:numFmt")):
        dlbl.remove(old)
    nf = parse_xml('<c:numFmt {} formatCode={} sourceLinked="0"/>'.format(nsdecls("c"), quoteattr(fmt)))
    after = [dlbl.find(qn(t)) for t in ("c:tx", "c:layout", "c:idx")]
    next(e for e in after if e is not None).addnext(nf)


def _shown(v, fmt):
    """What an Excel number format prints for `v`, near enough to measure it: literals, decimals, thousands, percent."""
    f, words = str(fmt or "").split(";")[0], []
    f = re.sub(r'"([^"]*)"|\\(.)', lambda m: words.append(m.group(1) or m.group(2) or "") or "\0", f)
    m = re.search(r"[#0][#0,.]*", f)
    if not m:
        return "{:.10g}".format(v)
    core = m.group(0).rstrip(",")
    v = v * (100 if "%" in f else 1) / 1000.0 ** (len(m.group(0)) - len(core))
    out = f[:m.start()] + "{:{}.{}f}".format(v, "," if "," in core else "", len(core.partition(".")[2])) + f[m.end():]
    for w in words:
        out = out.replace("\0", w, 1)
    return out


def _value_sizes(series, fmt, slot, size, face):
    """(size, the lead's size) at which the values over a row of columns stay clear of each other, `slot` inches apart; no
    smaller than 11pt: (None, None) when they still do not fit."""
    wide = max([line_w(_shown(float(v), fmt), size, face) for _n, vs in series for v in vs if v is not None] or [0]) + 0.06
    fit = size * min(1.0, slot / wide)
    if fit < min(11.0, size):
        return None, None
    return fit, fit * min(1.35, max(1.0, 2 * slot / (wide * fit / size) - 1))


def _one_line(label):
    """A value and its unit stay on one line: LibreOffice wraps a label wider than a fifth of the chart's height
    ("127.7 / km/h" on a low chart)."""
    from pptx.oxml.ns import qn
    label.find(".//" + qn("a:bodyPr")).set("wrap", "none")


def _part_end_names(ch, series, h, size, share):
    """The names at the ends of lines that finish close together are moved apart, half each way: PowerPoint draws them on top
    of one another (two gauges 8 cm apart after a storm, 2026-12-24). `share`: the plot's part of the chart's height."""
    from pptx.oxml import parse_xml
    from pptx.oxml.ns import nsdecls, qn
    ends = sorted((float([v for v in vs if v is not None][-1]), i) for i, (_n, vs) in enumerate(series))
    vals = [float(v) for _n, vs in series for v in vs if v is not None]
    ax = ch.value_axis
    lo = ax.minimum_scale if ax.minimum_scale is not None else min(vals + [0.0])
    hi = ax.maximum_scale if ax.maximum_scale is not None else max(vals + [0.0])
    plot, need = share * h, 1.3 * size / 72.0
    at = [plot * (v - lo) / ((hi - lo) or 1.0) for v, _i in ends]      # inches up the plot, lowest first
    want = list(at)
    for _ in range(40):
        for a in range(len(want) - 1):
            short = need - (want[a + 1] - want[a])
            if short > 1e-4:
                want[a], want[a + 1] = want[a] - short / 2, want[a + 1] + short / 2
    for (_v, i), was, now in zip(ends, at, want):
        if abs(now - was) > 0.01:
            d = ch.series[i]._element.findall(".//" + qn("c:dLbl"))[-1]
            for old in d.findall(qn("c:layout")):
                d.remove(old)
            d.find(qn("c:idx")).addnext(parse_xml('<c:layout {}><c:manualLayout><c:x val="0"/><c:y val="{:.4f}"/></c:manualLayout>'
                                                  '</c:layout>'.format(nsdecls("c"), (was - now) / h)))


def _flat_labels(k, ch, cats, w, size, face, kind):
    """Category labels stay level: a name wider than its slot is set smaller, down to 11pt, then wraps — PowerPoint and
    LibreOffice both turn a row of long names 45 degrees otherwise. A Chinese name that would leave one character on its
    second line ("ConvS2S 集 / 成") is set a little smaller too, when that keeps it whole. True when a long sequence was
    thinned instead (deckkit.fit_sequence_labels)."""
    from pptx.util import Pt
    from pptx.oxml.ns import qn
    if kind.startswith("bar"):
        return False
    if dk.fit_sequence_labels(ch, cats, w, size):
        return True
    slot = w / max(1, len(cats)) - 0.12
    widest = max(max(line_w(p_, size, face) for p_ in (re.split(r"\s+", str(c)) or [""])) for c in cats)
    if widest > slot:
        size = max(11.0, size * slot / widest)

    def split(z):
        return any(dk._has_cjk(str(c)) and vl._ends_alone(k, "step_line", str(c), z, slot + vl._INSET + more)
                   for c in cats for more in (0.0, 0.1))
    size = next((z for z in (size - 0.5 * i for i in range(int(2 * (size - 11.0)) + 1)) if not split(z)), size)
    ch.category_axis.tick_labels.font.size = Pt(round(size, 1))
    bp = ch.category_axis._element.find(qn("c:txPr")).find(qn("a:bodyPr"))
    bp.set("rot", "0"); bp.set("vert", "horz")
    return False


def _plot_inset(ch, *, left=0.07, top=0.05, right=0.2, bottom=0.13, labels_inside=False):
    """A manual plot area, so a name set at the end of a line has room inside the chart. `labels_inside`: it holds the axis
    labels too — LibreOffice slants a thinned row, and cut it to its first character ("11:50" was "1") under an inner one."""
    if labels_inside:
        left = bottom = 0.02
    from pptx.oxml import parse_xml
    from pptx.oxml.ns import nsdecls, qn
    pa = ch._chartSpace.xpath(".//c:plotArea")[0]
    for old in pa.findall(qn("c:layout")):
        pa.remove(old)
    pa.insert(0, parse_xml(
        '<c:layout {}><c:manualLayout><c:layoutTarget val="{}"/><c:xMode val="edge"/><c:yMode val="edge"/>'
        '<c:x val="{:.4f}"/><c:y val="{:.4f}"/><c:w val="{:.4f}"/><c:h val="{:.4f}"/></c:manualLayout></c:layout>'.format(
            nsdecls("c"), "outer" if labels_inside else "inner", left, top, 1 - left - right, 1 - top - bottom)))


# ─────────────────────────────────────────── the table ───────────────────────────────────────────
def draw_table(k, slide, rect, f, *, sizes=(22, 11.5), max_row=0.95, first_bold=False):
    """A native table at the largest size whose wrapped rows fit the rect, its rows opened up to fill it."""
    from pptx.util import Inches
    W, H, s, o = ctx(k)
    x, y, w, h = rect
    rows = [[str(c) for c in r] for r in f["rows"]]
    ncol = max(len(r) for r in rows)
    rows = [r + [""] * (ncol - len(r)) for r in rows]
    face = k.face("body")
    if any(re.search(r"[0-9]", c) for r in rows for c in r):
        face = dk.numeral_face(face, fallback=face)          # one lining face for the whole table: Georgia's digits bob
    numeric = [j for j in range(ncol) if j and all(dk._digit_share(r[j]) >= 0.4 or not re.search(r"\w", r[j]) for r in rows[1:])]
    pad = 0.26
    sz = sizes[0] * s
    while True:
        nat = [max(line_w(r[j], sz, face, True) * (1.03 if dk._has_cjk(r[j]) else 1.0) for r in rows) + pad
               for j in range(ncol)]
        if sum(nat) > w and sz > 16 * s:                      # a smaller line before a broken one
            sz -= 0.5
            continue
        if sum(nat) <= w:
            cw = [n + (w - sum(nat)) * n / sum(nat) for n in nat]
        else:                                                 # wrap the wordy columns, never a figure
            fixed = {j for j in range(ncol) if j in numeric or nat[j] <= 0.16 * w}
            left = w - sum(nat[j] for j in fixed)
            free = [j for j in range(ncol) if j not in fixed]
            if not free or left < 0.9 * s * len(free):
                fixed, free, left = set(), list(range(ncol)), w
            tot = sum(math.sqrt(nat[j]) for j in free)
            cw = [nat[j] if j in fixed else left * math.sqrt(nat[j]) / tot for j in range(ncol)]
        line = sz / 72.0 * 1.2
        need = [max(line if line_w(r[j], sz, face, i == 0) <= cw[j] - 0.2 else
                    dk.measure_text([(r[j], i == 0)], cw[j] - 0.2, sz, font=face) * 1.04 for j in range(ncol)) + 0.14 * s
                for i, r in enumerate(rows)]
        if sum(need) <= h or sz <= sizes[1] * s + 1e-6:
            break
        sz = max(sizes[1] * s, sz - 0.5)
    if sum(need) > h + 0.02:
        raise vl.VLTextOverflow("{}.table(): {} rows need {:.2f}in at {:.0f}pt but the page leaves {:.2f}in — split the table "
                                "or shorten the cells".format(k.name, len(rows), sum(need), sz, h))
    room = max(0.0, h - sum(need)) / len(rows)
    max_row *= 1.0 if o == "land" else 1.5                    # a tall page opens a short table further
    hs = [max(n, min(n + room, max_row * s)) for n in need]
    lead = f.get("lead")
    band = wash(0.84)
    dk.table(slide, x, y, w, rows, col_w=cw, highlight=lead, numeric_cols=numeric, size=round(sz, 1), row_h=min(hs),
             head_c=k.color("ink"), body_c=k.color("ink"), rule_c=k.color("mute"), hi_fill=band,
             hi_c=dk._on_surface(lead_colour(), band), font=face)
    gf = slide.shapes[-1]
    for i, rh in enumerate(hs):
        gf.table.rows[i].height = Inches(rh)
    gf.height = Inches(sum(hs))
    return (x, y, w, sum(hs)), gf.table


# ─────────────────────────────────────────── the process ───────────────────────────────────────────
def step_pictures(k, slide, steps, boxes, *, left=True):
    """Each step's own picture (an icon, a small figure) whole in its box, when the caller gave one: from the box's left
    edge, where the words under it start, or centred beside them."""
    from PIL import Image
    for st, (x, y, w, h) in zip(steps, boxes):
        if st[2]:
            if left:
                with Image.open(st[2]) as im:
                    w = min(w, h * im.size[0] / im.size[1])
            dk.picture(slide, st[2], x, y, w, h, fit="contain", alt=st[0])


def picture_room(k, want, room, least=0.60):
    """The height a row of step pictures takes: `want`, or what the words leave of it. Under `least` there is no row."""
    W, H, s, o = ctx(k)
    if room < least * s:
        raise NoPictureRoom("{}.process(): the words leave the pictures {:.2f}in — shorten the lines".format(k.name, room))
    return min(want, room)


def step_items(st):
    return [(n, t) for n, t in (("step_head", st[0]), ("step_line", st[1])) if t]


def draw_process(k, slide, rect, f):
    """Steps left to right on the language's cards, joined by its rule, numbered by its marker; top to bottom where the
    page is narrow or the steps are many."""
    W, H, s, o = ctx(k)
    x, y, w, h = rect
    steps, lead = f["steps"], f.get("lead")
    n = len(steps)
    flat = o == "land" and n <= 5 and vn.alt() < 2
    grid = vn.alt() == 2 and n >= 4                                # two or three rows of cells: the room a list has not got
    tight = vn.alt() > 0
    kw0 = {"anchor": "top" if flat else "middle"}
    d = (0.36 if tight else 0.46) * s
    pad = (0.15 if tight else 0.22) * s
    face = dk._skin_number_face("1", None)
    pics = any(st[2] for st in steps)
    if flat:
        g = 0.42 * s
        cw = (w - g * (n - 1)) / n
        cells = [(x + i * (cw + g), y, cw, h) for i in range(n)]
        share = pics and tight                                     # short of height, the picture stands beside its number
        dy = pad + (0.0 if share else d + 0.16 * s)
        inner = [(cx + pad, cy + dy, cw - 2 * pad, h - pad - dy) for cx, cy, _w, _h in cells]
        kw0["start"] = step_start(s)
        plans = v2.plan_together(k, slide, "process", [(c, step_items(st), kw0) for c, st in zip(inner, steps)])
        ph = 0.0
        if pics:                                                  # a row's picture, between the number and the words
            ph = picture_room(k, 0.32 * h, y + h - pad - max(foot_of(r, 0.0) for r, _d in plans) - 0.16 * s)
            dy += ph + 0.14 * s
            inner = [(cx + pad, cy + dy, cw - 2 * pad, h - pad - dy) for cx, cy, _w, _h in cells]
            plans = v2.plan_together(k, slide, "process", [(c, step_items(st), kw0) for c, st in zip(inner, steps)])
        ch = min(h, max(foot_of(r, 0.0) for r, _d in plans) + pad - y)
        ch = min(h, max(ch, 0.66 * h))
        off = (h - ch) / 2.0
        inner = [(a, b + off, c_, e) for a, b, c_, e in inner]
        cells = [(cx, cy + off, cw, ch) for cx, cy, _w, _h in cells]
        marks = [(cx + pad + d / 2, cy + pad + (ph if share else d) / 2) for cx, cy, _w, _h in cells]
        boxes = [(cx + pad + d + 0.16 * s, cy + pad, cw - 2 * pad - d - 0.16 * s, ph) if share else
                 (cx + pad, cy + pad + d + 0.12 * s, cw - 2 * pad, ph) for cx, cy, _w, _h in cells]
    elif grid:
        g = 0.30 * s if o == "land" else 0.18 * s
        nc = (4 if n > 6 else 3 if n > 4 else 2) if o == "land" else 2
        nr = -(-n // nc)
        cw, rh = (w - g * (nc - 1)) / nc, min(1.9 * s, (h - 0.12 * s * (nr - 1)) / nr)
        off = (h - nr * rh - 0.12 * s * (nr - 1)) / 2.0
        cells = [(x + (i % nc) * (cw + g), y + off + (i // nc) * (rh + 0.12 * s), cw, rh) for i in range(n)]
        pw = min(0.7 * rh, 0.26 * cw) if pics else 0.0
        inner = [(cx + 2 * pad + d, cy + 0.08 * s, cw - 3 * pad - d - pw, rh - 0.16 * s) for cx, cy, _w, _h in cells]
        boxes = [(cx + cw - pad - pw, cy + (rh - pw) / 2, pw, pw) for cx, cy, _w, _h in cells]
        marks = [(cx + pad + d / 2, cy + rh / 2) for cx, cy, _w, _h in cells]
    else:
        g = 0.16 * s
        rh = (h - g * (n - 1)) / n
        if rh < 0.62 * s:
            raise vl.VLTextOverflow("{}.process(): {} steps leave {:.2f}in each — split the process over two pages".format(
                k.name, n, rh))
        cells = [(x, y + i * (rh + g), w, rh) for i in range(n)]
        pw = 0.7 * rh if pics else 0.0
        inner = [(cx + 2 * pad + d, cy + 0.05 * s, w - 3 * pad - d - pw, rh - 0.1 * s) for cx, cy, _w, _h in cells]
        boxes = [(cx + w - pad - pw, cy + (rh - pw) / 2, pw, pw) for cx, cy, _w, _h in cells]
        marks = [(cx + pad + d / 2, cy + rh / 2) for cx, cy, _w, _h in cells]
    surfs = []
    for i, c in enumerate(cells):
        if i == lead:
            surf = wash(0.80, card_colour())
            if dk._skin("card") in ("hairline", "outlined", "filled"):
                dk.box(slide, *c, fill=surf, line=lead_colour(), line_w=1.5, round=dk._skin("card") != "hairline", r=0.08)
            else:
                surf = dk._skin_card(slide, *c, fill=surf, legacy=lambda c=c: dk.box(slide, *c, fill=surf, round=True, r=0.08))
            surfs.append(surf)
        else:
            surfs.append(dk._skin_body(slide, *c, legacy=None))
    arrow_c = dk._on_surface(k.color("mute"), ground_colour(), 3.0)
    for i in range(1, n):
        a, b = cells[i - 1], cells[i]
        if grid and b[1] > a[1]:
            continue                                               # a new row: the numbers carry the order
        across = flat or grid
        p0, p1 = (((a[0] + a[2] + 0.05, a[1] + a[3] / 2), (b[0] - 0.05, b[1] + b[3] / 2)) if across else
                  ((marks[i - 1][0], a[1] + a[3]), (marks[i][0], b[1])))
        if across:
            dk._skin_rule(slide, p0, p1, color=arrow_c, width=1.5, arrow=True,
                          legacy=lambda p0=p0, p1=p1: dk.connector(slide, p0, p1, color=arrow_c))
    plans = []
    for c, st, surf in zip(inner, steps, surfs):
        plans.append((c, step_items(st), dict(kw0, **on_surface(k, surf))))
    for (_r, dr) in v2.plan_together(k, slide, "process", plans):
        dr()
    step_pictures(k, slide, steps, boxes, left=flat)
    for i, (mx, my) in enumerate(marks):
        on_ = lead is None or i == lead
        fill = lead_colour() if on_ else dk._on_surface(k.color("mute"), surfs[i], 3.0)
        dk._skin_marker(slide, mx, my, d, str(i + 1), fill=fill, ink=dk._legible_ink(fill), size=(13 if tight else 16) * s, face=face,
                        active=on_, legacy=lambda mx=mx, my=my, fill=fill, i=i: _disc(slide, mx, my, d, i + 1, fill, (13 if tight else 16) * s, face))


def _disc(slide, cx, cy, d, n, fill, size, face):
    dk.box(slide, cx - d / 2, cy - d / 2, d, d, fill=fill, round=True, r=d / 2)
    dk.text(slide, cx - d / 2, cy - d / 2, d, d, [[(str(n), size, dk._legible_ink(fill), True, False, face)]],
            align=dk.PP_ALIGN.CENTER, anchor=dk.MSO_ANCHOR.MIDDLE, space_after=0)


GENERIC = {"frame": _frame, "chart": draw_chart, "table": draw_table, "process": draw_process}


# ─────────────────────────────────────────── the pages ───────────────────────────────────────────
def _words(name, page, f):
    for n in HEAD:
        v = f.get(n)
        if v is not None and not isinstance(v, str):
            raise ValueError("{}.{}(): {}= takes text, got {} {!r} — pass the words exactly as they should read".format(
                name, page, n, type(v).__name__, v))
    if not text_of(f, "title"):
        raise ValueError("{}.{}(): title= is required — the sentence this page shows".format(name, page))
    if f.get("side") is not None and f["side"] not in SIDES:
        raise ValueError("{}.{}(): side= is one of {} — where the takeaway goes".format(name, page, SIDES))
    if f.get("headline") is not None and f["headline"] not in HEADLINES:
        raise ValueError("{}.{}(): headline= is one of {} — where the title sits".format(name, page, HEADLINES))


def _index(name, page, f, n, what):
    v = f.get("lead")
    if v is None:
        return
    if isinstance(v, bool) or not isinstance(v, int) or not 0 <= v < n:
        raise ValueError("{}.{}(): lead= is the index of the {} the title is about, 0 to {}, got {!r}".format(
            name, page, what, n - 1, v))


def _check(name, page, f):
    _words(name, page, f)
    if page == "chart":
        cats, series = f.get("categories"), f.get("series")
        if not cats or not series:
            raise ValueError("{}.chart(): categories= and series=[(name, [values]), …] are required".format(name))
        for s_ in series:
            if not isinstance(s_, (list, tuple)) or len(s_) != 2 or len(s_[1]) != len(cats):
                raise ValueError("{}.chart(): each series is (name, [one value per category]) — {} categories, got {!r}".format(
                    name, len(cats), s_))
        kind = f.get("kind")
        _index(name, page, f, len(series) if len(series) > 1 else len(cats), "series" if len(series) > 1 else "bar")
        if kind is not None and not re.fullmatch(r"line(_markers)?|(column|bar)(_stacked(_100)?)?|area(_stacked(_100)?)?", kind):
            raise ValueError("{}.chart(): kind= {!r} — one of line, line_markers, column, bar, or a _stacked form".format(name, kind))
    elif page == "table":
        rows = f.get("rows")
        if not rows or len(rows) < 2 or not all(isinstance(r, (list, tuple)) for r in rows):
            raise ValueError("{}.table(): rows=[[header cells], [row cells], …] — a header and at least one row".format(name))
        _index(name, page, f, len(rows) - 1, "row (the header not counted)")
    elif page == "process":
        steps = f.get("steps")
        if not isinstance(steps, (list, tuple)) or not 2 <= len(steps) <= 8:
            raise ValueError("{}.process(): steps= takes 2 to 8 steps, each \"label\", (\"label\", \"one line\") or "
                             "(\"label\", \"one line\", picture_path)".format(name))
        out = []
        for st in steps:
            a, b, pic = (st, "", None) if isinstance(st, str) else (tuple(st) + ("", None))[:3] if len(st) > 1 else (st[0], "", None)
            if not str(a or "").strip():
                raise ValueError("{}.process(): a step has no label: {!r}".format(name, st))
            out.append((str(a).strip(), str(b or "").strip(), pic))
        f["steps"] = out
        _index(name, page, f, len(out), "step")


def compose(k, slide, page, fields):
    """Draw a content page; returns the figure's rect (x, y, w, h) in inches. A layout the copy does not fit is undone and
    the next is tried (a taller title, the takeaway under the figure); VLTextOverflow when none holds it."""
    bad = set(fields) - set(PAGES[page])
    if bad:
        raise TypeError("{}.{}(): unknown field(s) {} — this page takes {}".format(k.name, page, sorted(bad), list(PAGES[page])))
    f = dict(fields)
    _check(k.name, page, f)
    vl.leave_sheet()
    own = vn.CONTENT.get(k.name, {})
    n0, mark, state, last = len(slide.shapes), len(vn._REMOVED), dict(k.__dict__), None
    pics = page == "process" and any(st[2] for st in f["steps"])
    tries = [(a, z) for z in ((1.0, 0.94, 0.88, 0.82) if pics else (1.0,)) for a in (0, 1)] + [(2, 1.0)]
    spent = set()                                        # layouts the words themselves do not fit
    for a, z in tries:
        if a in spent:
            continue
        if a == 2 and fields.get("side"):
            break                                        # the caller placed the takeaway: it is not moved
        extra = {"side": "below"} if a == 2 else {}
        vn._ALT[0], _STEP[0] = a, z
        g = dict(f, **extra)
        try:
            railed = g.get("headline") == "rail"              # the rail column holds the finding too
            rect = own.get("frame", _frame)(k, slide, dict(g, stat=None, takeaway=None) if railed else g, page)
            if railed:
                rect = rail(k, slide, g, rect)
            k.paper = paper(k, slide)
            if rect[2] < 1.0 or rect[3] < 1.0:
                raise vl.VLTextOverflow("{}.{}(): the words leave the figure {:.1f}x{:.1f}in — shorten the title or the "
                                        "takeaway".format(k.name, page, rect[2], rect[3]))
            if page != "frame":
                own.get(page, GENERIC[page])(k, slide, rect, g)
            break
        except vl.VLTextOverflow as e:
            last = e
            if not isinstance(e, NoPictureRoom):
                spent.add(a)
            vn.undo(slide, n0, mark)
            vl.leave_sheet()
            k.__dict__.clear(); k.__dict__.update(state)
        except Exception:
            vn.undo(slide, n0, mark)
            vl.leave_sheet()
            k.__dict__.clear(); k.__dict__.update(state)
            raise
        finally:
            vn._ALT[0], _STEP[0] = 0, 1.0
    else:
        raise last
    if last is not None and len(slide.shapes) == n0:
        raise last
    del vn._REMOVED[mark:]
    for sh in list(slide.shapes)[n0:]:
        dk._compose_tag(sh, vl=k.name)
    if getattr(k, "memo", None):
        vl._MEMO[k.name] = dict(k.memo)
    dk.a11y_title(slide, text_of(f, "title"), ea=k.ea_face("display", text_of(f, "title")))
    return rect
