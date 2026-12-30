#!/usr/bin/env python3
"""vl_native — page compositions of the NATIVE visual languages (ink, poster, cutpaper, drafting); the second set —
starlit, broadsheet, journal, tally, chalkboard — is in vl_native2.py, imported at this module's foot.

Imported by visual_languages only for those languages; the image-led four never load it. Each page PLANS its text
first (measured: the kit's _flow for horizontal text, vcol for vertical CJK, display for poster-scale type —
shrinking to each field's floor and refusing with VLTextOverflow past it), then draws its native art with that
text kept clear, then sets the text — so art never sits over words and z-order is art below type.
Nothing here invents a word: seal/highlight/project/icons come from the caller or are not drawn.
"""
from __future__ import annotations

import copy
from pathlib import Path

import deckkit as dk
import native_art as na
import visual_languages as vl

COMPOSERS = {}     # language -> {page: fn(k, slide, fields, image) -> rects}
GROUNDS = {}       # language -> fn(k, slide): what every page of the language carries (new_slide)


ALTS = {}          # (language, page) -> how many layouts the page can try before it refuses
_ALT = [0]         # the layout being tried now (0: the designed one); read with alt()


def register(lang, page, alts=1):
    """Register a page composition. `alts` > 1: the composition reads alt() and offers that many layouts — the
    designed one first, then roomier ones; compose() tries them in order and refuses only when the last overflows."""
    def deco(fn):
        COMPOSERS.setdefault(lang, {})[page] = fn
        ALTS[(lang, page)] = alts
        return fn
    return deco


CONTENT = {}         # lang -> {page: fn}: a language's own frame / chart / table / process (vl_content draws the rest)


def content(lang, page):
    """Register `lang`'s own version of a content page: frame(k, slide, f, kind) -> the figure's rect, or
    chart / table / process(k, slide, rect, f), which draws the figure in it."""
    def deco(fn):
        CONTENT.setdefault(lang, {})[page] = fn
        return fn
    return deco


def stub(lang, page):
    """Register a page that is not composed yet (new_visual_language.py writes one per page): calling it raises, and the
    contract check counts it as a missing page, naming the file to compose it in."""
    def fn(k, slide, fields, image):
        raise NotImplementedError("{}.{}(): not composed yet — write it in scripts/vl_langs/{}.py "
                                  "(references/visual-language-authoring.md)".format(lang, page, lang))
    fn.stub = True
    fn.__name__ = "_{}_{}_stub".format(lang, page)
    return register(lang, page)(fn)


def alt():
    return _ALT[0]


def ctx(k):
    W, H = vl._canvas(k)
    return W, H, min(W, H) / 7.5, ("land" if W >= H * 1.2 else "port")


def fit_circle(k, cx, cy, d):
    """The largest diameter <= d whose circle at (cx, cy) stays whole on the page (a margin of 0.1in at 7.5in) — a
    figure sized for one aspect ran off a square or A4 page (2026-10-05)."""
    W, H, s, _o = ctx(k)
    m = 0.1 * s
    return max(0.2, min(d, 2 * (cx - m), 2 * (W - cx - m), 2 * (cy - m), 2 * (H - cy - m)))


def text_of(fields, name):
    v = fields.get(name)
    return str(v).strip() if v is not None and str(v).strip() else None


def points_of(items):
    """2-4 points: strings, (head, line) pairs or {"head", "line"} dicts -> [(head, line or None)]."""
    if not isinstance(items, (list, tuple)) or not 2 <= len(items) <= 4:
        raise ValueError("points(): items= takes 2 to 4 points, got {!r}".format(items))
    out = []
    for it in items:
        # a point is its head and its line: a third member or another key was dropped without a word, and a dict keyed
        # title/text was refused as "an empty one" (robustness audit, 2026-10-09)
        if isinstance(it, dict):
            other = sorted(set(it) - {"head", "line"})
            if other:
                raise ValueError("points(): a point is {{'head': ..., 'line': ...}} — {!r} also has {}".format(it, other))
            head, line = it.get("head"), it.get("line")
        elif isinstance(it, (list, tuple)):
            if len(it) > 2:
                raise ValueError("points(): a point is (head, line) — {!r} has {} parts".format(tuple(it), len(it)))
            head, line = (list(it) + [None, None])[:2]
        else:
            head, line = it, None
        for v in (head, line):
            if v is not None and not isinstance(v, (str, int)) or isinstance(v, bool):
                raise ValueError("points(): a point's head and line are text — got {!r} in {!r}".format(v, it))
        head = str(head or "").strip()
        if not head:
            raise ValueError("points(): every point needs its words — an empty one in {!r}".format(items))
        out.append((head, str(line).strip() if line is not None and str(line).strip() else None))
    return out


def _cjk(ch):
    o = ord(ch)
    return 0x3000 <= o <= 0x30FF or 0x3400 <= o <= 0x9FFF or 0xF900 <= o <= 0xFAFF or 0xFF00 <= o <= 0xFFEF or ch in "·—…"


def is_vertical(text):
    """Vertical only for CJK (Han/kana) with no Latin letters or digits — those would lie on their side — and only in
    a page's designed layout: when the vertical columns cannot hold the words, the page's second layout sets them
    horizontally (a 30-character title needs 4 columns; it is set across, not refused)."""
    return alt() == 0 and is_cjk_text(text)


def is_cjk_text(text):
    """Chinese or Japanese (Han/kana) with no Latin letters or digits — the text vertical setting can carry."""
    t = "".join(ch for ch in (text or "") if not ch.isspace())
    if not t or any(ch.isascii() and ch.isalnum() for ch in t):
        return False
    return dk.script_of(t) in ("han", "kana") and all(_cjk(ch) for ch in t)


def _kit_on(k, ink=None, accent=None, mute=None):
    if not (ink or accent or mute):
        return k
    kk = copy.copy(k)
    kk.P = dict(k.P)
    if ink:
        kk.P["ink"] = ink
    if mute:
        kk.P["mute"] = mute
    if accent:
        kk.P["text_accents"] = [accent] + list(k.P["text_accents"][1:])
    return kk


def flow(k, slide, page, col, items, *, anchor="top", align="l", ink=None, accent=None, mute=None, start=None):
    """PLAN horizontal text with the kit's measured flow; returns (rects, draw). ink/accent/mute override the
    colours for text that sits on a card or panel instead of the ground."""
    if not items:
        return {}, (lambda: None)
    kk = _kit_on(k, ink, accent, mute)
    return vl._flow(kk, slide, page, col, items, anchor=anchor, align=align, start=start)


def _color(k, ckey):
    return k.color("text_accents") if ckey == "accent" else k.color("mute") if ckey == "mute" else k.color("ink")


_CLAUSE_MARKS = "，。、；：！？"


def _clauses(text):
    """The text cut after each clause mark: "宋代点茶：一盏茶里的审美" -> ["宋代点茶：", "一盏茶里的审美"]."""
    out, cur = [], ""
    for ch in text:
        cur += ch
        if ch in _CLAUSE_MARKS:
            out.append(cur)
            cur = ""
    if cur:
        out.append(cur)
    return out


def vcol(k, slide, right, top, h_max, text, field, *, color=None, spacing=0.12, max_cols=2, size=None):
    """PLAN CJK `text` set vertically, right edge at `right`: starts at the field's size, shrinks toward its floor,
    refuses past `max_cols` columns at the floor. Columns break AFTER a clause mark when the clauses fit (down to 75%
    of the size) — "宋代点茶： / 一盏茶里的审美", never "宋代点茶：一 / 盏茶里的审美" (a weak-model run, 2026-10-05).
    `size=` sets the size (a couplet's two lines match) and refuses when the text needs more than max_cols columns at
    it. Returns ((x, y, w, h), size, draw)."""
    base, role, bold, ckey, _italic, floor = vl.TYPE[k.name][field]
    s = ctx(k)[2]
    fl = max(9.0, floor * s)
    n = len(text)

    def per_col(sz_):
        return max(1, int((h_max - 0.08) // (sz_ * (1.0 + spacing) / 72.0)))
    if size is not None:
        sz, cols = size, -(-n // per_col(size))
    else:
        # the FEWEST columns first: one tall column at >= 85% of the size reads as a scroll; two short ones at full
        # size read as a block (the approved cover). Only the last allowance shrinks all the way to the floor.
        for target in range(1, max_cols + 1):
            sz = base * s
            lo = fl if target == max_cols else max(fl, 0.85 * base * s)
            while True:
                cols = -(-n // per_col(sz))
                if cols <= target or sz <= lo + 1e-6:
                    break
                sz = max(lo, sz * 0.96)
            if cols <= target:
                break
    if cols > max_cols:
        raise vl.VLTextOverflow("{}: the {} {!r} needs {} vertical columns even at {:.0f}pt — shorten it".format(
            k.name, field, text[:24], cols, sz))
    paras = [text]
    clauses = _clauses(text)
    if cols >= 2 and len(clauses) >= 2:
        z = sz
        while z >= max(fl, 0.75 * sz) - 1e-6:           # pack whole clauses into columns, a little smaller if need be
            per, segs = per_col(z), [""]
            for c_ in clauses:
                if len(c_) > per:
                    segs = None
                    break
                if len(segs[-1]) + len(c_) <= per:
                    segs[-1] += c_
                else:
                    segs.append(c_)
            if segs and len(segs) <= max_cols and (size is None or z == size):
                paras, sz, cols = segs, z, len(segs)
                break
            if size is not None:
                break
            z *= 0.96
    adv = sz * (1.0 + spacing) / 72.0
    w = cols * sz * 1.28 / 72.0 + 0.06
    rows = max(len(p_) for p_ in paras) if len(paras) > 1 else -(-n // cols)     # characters in the longest column
    h = min(h_max, rows * adv + 0.12)
    x = right - w
    col = color or _color(k, ckey)

    def draw():
        tb = dk.text(slide, x, top, w, h, [k.runs(p_, sz, col, bold, role) for p_ in paras], space_after=0)
        for p in tb.text_frame.paragraphs:
            for r in p.runs:
                r._r.get_or_add_rPr().set("spc", str(int(round(sz * spacing * 100))))
        na.vertical(tb)
    return (x, top, w, h), sz, draw


def display(k, slide, rect, text, field, *, highlight=None, caps=True, ink=None, hl=None, hl_ink=None,
            align="l", anchor="t", floor=None, sit="top"):
    """PLAN poster-scale type in `rect`: measured, shrinking to the field's floor, refused past it; Latin set in
    capitals; `highlight` (words of the caller's own text) set on a highlighter. Lines break as the rest of the kit
    breaks them (_flow's order): at a clause mark first, else a little smaller, else a balanced narrower measure —
    never a lone CJK character or a lone word on the last line ("一盏茶的时 / 间", seen on the first render).
    `sit="bottom"` sets the words against the BOTTOM of the planned box (the box is reserved at the lint's 1.2 em a
    line but drawn at 0.86, so top-set words leave ~0.5in of reserve below them: the ink then ends 0.05in + 0.17 em above
    the box's foot — measured on the render, 2026-10-15). Returns (rect, size, draw)."""
    base, role, bold, ckey, _italic, field_floor = vl.TYPE[k.name][field]
    floor = field_floor if floor is None else floor    # a page may let display type shrink further than its field
    s = ctx(k)[2]
    t = text.upper() if caps and not dk._has_cjk(text) else text
    hi = None
    if highlight is not None:
        hi = str(highlight).strip()
        if not hi or hi.upper() not in t.upper():
            raise ValueError("{}: highlight= must be words of the {} itself, got {!r}".format(k.name, field, highlight))
    x, y, w, h = rect
    sz, fl = base * s, max(9.0, floor * s)
    # measure the weight that RENDERS: Kit.run sets CJK display type bold where the Latin face has no CJK (poster's
    # Impact), and bold Hiragino is wider — measured light, "预算 budget" was one line and rendered two (2026-10-05)
    bold = bool(bold) or (dk._has_cjk(t) and role in ("display", "numeral") and bool(k.L.get("ea_heavy")))

    def measure(lines_, sz_, w_):
        # reserve what the delivery lint measures (~1.2 em a line; it never credits spacing below single), though
        # the type is SET at 0.86 — measured 2026-10-05: a block reserved at 0.86 read as overlapping the line under it.
        # Each line is counted in the faces Kit.runs draws it in (vl._measure_faces): a CJK line's Latin words and
        # figures in its Latin face too — read in Songti SC, whose figures are narrow, a figure that breaks in the
        # render fitted the plan (2026-10-23) — and a line that is mostly figures in the lining face that sets it
        return sum(dk.measure_text([(l_, bool(bold))], w_, sz_, line_h_factor=dk._LINT_LINE_H,
                                   **vl._measure_faces(k, role, l_))
                   for l_ in (lines_ or [t]))
    def words_fit(sz_):
        # every Latin word must fit the line: LibreOffice breaks "1,250,000" after a comma, and a long token inside
        # Chinese text ("预算 Supercalifragilistic…", a URL) ran 8.9in past its box with no gate noticing (final
        # review) — so each non-CJK token is measured in the Latin faces it renders in, whatever else the text holds:
        # Kit.runs sets the figures of an old-style face in a lining one (vl._drawn_width). Measured in its role's
        # Hoefler Text, "2025–2026" was planned whole in a 3.2in box and rendered "2025– / 2026" (2026-10-23)
        for wd in vl._words(t):
            if dk._has_cjk(wd):
                continue                                   # CJK breaks between any two characters
            if vl._drawn_width(k, role, wd, sz_, bold, False, t) > w - dk.TEXT_INSET_LR:
                return False
        return True
    # measured in HEADROOM of the box and drawn at its full width, as every other field (vl.HEADROOM): on the CI's
    # Linux faces a poster title measured to fit exactly took one more line than its box held (2026-10-09)
    wm = w * vl.HEADROOM

    def need_at(sz_):
        # the lint's line model AND the glyph breaks the render follows — the larger: on Linux's stand-in faces the
        # glyph breaks took a line more than the lint model, and the title left its box (CI, 2026-10-09)
        return max(measure(None, sz_, wm), measure(vl._break_lines(k, field, t, sz_, wm), sz_, wm))
    while True:
        need = need_at(sz)
        if (need <= h and words_fit(sz) and not vl._figure_breaks(k, field, t, sz, wm)) or sz <= fl + 1e-6:
            break
        sz = max(fl, sz * 0.93)
    if need > h + 1e-6 or not words_fit(sz):
        raise vl.VLTextOverflow("{}: the {} {!r} does not fit {:.2f}x{:.2f}in even at {:.0f}pt — shorten it".format(
            k.name, field, text[:24], w, h, sz))
    def widowed(sz_, w_):
        # a Latin headline stacked one word a line ("THREE / MOVES.") is a poster's stack, not a widow
        if not vl._widowed(k, field, t, sz_, w_):
            return False
        ls = vl._break_lines(k, field, t, sz_, w_)
        return dk._has_cjk(t) or len(ls) < 2 or len(vl._words(ls[-2])) > 1

    lines, bw = None, wm                           # bw: the MEASURE; the box is drawn (w - wm) wider
    if field in vl._NO_WIDOW:
        sz2, tries = sz, 0
        while widowed(sz2, wm) and sz2 * 0.95 >= fl and tries < 10:
            sz2, tries = sz2 * 0.95, tries + 1
        fit = vl._phrase_lines(k, field, t, sz, wm, max(fl, min(0.7 * sz, sz2)))
        if fit is not None and (hi is None or any(hi.upper() in l_.upper() for l_ in fit[1])):
            sz2, lines = fit                       # a highlight is never split across a clause break
        elif (by_word := vl._word_lines(k, field, t, sz, wm, fl, hi)) is not None:
            sz2, lines = by_word
        elif widowed(sz2, wm):
            sz2 = sz
            bw = vl._balanced_width(k, field, t, sz, wm) or wm
        if measure(lines, sz2, bw) <= h + 1e-6:
            sz, need = sz2, measure(lines, sz2, bw)
        else:                                      # a guard, not a path: the plain fit stands
            lines, bw = None, wm
    if lines is None:                              # a wrapping title is SET in its measured lines (vl._set_lines)
        ls = vl._set_lines(k, field, t, sz, bw)
        if ls and measure(ls, sz, bw) <= h + 1e-6:
            lines, need = ls, measure(ls, sz, bw)
    bw = min(w, bw + (w - wm))
    if align == "r":
        x = x + w - bw
    elif align == "c":
        x = x + (w - bw) / 2.0
    ty = y if anchor == "t" else (y + h - need if anchor == "b" else y + (h - need) / 2.0)
    col = dk.RGBColor.from_string(ink) if ink else _color(k, ckey)

    def runs_for(piece):
        if hi and hi.upper() in piece.upper():
            i = piece.upper().index(hi.upper())
            j = i + len(hi)
            out = []
            for part, marked in ((piece[:i], False), (piece[i:j], True), (piece[j:], False)):
                if part and marked:
                    out += [dk.mark(r, hl) for r in k.runs(part, sz, dk.RGBColor.from_string(hl_ink), bold, role)]
                elif part:
                    out += k.runs(part, sz, col, bold, role)
            return out
        return k.runs(piece, sz, col, bold, role)

    def draw():
        al = {"l": dk.PP_ALIGN.LEFT, "c": dk.PP_ALIGN.CENTER, "r": dk.PP_ALIGN.RIGHT}[align]
        dk.text(slide, x, ty, bw, need, [runs_for(l_) for l_ in (lines or [t])], align=al, space_after=0,
                line_spacing=0.86, anchor=dk.MSO_ANCHOR.BOTTOM if sit == "bottom" else dk.MSO_ANCHOR.TOP)
    return (x, ty, bw, need), sz, draw


def place_image(k, slide, image, rect, page, treat="frame"):
    """The caller's picture in `rect` with the kit's own placement (feather for ink, a frame for the others)."""
    return vl._place_image(k, slide, image, rect, vl.L_((0, 0, 1, 1), treat, None), page)


def compose(k, slide, page, fields, image):
    fns = COMPOSERS.get(k.name, {})
    if page not in fns:
        raise NotImplementedError("{}.{}(): no composition is registered for this page".format(k.name, page))
    if page == "image_text" and image is None:
        raise ValueError("{}.image_text(): image= is required — for text alone use section(), quote() or points()"
                         .format(k.name))
    if not any(text_of(fields, f) for f in vl.PAGE_FIELDS[page] if f != "items") and not fields.get("items") \
            and image is None:
        raise ValueError("{}.{}(): nothing to place — pass the words".format(k.name, page))
    n0 = len(slide.shapes)
    had = [sh._element for sh in slide.shapes]
    state = dict(k.__dict__)
    mark = len(_REMOVED)
    last = None
    for a in range(ALTS.get((k.name, page), 1)):
        _ALT[0] = a
        try:
            rects = fns[page](k, slide, fields, image) or {}
            break
        except vl.VLTextOverflow as e:            # the copy does not fit THIS layout: undo it, try the next
            last = e
            undo(slide, n0, mark)
            k.__dict__.clear()
            k.__dict__.update(state)
        except Exception:                         # any other refusal leaves the slide as it found it, too
            undo(slide, n0, mark)
            k.__dict__.clear()
            k.__dict__.update(state)
            raise
        finally:
            _ALT[0] = 0
    else:
        raise last
    del _REMOVED[mark:]                           # the attempt stands: what it took off stays off
    for sh in slide.shapes:                       # by shape, not by count: a page may take a piece of its ground off first
        if sh._element not in had:
            dk._compose_tag(sh, vl=k.name)
    if getattr(k, "memo", None):
        vl._MEMO[k.name] = dict(k.memo)        # ordinary pages (rs.ground) read the deck's remembered extras
    return {"rects": rects, "image": None, "free": None}


_REMOVED = []        # (parent, index, element) an attempt took off the slide — put back if the attempt is undone


def remove_tracked(el):
    """Take `el` off the slide so that an undone attempt can put it back (drafting's old project block)."""
    parent = el.getparent()
    _REMOVED.append((parent, parent.index(el), el))
    parent.remove(el)


def undo(slide, n0, mark):
    """Undo an attempt: put back what it took off (first, so the shape indices are the ones n0 was counted in), then
    remove what it drew after the first n0 shapes. `mark` is len(_REMOVED) when the attempt began."""
    while len(_REMOVED) > mark:
        parent, idx, el = _REMOVED.pop()
        parent.insert(idx, el)
    _unbuild(slide, n0)


def _unbuild(slide, n0):
    """Remove everything an attempt drew after the first n0 shapes (and the picture links it added), so the next
    layout starts from the bare ground. Declarations live in shape names, so nothing else needs undoing. A picture
    link is dropped only when nothing on the slide still uses it: the caller's own picture of the same file shares it
    (dropping it left a dangling r:embed — the reopened deck failed, final review 2026-10-09)."""
    from pptx.oxml.ns import qn
    for sh in list(slide.shapes)[n0:]:
        el = sh._element
        rids = {b.get(qn("r:embed")) for b in el.iter(qn("a:blip")) if b.get(qn("r:embed"))}
        el.getparent().remove(el)
        for rid in rids:
            if slide._element.xpath('.//*[@r:embed="{}"]'.format(rid)):
                continue
            try:
                slide.part.drop_rel(rid)
            except Exception:
                pass


def paint_ground(k, slide):
    fn = GROUNDS.get(k.name)
    if fn:
        n0 = len(slide.shapes)
        fn(k, slide)
        for sh in list(slide.shapes)[n0:]:
            dk._compose_tag(sh, vl=k.name)


# ═══════════════════════════════════ ink 水墨 ═══════════════════════════════════
import math as _math
import re as _re

_NUM_ZH = "一二三四"


def _ink_seal(k, slide, fields, x, y, size):
    chars = text_of(fields, "seal")
    if not chars:
        return
    W, H, _s, _o = ctx(k)
    x = min(max(x, 0.12), W - size - 0.12)
    y = min(max(y, 0.12), H - size - 0.15)
    na.seal(slide, x, y, size, chars, fill=k.P["accents"][0], ink="F6EEE6",
            face=k.ea_face("display", chars) or k.face("display"))


def _ink_sun(k, slide, cx, cy, d, clear=()):
    """The sun (a moon on the night ground) at its designed spot — or its mirror, or high on the page — wherever it
    stays clear of the words; when nowhere is clear it is left out (it is ornament; the horizontal fallback once put
    it on the closing title)."""
    W, H, s, _o = ctx(k)
    pad = 0.15 * s
    for x, y in ((cx, cy), (W - cx, cy), (cx, 0.14 * H), (W - cx, 0.14 * H)):
        r = (x - d / 2, y - d / 2, d, d)
        on_page = r[0] >= 0.1 and r[1] >= 0.1 and r[0] + d <= W - 0.1 and r[1] + d <= H - 0.1
        if on_page and not any(r[0] < c[0] + c[2] + pad and c[0] < r[0] + d + pad and r[1] < c[1] + c[3] + pad
                               and c[1] < r[1] + d + pad for c in clear):
            sun_ = dk.decorative(na.disc(slide, x, y, d, k.P["sun"]), "the ink language's sun (a moon on the night ground)")
            dk.overlap_intent(sun_ if sun_ is not None else slide.shapes[-1],
                              "the sun sets behind the ink ridges: the ridge in front of it is the picture")
            return


def _ink_hairline(k, slide, x, y0, y1, alpha=0.45):
    return lambda: na.seg(slide, x, y0, x, y1, k.P["ink"], w=0.5, alpha=alpha)


def _vink_bottom(r, sz, spacing=0.12):
    """Where the LAST CHARACTER of a vertical column (vcol's planned rect `r` at `sz`pt) ends: the rect carries 0.12in
    of slack and the tracking after the final glyph below it — measured on the render, the ink ends 0.12-0.17in above
    the rect's foot (2026-10-15)."""
    return r[1] + r[3] - 0.12 - sz * spacing / 72.0


def _run_all(draws):
    for d in draws:
        d()


@register("ink", "cover", alts=2)
def _ink_cover(k, slide, f, image):
    W, H, s, o = ctx(k)
    title, kicker, sub = text_of(f, "title"), text_of(f, "kicker"), text_of(f, "subtitle")
    rects, draws, clear = {}, [], []
    if kicker:
        r, d = flow(k, slide, "cover", (0.07 * W, 0.06 * H, 0.45 * W, 0.08 * H), [("kicker", kicker)])
        rects.update(r); draws.append(d); clear.extend(r.values())
    if title and is_vertical(title) and (sub is None or is_vertical(sub)):
        r1, _z, d1 = vcol(k, slide, W * (0.90 if o == "land" else 0.92), 0.09 * H,
                          H * (0.62 if o == "land" else 0.46), title, "title")
        rects["title"] = r1; draws.append(d1); clear.append(r1)
        if sub:
            r2, _z2, d2 = vcol(k, slide, r1[0] - 0.36 * s, 0.12 * H, r1[3] * 0.85, sub, "subtitle")
            rects["subtitle"] = r2; draws.append(d2); clear.append(r2)
            draws.append(_ink_hairline(k, slide, r1[0] - 0.18 * s, 0.12 * H, max(r2[1] + r2[3], 0.12 * H + 0.5)))
        seal_at = (r1[0] + r1[2] / 2.0, r1[1] + r1[3] + 0.2 * s)
    else:
        col = (0.50 * W, 0.16 * H, 0.42 * W, 0.40 * H) if o == "land" else (0.08 * W, 0.12 * H, 0.84 * W, 0.34 * H)
        items = [(x_, t) for x_, t in (("title", title), ("subtitle", sub)) if t]
        r, d = flow(k, slide, "cover", col, items, anchor="top")
        rects.update(r); draws.append(d); clear.extend(r.values())
        low = max((v[1] + v[3] for v in r.values()), default=col[1])
        seal_at = (col[0] + 0.3 * s, low + 0.3 * s)
    _ink_sun(k, slide, (0.20 if o == "land" else 0.22) * W, (0.30 if o == "land" else 0.58) * H, 0.95 * s, clear=clear)
    na.ink_ridges(slide, color=k.P["ink"], layers=na.INK_LAYERS[o], seed=1,
                  peak_span=(0.0, 0.62) if o == "land" else (0.0, 1.0), keep_clear=clear)
    _run_all(draws)
    z = 0.62 * s
    _ink_seal(k, slide, f, seal_at[0] - z / 2.0, seal_at[1], z)
    return rects


@register("ink", "section", alts=2)
def _ink_section(k, slide, f, image):
    W, H, s, o = ctx(k)
    num, kicker, title = text_of(f, "number"), text_of(f, "kicker"), text_of(f, "title")
    rects, draws, clear = {}, [], []
    left = (0.10 * W, 0.16 * H, 0.38 * W, 0.56 * H) if o == "land" else (0.08 * W, 0.08 * H, 0.84 * W, 0.30 * H)
    items = [(x_, t) for x_, t in (("kicker", kicker), ("number", num)) if t]
    r, d = flow(k, slide, "section", left, items, anchor="top", ink=k.P["text_accents"][0], start={"number": 150 * s})
    rects.update(r); draws.append(d); clear.extend(r.values())
    if title:
        if is_vertical(title):
            r1, _z, d1 = vcol(k, slide, W * (0.86 if o == "land" else 0.90), (0.14 if o == "land" else 0.42) * H,
                              H * (0.60 if o == "land" else 0.42), title, "title")
        else:
            col = (0.52 * W, 0.20 * H, 0.40 * W, 0.50 * H) if o == "land" else (0.08 * W, 0.42 * H, 0.84 * W, 0.34 * H)
            rr, d1 = flow(k, slide, "section", col, [("title", title)], anchor="top")
            r1 = rr.get("title", col)
        rects["title"] = r1; draws.append(d1); clear.append(r1)
    na.ink_ridges(slide, color=k.P["ink"], layers=na.INK_LAYERS["faint"], seed=2, peak_span=(0.0, 1.0), keep_clear=clear)
    _run_all(draws)
    if rects.get("title"):
        rt, z = rects["title"], 0.5 * s
        _ink_seal(k, slide, f, rt[0] + rt[2] / 2.0 - z / 2.0, rt[1] + rt[3] + 0.18 * s, z)
    return rects


@register("ink", "image_text")
def _ink_image_text(k, slide, f, image):
    W, H, s, o = ctx(k)
    if o == "land":
        img, col = (0.04 * W, 0.08 * H, 0.52 * W, 0.84 * H), (0.62 * W, 0.16 * H, 0.32 * W, 0.68 * H)
    else:
        img, col = (0.05 * W, 0.04 * H, 0.90 * W, 0.46 * H), (0.08 * W, 0.53 * H, 0.84 * W, 0.40 * H)
    items = [(x_, text_of(f, x_)) for x_ in ("kicker", "title", "body", "caption") if text_of(f, x_)]
    r, d = flow(k, slide, "image_text", col, items, anchor="middle" if o == "land" else "top")
    place_image(k, slide, image, img, "image_text", treat="feather")
    d()
    if r:
        low = max(v[1] + v[3] for v in r.values())
        z = 0.45 * s
        _ink_seal(k, slide, f, col[0], low + 0.2 * s, z)
    return r


@register("ink", "quote", alts=2)
def _ink_quote(k, slide, f, image):
    W, H, s, o = ctx(k)
    q, attr = text_of(f, "quote"), text_of(f, "attribution")
    rects, draws, clear = {}, [], []
    if q and is_vertical(q) and (attr is None or is_vertical(attr)) and o == "land":
        parts = [p for p in _re.split(r"(?<=[，、；])", q) if p]
        cols = [parts[0], "".join(parts[1:])] if len(parts) > 1 else [q]
        right, top = 0.80 * W, 0.11 * H
        # a couplet is two EQUAL columns: one size, each line one column (a weak-model run split the second line
        # into two short columns because each line was sized on its own)
        spans = [(top + i * 0.14 * H, 0.76 * H - i * 0.14 * H) for i in range(len(cols))]
        z = min(vcol(k, slide, right, y_, h_, c, "quote", max_cols=1)[1] for (y_, h_), c in zip(spans, cols))
        for i, ((y_, h_), c) in enumerate(zip(spans, cols)):
            r1, _z, d1 = vcol(k, slide, right, y_, h_, c, "quote", max_cols=1, size=z)
            rects["quote%d" % i] = r1; draws.append(d1); clear.append(r1)
            right = r1[0] - 0.40 * s
        if attr:
            r2, _z2, d2 = vcol(k, slide, right, 0.48 * H, 0.32 * H, attr, "attribution")
            rects["attribution"] = r2; draws.append(d2); clear.append(r2)
        seal_at = (right - 0.1 * s, 0.82 * H)
    else:
        col = (0.14 * W, 0.22 * H, 0.62 * W, 0.50 * H) if o == "land" else (0.08 * W, 0.16 * H, 0.84 * W, 0.46 * H)
        items = [(x_, t) for x_, t in (("quote", q), ("attribution", attr)) if t]
        r, d = flow(k, slide, "quote", col, items, anchor="middle")
        rects.update(r); draws.append(d); clear.extend(r.values())
        low = max((v[1] + v[3] for v in r.values()), default=col[1])
        seal_at = (col[0] + 0.2 * s, low + 0.25 * s)
    _ink_sun(k, slide, 0.21 * W, (0.22 if o == "land" else 0.10) * H, 0.62 * s, clear=clear)
    na.ink_ridges(slide, color=k.P["ink"], layers=na.INK_LAYERS["faint"], seed=3,
                  peak_span=(0.0, 0.45), keep_clear=clear)
    _run_all(draws)
    _ink_seal(k, slide, f, seal_at[0] - 0.24 * s, seal_at[1], 0.48 * s)
    return rects


@register("ink", "data", alts=2)
def _ink_data(k, slide, f, image):
    W, H, s, o = ctx(k)
    num, label, note = text_of(f, "number"), text_of(f, "label"), text_of(f, "note")
    if o == "land":
        cx, cy, R = 0.27 * W, 0.50 * H, 0.33 * H
    else:
        cx, cy, R = 0.50 * W, 0.28 * H, 0.32 * W
    R = fit_circle(k, cx, cy, 2 * R + 0.1 * s) / 2.0 - 0.05 * s     # the brush's wobble stays on the page too
    rects, draws, clear = {}, [], [(cx - R, cy - R, 2 * R, 2 * R)]
    if num:
        inner = (cx - R * 0.80, cy - R * 0.70, R * 1.60, R * 1.40)   # the brush ring's interior is ~1.66R wide
        r, d = flow(k, slide, "data", inner, [("number", num)], anchor="middle", align="c")
        rects.update(r); draws.append(d)
    if o == "land" and label and is_vertical(label) and (note is None or is_vertical(note)):
        x0 = cx + R + 0.9 * s
        r1, _z, d1 = vcol(k, slide, x0 + 1.2 * s, 0.18 * H, 0.60 * H, label, "label")
        rects["label"] = r1; draws.append(d1); clear.append(r1)
        if note:
            r2, _z2, d2 = vcol(k, slide, r1[0] - 0.42 * s, 0.20 * H, 0.52 * H, note, "note")
            rects["note"] = r2; draws.append(d2); clear.append(r2)
            draws.append(_ink_hairline(k, slide, r1[0] - 0.21 * s, 0.20 * H, 0.20 * H + max(r1[3], r2[3]), 0.4))
        seal_at = (r1[0] + r1[2] / 2.0, r1[1] + r1[3] + 0.2 * s)
    else:
        hcol = ((cx + R + 0.6 * s, 0.22 * H, 0.92 * W - (cx + R + 0.6 * s), 0.56 * H) if o == "land"
                else (0.08 * W, cy + R + 0.4 * s, 0.84 * W, 0.88 * H - (cy + R + 0.4 * s)))
        items = [(x_, t) for x_, t in (("label", label), ("note", note)) if t]
        r, d = flow(k, slide, "data", hcol, items, anchor="middle" if o == "land" else "top")
        rects.update(r); draws.append(d); clear.extend(r.values())
        low = max((v[1] + v[3] for v in r.values()), default=hcol[1])
        seal_at = (hcol[0] + 0.3 * s, low + 0.25 * s)
    na.enso(slide, cx, cy, R, R * 0.17, color=k.P["ink"], seed=5)
    na.ink_ridges(slide, color=k.P["ink"], layers=na.INK_LAYERS["faint"], seed=4, peak_span=(0.4, 1.0), keep_clear=clear)
    _run_all(draws)
    _ink_seal(k, slide, f, seal_at[0] - 0.22 * s, seal_at[1], 0.45 * s)
    return rects


@register("ink", "closing", alts=2)
def _ink_closing(k, slide, f, image):
    W, H, s, o = ctx(k)
    title, line = text_of(f, "title"), text_of(f, "line")
    rects, draws, clear = {}, [], []
    if title and is_vertical(title) and (line is None or is_vertical(line)):
        r1, _z, d1 = vcol(k, slide, W * (0.62 if o == "land" else 0.70), 0.10 * H, H * (0.56 if o == "land" else 0.44),
                          title, "title")
        rects["title"] = r1; draws.append(d1); clear.append(r1)
        if line:
            r2, _z2, d2 = vcol(k, slide, r1[0] - 0.4 * s, 0.14 * H, r1[3] * 0.8, line, "line")
            rects["line"] = r2; draws.append(d2); clear.append(r2)
        seal_at = (r1[0] + r1[2] / 2.0, r1[1] + r1[3] + 0.2 * s)
    else:
        col = (0.12 * W, 0.18 * H, 0.76 * W, 0.36 * H) if o == "land" else (0.08 * W, 0.12 * H, 0.84 * W, 0.34 * H)
        items = [(x_, t) for x_, t in (("title", title), ("line", line)) if t]
        r, d = flow(k, slide, "closing", col, items, anchor="top", align="c")
        rects.update(r); draws.append(d); clear.extend(r.values())
        low = max((v[1] + v[3] for v in r.values()), default=col[1])
        seal_at = (W / 2.0, low + 0.25 * s)
    _ink_sun(k, slide, (0.80 if o == "land" else 0.75) * W, (0.20 if o == "land" else 0.52) * H, 1.1 * s, clear=clear)
    na.ink_ridges(slide, color=k.P["ink"], layers=na.INK_LAYERS[o], seed=7, peak_span=(0.2, 1.0), keep_clear=clear)
    _run_all(draws)
    _ink_seal(k, slide, f, seal_at[0] - 0.25 * s, seal_at[1], 0.5 * s)
    return rects


@register("ink", "points", alts=2)
def _ink_points(k, slide, f, image):
    W, H, s, o = ctx(k)
    title, kicker = text_of(f, "title"), text_of(f, "kicker")
    pts = points_of(f.get("items"))
    vertical_ok = (o == "land" and all(is_vertical(h) and (l is None or is_vertical(l)) for h, l in pts)
                   and (title is None or is_vertical(title)))
    rects, draws, clear = {}, [], []
    if vertical_ok:                                    # columns read right to left, as a book is
        right = 0.93 * W
        tail = 0.2 * s                                 # a column rule runs this far past the last of its words
        if title:
            r0, z0, d0 = vcol(k, slide, right, 0.10 * H, 0.60 * H, title, "title")
            rects["title"] = r0; draws.append(d0); clear.append(r0)
            right = r0[0] - 0.55 * s
        n = len(pts)
        step = min(2.35 * s, (right - 0.10 * W) / n)
        feet = []
        for i, (head, line) in enumerate(pts):
            cr_ = right - i * step
            nr, nd = flow(k, slide, "points", (cr_ - step * 0.75, 0.10 * H, step * 0.6, 0.09 * H), [("mark", _NUM_ZH[i])],
                          align="c", start={"mark": 30 * s})
            rh, zh, dh = vcol(k, slide, cr_ - step * 0.12, 0.23 * H, 0.42 * H, head, "item_head")
            draws += [nd, dh]; clear += list(nr.values()) + [rh]
            foot = _vink_bottom(rh, zh)
            if line:
                rl, zl, dl = vcol(k, slide, rh[0] - 0.18 * s, 0.25 * H, 0.50 * H, line, "item_line")
                draws.append(dl); clear.append(rl)
                foot = max(foot, _vink_bottom(rl, zl))
            feet.append(foot)
        # the rule between two columns stops at the words of the LONGER one (it ran to a fixed 0.76H; then to its right
        # column's words only, and a long column beside a short one ran 2.5in past it — final review 2026-10-16)
        for i in range(n - 1):
            draws.append(_ink_hairline(k, slide, right - i * step - step * 0.96, 0.12 * H,
                                       max(feet[i], feet[i + 1]) + tail, 0.3))
        if title:
            draws.append(_ink_hairline(k, slide, rects["title"][0] - 0.28 * s, 0.12 * H, _vink_bottom(r0, z0) + tail, 0.45))
        seal_at = ((rects["title"][0] + rects["title"][2] / 2.0) if title else right,
                   (rects["title"][1] + rects["title"][3] + 0.2 * s) if title else 0.82 * H)
    else:
        top = 0.10 * H
        head_items = [(x_, t) for x_, t in (("kicker", kicker), ("title", title)) if t]
        r, d = flow(k, slide, "points", (0.08 * W, top, 0.84 * W, (0.20 if alt() == 0 else 0.30) * H), head_items,
                    anchor="top")
        rects.update(r); draws.append(d); clear.extend(r.values())
        y0 = max((v[1] + v[3] for v in r.values()), default=top) + 0.35 * s
        cols = 1 if (alt() == 0 or len(pts) < 3) else 2         # long copy, 3-4 points: two columns of rows
        rows = -(-len(pts) // cols)
        row_h, colw = (0.86 * H - y0) / rows, 0.84 * W / cols
        cjk_num = title is not None and is_cjk_text(title)
        for i, (head, line) in enumerate(pts):
            x, y = 0.08 * W + (i % cols) * colw, y0 + (i // cols) * row_h
            nr, nd = flow(k, slide, "points", (x, y, 0.9 * s, row_h), [("mark", _NUM_ZH[i] if cjk_num else str(i + 1))],
                          start={"mark": 30 * s})
            tr, td_ = flow(k, slide, "points", (x + 1.0 * s, y, colw - 1.15 * s, row_h - 0.12 * s),
                           [(x_, t) for x_, t in (("item_head", head), ("item_line", line)) if t], anchor="top")
            draws += [nd, td_]; clear += list(nr.values()) + list(tr.values())
            if i // cols < rows - 1:
                # the rule hangs 0.2in under THIS row's words (it sat at the row's far edge: 1.1in below two short rows),
                # or half-way to the next row when the copy is long and the rows are close
                low = max([v[1] + v[3] for v in tr.values()] + [y])
                yy = low + min(0.2 * s, max(0.02, (y + row_h - low) / 2.0))
                draws.append(lambda x=x, yy=yy: na.seg(slide, x, yy, x + colw - 0.25 * s, yy, k.P["ink"], w=0.5, alpha=0.25))
        seal_at = (0.86 * W, 0.12 * H)
    na.ink_ridges(slide, color=k.P["ink"], layers=na.INK_LAYERS["faint"], seed=6, peak_span=(0.0, 1.0), keep_clear=clear)
    _run_all(draws)
    _ink_seal(k, slide, f, seal_at[0] - 0.25 * s, seal_at[1], 0.5 * s)
    return rects


# ═══════════════════════════════════ poster 海报大字 ═══════════════════════════════════
# One saturated field per page, in turn. Every text colour is chosen against ITS field (tested >= 4.5:1).
POSTER_FIELDS = {
    "light": [
        dict(bg="1F3BFF", ink="F3F0E8", accent="D7FF3B", panel="141414", panel_ink="F3F0E8", panel_accent="D7FF3B",
             hl="D7FF3B", hl_ink="141414", block=("D7FF3B", "141414")),
        dict(bg="D7FF3B", ink="141414", accent="1F3BFF", panel="141414", panel_ink="F3F0E8", panel_accent="D7FF3B",
             hl="141414", hl_ink="D7FF3B", block=("1F3BFF", "141414")),
        dict(bg="141414", ink="F3F0E8", accent="D7FF3B", panel="D7FF3B", panel_ink="141414", panel_accent="141414",
             hl="D7FF3B", hl_ink="141414", block=("D7FF3B", "FF4B1F")),
        dict(bg="FF4B1F", ink="141414", accent="141414", panel="141414", panel_ink="F3F0E8", panel_accent="FF4B1F",
             hl="141414", hl_ink="FF4B1F", block=("141414", "F3F0E8"))],
    "paper": [
        dict(bg="F3F0E8", ink="141414", accent="1F3BFF", panel="141414", panel_ink="F3F0E8", panel_accent="F3F0E8",
             hl="1F3BFF", hl_ink="F3F0E8", block=("1F3BFF", "141414")),
        dict(bg="F3F0E8", ink="141414", accent="1F3BFF", panel="1F3BFF", panel_ink="F3F0E8", panel_accent="F3F0E8",
             hl="141414", hl_ink="F3F0E8", block=("141414", "1F3BFF")),
        dict(bg="141414", ink="F3F0E8", accent="9AA8FF", panel="F3F0E8", panel_ink="141414", panel_accent="1F3BFF",
             hl="1F3BFF", hl_ink="F3F0E8", block=("1F3BFF", "F3F0E8")),
        dict(bg="1F3BFF", ink="F3F0E8", accent="F3F0E8", panel="F3F0E8", panel_ink="141414", panel_accent="1F3BFF",
             hl="F3F0E8", hl_ink="1F3BFF", block=("F3F0E8", "141414"))],
}


def _away(bg, ink, t=0.14):
    """An ordinary page's card on a field: the field pushed AWAY from its ink (a near-black field is lifted), so the
    field's own ink and accent read on the card as they do on the field."""
    b = vl._rgb(bg)
    if vl._lum(ink) > vl._lum(bg):
        to, t = ((255, 255, 255), 0.10) if vl._lum(bg) < 0.03 else ((0, 0, 0), t)
    else:
        to = (255, 255, 255)
    return "".join("{:02X}".format(int(round(b[j] * (1 - t) + to[j] * t))) for j in range(3))


def _poster_ground(k, slide):
    """Every poster page takes the next colour field. The deck's default inks (dk.DEEP …), its card (rs.card) and the
    kit's palette follow the field, so an ORDINARY page started with k.new_slide() stays readable on cobalt as on
    lime — measured 2026-10-05: with the deck-wide palette, a cream dk.DEEP sat on the lime field at 1.1:1."""
    fields = POSTER_FIELDS[k.ground]
    fld = fields[(len(k.prs.slides) - 1) % len(fields)]
    k.field = fld
    card = _away(fld["bg"], fld["ink"])
    k.P = dict(k.P, ground=fld["bg"], ink=fld["ink"], mute=fld["ink"], panel=card,
               text_accents=[fld["accent"], fld["ink"]])
    vl._PAL_OVERRIDE["poster"] = k.P
    na.solid_background(slide, fld["bg"])
    dk.set_ground(fld["bg"])
    # every accent constant vl.use() sets follows the field (text_accents [accent, ink] → magenta, blue, teal): a
    # deck-wide BLUE left step_list's numerals cream on the lime field, 1.0:1
    dk.set_palette(deep=fld["ink"], slate=fld["ink"], mute=fld["ink"], tint=card, magenta=fld["accent"],
                   blue=fld["ink"], teal=fld["accent"], accents=[fld["accent"], fld["ink"]])
    # the components' theme follows the field too (their cards, rules and inks), not only the palette constants
    dark = vl._lum(fld["ink"]) > vl._lum(fld["bg"])
    rule = _away(fld["bg"], fld["ink"])
    # the field's own accent and ink first, then the ground's DESIGNED series colours that read on this field
    own = [fld["accent"], fld["ink"]]
    designed = [c for c in vl.REGISTRY["poster"]["grounds"][k.ground]["roles"]["series"]
                if c.upper() not in [o.upper() for o in own] and dk.contrast_ratio(c, fld["bg"]) >= 3.0]
    dk.set_theme(dict(dk.THEME, ground=fld["bg"], ink=fld["ink"], mute=fld["ink"], card=card, card_ink=fld["ink"],
                      rule=rule, axis=fld["ink"], track=rule, highlight=fld["accent"],
                      series=own + designed, dark=dark))


GROUNDS["poster"] = _poster_ground


def _meta_height(k, kicker):
    """How tall the credit line's kicker is — measured, so a long one wraps and the page starts below it (a 13-word
    kicker ran into the cover title on a square page, 2026-10-05)."""
    W, H, s, _o = ctx(k)
    if not kicker:
        return 0.4 * s
    t = kicker if dk._has_cjk(kicker) else kicker.upper()
    return max(0.4 * s, dk.measure_text([(t, True)], 0.62 * W, max(9.0, 11.0 * s), line_h_factor=dk._LINT_LINE_H,
                                        **vl._measure_faces(k, "mono", t)))      # in the faces it is drawn in


def _below_meta(k, rect, kicker):
    """`rect` starting below the credit line (shortened by what it gave up), when the kicker reaches into it."""
    W, H, s, _o = ctx(k)
    x, y, w, h = rect
    floor_y = 0.045 * H + _meta_height(k, kicker) + 0.12 * s
    if y >= floor_y:
        return rect
    return (x, floor_y, w, max(0.3, h - (floor_y - y)))


def _poster_meta(k, slide, kicker):
    """The fine print: the caller's kicker left, the page number right — a poster's credit line."""
    W, H, s, _o = ctx(k)
    fld = k.field
    sz = max(9.0, 11.0 * s)
    col = dk.RGBColor.from_string(fld["ink"])
    if kicker:
        t = kicker if dk._has_cjk(kicker) else kicker.upper()
        dk.text(slide, 0.04 * W, 0.045 * H, 0.62 * W, _meta_height(k, kicker), [k.runs(t, sz, col, True, "mono")],
                space_after=0)
    dk.text(slide, 0.76 * W, 0.045 * H, 0.20 * W, 0.4 * s, [k.runs("{:02d}".format(len(k.prs.slides)), sz, col, True, "mono")],
            align=dk.PP_ALIGN.RIGHT, space_after=0)


def _blocks(k, slide, blocks):
    for (bx, by, bw, bh, deg), fill in zip(blocks, k.field["block"]):
        na.clipped_block(slide, bx, by, bw, bh, deg, fill=fill)


@register("poster", "cover")
def _poster_cover(k, slide, f, image):
    W, H, s, o = ctx(k)
    fld = k.field
    title, kicker, sub, hl = text_of(f, "title"), text_of(f, "kicker"), text_of(f, "subtitle"), text_of(f, "highlight")
    if o == "land":
        trect = (0.035 * W, 0.11 * H, 0.56 * W, 0.84 * H)
        blocks = ((0.63 * W, 0.45 * H, 0.37 * W, 0.37 * W, -9.0), (0.79 * W, 0.66 * H, 0.26 * W, 0.39 * H, -9.0))
    else:
        trect = (0.06 * W, 0.08 * H, 0.88 * W, 0.56 * H)
        blocks = ((0.46 * W, 0.74 * H, 0.60 * W, 0.40 * W, -9.0), (0.70 * W, 0.86 * H, 0.40 * W, 0.20 * H, -9.0))
    trect = _below_meta(k, trect, kicker)
    rects, draws = {}, []
    if sub:
        srect = (trect[0], trect[1] + trect[3] - 0.9 * s, trect[2], 0.9 * s)
        r, d = flow(k, slide, "cover", srect, [("subtitle", sub)], anchor="bottom")
        rects.update(r); draws.append(d)
        trect = (trect[0], trect[1], trect[2], trect[3] - 1.0 * s)
    if title:
        r1, _z, d1 = display(k, slide, trect, title, "title", highlight=hl, hl=fld["hl"], hl_ink=fld["hl_ink"],
                             floor=vl.TYPE[k.name]["label"][5])
        rects["title"] = r1; draws.append(d1)
    _blocks(k, slide, blocks)
    _poster_meta(k, slide, kicker)
    _run_all(draws)
    return rects


@register("poster", "section")
def _poster_section(k, slide, f, image):
    W, H, s, o = ctx(k)
    fld = k.field
    num, kicker, title, hl = text_of(f, "number"), text_of(f, "kicker"), text_of(f, "title"), text_of(f, "highlight")
    nrect = _below_meta(k, (0.04 * W, 0.12 * H, 0.44 * W, 0.80 * H) if o == "land" else (0.06 * W, 0.08 * H, 0.88 * W, 0.40 * H),
                        kicker)
    trect = (0.52 * W, 0.26 * H, 0.44 * W, 0.56 * H) if o == "land" else (0.06 * W, 0.52 * H, 0.88 * W, 0.36 * H)
    rects, draws = {}, []
    if num:
        r, _z, d = display(k, slide, nrect, num, "number", caps=False, ink=fld["accent"], anchor="b")
        rects["number"] = r; draws.append(d)
    if title:
        r, _z, d = display(k, slide, trect, title, "label", highlight=hl, hl=fld["hl"], hl_ink=fld["hl_ink"])
        rects["title"] = r; draws.append(d)
    _poster_meta(k, slide, kicker)
    _run_all(draws)
    return rects


@register("poster", "image_text", alts=4)
def _poster_image_text(k, slide, f, image):
    """The picture beside (or over) the headline; for long copy (alt 1) the picture gives the words room — a 14-word
    title with a body and a caption was refused on 4:3, square and A4 (the long-copy corpus, 2026-10-09)."""
    W, H, s, o = ctx(k)
    g = (0.0, 0.10, 0.18, 0.26)[alt()]     # the picture gives the words room, a little then more
    img = (0.52 * W + g * W, 0.12 * H, (0.44 - g) * W, 0.76 * H) if o == "land" else (0.06 * W, 0.08 * H, 0.88 * W, (0.42 - g) * H)
    col = (0.05 * W, 0.14 * H, (0.42 + g) * W, 0.72 * H) if o == "land" else (0.06 * W, (0.54 - g) * H, 0.88 * W, (0.38 + g) * H)
    items = [(x_, text_of(f, x_)) for x_ in ("title", "body", "caption") if text_of(f, x_)]
    r, d = flow(k, slide, "image_text", col, items, anchor="middle" if o == "land" else "top")
    place_image(k, slide, image, img, "image_text")
    _poster_meta(k, slide, text_of(f, "kicker"))
    d()
    return r


@register("poster", "quote")
def _poster_quote(k, slide, f, image):
    W, H, s, o = ctx(k)
    fld = k.field
    q, attr, hl = text_of(f, "quote"), text_of(f, "attribution"), text_of(f, "highlight")
    rects, draws = {}, []
    mrect = (0.03 * W, 0.08 * H, 0.18 * W, 0.40 * H) if o == "land" else (0.06 * W, 0.06 * H, 0.30 * W, 0.18 * H)
    qrect = (0.20 * W, 0.20 * H, 0.74 * W, 0.56 * H) if o == "land" else (0.06 * W, 0.26 * H, 0.88 * W, 0.52 * H)
    r, _z, d = display(k, slide, mrect, "“", "mark", caps=False, ink=fld["accent"], floor=36)
    draws.append(d)
    ya = qrect[1]                      # a secondary field is drawn whether or not its primary is given — the caller's
    if q:                              # words are never dropped for a missing sibling (robustness audit, 2026-10-09)
        # the words sit on the BOTTOM of their box, so the attribution can ride just under it: set from the top, they
        # left 0.5-0.8in of reserve (1.2 em a line reserved, 0.86 drawn) between the last line and the credit
        r1, z1, d1 = display(k, slide, qrect, q, "quote", highlight=hl, hl=fld["hl"], hl_ink=fld["hl_ink"], sit="bottom")
        rects["quote"] = r1; draws.append(d1)
        # the credit's ink starts 0.4in under the quote's last ink: that is 0.05in + 0.17 em under the box's foot, plus
        # the credit's own 0.14in of top room; never above the box (the lint reads the box's foot as the text's)
        ya = max(r1[1] + r1[3] - 0.05 * s, r1[1] + r1[3] + (0.26 - 0.17 * z1 / 72.0) * s)
    if attr:
        ar, ad = flow(k, slide, "quote", (qrect[0], ya, qrect[2], 0.6 * s), [("attribution", attr)], accent=fld["accent"])
        rects.update(ar); draws.append(ad)
    _poster_meta(k, slide, None)
    _run_all(draws)
    return rects


@register("poster", "data")
def _poster_data(k, slide, f, image):
    W, H, s, o = ctx(k)
    num, label, note = text_of(f, "number"), text_of(f, "label"), text_of(f, "note")
    nrect = (0.02 * W, 0.08 * H, 0.52 * W, 0.86 * H) if o == "land" else (0.05 * W, 0.08 * H, 0.90 * W, 0.42 * H)
    lrect = (0.56 * W, 0.24 * H, 0.40 * W, 0.34 * H) if o == "land" else (0.06 * W, 0.54 * H, 0.88 * W, 0.20 * H)
    rects, draws = {}, []
    if num:
        r, _z, d = display(k, slide, nrect, num, "number", caps=False, anchor="b", floor=48)   # 1,250,000 fits one line
        rects["number"] = r; draws.append(d)
    yn = lrect[1]                      # the note stands without a label (see _poster_quote)
    if label:
        r1, _z, d1 = display(k, slide, lrect, label, "label")
        rects["label"] = r1; draws.append(d1)
        yn = r1[1] + r1[3] + 0.2 * s
    if note:
        nr, nd = flow(k, slide, "data", (lrect[0], yn, lrect[2], 1.2 * s), [("note", note)])
        rects.update(nr); draws.append(nd)
    _poster_meta(k, slide, text_of(f, "kicker"))
    _run_all(draws)
    return rects


@register("poster", "closing")
def _poster_closing(k, slide, f, image):
    W, H, s, o = ctx(k)
    fld = k.field
    title, line, hl = text_of(f, "title"), text_of(f, "line"), text_of(f, "highlight")
    trect = (0.05 * W, 0.14 * H, 0.70 * W, 0.58 * H) if o == "land" else (0.06 * W, 0.12 * H, 0.88 * W, 0.50 * H)
    rects, draws = {}, []
    yl = trect[1]                      # the line stands without a title (see _poster_quote)
    if title:
        r, _z, d = display(k, slide, trect, title, "title", highlight=hl, hl=fld["hl"], hl_ink=fld["hl_ink"],
                           floor=vl.TYPE[k.name]["label"][5])
        rects["title"] = r; draws.append(d)
        yl = r[1] + r[3] + 0.3 * s
    if line:
        lr, ld = flow(k, slide, "closing", (trect[0], yl, trect[2], 1.0 * s), [("line", line)])
        rects.update(lr); draws.append(ld)
    blocks = ((0.80 * W, 0.62 * H, 0.30 * W, 0.30 * W, 12.0),) if o == "land" else ((0.62 * W, 0.80 * H, 0.50 * W, 0.24 * H, 12.0),)
    _blocks(k, slide, blocks)
    _poster_meta(k, slide, None)
    _run_all(draws)
    return rects


def _poster_stairs(k, slide, lay, title, kicker, pts):
    """Plan, then draw, the rising staircase of panels (layout `lay`): "wide" climbs across the whole page from its
    bottom-left corner, the title in the free corner above the first step (landscape only); "side" puts the steps
    beside the title (and under it on a portrait page). Nothing is drawn until every text has fitted, so a refusal
    leaves the slide as it was and the caller can try the other layout. Returns (rects, draws)."""
    W, H, s, o = ctx(k)
    fld = k.field
    n, gap = len(pts), 0.15 * s
    rects, draws = {}, []
    if lay == "wide":
        yb = 0.93 * H
        pw = (0.92 * W - (n - 1) * gap) / n
        # the title is as wide as the first step, so only that step has to stay clear of it; the others climb past
        trect = _below_meta(k, (0.04 * W, 0.11 * H, pw, 0.42 * H), kicker)
        tb = trect[1]
        if title:
            r, _z, d = display(k, slide, trect, title, "title", floor=vl.TYPE[k.name]["label"][5])
            rects["title"] = r; draws.append(d)
            tb = r[1] + r[3]
        hN = yb - 0.15 * H                                 # the last step: up to the credit line
        h1 = min(yb - (tb + 0.25 * s), 0.62 * hN)          # the first: under the title, and never nearly as tall as the last
        if h1 < 0.30 * hN:
            raise vl.VLTextOverflow("poster.points: the title leaves no room for the first step")
        hs = [h1 + (hN - h1) * i / float(max(n - 1, 1)) for i in range(n)]
        geo = [(0.04 * W + i * (pw + gap), yb - hs[i], pw, hs[i]) for i in range(n)]
    else:
        if o == "land":
            trect, (rx, ry, rw, rh) = (0.04 * W, 0.11 * H, 0.42 * W, 0.42 * H), (0.50 * W, 0.30 * H, 0.46 * W, 0.63 * H)
        else:
            trect, (rx, ry, rw, rh) = (0.06 * W, 0.08 * H, 0.88 * W, 0.20 * H), (0.06 * W, 0.34 * H, 0.88 * W, 0.58 * H)
        trect = _below_meta(k, trect, kicker)
        if title:
            # display size first, but a long title shrinks to the label's floor rather than being refused (measured
            # 2026-10-05: at the title field's 44pt floor, CI's wider Linux faces refused the matrix copy on 4:3)
            r, _z, d = display(k, slide, trect, title, "title", floor=vl.TYPE[k.name]["label"][5])
            rects["title"] = r; draws.append(d)
        pw = (rw - (n - 1) * gap) / n
        geo = []
        for i in range(n):
            ph = rh * (0.64 + 0.36 * (i / float(max(n - 1, 1))))
            geo.append((rx + i * (pw + gap), ry + rh - ph, pw, ph))
    for i, ((head, line), (px, py, pw_, ph)) in enumerate(zip(pts, geo)):
        mh = min(1.4 * s, ph * 0.4)
        _nr, _z, nd = display(k, slide, (px + 0.12 * s, py + 0.10 * s, pw_ - 0.24 * s, mh), "{:02d}".format(i + 1),
                              "mark", caps=False, ink=fld["panel_accent"], floor=12)   # the numeral fits its panel
        # the words end 0.2in above the panel's foot (the lint wants >= 0.09in of padding under them)
        tr, td_ = flow(k, slide, "points", (px + 0.14 * s, py + ph * 0.45, pw_ - 0.28 * s, ph * 0.55 - 0.2 * s),
                       [(x_, t) for x_, t in (("item_head", head), ("item_line", line)) if t], anchor="bottom",
                       ink=fld["panel_ink"], mute=fld["panel_ink"])
        draws += [nd, td_]
    for px, py, pw_, ph in geo:
        dk.box(slide, px, py, pw_, ph, fill=fld["panel"])
    return rects, draws


@register("poster", "points", alts=2)
def _poster_points(k, slide, f, image):
    """Points as a rising staircase of panels; on a landscape page it climbs across the whole page from the bottom-left
    corner with the title above its low end (the half under the title was empty), and when the title is too long for
    that corner it stands beside the steps as it always did. When the steps are too narrow for their words (a small
    canvas, long lines), the second layout puts the title across the top and the steps underneath as full-width bars
    that step in, one per point."""
    W, H, s, o = ctx(k)
    fld = k.field
    title, kicker = text_of(f, "title"), text_of(f, "kicker")
    pts = points_of(f.get("items"))
    n = len(pts)
    rects, draws = {}, []
    gap = 0.15 * s
    if alt() == 0:
        lays = ("wide", "side") if o == "land" else ("side",)
        for lay in lays:
            n0 = len(slide.shapes)
            try:
                rects, draws = _poster_stairs(k, slide, lay, title, kicker, pts)
                break
            except vl.VLTextOverflow:
                if lay == lays[-1]:
                    raise
                _unbuild(slide, n0)
    else:
        # a shorter band than the designed layout's: display type fills the rect it gets, and the steps need the room
        trect = (0.04 * W, 0.09 * H, 0.92 * W, 0.17 * H) if o == "land" else (0.06 * W, 0.07 * H, 0.88 * W, 0.21 * H)
        trect = _below_meta(k, trect, kicker)
        top = trect[1]
        if title:                    # the roomier layout lets the title go smaller still (20pt) before it refuses
            r, _z, d = display(k, slide, trect, title, "title", floor=min(20, vl.TYPE[k.name]["label"][5]))
            rects["title"] = r; draws.append(d)
            top = r[1] + r[3]
        rx, ry, rw = trect[0], top + 0.25 * s, trect[2]
        rh = H * 0.93 - ry
        ph = (rh - (n - 1) * gap) / n
        ind = min(0.55 * s, rw * 0.06)
        for i, (head, line) in enumerate(pts):
            px, py, pw = rx + i * ind, ry + i * (ph + gap), rw - i * ind
            dk.box(slide, px, py, pw, ph, fill=fld["panel"])
            nw = min(1.3 * s, pw * 0.18)
            _nr, _z, nd = display(k, slide, (px + 0.15 * s, py + 0.04 * s, nw, ph - 0.08 * s), "{:02d}".format(i + 1),
                                  "mark", caps=False, ink=fld["panel_accent"], anchor="m", floor=12)
            tx = px + nw + 0.35 * s
            tr, td_ = flow(k, slide, "points", (tx, py + 0.06 * s, px + pw - 0.2 * s - tx, ph - 0.12 * s),
                           [(x_, t) for x_, t in (("item_head", head), ("item_line", line)) if t], anchor="middle",
                           ink=fld["panel_ink"], mute=fld["panel_ink"])
            draws += [nd, td_]
    _poster_meta(k, slide, kicker)
    _run_all(draws)
    return rects


# ═══════════════════════════════════ cutpaper 剪纸层叠 ═══════════════════════════════════
CUT_ART = {
    "light": {"hills": ("D3E8C9", "A2CFA3", "5AA38A", "2F6F62"), "sun": ("F7D38A", "F2B33D"),
              "rings": ("FBE6B4", "F7D38A", "F2B33D", "E8902F"), "cloud": "FFFFFF", "sheets": ("F2B33D", "EE8A6B"),
              "discs": ("C2553A", "2E6DA4", "5B3F6E", "2F7F69")},
    "night": {"hills": ("2E4A63", "3B6476", "467E7A", "234F4E"), "sun": ("D9CDA6", "F1E7C8"),
              "rings": ("39466A", "D9CDA6", "F1E7C8", "C9B98A"), "cloud": "C9D3E3", "sheets": ("F1E7C8", "EE8A6B"),
              "discs": ("C2553A", "2E6DA4", "5B3F6E", "2F7F69")},
}


def _paper(k):
    """The sheet the language's cards are cut from: white on the day ground, the cream of the back sheet on the night one
    (a pure-white card was a slab of the brightest thing on the navy page). `panel` is the ORDINARY page's card and
    carries the light default inks, so it stays the night's navy."""
    return k.P.get("paper", "FFFFFF")


def _card_flow(k, slide, page, col, items, **kw):
    return flow(k, slide, page, col, items, ink=k.P["card_ink"], mute=k.P["card_mute"], accent=k.P["card_accent"], **kw)


def _back_hills(k, slide, o, seed=1):
    W, H, s, _o = ctx(k)
    A = CUT_ART[k.ground]
    base = (0.61, 0.71) if o == "land" else (0.70, 0.78)
    na.paper_hill(slide, na.hill_points(W, base[0] * H, 0.16 * H if o == "land" else 0.08 * H, seed, 1.3), H, fill=A["hills"][0])
    na.paper_hill(slide, na.hill_points(W, base[1] * H, 0.15 * H if o == "land" else 0.07 * H, seed + 3, 1.7), H, fill=A["hills"][1])


def _front_crest(k, o):
    """The highest point (smallest y) the front hills can reach: base minus amplitude (native_art.hill_points)."""
    W, H, s, _o = ctx(k)
    return (0.82 if o == "land" else 0.86) * H - 0.08 * H


def _front_hills(k, slide, o, seed=7, low=False):
    W, H, s, _o = ctx(k)
    A = CUT_ART[k.ground]
    if not low:
        na.paper_hill(slide, na.hill_points(W, (0.82 if o == "land" else 0.86) * H, 0.08 * H, seed, 1.9), H, fill=A["hills"][2])
    na.paper_hill(slide, na.hill_points(W, (0.92 if o == "land" else 0.93) * H, 0.05 * H, seed + 2, 2.6), H, fill=A["hills"][3])


@register("cutpaper", "cover", alts=2)
def _cut_cover(k, slide, f, image):
    W, H, s, o = ctx(k)
    A = CUT_ART[k.ground]
    if o == "land":
        card, sun, clouds = (0.064 * W, 0.14 * H, 0.48 * W, 0.47 * H), (0.76 * W, 0.23 * H, 0.35 * H), \
            ((0.56 * W, 0.17 * H, 0.15 * W), (0.91 * W, 0.43 * H, 0.11 * W))
        if alt():                    # long copy: a wider, taller card, still tucked into the hills
            card = (0.05 * W, 0.07 * H, 0.60 * W, 0.66 * H)
    else:
        card, sun, clouds = (0.08 * W, 0.10 * H, 0.84 * W, 0.32 * H), (0.70 * W, 0.53 * H, 0.26 * W), \
            ((0.28 * W, 0.50 * H, 0.30 * W),)
        if alt():                    # a column with margin for wider faces (Linux substitutes measure wider)
            card = (0.06 * W, 0.06 * H, 0.88 * W, 0.56 * H)
    pad = 0.4 * s
    items = [(x_, text_of(f, x_)) for x_ in ("kicker", "title", "subtitle") if text_of(f, x_)]
    r, d = _card_flow(k, slide, "cover", (card[0] + pad, card[1] + pad, card[2] - 2 * pad, card[3] - 2 * pad), items,
                      start={"title": 76 * s})
    if alt() == 0 and "title" in r:
        # the narrow card keeps a title only at >= 85% of the language's title size; a longer one takes the wide card
        # (alt 1) instead of shrinking to 37pt in this one (Phase 3 verification, 2026-10-15) — measured on a scratch
        # draw of the planned text, which compose() undoes with everything else when this layout is declined
        n0_ = len(slide.shapes)
        d()
        t_ = text_of(f, "title")
        z = max((rn.font.size.pt for sh in list(slide.shapes)[n0_:] if getattr(sh, "has_text_frame", False)
                 and t_[:6] in sh.text_frame.text for p_ in sh.text_frame.paragraphs for rn in p_.runs if rn.font.size),
                default=None)
        for sh in list(slide.shapes)[n0_:]:
            sh._element.getparent().remove(sh._element)
        if z is not None and z < 0.85 * vl.TYPE[k.name]["title"][0] * s:
            raise vl.VLTextOverflow("cutpaper.cover: the title sets at {:.0f}pt in the narrow card".format(z))
    text_bottom = max((v[1] + v[3] for v in r.values()), default=card[1])
    if o != "land":                  # a free-standing card fits its words
        card = (card[0], card[1], card[2], text_bottom + pad - card[1])
    else:                            # so does this one: its words + padding + the 0.3in the near hill tucks it under
        # (a fixed 0.47H left 1.3in of bare card under a short title; the wide card's 0.66H let the hill cut into a
        # long one — Phase 3 verification, 2026-10-15)
        card = (card[0], card[1], card[2], text_bottom + pad + 0.30 * s - card[1])
    if o != "land":                  # under the card (fitted to its words), never buried beneath it
        foot = card[1] + card[3]
        sun = (sun[0], max(sun[1], foot + sun[2] * 0.55 + 0.1 * s), sun[2])
        clouds = tuple((cx_, max(cy_, foot + 0.22 * cw_ + 0.1 * s), cw_) for cx_, cy_, cw_ in clouds)   # by its height
    na.paper_sun(slide, sun[0], sun[1], (sun[2], sun[2] * 0.7), A["sun"])
    for cx, cy, cw in clouds:
        na.cloud(slide, cx, cy, cw, fill=A["cloud"])
    _back_hills(k, slide, o)
    na.paper_card(slide, *card, fill=_paper(k))
    if o == "land":                  # the near hill tucks the card's foot into the scene — never above its words
        foot = card[1] + card[3]
        tuck = max(text_bottom + 0.15 * s, foot - 0.30 * s)
        right = card[0] + card[2]
        pts = [(W * i / 16.0, min(H - 0.3, tuck + 0.12 * s * _math.sin(i * 0.9) + max(0.0, W * i / 16.0 - right) * 0.16))
               for i in range(17)]
        near = na.paper_hill(slide, pts, H, fill=A["hills"][2])
        dk.overlap_intent(near, "the near paper hill tucks the title card's foot into the scene")
        _front_hills(k, slide, o, low=True)
    else:
        _front_hills(k, slide, o)
    d()
    return r


@register("cutpaper", "section", alts=2)
def _cut_section(k, slide, f, image):
    W, H, s, o = ctx(k)
    A = CUT_ART[k.ground]
    num, kicker, title = text_of(f, "number"), text_of(f, "kicker"), text_of(f, "title")
    cx, cy, d0 = (0.24 * W, 0.46 * H, 0.52 * H) if o == "land" else (0.50 * W, 0.26 * H, 0.56 * W)
    if alt() and o != "land":                # long copy: a smaller sun higher up, the words get the room below
        cy, d0 = 0.20 * H, 0.36 * W
    d0 = fit_circle(k, cx, cy, d0)
    rects, draws = {}, []
    if num:
        r, d = _card_flow(k, slide, "section", (cx - d0 * 0.3, cy - d0 * 0.3, d0 * 0.6, d0 * 0.6), [("number", num)],
                          anchor="middle", align="c", start={"number": 120 * s})
        rects.update(r); draws.append(d)
    col = (0.48 * W, 0.24 * H, 0.44 * W, 0.46 * H) if o == "land" else (0.08 * W, 0.56 * H, 0.84 * W, 0.28 * H)
    if alt():
        col = (0.46 * W, 0.12 * H, 0.48 * W, 0.70 * H) if o == "land" else (0.08 * W, cy + d0 / 2 + 0.3 * s, 0.84 * W,
                                                                             0.86 * H - (cy + d0 / 2 + 0.3 * s))
    # the words end above the front hills' highest crest: on 3:4 a long title's last line sat on the green hill (the
    # column ran to 0.86H, the crest rises to 0.78H — audit sweep, 2026-10-09)
    crest = _front_crest(k, o) - 0.15 * s
    col = (col[0], col[1], col[2], max(0.5 * s, min(col[3], crest - col[1])))
    items = [(x_, t) for x_, t in (("kicker", kicker), ("title", title)) if t]
    r, d = flow(k, slide, "section", col, items, anchor="middle" if o == "land" else "top")
    rects.update(r); draws.append(d)
    na.paper_sun(slide, cx, cy, (d0, d0 * 0.72), (A["rings"][1], A["rings"][3]))
    _front_hills(k, slide, o, seed=11)
    _run_all(draws)
    return rects


@register("cutpaper", "image_text", alts=3)
def _cut_image_text(k, slide, f, image):
    """The picture on its paper frame and the words on a card beside it; for long copy (alt 1) the frame gives the card
    room (a 14-word title was refused on the 10in 16:9, the long-copy corpus, 2026-10-09)."""
    W, H, s, o = ctx(k)
    g = (0.0, 0.10, 0.18)[alt()]           # the picture gives the words room, a little then more
    frame = (0.06 * W, 0.10 * H, (0.46 - g) * W, 0.76 * H) if o == "land" else (0.08 * W, 0.05 * H, 0.84 * W, (0.44 - g) * H)
    card = ((0.57 - g) * W, 0.18 * H, (0.37 + g) * W, 0.62 * H) if o == "land" else (0.08 * W, (0.53 - g) * H, 0.84 * W, (0.36 + g) * H)
    pad = 0.35 * s
    items = [(x_, text_of(f, x_)) for x_ in ("kicker", "title", "body", "caption") if text_of(f, x_)]
    r, d = _card_flow(k, slide, "image_text", (card[0] + pad, card[1] + pad, card[2] - 2 * pad, card[3] - 2 * pad), items,
                      anchor="middle")
    na.paper_card(slide, *frame, fill=_paper(k))
    inset = 0.14 * s
    place_image(k, slide, image, (frame[0] + inset, frame[1] + inset, frame[2] - 2 * inset, frame[3] - 2 * inset), "image_text")
    na.paper_card(slide, *card, fill=_paper(k))
    d()
    return r


@register("cutpaper", "quote")
def _cut_quote(k, slide, f, image):
    W, H, s, o = ctx(k)
    A = CUT_ART[k.ground]
    card = (0.12 * W, 0.17 * H, 0.76 * W, 0.61 * H) if o == "land" else (0.08 * W, 0.18 * H, 0.84 * W, 0.56 * H)
    # the stack SHOWS: each sheet is the card's own size, offset down and right so it peeks past the card's edges
    # (the plan's smaller sheets sat wholly behind it — measured 2026-10-05, nothing but a rotated corner showed)
    for (dx, dy, rot), col in zip(((0.42, 0.40, 2.5), (0.22, 0.20, -1.5)), A["sheets"]):
        na.paper_card(slide, card[0] + dx * s, card[1] + dy * s, card[2], card[3], fill=col, rotation=rot)
    na.paper_card(slide, *card, fill=_paper(k))
    pad = 0.6 * s
    items = [(x_, text_of(f, x_)) for x_ in ("quote", "attribution") if text_of(f, x_)]
    items = [("mark", "“")] + items
    r, d = _card_flow(k, slide, "quote", (card[0] + pad, card[1] + pad * 0.6, card[2] - 2 * pad, card[3] - 1.2 * pad), items,
                      anchor="middle")
    d()
    return r


@register("cutpaper", "data")
def _cut_data(k, slide, f, image):
    W, H, s, o = ctx(k)
    A = CUT_ART[k.ground]
    num, label, note = text_of(f, "number"), text_of(f, "label"), text_of(f, "note")
    cx, cy, D = (0.27 * W, 0.50 * H, min(0.86 * H, 0.52 * W)) if o == "land" else (0.50 * W, 0.28 * H, 0.86 * W)
    cx = max(cx, D / 2.0 + 0.1 * s)              # the whole sun on the page, on any canvas (4:3 ran 0.52in off it)
    D = fit_circle(k, cx, cy, D)
    rects, draws = {}, []
    if num:
        inner, wide = D * 0.39, D * 0.72         # the figure is as tall as the inner disc; a long one spans the rings
        r, d = _card_flow(k, slide, "data", (cx - wide / 2, cy - inner / 2, wide, inner), [("number", num)],
                          anchor="middle", align="c")
        rects.update(r); draws.append(d)
    col = (cx + D / 2 + 0.5 * s, 0.24 * H, 0.94 * W - (cx + D / 2 + 0.5 * s), 0.50 * H) if o == "land" else \
        (0.08 * W, cy + D / 2 + 0.4 * s, 0.84 * W, 0.84 * H - (cy + D / 2 + 0.4 * s))
    items = [(x_, t) for x_, t in (("label", label), ("note", note)) if t]
    r, d = flow(k, slide, "data", col, items, anchor="middle" if o == "land" else "top")
    rects.update(r); draws.append(d)
    na.paper_sun(slide, cx, cy, tuple(D * x for x in (1.0, 0.78, 0.58, 0.39)), A["rings"])
    _run_all(draws)
    return rects


@register("cutpaper", "closing", alts=2)
def _cut_closing(k, slide, f, image):
    W, H, s, o = ctx(k)
    A = CUT_ART[k.ground]
    card = (0.22 * W, 0.16 * H, 0.56 * W, 0.36 * H) if o == "land" else (0.08 * W, 0.12 * H, 0.84 * W, 0.30 * H)
    if alt():                        # long copy: a roomier card (the paper sun sits behind it, as paper layers do)
        card = (0.10 * W, 0.08 * H, 0.80 * W, 0.56 * H) if o == "land" else (0.06 * W, 0.07 * H, 0.88 * W, 0.46 * H)
    pad = 0.4 * s
    items = [(x_, text_of(f, x_)) for x_ in ("title", "line") if text_of(f, x_)]
    r, d = _card_flow(k, slide, "closing", (card[0] + pad, card[1] + pad, card[2] - 2 * pad, card[3] - 2 * pad), items,
                      anchor="middle", align="c")
    na.paper_sun(slide, 0.85 * W, (0.14 if o == "land" else 0.50) * H, (0.16 * min(W, H), 0.11 * min(W, H)), A["sun"])
    _back_hills(k, slide, o, seed=21)
    na.paper_card(slide, *card, fill=_paper(k))
    _front_hills(k, slide, o, seed=23)
    d()
    return r


@register("cutpaper", "points", alts=2)
def _cut_points(k, slide, f, image):
    import icons as _ic
    import tempfile as _tf
    W, H, s, o = ctx(k)
    A = CUT_ART[k.ground]
    pts = points_of(f.get("items"))
    icons_ = f.get("icons")
    if icons_ is not None and (not isinstance(icons_, (list, tuple)) or len(icons_) != len(pts)):
        raise ValueError("cutpaper.points(): icons= takes one icon spec per point ({} points), got {!r}".format(len(pts), icons_))
    rects, draws = {}, []
    head_items = [(x_, text_of(f, x_)) for x_ in ("kicker", "title") if text_of(f, x_)]
    r, d = flow(k, slide, "points", (0.07 * W, 0.08 * H, 0.86 * W, (0.16 if alt() == 0 else 0.30) * H), head_items)
    rects.update(r); draws.append(d)
    n = len(pts)
    head_bottom = max((v[1] + v[3] for v in r.values()), default=0.08 * H)
    if o == "land":
        gap = 0.35 * s
        top = max(0.28 * H, head_bottom + 0.3 * s) if alt() == 0 else head_bottom + 0.25 * s
        ch = 0.76 * H - top if alt() == 0 else 0.88 * H - top
        cw = (0.86 * W - (n - 1) * gap) / n
        cards = [(0.07 * W + i * (cw + gap), top, cw, ch) for i in range(n)]
    else:
        gap = 0.25 * s
        top = max(0.24 * H, head_bottom + 0.3 * s) if alt() == 0 else head_bottom + 0.25 * s
        cols = 1 if (alt() == 0 or n < 3) else 2              # long copy, 3-4 points: a 2-column grid of cards
        rows = -(-n // cols)
        ch = ((0.88 * H - top) - (rows - 1) * gap) / rows
        cwid = (0.84 * W - (cols - 1) * gap) / cols
        cards = [(0.08 * W + (i % cols) * (cwid + gap), top + (i // cols) * (ch + gap), cwid, ch) for i in range(n)]
    compact = alt() > 0 and o != "land"
    dds = [min(0.75 * s, chh * 0.30, cw * 0.24) if compact else min(1.1 * s, chh * 0.38, cw * 0.38)
           for _cx, _cy, cw, chh in cards]                     # the discs keep the slots' size

    def geom(cx, cy, cw, chh, dd):
        """The disc's centre and the words' column for a card at (cx, cy, cw, chh)."""
        if compact:
            return (cx + 0.25 * s + dd / 2, cy + 0.25 * s + dd / 2), (cx + 0.45 * s + dd, cy + 0.2 * s, cw - dd - 0.65 * s, chh - 0.4 * s)
        c = (cx + 0.3 * s + dd / 2, cy + 0.3 * s + dd / 2)
        if o == "land":
            return c, (cx + 0.3 * s, cy + 0.45 * s + dd, cw - 0.6 * s, chh - dd - 0.7 * s)
        return c, (cx + 0.6 * s + dd, cy + 0.25 * s, cw - dd - 0.9 * s, chh - 0.5 * s)

    def words(head, line, tcol):
        return _card_flow(k, slide, "points", tcol, [(x_, t) for x_, t in (("item_head", head), ("item_line", line)) if t],
                          anchor="top")
    # PLAN every card's words in its slot first: the cards are then cut to what the tallest of them holds — one shared
    # height — instead of filling the slot (22-30% of each was bare card, Phase 3 verification 2026-10-15)
    need = 0.0
    for (cx, cy, cw, chh), dd, (head, line) in zip(cards, dds, pts):
        (dx, dy), tcol = geom(cx, cy, cw, chh, dd)
        tr, _td = words(head, line, tcol)
        need = max(need, max([v[1] + v[3] for v in tr.values()] + [dy + dd / 2]) - cy + 0.3 * s)   # words/disc + 0.3in
    slot_h = cards[0][3]
    row_h = min(max(need, 1.0 * s), slot_h)
    per_row = n if o == "land" else (1 if (alt() == 0 or n < 3) else 2)
    rows_n = -(-n // per_row)
    # the block of cards sits centred where the slots' block sat
    y0 = top + (rows_n * (slot_h - row_h)) / 2.0
    cards = [(cx, y0 + (i // per_row) * (row_h + gap), cw, row_h) for i, (cx, _cy, cw, _ch) in enumerate(cards)]
    _front_hills(k, slide, o, seed=31, low=True)
    for i, ((cx, cy, cw, chh), dd, (head, line)) in enumerate(zip(cards, dds, pts)):
        na.paper_card(slide, cx, cy, cw, chh, fill=_paper(k))
        (dx, dy), tcol = geom(cx, cy, cw, chh, dd)
        na.disc(slide, dx, dy, dd, A["discs"][i % len(A["discs"])], shadow=True)
        if icons_:
            png = str(Path(_tf.gettempdir()) / "slide-maker-native-art" / "icon_{}.png".format(str(icons_[i]).replace(":", "_")))
            Path(png).parent.mkdir(parents=True, exist_ok=True)
            _ic.icon_png(icons_[i], png, color="FFFFFF", px=200)
            draws.append(lambda png=png, dx=dx, dy=dy, dd=dd, head=head: dk.icon(slide, png, dx - dd * 0.3, dy - dd * 0.3, dd * 0.6, alt=head))
        else:
            nr, nd = flow(k, slide, "points", (dx - dd / 2, dy - dd / 2, dd, dd), [("mark", str(i + 1))], align="c",
                          anchor="middle", ink="FFFFFF", accent="FFFFFF", start={"mark": dd * 72 * 0.5})
            draws.append(nd)
        tr, td_ = words(head, line, tcol)
        draws.append(td_)
    _run_all(draws)
    return rects


# ═══════════════════════════════════ drafting 蓝图技术线稿 ═══════════════════════════════════
def _bp_ground(k, slide):
    na.grid_background(slide, base=k.P["ground"], ink=k.P["ink"])
    content, block = na.drawing_sheet(slide, ink=k.P["ink"], mute=k.P["mute"], accent=k.P["text_accents"][0],
                                      number=len(k.prs.slides), project=None, face=k.face("mono"))
    drawn = None
    if k.project and na.title_block_project(slide, block, k.project, ink=k.P["ink"], mute=k.P["mute"],
                                            face=k.face("mono")):
        drawn = k.project
    k._sheet = (content, block, drawn)                # the words this sheet's title block carries (None: none yet)


GROUNDS["drafting"] = _bp_ground


def _bp_area(k):
    """The sheet's content rect above the title block, and the block itself."""
    W, H, s, o = ctx(k)
    (cx, cy, cw, ch), block, _done = k._sheet
    return (cx, cy, cw, block[1] - 0.15 * s - cy), block


def _bp_project(k, slide, f, fallback=None):
    """Remember the caller's project words (project=, else the cover title) and make THIS sheet's title block carry
    them: written when the ground had none yet (the cover is where the title first arrives), rewritten in place when
    the caller names a new project on a later sheet."""
    explicit = text_of(f, "project")
    words = explicit or k.project or fallback
    if not words:
        return
    content, block, drawn = k._sheet
    if drawn == words:
        k.project = words
        return
    old = None
    if drawn is not None:                     # a new project on a later sheet: find the old words…
        for sh in list(slide.shapes):
            ps = sh.text_frame.paragraphs if getattr(sh, "has_text_frame", False) else []
            if len(ps) >= 2 and ps[0].text == "PROJECT" and ps[1].text == drawn:
                old = sh
                break
    if na.title_block_project(slide, block, words, ink=k.P["ink"], mute=k.P["mute"], face=k.face("mono")):
        if old is not None:                   # …and remove them only once the new ones are in (validate, then mutate),
            remove_tracked(old._element)      # put back if this page's attempt is undone
        k.project = words
        k._sheet = (content, block, words)
    elif explicit:
        raise vl.VLTextOverflow("drafting: project={!r} does not fit the sheet's title block even at 7pt — shorten "
                                "it".format(explicit[:40]))
    else:                                     # a remembered title too long for the block: the sheet number alone
        k.project = None
        k._sheet = (content, block, None)


def _bp_ghost(k, slide, kind, avoid):
    """The sheet's own faint drawing in the free corner the words leave: right of every word box on a landscape sheet,
    below them on a portrait one — a ghost iso box ("iso") or section detail ("detail") in the line colour at low
    strength, declared decorative, never within 0.35in of a word, left out when the free corner is under 2.2in.
    Returns True when it drew."""
    W, H, s, o = ctx(k)
    (cx, cy, cw, ch), _b = _bp_area(k)
    if o == "land":
        left = max([a[0] + a[2] for a in avoid] + [cx]) + 0.35 * s
        reg = (left, cy + 0.04 * ch, cx + cw - left - 0.1 * s, 0.92 * ch)
    else:
        top = max([a[1] + a[3] for a in avoid] + [cy]) + 0.35 * s
        reg = (cx + 0.05 * cw, top, 0.90 * cw, cy + ch - top - 0.1 * s)
    if reg[2] < 2.2 * s or reg[3] < 2.2 * s:
        return False
    draw = na.ghost_iso if kind == "iso" else na.ghost_detail
    for sh in draw(slide, *reg, ink=k.P["ink"]):
        dk.decorative(sh, "the sheet's own faint drawing: nothing a reader needs rides on seeing it")
    return True


@register("drafting", "cover")
def _bp_cover(k, slide, f, image):
    W, H, s, o = ctx(k)
    (cx, cy, cw, ch), _b = _bp_area(k)
    _bp_project(k, slide, f, fallback=text_of(f, "title"))
    col = (cx, cy + 0.10 * ch, cw * (0.62 if o == "land" else 1.0), ch * 0.80)
    items = [(x_, text_of(f, x_)) for x_ in ("kicker", "title", "subtitle") if text_of(f, x_)]
    r, d = flow(k, slide, "cover", col, items, anchor="middle", start={"title": 70 * s})
    _bp_ghost(k, slide, "iso", list(r.values()))
    d()
    return r


@register("drafting", "section")
def _bp_section(k, slide, f, image):
    W, H, s, o = ctx(k)
    (cx, cy, cw, ch), _b = _bp_area(k)
    _bp_project(k, slide, f)
    num, kicker, title = text_of(f, "number"), text_of(f, "kicker"), text_of(f, "title")
    rects, draws = {}, []
    dd = min(1.8 * s, ch * 0.5)
    by_ = cy + (ch - dd) / 2 if o == "land" else cy + 0.1 * ch
    if num:
        na.balloon(slide, cx, by_, dd, num, ink=k.P["ink"], accent=k.P["text_accents"][0], face=k.face("mono"),
                   fill=k.P["ground"])
    col = (cx + dd + 0.5 * s, cy, cw - dd - 0.5 * s, ch) if o == "land" else (cx, by_ + dd + 0.4 * s, cw, ch * 0.5)
    items = [(x_, t) for x_, t in (("kicker", kicker), ("title", title)) if t]
    r, d = flow(k, slide, "section", col, items, anchor="middle" if o == "land" else "top")
    rects.update(r); draws.append(d)
    _run_all(draws)
    return rects


@register("drafting", "image_text", alts=3)
def _bp_image_text(k, slide, f, image):
    """The dimensioned figure beside (or over) its words; for long copy the figure gives the words room (alt 1, 2) —
    a 14-word title with a body and a caption was refused on the square sheet (the long-copy corpus, 2026-10-09)."""
    W, H, s, o = ctx(k)
    (cx, cy, cw, ch), _b = _bp_area(k)
    _bp_project(k, slide, f)
    g = (0.0, 0.10, 0.18)[alt()]
    img = (cx, cy, cw * (0.56 - g), ch) if o == "land" else (cx, cy, cw, ch * (0.50 - g))
    col = ((cx + cw * (0.62 - g), cy + 0.1 * ch, cw * (0.38 + g), ch * 0.8) if o == "land"
           else (cx, cy + ch * (0.56 - g), cw, ch * (0.44 + g)))
    items = [(x_, text_of(f, x_)) for x_ in ("kicker", "title", "body", "caption") if text_of(f, x_)]
    r, d = flow(k, slide, "image_text", col, items, anchor="middle" if o == "land" else "top")
    place_image(k, slide, image, img, "image_text")
    d()
    return r


@register("drafting", "quote")
def _bp_quote(k, slide, f, image):
    W, H, s, o = ctx(k)
    (cx, cy, cw, ch), _b = _bp_area(k)
    _bp_project(k, slide, f)
    has_img = image is not None
    items = [(x_, text_of(f, x_)) for x_ in ("quote", "attribution") if text_of(f, x_)]
    ghost = o == "land" and not has_img
    if ghost:      # a narrower column leaves the free corner its drawing; a quote that will not fit it keeps the wide one
        col = (cx, cy + 0.12 * ch, cw * 0.56, ch * 0.72)
        try:
            r, d = flow(k, slide, "quote", col, items, anchor="middle")
        except vl.VLTextOverflow:
            ghost = False
    if not ghost:
        col = (cx, cy + 0.12 * ch, cw * (0.58 if has_img and o == "land" else 0.85), ch * 0.72)
        r, d = flow(k, slide, "quote", col, items, anchor="middle")
    if not has_img:
        _bp_ghost(k, slide, "detail", list(r.values()))
    if has_img:
        place_image(k, slide, image, (cx + cw * 0.64, cy, cw * 0.36, ch) if o == "land" else (cx, cy + ch * 0.6, cw, ch * 0.4),
                    "quote")
    d()
    return r


@register("drafting", "data")
def _bp_data(k, slide, f, image):
    W, H, s, o = ctx(k)
    (cx, cy, cw, ch), _b = _bp_area(k)
    _bp_project(k, slide, f)
    num, label, note = text_of(f, "number"), text_of(f, "label"), text_of(f, "note")
    rects, draws = {}, []
    nrect = (cx, cy, cw * 0.40, ch) if o == "land" else (cx, cy, cw, ch * 0.48)
    if num:
        r, d = flow(k, slide, "data", nrect, [("number", num)], anchor="middle", align="c")
        rects.update(r); draws.append(d)
        nr = r.get("number", nrect)
        # beside the numeral's INK (it is centred in its rect): the plan clamped x to 46% of the width, which put the
        # line through the "3" on a portrait sheet. The ink as DRAWN: at the size the flow set it (its rect, inverted
        # as one line, read a Didot "98.6%" planned two lines tall at twice that) and in the faces Kit.runs draws
        # (vl._drawn_width, floor=False: an old-style numeral's figures are set in a lining face — read in Didot, the
        # line stood 0.19in off "1,250" where 0.30in was meant)
        nsz = getattr(d, "sizes", {}).get("number") or (nr[3] - 0.06) / 1.2 * 72.0
        ink_w = vl._drawn_width(k, "numeral", num, nsz, vl.TYPE[k.name]["number"][2], floor=False) or nr[2] * 0.5
        dxl = nr[0] + nr[2] / 2.0 + ink_w / 2.0 + 0.3 * s
        draws.append(lambda: na.dimension_line(slide, dxl, nr[1] + 0.1 * nr[3], nr[1] + 0.9 * nr[3], ink=k.P["ink"]))
    col = (cx + cw * 0.50, cy + 0.15 * ch, cw * 0.50, ch * 0.7) if o == "land" else (cx, cy + ch * 0.54, cw, ch * 0.44)
    items = [(x_, t) for x_, t in (("label", label), ("note", note)) if t]
    r, d = flow(k, slide, "data", col, items, anchor="middle" if o == "land" else "top")
    rects.update(r); draws.append(d)
    _run_all(draws)
    return rects


@register("drafting", "closing")
def _bp_closing(k, slide, f, image):
    W, H, s, o = ctx(k)
    (cx, cy, cw, ch), _b = _bp_area(k)
    _bp_project(k, slide, f)
    col = (cx, cy + 0.15 * ch, cw * (0.70 if o == "land" else 1.0), ch * 0.6)
    items = [(x_, text_of(f, x_)) for x_ in ("title", "line") if text_of(f, x_)]
    r, d = flow(k, slide, "closing", col, items, anchor="middle")
    d()
    return r


@register("drafting", "points", alts=3)
def _bp_points(k, slide, f, image):
    """One iso layer per point, each with a numbered leader to its note. The notes take EVEN slots of the free
    height, not the layers' gap (measured 2026-10-05: tied to the gap, a note got 0.47in and ordinary copy was
    refused); the leaders angle from each layer's right corner to its balloon."""
    W, H, s, o = ctx(k)
    (cx, cy, cw, ch), _b = _bp_area(k)
    _bp_project(k, slide, f)
    pts = points_of(f.get("items"))
    n = len(pts)
    rects, draws = {}, []
    head_items = [(x_, text_of(f, x_)) for x_ in ("kicker", "title") if text_of(f, x_)]
    hw = cw * (0.62 if o == "land" and alt() == 0 else 1.0)
    hh = ch * ((0.30 if o == "land" else 0.20) if alt() == 0 else (0.36 if o == "land" else 0.26) if alt() == 1
               else (0.34 if o == "land" else 0.40))
    # the parts-legend layout is the last resort for long copy: its title starts near its floor and takes only the
    # height it needs, leaving the rest to the notes
    r, d = flow(k, slide, "points", (cx, cy, hw, hh), head_items, start={"title": 30 * s} if alt() == 2 else None)
    rects.update(r); draws.append(d)
    top = max((v[1] + v[3] for v in r.values()), default=cy) + (0.35 if alt() < 2 else 0.2) * s
    avail = cy + ch - top                                  # above the title block: where the notes go
    thick = 0.18
    if o == "land":                                        # the block is at the right: the drawing may go lower
        sheet = k._sheet[0]
        stack_avail = sheet[1] + sheet[3] - top
        size = min(cw * 0.26, stack_avail * 0.46)         # the drawing fills the height: the plates, then air between
        scx, notes_x = cx + cw * 0.26, cx + cw * 0.56
        if alt():                                          # long copy: a smaller drawing, the notes get the width
            size, scx, notes_x = min(cw * 0.19, stack_avail * 0.40), cx + cw * 0.19, cx + cw * 0.42
    else:
        stack_avail = avail
        size = min(cw * 0.30, avail * 0.34)
        scx, notes_x = cx + cw * 0.30, cx + cw * 0.62
        if alt() == 1:
            size, scx, notes_x = min(cw * 0.24, avail * 0.30), cx + cw * 0.24, cx + cw * 0.50
        elif alt() == 2:                                   # the parts legend needs the width more than the drawing
            size, scx, notes_x = min(cw * 0.13, avail * 0.30), cx + cw * 0.13, cx + cw * 0.30
    gap = min(0.9 * s, max(0.35 * s, (stack_avail - size - thick - 0.2 * s) / max(n - 1, 1)))
    tops = na.iso_stack(slide, scx, top, size, gap, n, ink=k.P["ink"], accent=k.P["accents"][0], accent_layer=0,
                        thick=thick)
    bd = 0.42 * s
    extent = size + (n - 1) * gap + thick                  # the notes span the stack they label (room for their words)
    slot = min(avail, max(extent, n * 1.05 * s)) / n
    tx = notes_x + bd + 0.2 * s
    if alt() == 2:                 # a drawing's parts list: a balloon on each layer, the notes in a numbered legend
        bd = 0.36 * s                                          # a parts list's balloons are smaller than leaders'
        bdl = min(bd, gap * 0.9)                               # layer balloons never touch their neighbours
        notes_x = max(notes_x, scx + size * 0.866 + 0.08 * s + bdl + 0.35 * s)   # nor the legend's balloons
        cols = 2 if (n >= 3 and (cx + cw - notes_x) / 2 >= 1.6 * s) else 1     # two columns only when each is wide
        rows = -(-n // cols)
        lw = (cx + cw - notes_x - (cols - 1) * 0.2 * s) / cols
        lh = avail / rows
        for i, ((head, line), layer) in enumerate(zip(pts, tops)):
            ax, ay = layer[1]
            lx, ly = notes_x + (i % cols) * (lw + 0.2 * s), top + (i // cols) * lh
            tr, td_ = flow(k, slide, "points", (lx + bd + 0.15 * s, ly - 0.05 * s, lw - bd - 0.15 * s, lh - 0.03 * s),
                           [(x_, t) for x_, t in (("item_head", head), ("item_line", line)) if t], anchor="top")
            for bx_, by2, dd_ in ((ax + 0.08 * s, ay - bdl / 2, bdl), (lx, ly, bd)):
                draws.append(lambda bx_=bx_, by2=by2, dd_=dd_, i=i: na.balloon(
                    slide, bx_, by2, dd_, str(i + 1), ink=k.P["ink"], accent=k.P["text_accents"][0],
                    face=k.face("mono"), fill=k.P["ground"]))
            draws.append(td_)
        _run_all(draws)
        return rects
    for i, ((head, line), layer) in enumerate(zip(pts, tops)):
        ax, ay = layer[1]                                     # the layer's right corner
        by_ = top + i * slot
        tr, td_ = flow(k, slide, "points", (tx, by_ - 0.05 * s, cx + cw - tx, slot * 0.92),
                       [(x_, t) for x_, t in (("item_head", head), ("item_line", line)) if t], anchor="top")
        draws.append(lambda ax=ax, ay=ay, by_=by_: na.seg(slide, ax, ay, notes_x, by_ + bd / 2, k.P["ink"], w=0.6))
        draws.append(lambda by_=by_, i=i: na.balloon(slide, notes_x, by_, bd, str(i + 1), ink=k.P["ink"],
                                                     accent=k.P["text_accents"][0], face=k.face("mono"),
                                                     fill=k.P["ground"]))
        draws.append(td_)
    _run_all(draws)
    return rects


# ── the second set (P4) registers its compositions on import: every importer of vl_native gets them ──
import vl_native2  # noqa: E402,F401
import vl_native3  # noqa: E402,F401
# …and every language written after the fifteen, from scripts/vl_langs/<name>.py (its compositions register on import)
import vl_langs  # noqa: E402
vl_langs.load()
import vl_process  # noqa: E402,F401  each look's own process page
