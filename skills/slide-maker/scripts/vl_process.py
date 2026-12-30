#!/usr/bin/env python3
"""vl_process — a process page of each native look's own (k.process, wide pages of 2 to 5 steps).

WHY. All looks but four drew a process as one row of cards joined by arrows, in their own colours: seen side by side they were one
page (2026-12-30). Here the steps are the look's own thing, a little further on at every step: the moon fills, the wall gains a
brick, the circle of the brush closes. So the drawing says what a process is, and the words stand beside the part they are about.

Every page falls back to the generic one (vl_content.draw_process) where its form has no room: a tall or square page, more than five
steps, pictures in the steps, copy that outgrows the drawing. journal, tally, calendar and receipt keep theirs, beside their other pages.
Each function plans its words first (measured, never under a floor), draws clear of them, then sets them."""
from __future__ import annotations

import math

import deckkit as dk
import native_art as na
import visual_languages as vl
import vl_content as vc
import vl_native2 as v2
import vl_native as vn
from vl_native import _run_all, alt, content, ctx

MID, CENTER = dk.MSO_ANCHOR.MIDDLE, dk.PP_ALIGN.CENTER


def fits(o, steps, most=5):
    return o == "land" and len(steps) <= most and alt() < 2 and not any(st[2] for st in steps)


def own(lang, most=5):
    """Register a look's process page: fn(k, slide, (x, y, w, h), steps, lead, s), called only where its form has room."""
    def deco(fn):
        @content(lang, "process")
        def page(k, slide, rect, f):
            W, H, s, o = ctx(k)
            if not fits(o, f["steps"], most):
                return vc.draw_process(k, slide, rect, f)
            n0, mark = len(slide.shapes), len(vn._REMOVED)
            try:
                return fn(k, slide, rect, f["steps"], f.get("lead"), s)
            except vl.VLTextOverflow:                                                   # the words outgrow the drawing: the row of cards holds more
                vn.undo(slide, n0, mark)
                return vc.draw_process(k, slide, rect, f)
        page.__doc__ = fn.__doc__
        return fn
    return deco


def foot(words):
    return max(v[1] + v[3] for r, _d in words for v in r.values())


def art(sh, why="part of the look's drawing of the steps; the words beside it carry the meaning"):
    """`sh` declared an ornament that lies on its neighbours by design (None passes through)."""
    if sh is not None:
        dk.decorative(sh, why)
        dk.overlap_intent(sh, "the parts of one drawing lie over each other by design")
    return sh


def smallest(words):
    """The smallest size, in points, among planned words."""
    return min((z for _r, d in words for z in d.sizes.values()), default=99.0)


def plan(k, slide, cols, steps, s, each=None, **kw):
    """The words of every step, planned at one size. A drawing never costs them more than a fifth of it: the row of cards then
    holds them larger, and VLTextOverflow hands the page over."""
    base = dict({"anchor": "top", "start": vc.step_start(s)}, **kw)
    words = v2.plan_together(k, slide, "process", [(c, vc.step_items(st), dict(base, **(each[i] if each else {})))
                                                   for i, (c, st) in enumerate(zip(cols, steps))])
    if smallest(words) < 0.8 * min(vc.step_start(s).values()):
        raise vl.VLTextOverflow("{}.process(): beside this drawing the words of {} steps come out at {:.0f}pt".format(k.name, len(steps), smallest(words)))
    return words


def words_h(k, slide, rect, steps, s, cw):
    """How tall the words of the steps stand at their own size, in columns `cw` wide."""
    x, y, _w, h = rect
    return foot(plan(k, slide, [(x, y, cw, h)] * len(steps), steps, s)) - y


def room(k, slide, rect, steps, s, want, *, under=0.16, cw=None):
    """How tall a drawing over the words may be: `want`, or what the words leave of the height at their own size."""
    n, w, h = len(steps), rect[2], rect[3]
    left = h - words_h(k, slide, rect, steps, s, cw or (w - 0.22 * s * (n - 1)) / n) - under * s
    if left < 0.6 * want * s:
        raise vl.VLTextOverflow("{}.process(): the words of {} steps leave the drawing {:.2f}in".format(k.name, n, left))
    return min((want if alt() == 0 else 0.8 * want) * s, left)


def rounded(pts, r, n=6):
    """A polygon's points with its corners rounded by `r`."""
    out = []
    for i, (x, y) in enumerate(pts):
        (ax, ay), (bx, by) = pts[i - 1], pts[(i + 1) % len(pts)]
        la, lb = math.hypot(ax - x, ay - y), math.hypot(bx - x, by - y)
        ra, rb = min(r, la / 2) / la, min(r, lb / 2) / lb
        p, q = (x + (ax - x) * ra, y + (ay - y) * ra), (x + (bx - x) * rb, y + (by - y) * rb)
        out += [((1 - t) ** 2 * p[0] + 2 * t * (1 - t) * x + t * t * q[0], (1 - t) ** 2 * p[1] + 2 * t * (1 - t) * y + t * t * q[1])
                for t in (j / n for j in range(n + 1))]
    return out


def listing(k, slide, cols, steps, s):
    """Words of steps that stand one under the other: the line under its head, or beside it where the rows are too low for a
    line to stand nearer to its own head than to the next one."""
    n, w, h = len(steps), cols[0][2], cols[0][3]
    if h < 0.55 * s:
        raise vl.VLTextOverflow("{}.process(): {} steps leave {:.2f}in each".format(k.name, n, h))
    try:
        under = plan(k, slide, cols, steps, s, anchor="middle")
    except vl.VLTextOverflow:
        under = None
    if under and smallest(under) >= 17 * s and all(foot([wd]) - min(v[1] for v in wd[0].values()) < h - 0.24 * s for wd in under):
        return under
    if not all(st[1] for st in steps):                                                  # a step with no line has nothing to stand beside
        if under is None:
            raise vl.VLTextOverflow("{}.process(): {} steps leave {:.2f}in each".format(k.name, n, h))
        return under
    hw = min(.42 * w, max(v2.ink_w(k, "step_head", st[0], vc.step_start(s)["step_head"]) for st in steps) + .12 * s)
    kw, g = {"anchor": "middle", "start": vc.step_start(s)}, .22 * s
    two = v2.plan_together(k, slide, "process", [((c[0], c[1], hw, c[3]), [("step_head", st[0])], kw) for c, st in zip(cols, steps)] +
                           [((c[0] + hw + g, c[1], c[2] - hw - g, c[3]), [("step_line", st[1])], kw) for c, st in zip(cols, steps)])
    if smallest(two) < (0.9 * smallest(under) if under else 0.8 * min(vc.step_start(s).values())):
        if under is None:
            raise vl.VLTextOverflow("{}.process(): the words of {} steps come out at {:.0f}pt".format(k.name, n, smallest(two)))
        return under
    return [(dict(a[0], **b[0]), lambda a=a, b=b: (a[1](), b[1]())) for a, b in zip(two[:n], two[n:])]


def columns(k, slide, rect, steps, s, art_h, *, under=0.16, gap=0.22, align="c", lift=None):
    """A column to each step: a place `art_h` tall for its drawing and its words `under` it, the block at the optical centre of
    `rect`. `lift[i]` raises a column over the lowest. -> [(x, top, w)], words."""
    x, y, w, h = rect
    n, g = len(steps), gap * s
    cw, lift = (w - g * (n - 1)) / n, lift or [0.0] * len(steps)

    def lay(y0):
        tops = [y0 + max(lift) - up for up in lift]
        cols = [(x + i * (cw + g), t + art_h + under * s, cw, y + h - t - art_h - under * s) for i, t in enumerate(tops)]
        return tops, plan(k, slide, cols, steps, s, align=align)
    tops, words = lay(y)
    off = (y + h - foot(words)) * 0.42
    if off > 0.05:
        tops, words = lay(y + off)
    return [(x + i * (cw + g), t, cw) for i, t in enumerate(tops)], words


def number(k, slide, cx, cy, i, size, color, role="display"):
    """The step's number centred on (cx, cy), its box no wider than the digit."""
    box = 0.55 * size / 72.0
    tb = dk.text(slide, cx - box, cy - size / 72.0 * 0.75, 2 * box, size / 72.0 * 1.5, [k.runs(str(i + 1), size, dk._as_rgb(color), True, role)],
                 align=CENTER, anchor=MID, space_after=0)
    dk.overlap_intent(tb, "the number stands on the drawing of its step")
    return tb


def mix(a, b, t):
    """Colour `a` moved `t` of the way to `b`, as hex."""
    return str(dk._blend(a, b, t))


def head_box(r):
    return r.get("step_head") or list(r.values())[0]


def ink_w(k, field, text, s, box):
    """How wide a one-line `text` of a planned `box` is drawn."""
    size = box[3] * 72 / 1.2
    return min(box[2], v2.ink_w(k, field, text, min(size, vc.step_start(s).get(field, size))))


def circle(cx, cy, r, n=64, ry=None):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + (ry or r) * math.sin(2 * math.pi * i / n)) for i in range(n)]


def petal(bx, by, ang, L, wide=0.42, n=14):
    """A leaf or a petal from its base (bx, by) along `ang` (radians, y down)."""
    ca, sa = math.cos(ang), math.sin(ang)
    side = [(L * t / n, L * wide / 2.0 * math.sin(math.pi * (t / n) ** 0.85)) for t in range(n + 1)]
    return [(bx + ca * d - sa * q, by + sa * d + ca * q) for d, q in side] + [(bx + ca * d + sa * q, by + sa * d - ca * q) for d, q in side[::-1]]


def smooth(f, a, b, n=60):
    return [(a + (b - a) * i / n, f(a + (b - a) * i / n)) for i in range(n + 1)]


# ─────────────────────────────────────────── the first four ───────────────────────────────────────────
@own("starlit")
def _starlit(k, slide, rect, steps, lead, s):
    """The moon crosses the page and fills: a crescent at the first step, full at the last, its words under it. The step the
    title is about is larger, in its own glow."""
    x, y, w, h = rect
    n = len(steps)
    cw = w / n
    d = min(1.18 * s, 0.56 * cw)
    rise = min(0.95 * s, 0.22 * h)
    arc = lambda t: rise * (1 - math.sin(math.pi * (.14 + .72 * t)))                    # noqa: E731

    def lay(y0):
        cs = [(x + cw * (i + .5), y0 + 0.72 * d + arc(i / max(1, n - 1))) for i in range(n)]
        cols = [(cx - cw / 2 + 0.12 * s, cy + 0.84 * d, cw - 0.24 * s, y + h - cy - 0.84 * d) for cx, cy in cs]
        return cs, plan(k, slide, cols, steps, s, align="c")
    cs, words = lay(y)
    off = (y + h - foot(words)) * 0.42
    if off > 0.05:
        cs, words = lay(y + off)
    gold, glow, white = k.P["text_accents"][0], k.P["glow"], "FFFFFF"
    beyond, top = 0.55 / max(1, n - 1), cs[0][1] - arc(0)
    for j in range(121):                                                                # its way, dotted, from edge to edge
        t = -beyond + (1 + 2 * beyond) * j / 120
        px, py = cs[0][0] + t * (cs[-1][0] - cs[0][0]), top + arc(t)
        if x < px < x + w and not any(math.hypot(px - cx, py - cy) < (0.80 if i == lead else 0.64) * d for i, (cx, cy) in enumerate(cs)):
            art(na.disc(slide, px, py, 0.030 * s, gold))
    seas = ((-.30, -.34, .22), (.02, -.44, .15), (.30, -.20, .17), (.36, .12, .13), (-.12, .02, .20), (-.40, .16, .14), (.08, .46, .12), (.18, .22, .08))
    for i, (cx, cy) in enumerate(cs):
        R, part = d / 2 * (1.22 if i == lead else 1.0), (i + 1) / n
        if i == lead or lead is None and i == n - 1:
            art(na.radial_glow(slide, cx, cy, 4.2 * R, glow, alpha=.5))
        else:
            art(na.radial_glow(slide, cx, cy, 3.0 * R, glow, alpha=.10 + .16 * part))
        art(na.poly(slide, circle(cx, cy, R, 80), fill=mix(k.P["panel"], k.P["mute"], .10), line=mix(k.P["panel"], k.P["mute"], .28), line_w=.6))
        limb = [-math.pi / 2 + math.pi * t / 40 for t in range(41)]
        lit = [(cx + R * math.cos(t), cy + R * math.sin(t)) for t in limb] + [(cx + (1 - 2 * part) * R * math.cos(t), cy + R * math.sin(t)) for t in reversed(limb)]
        art(na.poly(slide, lit, fill=[(0, mix(glow, gold, .45), 1), (.55, mix(glow, white, .22), 1), (1, mix(glow, white, .65), 1)], angle=0))
        for mx, my, mr in seas:                                                         # its seas, where the light has reached them
            if mx - mr > (1 - 2 * part) * math.sqrt(1 - my * my) + .04:
                art(na.poly(slide, [(cx + R * (mx + mr * (1 + .12 * math.sin(3 * t + i)) * math.cos(t)), cy + R * (my + .82 * mr * math.sin(t)))
                                    for t in (2 * math.pi * q / 26 for q in range(26))], fill=mix(gold, "8A6A30", .25), alpha=.34))
    _run_all([dr for _r, dr in words])


@own("vinyl")
def _vinyl(k, slide, rect, steps, lead, s):
    """The steps are the tracks of one side, from the rim inward: a band of grooves each, and its line on the track list."""
    W, H, _s, _o = ctx(k)
    x, y, w, h = rect
    n = len(steps)
    whole = y + h > H - 0.95 * s                                                        # nothing under the figure: the record runs off the foot
    base = H if whole else y + h
    y0, y1 = y + 0.05 * s, (H - 0.55 * s if whole else y + h - .05 * s)
    R, cx, cy = base - y + 0.05 * s, W, base
    lr = 0.26 * R
    dark = k.P["record"]
    hues = ["F1ECE2", "8FBDEB", "E6B33D", "5DBDA8", "F2A07B"]
    quarter = lambda r, m=48: [(cx + r * math.cos(math.pi + math.pi / 2 * t / m), cy + r * math.sin(math.pi + math.pi / 2 * t / m))   # noqa: E731
                               for t in range(m + 1)]
    band, num, rows = (R * .965 - lr * 1.14) / n, 0.62 * s, (y1 - y0) / n
    cols = []
    for i in range(n):                                                                  # the words first, in the room the record leaves at their row
        ya = y0 + i * rows
        rim = cx - math.sqrt(max(0.0, R * R - (cy - ya - rows * .92) ** 2))
        cols.append((x + num, ya, min(rim - 0.55 * s - x - num, 0.50 * w), rows - 0.10 * s))
    words = listing(k, slide, cols, steps, s)
    art(na.poly(slide, quarter(R) + [(cx, cy)], fill=dark))
    for i in range(n):
        ro, ri = R * .965 - band * i, R * .965 - band * (i + 1) + 0.055 * s
        c = hues[i]
        fill = k.P["label"] if i == lead else c if lead is None else mix(c, dark, .58)
        art(na.poly(slide, quarter(ro) + quarter(ri)[::-1], fill=fill))
        for g in range(1, int((ro - ri) / (0.052 * s))):
            art(na.polyline(slide, quarter(ri + g * 0.052 * s, 40), mix(fill, dark, .30), w=.5))
    for a in (.36, .40):                                                                # light on the grooves
        t0, t1 = math.pi * (1 + a), math.pi * (1 + a + .035)
        art(na.poly(slide, [(cx + r * math.cos(t), cy + r * math.sin(t)) for r, t in ((lr * 1.14, t0), (R * .965, t0 - .03), (R * .965, t1 + .03), (lr * 1.14, t1))],
                    fill="FFFFFF", alpha=.10))
    art(na.poly(slide, quarter(lr) + [(cx, cy)], fill=na.lit(k.P["label"], .16, .14)))
    art(na.poly(slide, quarter(lr * .16) + [(cx, cy)], fill=k.P["ground"]))
    if not whole:
        na.seg(slide, cx - R - .25 * s, cy, W, cy, k.P["ink"], w=1.5)
    for i, (r, _d) in enumerate(words):
        on = lead is None or i == lead
        c = str(dk._on_surface(k.P["text_accents"][0] if i == lead else hues[i] if on else k.P["mute"], k.P["ground"], 3.0))
        hd, ln = head_box(r), r.get("step_line")
        ym = hd[1] + hd[3] / 2
        dk.text(slide, x, ym - .3 * s, num, .6 * s, [k.runs("A" + str(i + 1), 17 * s, dk._as_rgb(c), True, "display")], anchor=MID)
        rm = R * .965 - band * (i + .5) + .03 * s                                       # from the track's name to its own band
        th = min(math.radians(78), math.asin(min(1, max(0.06, (cy - ym) / rm))))
        px, py = cx - rm * math.cos(th), cy - rm * math.sin(th)
        beside = ln is not None and ln[0] > hd[0] + .1
        x0 = (ln[0] + ink_w(k, "step_line", steps[i][1], s, ln) if beside else hd[0] + ink_w(k, "step_head", steps[i][0], s, hd)) + .16 * s
        rim, wd = cx - math.sqrt(max(0.0, R * R - (cy - ym) ** 2)), 1.6 if i == lead else 1.0
        mark = dark if lead is None else "FFFFFF" if on else "B8B4AC"                   # read on the bands it crosses: all bright, or all but one dimmed
        turn = max(rim, px - abs(py - ym))
        art(na.polyline(slide, [(x0, ym), (rim, ym)], c, w=wd))
        art(na.polyline(slide, [(rim, ym), (turn, ym), (px, py)], mark, w=wd))
        art(na.disc(slide, px, py, .15 * s, mark))
    _run_all([dr for _r, dr in words])


@own("bricks")
def _bricks(k, slide, rect, steps, lead, s):
    """Each step is a brick laid on all the ones before it: a stair, the words standing on their own tread."""
    from vl_langs import bricks as bk
    x, y, w, h = rect
    n = len(steps)
    per = max(3, round(w / n / (.47 * s)))
    p = w / (n * per + bk.DX)
    cw = per * p
    bh = min(.62 * s, (h - words_h(k, slide, rect, steps, s, cw - .22 * s) - .16 * s - bk._top(p)) / n)
    if bh < .3 * s:
        return vc.draw_process(k, slide, rect, {"steps": steps, "lead": lead})
    tread = [y + h - (i + 1) * bh for i in range(n)]
    words = plan(k, slide, [(x + i * cw + .06 * s, y, cw - .22 * s, tread[i] - bk._top(p) - .12 * s - y) for i in range(n)], steps, s, anchor="bottom")
    quiet = [k.P[q] for q in ("brick_blue", "brick_yellow", "brick_green")]
    for i in range(n):
        c = bk._colour(k, i) if lead is None else k.P["brick_red"] if i == lead else mix(quiet[(i - (i > lead)) % 3], k.P["ground"], .55)
        wide = (n - i) * cw
        bk._brick(k, slide, x + i * cw, tread[i], wide, bh, c, p=p, studs=False)
        bk._studs(k, slide, x + i * cw, tread[i], cw if i < n - 1 else wide, c, p=p, n=per)
        dk.text(slide, x + i * cw + .16 * s, tread[i], cw * .6, bh, [k.runs(str(i + 1), .58 * bh * 72, dk._legible_ink(c), True, "display")], anchor=MID)
    _run_all([dr for _r, dr in words])


@own("wayfinding")
def _wayfinding(k, slide, rect, steps, lead, s):
    """One line of the map from its first stop to its last, a fare zone to each step; the stop the title is about is the
    interchange."""
    x, y, w, h = rect
    n = len(steps)
    cw = w / n
    lv = [y + (.62 if i % 2 else 1.52) * s for i in range(n)]
    sx = [x + i * cw + .50 * s for i in range(n)]
    zone = (k.P["panel"], mix(k.P["panel"], k.P["ground"], .55))
    words = plan(k, slide, [(x + i * cw + .22 * s, lv[i] + .52 * s, cw - .62 * s, y + h - lv[i] - .7 * s) for i in range(n)], steps, s,
                 each=[vc.on_surface(k, zone[i % 2]) for i in range(n)])
    end_y = min(y + h, max(foot(words) + .4 * s, y + .78 * h))
    for i in range(n):
        x0 = x + i * cw
        art(na.poly(slide, [(x0, y), (x0 + cw, y), (x0 + cw, end_y), (x0, end_y)], fill=zone[i % 2]), "a zone of the map, one for each step; the words say which")
    col, rim, end = k.P["lines"][0], k.P["casing"], x + w - .30 * s
    pts = [(sx[0], lv[0])]
    for i in range(1, n):
        xb, dy = x + i * cw - .02 * s, abs(lv[i] - lv[i - 1])
        pts += [(xb - dy / 2, lv[i - 1]), (xb + dy / 2, lv[i])]
    pts.append((end, lv[-1]))
    na.route(slide, pts, col, w=.20 * s)
    art(na.poly(slide, [(end - .02 * s, lv[-1] - .24 * s), (end + .24 * s, lv[-1]), (end - .02 * s, lv[-1] + .24 * s)], fill=col))
    for i in range(n):
        on = i == lead
        d = (.62 if on else .46) * s
        if on:
            art(na.disc(slide, sx[i], lv[i], d + .18 * s, k.P["ink"]))
        na.station(slide, sx[i], lv[i], d, ring=rim, w=2.5, fill=col if on else "FFFFFF")
        number(k, slide, sx[i], lv[i], i, (17 if on else 14) * s, dk._legible_ink(col) if on else rim)
    _run_all([dr for _r, dr in words])


# ─────────────────────────────────────────── a thing that grows ───────────────────────────────────────────
@own("ink")
def _ink(k, slide, rect, steps, lead, s):
    """One circle of the brush, a little more of it at every step, closed at the last."""
    n = len(steps)
    d = room(k, slide, rect, steps, s, 1.62)
    at, words = columns(k, slide, rect, steps, s, d)
    for i, (x, y, w) in enumerate(at):
        cx, cy, on = x + w / 2, y + d / 2, lead is None or i == lead
        guide = circle(cx, cy, d / 2 * .94, 72)
        art(na.polyline(slide, guide + guide[:1], k.P["mute"], w=.6, alpha=.35))
        na.enso(slide, cx, cy, d / 2, .15 * d, color=k.P["ink"], seed=5 + i, gap=360.0 - (90.0 + 240.0 * i / max(1, n - 1)), start=118.0, alpha=.92 if on else .5)
        number(k, slide, cx, cy, i, .33 * d * 72, k.P["text_accents"][0] if i == lead else k.P["ink"] if on else k.P["mute"])
    _run_all([dr for _r, dr in words])


@own("cutpaper")
def _cutpaper(k, slide, rect, steps, lead, s):
    """A plant grows out of the same paper ground: a sprout at the first step, in flower at the last."""
    W = ctx(k)[0]
    n = len(steps)
    strip = .50 * s
    tall = room(k, slide, rect, steps, s, 2.55, under=.14) - strip
    at, words = columns(k, slide, rect, steps, s, tall + strip, under=.14)
    green, coral, gold = k.P["accents"][3], k.P["accents"][0], "F2B33D"
    deep, pale = mix(green, "10231C", .28), mix(green, "FFFFFF", .30)
    gy = at[0][1] + tall
    wave = lambda base, amp, ph: (lambda x: base + amp * math.sin(ph + x / (.62 * s)))                          # noqa: E731
    back = smooth(wave(gy - .10 * s, .05 * s, 1.1), 0, W)
    art(na.soft_shadow(na.poly(slide, back + [(W, gy + .3 * s), (0, gy + .3 * s)], fill=pale), blur=.08, dist=.03, alpha=.20, direction=270.0))

    def leaf(bx, by, a, L, c):
        art(na.soft_shadow(na.poly(slide, petal(bx, by, a, L), fill=c), blur=.05, dist=.025, alpha=.25))
    for i, (x, _y, w) in enumerate(at):
        cx, t = x + w / 2, (i + 1) / n
        up = tall * (.20 + .56 * t)
        stem = lambda u, cx=cx, up=up: (cx + .07 * s * math.sin(2.4 * u), gy + .08 * s - up * u)                # noqa: E731
        side = [stem(q / 12) for q in range(13)]
        art(na.poly(slide, [(px - .032 * s, py) for px, py in side] + [(px + .022 * s, py) for px, py in side[::-1]], fill=deep))
        pairs = max(1, round(3 * t))
        for q in range(pairs):
            u = .92 if pairs == 1 else .34 + .50 * q / (pairs - 1)
            px, py = stem(u)
            L = (.62 - .10 * q) * s * (.62 + .38 * t)
            leaf(px, py, -.42 - .12 * q, L, green)
            leaf(px, py, math.pi + .42 + .12 * q, L, deep if q % 2 else mix(green, deep, .45))
        px, py = stem(1.0)
        if i == n - 1:
            for q in range(8):
                leaf(px, py, 2 * math.pi * q / 8 + .2, .44 * s, coral if q % 2 else mix(coral, "FFFFFF", .22))
            art(na.disc(slide, px, py, .27 * s, gold, shadow=True))
        elif i == n - 2 and n > 2:
            for a in (-1.15, -1.99, -1.57):
                leaf(px, py + .03 * s, a, .34 * s, coral if a != -1.57 else mix(coral, "FFFFFF", .22))
    front = smooth(wave(gy + .04 * s, .035 * s, 0.0), 0, W)
    hem = smooth(wave(gy + strip, .035 * s, 2.2), 0, W)
    art(na.soft_shadow(na.poly(slide, front + hem[::-1], fill=green), blur=.10, dist=.04, alpha=.24, direction=270.0))
    for i, (x, _y, w) in enumerate(at):
        paper = coral if i == lead else k.P["paper"]
        art(na.disc(slide, x + w / 2, gy + .28 * s, .36 * s, paper, shadow=True))
        number(k, slide, x + w / 2, gy + .28 * s, i, 14 * s, dk._legible_ink(paper), role="body")
    _run_all([dr for _r, dr in words])


@own("drafting")
def _drafting(k, slide, rect, steps, lead, s):
    """The same object at every step with one more part on it, over one datum line: the part just added is the tinted one."""
    x0, _y, w0, _h = rect
    n = len(steps)
    tall = room(k, slide, rect, steps, s, 1.95, under=.52)
    at, words = columns(k, slide, rect, steps, s, tall, under=.52)
    size = min(.95 * s, (at[0][2] - .30 * s) / 1.74, .5 * tall)
    step = min(.36 * s, (tall - size) / n)
    thick = min(.15 * s, .78 * step)
    ink, ground = k.P["ink"], k.P["ground"]
    base = at[0][1] + tall + .24 * s
    corner = lambda cx, y, a, b: (cx + (a - b) * .866 * size, y + (a + b) / 2 * size)                           # noqa: E731
    line = dict(line=ink, line_w=1.0)
    for i, (x, y, w) in enumerate(at):
        cx, floor = x + w / 2, y + tall - thick - size
        for j in range(i + 1):
            yy = floor - j * step
            top = [corner(cx, yy, *c) for c in ((0, 0), (1, 0), (1, 1), (0, 1))]
            low = [(px, py + thick) for px, py in top]
            new = j == i
            fill = ground if not new else k.P["accents"][0] if i == lead else mix(k.P["accents"][0], ground, .30) if lead is None else mix(ground, ink, .16)
            art(na.poly(slide, [top[3], top[2], low[2], low[3]], fill=mix(fill, ink, .10), **line))
            art(na.poly(slide, [top[2], top[1], low[1], low[2]], fill=mix(fill, ink, .20), **line))
            art(na.poly(slide, top, fill=fill, **line))
    d = .42 * s
    xs = [x0] + [v for x, _t, w in at for v in (x + w / 2 - d / 2, x + w / 2 + d / 2)] + [x0 + w0]
    art(na.strokes(slide, [((xs[q], base), (xs[q + 1], base)) for q in range(0, len(xs), 2)], ink, w=.6))
    for i, (x, _t, w) in enumerate(at):
        na.balloon(slide, x + w / 2 - d / 2, base - d / 2, d, str(i + 1), ink=k.P["accents"][0] if i == lead else ink, accent=k.P["text_accents"][0],
                   face=k.face("mono"), fill=ground)
    _run_all([dr for _r, dr in words])


@own("recipe")
def _recipe(k, slide, rect, steps, lead, s):
    """A jar filled layer by layer: every step puts its own layer on the ones before."""
    n = len(steps)
    tall = room(k, slide, rect, steps, s, 2.05)
    at, words = columns(k, slide, rect, steps, s, tall)
    layers = ["C98A4B", k.P["check"], k.P["tape"], "E9B44C", k.P["blue_rule"]]
    glass, card = k.P["clip"], k.P["panel"]
    bw = min(.70 * tall, .72 * at[0][2])
    for i, (x, y, w) in enumerate(at):
        cx, neck, base = x + w / 2, y + .19 * tall, y + tall
        x0, x1 = cx - bw / 2, cx + bw / 2
        r = .12 * bw
        body = rounded([(x0 + r * 1.7, neck), (x1 - r * 1.7, neck), (x1 - r * 1.7, neck + r * .3), (x1, neck + r * 1.3), (x1, base), (x0, base), (x0, neck + r * 1.3),
                        (x0 + r * 1.7, neck + r * .3)], r * 1.1)
        art(na.soft_shadow(na.poly(slide, body, fill=mix(card, k.P["blue_rule"], .16)), blur=.08, dist=.03, alpha=.18))
        each_h = (base - .05 * s - neck - r * 2.1) / n
        for j in range(i + 1):
            lo, hi = base - .05 * s - j * each_h, base - .05 * s - (j + 1) * each_h
            a, b, ph = x0 + .05 * s, x1 - .05 * s, .9 * j + .4
            top = [(a + (b - a) * q / 14, hi + .022 * s * math.sin(ph + q * .9)) for q in range(15)]
            c = layers[j] if lead is None or j == lead else mix(layers[j], card, .45)
            low = rounded([(a, hi), (b, hi), (b, lo), (a, lo)], r)[14:] if j == 0 else [(b, lo), (a, lo)]             # the first follows the jar's own corners
            art(na.poly(slide, top + low, fill=c))
        art(na.poly(slide, body, line=glass, line_w=1.4))
        art(na.polyline(slide, [(x0 + .10 * bw, neck + r * 2.4), (x0 + .10 * bw, base - r * 1.8)], "FFFFFF", w=2.6 * s, alpha=.75))
        lid = rounded([(x0 + r * 1.2, y + .02 * s), (x1 - r * 1.2, y + .02 * s), (x1 - r * 1.2, neck - .02 * s), (x0 + r * 1.2, neck - .02 * s)], .05 * s, 3)
        c = k.P["drawn"] if lead is None or i == lead else mix(k.P["clip"], card, .35)
        art(na.poly(slide, lid, fill=c))
        number(k, slide, cx, (y + neck) / 2, i, .115 * tall * 72, dk._legible_ink(c), role="body")
    _run_all([dr for _r, dr in words])


@own("stainedglass")
def _stainedglass(k, slide, rect, steps, lead, s):
    """One window being glazed: at every step more of the lead holds coloured glass, from the sill up, until it is whole."""
    from vl_langs import stainedglass as sg
    n = len(steps)
    tall = room(k, slide, rect, steps, s, 2.25, under=.26)
    at, words = columns(k, slide, rect, steps, s, tall, under=.26)
    w0, rho, fs, b = .50 * tall, 1.0, .09 * s, .09 * s
    jewels = [("sapphire", "sapphire2"), ("ruby", "ruby2"), ("emerald", "emerald2"), ("violet", "violet2"), ("amber", "amber2")]
    for i, (cx0, y, w) in enumerate(at):
        x, top, yb = cx0 + w / 2 - w0 / 2, y + fs, y + tall - fs
        ys = top + sg._apex_h(w0, rho)
        sg._decl(na.poly(slide, sg._arch(x, w0, ys, yb, rho, fs, n=24), fill=k.P["stone"], line=k.P["stone_edge"], line_w=.6), "the stone surround of a window: ornament, nothing to read in it")
        G = sg._Glazing(k, slide, 1.1)
        line = yb - (yb - top) * (i + 1) / n                                            # the glaziers have come this far
        field, inner = sg._arch(x, w0, ys, yb, rho, 0.0, n=24), sg._arch(x, w0, ys, yb, rho, -b, n=24)
        qa, qb = (w0 - 2 * b) / 6.0, (w0 - 2 * b) / 6.0 * 1.42
        glass = lambda py, name: name if py >= line - .02 else "pane"                   # noqa: E731
        m = len(field)
        for q in range(0, m, 3):
            idx = [(q + v) % m for v in range(4)]
            pts = [field[v] for v in idx] + [inner[v] for v in reversed(idx)]
            G.piece(pts, glass(sum(p[1] for p in pts) / len(pts), ("amber", "ruby")[(q // 3) % 2] if i % 5 != 1 else ("amber", "sapphire")[(q // 3) % 2]), 1)
        j, yy = 0, top - qb
        while yy <= yb + qb:
            for q in range(-1, 8):
                xq = x + b + 2 * qa * q + (qa if j % 2 else 0)
                p = sg._clip([(xq, yy - qb), (xq + qa, yy), (xq, yy + qb), (xq - qa, yy)], inner)
                if len(p) >= 3:
                    G.piece(p, glass(yy, jewels[i % 5][1 if (q + j // 2) % 3 == 0 else 0]), 1)
            yy += qb
            j += 1
        G.line(inner, 1, w=1.3)
        G.line(field, 4, w=2.0 if i != lead else 2.6)
        G.draw()
        rr, my = .19 * s, yb - .36 * (yb - ys) - .10 * s
        art(na.disc(slide, cx0 + w / 2, my, 2 * rr + .09 * s, k.P["lead"]))
        paper = k.P["amber2"] if i == lead else "FAF6EC"
        art(na.disc(slide, cx0 + w / 2, my, 2 * rr, paper))
        number(k, slide, cx0 + w / 2, my, i, 15 * s, dk._legible_ink(paper))
        if i == lead:
            sg._glow(k, slide.shapes[-3], .3 * s)
    x0, _y, wa, _h = rect
    sill = at[0][1] + tall
    sg._decl(na.poly(slide, [(x0, sill), (x0 + wa, sill), (x0 + wa, sill + .09 * s), (x0, sill + .09 * s)], fill=k.P["stone"], line=k.P["stone_edge"], line_w=.6), "the sill the windows stand on")
    _run_all([dr for _r, dr in words])


# ─────────────────────────────────────────── a way with stations ───────────────────────────────────────────
@own("chalkboard")
def _chalkboard(k, slide, rect, steps, lead, s):
    """A number line in chalk, and the hops along it."""
    x0, _y, w0, _h = rect
    n = len(steps)
    tall, d = room(k, slide, rect, steps, s, 1.55, under=.18), .66 * s
    at, words = columns(k, slide, rect, steps, s, tall, under=.18)
    hues = k.P["accents"]
    cy = at[0][1] + tall - d / 2
    cs = [x + w / 2 for x, _t, w in at]
    stops = [x0] + [v for cx in cs for v in (cx - d / 2 - .05 * s, cx + d / 2 + .05 * s)] + [x0 + w0]
    for q in range(0, len(stops) - 2, 2):
        na.chalk_path(slide, [(stops[q] + (stops[q + 1] - stops[q]) * t / 8, cy + .012 * s * math.sin(t * 2 + q)) for t in range(9)], k.P["mute"], w=1.6, seed=q, passes=1)
    na.chalk_arrow(slide, stops[-2], cy, stops[-1], cy, k.P["mute"], seed=9)
    for i, cx in enumerate(cs):
        c = hues[0] if i == lead else k.P["ink"] if lead is not None else hues[i % len(hues)]
        na.chalk_ellipse(slide, cx, cy, d / 2, d / 2, c, seed=i + 2, turns=2.05 if i == lead else 1.06)
        number(k, slide, cx, cy, i, 20 * s, c)
        if i < n - 1:                                                                   # the hop to the next
            a, b, up = cx + .16 * s, cs[i + 1] - .16 * s, tall - d - .10 * s
            hop = [(a + (b - a) * t / 24, cy - d / 2 - .08 * s - up * math.sin(math.pi * t / 24)) for t in range(25)]
            hc = hues[(i + 1) % len(hues)]
            na.chalk_path(slide, hop, hc, w=2.4, seed=20 + i)
            tx, ty = hop[-1]
            na.chalk_path(slide, [(tx - .17 * s, ty - .10 * s), (tx, ty), (tx + .06 * s, ty - .19 * s)], hc, w=2.4, seed=40 + i, passes=1)
    if lead is not None:
        hd = head_box(words[lead][0])
        wd = ink_w(k, "step_head", steps[lead][0], s, hd)
        if hd[3] < .62 * s:                                                             # one line: underlined, as a teacher would
            na.chalk_underline(slide, hd[0] + (hd[2] - wd) / 2, hd[1] + hd[3] - .02 * s, wd, hues[0], seed=3)
    _run_all([dr for _r, dr in words])


@own("airmail")
def _airmail(k, slide, rect, steps, lead, s):
    """One letter's way: a postmark at every stop, the dotted flight between them, the plane ahead of the last."""
    from vl_langs import airmail as am
    n = len(steps)
    whole = room(k, slide, rect, steps, s, 1.92, under=.28)
    d = min(1.02 * s, .74 * whole)
    rise = min(.80 * s, whole - d)
    at, words = columns(k, slide, rect, steps, s, d + .12 * s, lift=[rise * i / max(1, n - 1) for i in range(n)])
    cs = [(x + w / 2, t + d / 2 + .06 * s) for x, t, w in at]
    pm, red = k.P["postmark"], k.P["stripe_a"]
    for i, ((ax, ay), (bx, by)) in enumerate(zip(cs, cs[1:])):
        up = .34 * s
        way = [(ax + (bx - ax) * t / 40, ay + (by - ay) * t / 40 - up * math.sin(math.pi * t / 40)) for t in range(41)]
        way = [p for p in way if min(math.dist(p, (ax, ay)), math.dist(p, (bx, by))) > d / 2 + .08 * s]
        art(na.strokes(slide, [(way[q], way[q + 1]) for q in range(0, len(way) - 1, 2)], k.P["stripe_b"], w=1.6))
    for i, (cx, cy) in enumerate(cs):
        on = lead is None or i == lead
        c = red if i == lead else pm
        for r, wd in ((d / 2, 2.4 if i == lead else 1.6), (d * .39, .8)):
            ring = circle(cx, cy, r, 60)
            art(na.polyline(slide, ring + ring[:1], c, w=wd, alpha=.95 if on else .6))
        if i == lead:                                                                   # struck: its cancel lines run on
            for j in range(4):
                yy = cy + (j - 1.5) * .13 * s
                art(na.polyline(slide, [(cx + d / 2 + .06 * s + .55 * s * q / 24, yy + .035 * s * math.sin(q * .8)) for q in range(25)], c, w=1.0, alpha=.7))
        number(k, slide, cx, cy, i, 25 * s, str(dk._on_surface(k.P["text_accents"][0] if i == lead else k.P["ink"] if on else k.P["mute"], k.P["ground"])))
    (px, py), z = cs[-1], .62 * s
    right = rect[0] + rect[2] - px - d / 2
    if right > .35 * s and lead != n - 1:
        z = min(z, right - .02 * s)
        P = lambda u, v: (px + d / 2 + .04 * s + u * z, py - .74 * d + v * z)            # noqa: E731
        am._multipoly(slide, [[P(0, .52), P(1, 0), P(.34, .70)]], k.P["plane"], reason="the paper plane that flies ahead: air mail's emblem")
        am._multipoly(slide, [[P(.34, .70), P(1, 0), P(.52, 1.0)]], red, reason="the paper plane's lower wing: air mail's emblem")
    _run_all([dr for _r, dr in words])


@own("topo")
def _topo(k, slide, rect, steps, lead, s):
    """The profile of a climb: a camp at every step, each higher than the last, the flag on the summit."""
    from vl_langs import topo as tp
    x0, _y, w0, _h = rect
    n = len(steps)
    tall = room(k, slide, rect, steps, s, 1.95, under=.20)
    at, words = columns(k, slide, rect, steps, s, tall, under=.20)
    base = at[0][1] + tall
    cs = [(x + w / 2, base - tall * (.24 + .50 * i / max(1, n - 1))) for i, (x, _t, w) in enumerate(at)]
    way = [(x0, base - .10 * tall)]
    for i, (cx, cy) in enumerate(cs):
        way.append((cx, cy))
        if i < n - 1:                                                                   # the ground dips before the next climb
            nx, ny = cs[i + 1]
            way.append((cx + .42 * (nx - cx), cy + .05 * tall))
    way.append((x0 + w0, cs[-1][1] + .30 * tall))
    line = tp._catmull(way, .06 * s)
    ground = k.P["ground"]
    art(na.poly(slide, line + [(x0 + w0, base), (x0, base)], fill=mix(k.P["contour"], ground, .80)))
    for q in (.78, .56, .34):                                                           # the height bands under it
        art(na.polyline(slide, [(px, base - (base - py) * q) for px, py in line], k.P["contour"], w=.7, alpha=.75))
    art(na.seg(slide, x0, base, x0 + w0, base, k.P["index"], w=1.2))
    art(tp._path(slide, [(line, False)], k.P["trail"], 2.0 * s, dash="dash"))
    d = .46 * s
    for i, (cx, cy) in enumerate(cs):
        on = i == lead
        art(na.strokes(slide, [((cx, cy + d / 2), (cx, base))], k.P["index"], w=.7, dash=True))
        if i == n - 1:
            tp._flag(k, slide, cx, cy - d / 2, .52 * s)
        fill = k.P["trail"] if on else k.P["panel"]
        dk.disc(slide, cx - d / 2, cy - d / 2, d, fill=fill, line=dk._as_rgb(k.P["trail"]), line_w=1.6)
        number(k, slide, cx, cy, i, 15 * s, dk._legible_ink(fill), role="body")
    _run_all([dr for _r, dr in words])


@own("pixel")
def _pixel(k, slide, rect, steps, lead, s):
    """A level: tiles that climb to the goal, the hero on the one the title is about (the first, when it names none)."""
    from vl_langs import pixel as px_
    n = len(steps)
    P = px_._grid(k)[4]
    hw, hh = px_._size("hero")
    tw, th = 26 * P, 12 * P
    head = (hh + 1) * P
    rise = min(.95 * s, max(0.0, room(k, slide, rect, steps, s, 2.7, under=.18) - head - th))
    at, words = columns(k, slide, rect, steps, s, head + th, lift=[rise * i / max(1, n - 1) for i in range(n)], under=.18)
    tw = min(tw, P * max(16, int(at[0][2] / P) - 8))                                   # narrow columns: the tile gives way, the path stays a path
    tiles = [(px_._gx(k, x + w / 2 - tw / 2), px_._gy(k, t + head)) for x, t, w in at]
    here = lead or 0
    for (ax, ay), (bx, by) in zip(tiles, tiles[1:]):                                    # the way up, pixel by pixel: along, up, along
        if bx - ax - tw < 6 * P:                                                        # crumbs on the tiles' edges
            continue
        x0, y0, across, up = ax + tw + 2 * P, ay + th / 2, max(2, round((bx - ax - tw) / P) - 4), max(0, round((ay - by) / P))
        cells = ([(q, 0) for q in range(across // 2)] + [(across // 2, q) for q in range(up)] + [(q, up) for q in range(across // 2, across + 1)])[::2]
        art(na.multipoly(slide, [px_._rect_poly(x0 + (cx - .5) * P, y0 - (cy + .5) * P, P, P) for cx, cy in cells], k.P["path"]))
    cw, ch = px_._size("coin") if "coin" in px_.SPRITES else px_._size("hud_coin")
    coin = "coin" if "coin" in px_.SPRITES else "hud_coin"
    for i, (tx, ty) in enumerate(tiles):
        px_._window(k, slide, tx, ty, tw, th, fill=k.P["bar"] if i == lead else k.P["tile"])
        number(k, slide, tx + tw / 2, ty + th / 2, i, 19 * s, dk._legible_ink(k.P["bar"]) if i == lead else k.P["tile_ink"])
        if i == here:
            px_._sprite(k, slide, "hero", px_._gx(k, tx + (tw - hw * P) / 2 - (4 * P if i == n - 1 else 0)), ty - hh * P, P, "the hero on the tile of this step")
        elif i < n - 1:
            px_._sprite(k, slide, coin, px_._gx(k, tx + (tw - cw * P) / 2), ty - (ch + 3) * P, P, "a coin over a tile; it counts nothing")
        if i == n - 1:
            px_._goal(k, slide, px_._gx(k, tx + tw - 4 * P), ty, (hh + 1) * P, P)
    _run_all([dr for _r, dr in words])


@own("scoreboard")
def _scoreboard(k, slide, rect, steps, lead, s):
    """One attack on the pitch: every step a player, every pass the way to the next, the last one into the goal."""
    from vl_langs import scoreboard as sb
    x, y, w, h = rect
    n = len(steps)
    pw = min(.44 * w, h * sb.PL / sb.PW)
    ph = pw * sb.PW / sb.PL
    pitch = (x + w - pw - .06 * s, y + (h - ph) * .42, pw, ph)
    row, mark = h / n, .74 * s
    words = listing(k, slide, [(x + mark, y + i * row, w - pw - mark - .45 * s, row - .08 * s) for i in range(n)], steps, s)
    lines, _spots = sb._markings()
    fn = sb._top_down(pitch, False)
    sb._chalk(k, slide, sb._map(lines, fn), pitch, [], w=1.3, alpha=.40 if k.ground == "light" else .7)
    men = [fn(12 + 72 * i / max(1, n - 1), 17 if i % 2 else 49) for i in range(n)]
    goal = fn(sb.PL - .5, sb.PW / 2)
    jw = .50 * s
    gold, quiet = k.P["jersey"], mix(k.P["jersey"], k.P["ground"], .50)
    for i, a in enumerate(men):
        b = men[i + 1] if i < n - 1 else goal
        L = math.dist(a, b)
        ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        p0 = (a[0] + ux * jw * .72, a[1] + uy * jw * .72)
        p1 = (b[0] - ux * (jw * .74 if i < n - 1 else 0), b[1] - uy * (jw * .74 if i < n - 1 else 0))
        c = gold if lead is None or i == lead or i == n - 1 else k.P["chalk"]
        art(na.strokes(slide, [(p0, (p1[0] - ux * .10 * s, p1[1] - uy * .10 * s))], c, w=2.0, dash=i < n - 1))
        art(na.poly(slide, [p1, (p1[0] - ux * .17 * s - uy * .08 * s, p1[1] - uy * .17 * s + ux * .08 * s), (p1[0] - ux * .17 * s + uy * .08 * s, p1[1] - uy * .17 * s - ux * .08 * s)], fill=c))
    for i, (mx, my) in enumerate(men):
        on = lead is None or i == lead
        z = jw * (1.22 if i == lead else 1.0)
        fill = gold if on else quiet
        sb._shirt(k, slide, mx - z / 2, my - z * .52, z, z * 1.04, fill=fill, detail=False)
        number(k, slide, mx, my + .03 * s, i, z * 26, dk._legible_ink(fill))
        r = words[i][0]
        ym = (min(v[1] for v in r.values()) + max(v[1] + v[3] for v in r.values())) / 2
        sb._shirt(k, slide, x, ym - .27 * s, .52 * s, .54 * s, fill=fill, detail=False)
        number(k, slide, x + .26 * s, ym + .03 * s, i, 14 * s, dk._legible_ink(fill))
    _run_all([dr for _r, dr in words])


# ─────────────────────────────────────────── a sheet with its own parts ───────────────────────────────────────────
@own("poster")
def _poster(k, slide, rect, steps, lead, s):
    """Flat arrows cut into each other from edge to edge, a huge number on each."""
    W = ctx(k)[0]
    x, y, w, h = rect
    n = len(steps)
    tip, gap, pad = .40 * s, .10 * s, .22 * s
    left = x - tip - pad
    cw = (W - tip + gap - left) / n
    big, nh = (92 if alt() == 0 else 60) * s, (1.30 if alt() == 0 else .90) * s
    ground = str(vc.ground_colour())                                                    # the pages of this look change ground
    plain = "141414" if dk._legible_ink(ground) == dk._legible_ink("D7FF3B") or vl._contrast("141414", ground) > 3 else "F3F0E8"
    strong = max(("D7FF3B", "FF4B1F", "1F3BFF"), key=lambda c: min(vl._contrast(c, ground), 2 * vl._contrast(c, plain)))
    fill = [strong if i == lead else plain for i in range(n)]
    inks = [str(dk._as_rgb(dk._legible_ink(c))) for c in fill]
    cols = [(x + i * cw, y + nh + pad, cw - tip - gap - pad - .12 * s, h - nh - 2 * pad) for i in range(n)]
    words = plan(k, slide, cols, steps, s, each=[dict(ink=c, mute=c, accent=c) for c in inks])
    hh = min(h, max(foot(words) + .42 * s - y, .80 * h))
    for i in range(n):
        a, b = left + i * cw, left + (i + 1) * cw - gap
        a = 0.0 if i == 0 else a
        art(na.poly(slide, [(a, y), (b, y), (b + tip, y + hh / 2), (b, y + hh), (a, y + hh)] + ([(a + tip, y + hh / 2)] if i else []), fill=fill[i]))
        tb = dk.text(slide, x + i * cw - .02 * s, y + .10 * s, cw - tip, nh, [k.runs(str(i + 1), big, dk._legible_ink(fill[i]), True, "display")], anchor=MID, space_after=0)
        dk.overlap_intent(tb, "the number stands on the arrow of its step")
    _run_all([dr for _r, dr in words])


@own("broadsheet")
def _broadsheet(k, slide, rect, steps, lead, s):
    """Newspaper columns under one heavy rule, a big numeral at the head of each; the column the title is about runs reversed."""
    x, y, w, h = rect
    n = len(steps)
    cw, pad = w / n, .20 * s
    nh = room(k, slide, rect, steps, s, 1.75 if n < 4 else 1.45, cw=cw - 1.6 * pad, under=.36)
    ink = k.P["ink"]
    each = [vc.on_surface(k, ink if i == lead else k.P["ground"]) for i in range(n)]
    if lead is not None:
        each[lead]["ink"] = each[lead]["mute"] = k.P["ground"]
    cols = [(x + i * cw + (pad if i or lead == 0 else 0), y + nh + .16 * s, cw - (1.6 if i or lead == 0 else .8) * pad, h - nh - .36 * s) for i in range(n)]
    words = plan(k, slide, cols, steps, s, each=each)
    hh = min(h, max(foot(words) + .26 * s - y, .82 * h))
    na.seg(slide, x, y, x + w, y, ink, w=3.0)
    if lead is not None:
        x0 = x + lead * cw
        art(na.poly(slide, [(x0, y), (x0 + cw, y), (x0 + cw, y + hh), (x0, y + hh)], fill=ink), "a reversed column, white on black, as a newspaper sets its main piece")
    for i in range(1, n):
        if lead not in (i, i - 1):
            na.seg(slide, x + i * cw, y + .18 * s, x + i * cw, y + hh, k.P["mute"], w=.6)
    na.seg(slide, x, y + hh, x + w, y + hh, ink, w=.8)
    for i in range(n):
        c = k.P["ground"] if i == lead else k.P["text_accents"][0] if lead is None else ink
        tb = dk.text(slide, cols[i][0], y + .12 * s, cw - pad, nh, [k.runs(str(i + 1), .80 * nh * 72, dk._as_rgb(c), True, "display")], anchor=MID, space_after=0)
        dk.overlap_intent(tb, "the numeral heads its own column")
    _run_all([dr for _r, dr in words])


@own("interface")
def _interface(k, slide, rect, steps, lead, s):
    """The app's own stepper, on the window the page already is: one track, filled as far as the step the title is about."""
    x, y, w, h = rect
    n = len(steps)
    d = .58 * s
    cw = w / n
    blue, panel, rim = k.P["primary_fill"], k.P["panel"], k.P["off_line"]
    soft = mix(blue, panel, .88)
    cx = [x + i * cw + (.20 * s if lead == 0 else .04 * s) for i in range(n)]
    each = [vc.on_surface(k, soft if i == lead else panel) for i in range(n)]

    def lay(top):
        return plan(k, slide, [(cx[i], top + d + .56 * s, cw - .36 * s, y + h - top - d - .76 * s) for i in range(n)], steps, s, each=each)
    top, words = y, lay(y)
    off = (y + h - foot(words) - .2 * s) * .36
    if off > .05:
        top, words = y + off, lay(y + off)
    ty = top + .24 * s + d / 2
    if lead is not None:
        art(dk.box(slide, cx[lead] - .20 * s, top, cw - .04 * s, foot(words) + .26 * s - top, fill=soft, round=True, r=.14 * s), "the soft block behind the current step")
    done = n - 1 if lead is None else lead
    for i in range(n - 1):
        art(dk.box(slide, cx[i] + d + .08 * s, ty - .035 * s, cw - d - .16 * s, .07 * s, fill=blue if i < done else k.P["line"], round=True, r=.035 * s))
    for i in range(n):
        on = i <= done
        if i == lead:
            art(na.disc(slide, cx[i] + d / 2, ty, d + .16 * s, mix(blue, panel, .66)))
        dk.disc(slide, cx[i], ty - d / 2, d, fill=blue if on else panel, line=None if on else dk._as_rgb(rim), line_w=1.5)
        number(k, slide, cx[i] + d / 2, ty, i, 17 * s, "FFFFFF" if on else k.P["mute"], role="body")
    _run_all([dr for _r, dr in words])


@own("herbarium")
def _herbarium(k, slide, rect, steps, lead, s):
    """One pressed branch across the sheet, a tag tied to it for every step, in the order it grew."""
    from vl_langs import herbarium as hb
    x, y, w, h = rect
    n = len(steps)
    cw, tw = w / n, w / n - .22 * s
    drop = [(.98 if i % 2 == 0 else 1.28) * s if alt() == 0 else .92 * s for i in range(n)]
    pad, nh = .18 * s, .62 * s
    panel, frame, stem = k.P["panel"], k.P["frame"], k.P["stem"]
    fill = [mix(k.P["accents"][1], panel, .80) if i == lead else panel for i in range(n)]

    def lay(y0):
        return plan(k, slide, [(x + i * cw + .11 * s + pad, y0 + drop[i] + nh, tw - 2 * pad, y + h - y0 - drop[i] - nh - pad) for i in range(n)], steps, s,
                    each=[vc.on_surface(k, fill[i]) for i in range(n)])
    y0, words = y, lay(y)
    off = (y + h - foot(words) - pad) * .42
    if off > .05:
        y0, words = y + off, lay(y + off)
    branch = lambda px: y0 + .48 * s + .13 * s * math.sin((px - x) / w * 5.2 + .4) - .16 * s * (px - x) / w        # noqa: E731
    ends = [(px, branch(px)) for px in (x + (w + .02 * s) * q / 50 for q in range(51))]
    thick = lambda q: (.050 - .036 * q / 50) * s                                                                # noqa: E731
    tips, kinds = [], ("leaf", "leaf_dark", "leaf", "leaf_dry")
    for q in range(2 * n + 1):                                                          # leaves in pairs, none where a string is tied
        px = x + w * (q + .5) / (2 * n + 1)
        if min(abs(px - (x + (i + .5) * cw)) for i in range(n)) < .20 * s:
            px += .26 * s
        if px > x + w - .1 * s:
            continue
        L = (.72 - .24 * px / (x + w)) * s
        tips += [(px, -.95, L, kinds[q % 4]), (px + .07 * s, .62, L * .66, kinds[(q + 1) % 4])]
    for px, a, L, c in tips:
        hb._leaf(k, slide, px, branch(px), a, L, "ovate", k.P[c])
    art(na.poly(slide, [(px, py - thick(q)) for q, (px, py) in enumerate(ends)] + [(px, py + thick(q)) for q, (px, py) in reversed(list(enumerate(ends)))], fill=stem))
    na_end = x + w
    hb._leaf(k, slide, na_end, branch(na_end), -.25, .42 * s, "ovate", k.P["leaf"])
    for i in range(n):
        tx, ty = x + i * cw + .11 * s, y0 + drop[i]
        cx, c = tx + tw / 2, .16 * s
        end = max(v[1] + v[3] for v in words[i][0].values()) + pad
        by = branch(cx)
        art(na.poly(slide, [(tx + c, ty), (tx + tw - c, ty), (tx + tw, ty + c), (tx + tw, end), (tx, end), (tx, ty + c)], fill=fill[i], line=k.P["accents"][1] if i == lead else frame,
                    line_w=1.4 if i == lead else .8), "the paper tag the words of this step are written on")
        art(na.polyline(slide, [(cx, ty + .13 * s), (cx - .05 * s, (ty + by) / 2), (cx, by)], stem, w=.9))
        art(na.polyline(slide, [(cx, ty + .13 * s), (cx + .06 * s, (ty + by) / 2), (cx + .02 * s, by)], stem, w=.9))
        art(na.poly(slide, circle(cx, by, .055 * s, 16), fill=stem))
        art(na.poly(slide, circle(cx, ty + .13 * s, .05 * s, 20), fill=k.P["ground"], line=frame, line_w=.8))
        number(k, slide, tx + pad + .10 * s, ty + .36 * s, i, 18 * s, str(dk._on_surface(k.P["text_accents"][0], fill[i])), role="mono")
    _run_all([dr for _r, dr in words])


@own("comic")
def _comic(k, slide, rect, steps, lead, s):
    """A strip of slanted panels, a number bursting out of each; the panel the title is about has the focus lines."""
    from vl_langs import comic as cm
    x, y, w, h = rect
    n = len(steps)
    g, sl = .12 * s, .17 * s
    cw = (w - g * (n - 1)) / n
    tints, dots = ("tint_a", "tint_b", "tint_c"), ("dot_a", "dot_b", "dot_c")
    art_h = (1.45 if alt() == 0 else 1.05) * s
    pad = .20 * s
    words = plan(k, slide, [(x + i * (cw + g) + sl + pad, y + pad, cw - 2 * sl - 2 * pad + .10 * s, h - art_h - pad) for i in range(n)], steps, s,
                 each=[vc.on_surface(k, k.P[tints[i % 3]]) for i in range(n)])
    hh = min(h, max(foot(words) + art_h - y, .84 * h))
    for i in range(n):
        a, b = x + i * (cw + g), x + i * (cw + g) + cw
        l, r = (sl if i else 0), (sl if i < n - 1 else 0)
        pts = [(a + l, y), (b + r, y), (b - r, y + hh), (a - l, y + hh)]
        cm._panel_fill(k, slide, pts, k.P[tints[i % 3]])
        bx, by, on = b - .74 * s, y + hh - .70 * s, i == lead
        end = max(v[1] + v[3] for v in words[i][0].values()) + .12 * s
        inner = cm._clip(pts, cm._rect(a - l + .07 * s, y + .05 * s, b - a + l + r - .14 * s, hh - .10 * s))
        if on:
            cm._focus(k, slide, (a + .05 * s, end, cw - .10 * s, y + hh - end - .03 * s), (bx, by), (.62 * s, .52 * s), k.P["speed"], n=40, seed=i + 3, w0=.035 * s)
        else:
            cm._dots(k, slide, inner, k.P[dots[i % 3]], (a, y + hh), hh - (end - y), axis=(0.0, -1.0), pitch=.19 * s, gamma=.8)
        cm._panel_line(k, slide, pts)
        rx = (.46 if on else .36) * s
        cm._burst(k, slide, bx, by, rx * 1.12, rx, n=11, spike=.17 * s, seed=i + 5, fill=k.P["burst_out"] if on else k.P["burst"])
        number(k, slide, bx, by, i, (34 if on else 27) * s, dk._legible_ink(k.P["burst_out"]) if on else k.P["burst_ink"])
    _run_all([dr for _r, dr in words])


@own("boardgame")
def _boardgame(k, slide, rect, steps, lead, s):
    """The board's own track: a square to each step, the words printed on it, the pawn hopping to the one the title is about."""
    from vl_langs import boardgame as bg
    W = ctx(k)[0]
    x, y, w, h = rect
    n = len(steps)
    air, bd, pad = (.98 if alt() == 0 else .75) * s, .44 * s, .18 * s
    cw = w / n
    paper = k.P["square"]
    here = n - 1 if lead is None else lead
    each = [vc.on_surface(k, paper)] * n

    def lay(y0):
        return plan(k, slide, [(x + i * cw + pad, y0 + air + bd + .34 * s, cw - 2 * pad, y + h - y0 - air - bd - .34 * s - pad) for i in range(n)], steps, s, align="c", each=each)
    y0, words = y, lay(y)
    hh = min(y + h - y0 - air, max(foot(words) + .30 * s - y0 - air, 2.1 * s))
    off = (y + h - y0 - air - hh) * .42
    if off > .05:
        y0, words = y + off, lay(y + off)
    top = y0 + air
    sq = .80 * s
    for side in (-1, 1):                                                                # the track runs on past the page, plain squares
        q = 0
        while True:
            a = x - (q + 1) * sq if side < 0 else x + w + q * sq
            if a > W or a + sq < 0:
                break
            a0, a1 = max(0.0, a), min(W, a + sq)
            art(na.poly(slide, bg._rect(a0, top, a1 - a0, hh), fill=paper, line=k.P["line"], line_w=1.0), "a plain square of the board; nothing to read")
            q += 1
    for i in range(n):
        bg._square(k, slide, x + i * cw, top, cw, hh, k.P["bands"][bg._PT_BANDS[i % 8]], "top", bd)
        cx = x + (i + .5) * cw
        art(dk.disc(slide, cx - .25 * s, top + bd - .25 * s, .50 * s, fill=k.P["panel"], line=dk._as_rgb(k.P["line"]), line_w=1.0), "the token with the square's number")
        number(k, slide, cx, top + bd, i, 16 * s, dk._legible_ink(k.P["panel"]))
        if i < here:
            stop = .30 * s if i + 1 == here else .06 * s
            bg._hop(k, slide, (cx + .06 * s, top - .04 * s), (cx + cw - stop, top - .05 * s), .22 * s)
    bg._pawn(k, slide, x + (here + .5) * cw, top + .05 * s, .84 * s if alt() == 0 else .62 * s)
    if here < n - 1 and lead is not None:
        z = .40 * s
        bg._dice_pair(k, slide, x + (n - .5) * cw, top - .34 * s, z)
    _run_all([dr for _r, dr in words])


@own("circuit")
def _circuit(k, slide, rect, steps, lead, s):
    """A timing diagram: a line to each step, high for as long as the step runs, one after another."""
    x, y, w, h = rect
    n = len(steps)
    sw = .43 * w
    sx, row = x + w - sw, min(h / n, 1.15 * s)
    y = y + (h - row * n) * .42
    screen, wire, hot = k.P["chip"], k.P["trace_hi"], k.P["pad"]
    words = listing(k, slide, [(x + .62 * s, y + i * row, w - sw - 1.05 * s, row - .06 * s) for i in range(n)], steps, s)
    art(na.poly(slide, [(sx, y), (x + w, y), (x + w, y + n * row), (sx, y + n * row)], fill=screen, line=k.P["silk"], line_w=1.0), "the screen the lines are read on")
    inn, slot = .22 * s, (sw - .44 * s) / n
    art(na.strokes(slide, [((sx + inn + q * slot, y + .10 * s), (sx + inn + q * slot, y + n * row - .10 * s)) for q in range(n + 1)], k.P["chip_edge"], w=.7, dash=True))
    for i in range(n):
        on = lead is None or i == lead
        c = hot if on else mix(hot, screen, .52)
        lo, hi = y + (i + 1) * row - .20 * s, y + i * row + .20 * s
        a, b, e = sx + inn + i * slot, sx + inn + (i + 1) * slot, .05 * s
        if i == lead:
            art(na.poly(slide, [(a, lo), (a + e, hi), (b - e, hi), (b, lo)], fill=hot, alpha=.30))
        art(na.polyline(slide, [(sx + .08 * s, lo), (a, lo), (a + e, hi), (b - e, hi), (b, lo), (x + w - .08 * s, lo)], c, w=2.6 if i == lead else 2.0))
        ym = y + (i + .5) * row - .02 * s
        r = words[i][0]
        art(na.polyline(slide, [(x + .24 * s, ym), (x + .50 * s, ym)], wire, w=1.6))
        for cx, d in ((x + .24 * s, .46 * s),):                                         # the pad with the step's number, a trace to its words
            art(na.disc(slide, cx, ym, d, hot if on else k.P["pad_dark"]))
            art(na.disc(slide, cx, ym, d * .74, k.P["hole"]))
            number(k, slide, cx, ym, i, 13.5 * s, "FFFFFF", role="body")
        end = min(sx - .30 * s, max(v[0] + ink_w(k, f, t, s, v) for (f, t), v in zip(vc.step_items(steps[i]), r.values())) + .20 * s)
        if sx - .18 * s - end > .2 * s:
            art(na.polyline(slide, [(end, ym), (sx - .30 * s, ym), (sx - .12 * s, lo), (sx, lo)] if lo - ym > .02 else [(end, ym), (sx, ym)], wire, w=1.2, alpha=.8))
    _run_all([dr for _r, dr in words])


@own("periodic")
def _periodic(k, slide, rect, steps, lead, s):
    """A period of the table: tile beside tile, and in each an atom with one electron more."""
    from vl_langs import periodic as pt
    x, y, w, h = rect
    n = len(steps)
    g, pad = max(.11, .08 * s), .20 * s
    cw = (w - g * (n - 1)) / n
    air = room(k, slide, rect, steps, s, 1.7, cw=cw - 2 * pad, under=.1 + .2)
    face = [pt._solid(k, i) if i == lead else pt._tint(k, i) for i in range(n)]
    words = plan(k, slide, [(x + i * (cw + g) + pad, y + air + .1 * s, cw - 2 * pad, h - air - .1 * s - pad) for i in range(n)], steps, s,
                 each=[dict.fromkeys(("ink", "mute", "accent"), str(dk._as_rgb(dk._legible_ink(c)))) if i == lead else vc.on_surface(k, c) for i, c in enumerate(face)])
    hh = min(h, max(foot(words) + .30 * s - y, .74 * h))
    for i in range(n):
        a = x + i * (cw + g)
        pt._tile_box(k, slide, (a, y, cw, hh), i, solid=i == lead)
        ink = str(dk._as_rgb(dk._legible_ink(face[i])) if i == lead else dk._on_surface(k.P["ink"], face[i]))
        dot = ink if i == lead else pt._shade(k, pt._fam(k, i), face[i], 3.2)
        number(k, slide, a + pad + .10 * s, y + .32 * s, i, 19 * s, ink, role="display")
        r2 = min(.42 * air, (cw - pad - .42 * s) / 2)                                   # inside the tile, clear of its number
        cx, cy, r1 = a + cw - max(.84 * s if cw > 2.0 * s else 0, r2 + .10 * s), y + .10 * s + air / 2, .6 * r2
        for q, r in enumerate((r1, r2)):
            if q == 0 or i >= 2:                                                        # two electrons fill the first shell
                ring = circle(cx, cy, r, 56)
                art(na.polyline(slide, ring + ring[:1], dot, w=1.0, alpha=.75))
        art(na.disc(slide, cx, cy, .20 * s, dot))
        inner, outer = min(2, i + 1), max(0, i - 1)
        for cnt, r, ph in ((inner, r1, -.6), (outer, r2, .5)):
            for q in range(cnt):
                t = ph + 2 * math.pi * q / cnt
                art(na.disc(slide, cx + r * math.cos(t), cy + r * math.sin(t), .12 * s, dot))
    _run_all([dr for _r, dr in words])
