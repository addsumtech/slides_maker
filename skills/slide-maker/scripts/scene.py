#!/usr/bin/env python3
"""scene — draw a deck's WORLD once, then show it through a camera, one camera per slide.

A deck about a city, a shelf, a machine, a river or a timeline usually has a real space or object at
its centre. Drawing a new infographic per page throws that away; drawing the world once and moving a
camera through it keeps it: a wide shot sets the whole, a closer shot makes one number legible, a
close-up lets detail appear, and pulling back closes the argument. Consecutive cameras on the same
world become one continuous push, pull or pan in PowerPoint (Morph), with a fade everywhere else.

    import deckkit as dk, scene as sc
    w = sc.World()
    w.rect("street", 0, 20, 60, 0.3, fill="CFC8BA", bleed=True)       # continuous: may run off
    w.rect("tower_1", 28, 11, 1.6, 9, fill="C8322B")
    w.rect("win_1", 28.2, 11.4, 0.3, 0.3, fill="E9A79F", lod=0.08)   # appears only up close
    w.text("label_1", 27, 21, 4, 1, [[("街谷困住热量", 9, dk.DEEP, True, False, None, "Songti SC")]], lod=2.5)
    w.line("curve", [(0, 9), (30, 6), (60, 9)], "1E2329", 1.6)
    w.poly("roof", [(27.6, 11), (28.8, 10), (30, 11)], fill="8E2A20")  # any outline: a hull, a leaf, a gate, a wing

    s = dk.add_slide(prs)
    T = w.shoot(s, cx=30, view_w=26, ground=(20, 5.2))   # world y=20 lands 5.2 in from the top
    sc.callout(s, T, (29, 15), 9.3, 5.4, "城市几何", "街谷困住热量、挡风")
    w.shoot(s, window=(6, 1, 6, 5), **sc.fit(w, (6, 5), only="tower"))   # the camera that makes the towers fill that window
    sc.morph_in(s)                                         # Morph from the previous camera

World units are inches at zoom 1. `view_w` is how many world inches the slide's width shows; smaller
is closer. Shape sizes, line weights and text all scale with the camera; `lod=` (inches on the slide)
drops an item that would be too small to read at this zoom — so detail appears as the camera moves in.
A unit the frame would CUT is left out of that camera, with the details drawn on it: a sliced house or
box reads as overflow, not as a world continuing (the user, 2026-11-27, on a shelf of facings cut at
both edges). Anything larger than half the frame stays — a tower the camera stands under is cut by
the top edge the way a photograph cuts it. Only what is
continuous runs past the trim — ground, road, river, sky band, a curve — marked `bleed=True` (lines
always may). `decor=True` marks a detail that belongs to an object — the windows of a tower, the leaves of
a tree — so the 3:1 non-text contrast floor judges the object, not each of its parts.

Nothing hangs off the page: whatever the frame cuts and does not leave out is CLIPPED to the canvas (the
render is identical, and the file opens as one page in PowerPoint, not a 50-inch drawing around it). What a camera
left out it says: a warning names the parts, and `T.left_out` lists them. A wheel gone from a bicycle that is still there
wants `bleed=True` on the wheel, or a camera a little further away (fit). Every shape is named `!!<key>+bleed:camera crop…` — the `!!` key pairs it with the same key on the
neighbouring slide (Morph needs the WHOLE name identical, so the bleed declaration rides on every
camera, cut or not), and `+bleed` is how deckkit's lint reads a deliberate crop. Text the camera cuts is dropped instead — a half word is
never a design. LibreOffice renders each slide's end state only; the motion shows in PowerPoint.
"""
from __future__ import annotations

import math
import warnings

import deckkit as dk
from deckkit import RGBColor
from pptx.util import Inches, Pt

_CROP = "+bleed:camera crop, the world continues past the frame"
_DECOR = "+bleed+decor:camera crop, a detail of a drawn object (the object carries the meaning)"


LEFT_OUT = []      # (slide id, [keys]) for every camera that left parts out, which option_pages prints


def _rgb(c):
    return c if c is None or isinstance(c, RGBColor) else RGBColor.from_string(str(c).lstrip("#"))


class World:
    """Items in world inches (or any unit of the thing's own): rect, disc, poly, line, text, picture; then shoot().
    Keys must be unique: they are the Morph identity across slides. `fill` is "RRGGBB" or light: native_art's lit(), metal(),
    haze() or stops, along `angle` (0 left to right, 90 top to bottom)."""

    def __init__(self):
        self.items = []
        self._keys = set()

    def _add(self, kind, key, box, attrs, lod):
        key = str(key)
        if not key or any(ch in key for ch in ":|+"):
            raise ValueError("scene key %r: use letters, digits, _ - . (':' '|' '+' are tag syntax)" % key)
        if key in self._keys:
            raise ValueError("scene key %r is used twice — keys are the Morph identity" % key)
        self._keys.add(key)
        self.items.append((kind, key, box, attrs, float(lod or 0)))

    def rect(self, key, x, y, w, h, fill=None, line=None, line_w=1.0, lod=0.0, bleed=False, decor=False, angle=90.0):
        self._add("rect", key, (x, y, w, h), dict(fill=fill, line=line, lw=line_w, bleed=bleed, decor=decor, angle=angle), lod)

    def disc(self, key, x, y, d, fill=None, line=None, line_w=1.0, lod=0.0, bleed=False, decor=False, angle=90.0):
        self._add("disc", key, (x, y, d, d), dict(fill=fill, line=line, lw=line_w, bleed=bleed, decor=decor, angle=angle), lod)

    def poly(self, key, pts, fill=None, line=None, line_w=1.0, lod=0.0, bleed=False, decor=False, angle=90.0):
        """Any outline, as its corner points (a curve: enough of them). The frame cuts it like everything else."""
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        if len(pts) < 3:
            raise ValueError("scene poly %r needs three points" % key)
        self._add("poly", key, (min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)),
                  dict(pts=list(pts), fill=fill, line=line, lw=line_w, bleed=bleed, decor=decor, angle=angle), lod)

    def text(self, key, x, y, w, h, runs, lod=0.0, align=None):
        """`runs` as for dk.text(); each run's SIZE is in world points and scales with the camera."""
        self._add("text", key, (x, y, w, h), dict(runs=runs, align=align), lod)

    def picture(self, key, path, x, y, w, h, lod=0.0, bleed=False):
        self._add("pic", key, (x, y, w, h), dict(path=path, bleed=bleed), lod)

    def line(self, key, pts, color, width_pt=1.5, dash=False):
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        if len(pts) < 2:
            raise ValueError("scene line %r needs two points" % key)
        self._add("line", key, (min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)),
                  dict(pts=list(pts), color=color, width=width_pt, dash=dash, bleed=True), 0.0)

    def shoot(self, slide, cx, view_w, cy=None, ground=None, canvas=None, window=None):
        """Draw the world through a camera centred on world x `cx`, `view_w` world inches wide.
        Place it vertically with `cy` (world y at the slide's centre) or `ground=(world_y, slide_in)`
        (that world y lands `slide_in` inches from the top). `window=(x, y, w, h)` shows it in that part of
        the slide only, cut at the window's edges (a visual language's `k.paper`, under the title); cx,
        view_w and cy are then the window's. Returns T(x, y) -> slide inches."""
        L, U, W, H = window or (0, 0) + tuple(canvas or _canvas(slide))
        R, B = L + W, U + H
        if view_w <= 0:
            raise ValueError("view_w must be positive")
        s = W / view_w
        if ground is not None:
            oy = ground[0] - (ground[1] - U) / s
        elif cy is not None:
            oy = cy - (H / s) / 2
        else:
            raise ValueError("shoot(): give cy= or ground=(world_y, slide_in)")
        ox = cx - view_w / 2

        def T(x, y):
            return L + (x - ox) * s, U + (y - oy) * s

        from collections import Counter
        sizes = Counter((round(w, 2), round(h, 2)) for kind, _k, (x, y, w, h), _a, _l in self.items if kind != "line")

        def sliced(x, y, w, h, a):
            """A UNIT the frame cuts — a house in a row of like houses, a box, a word — reads as overflow
            (deckkit's CUT_UNIT says the same). A one-off structure larger than half the frame is one the
            camera stands inside (a tower at street level), and the frame crops it like a photograph."""
            X, Y = T(x, y)
            ww, hh = w * s, h * s
            cut = X < L or Y < U or X + ww > R or Y + hh > B
            if not cut or a.get("bleed"):
                return False
            unit = a.get("kind") == "text" or sizes[(round(w, 2), round(h, 2))] >= 3
            return unit or max(ww / W, hh / H) < 0.5

        gone = [(key, (x, y, w, h)) for kind, key, (x, y, w, h), a, lod in self.items
                if kind != "line" and sliced(x, y, w, h, dict(a, kind=kind))]
        dropped = [box for _key, box in gone]
        T.left_out = [key for key, (x, y, w, h) in gone
                      if T(x + w, 0)[0] > L and T(0, y + h)[1] > U and T(x, 0)[0] < R and T(0, y)[1] < B]
        if T.left_out:
            LEFT_OUT.append((slide.slide_id, T.left_out))
            warnings.warn("scene: the frame cuts these parts, so this camera leaves them out whole: {}{} (bleed=True keeps a part and cuts it; "
                          "or move the camera)".format(", ".join(T.left_out[:8]), " ..." if len(T.left_out) > 8 else ""), stacklevel=2)
        for kind, key, (x, y, w, h), a, lod in self.items:
            X, Y = T(x, y)
            ww, hh = w * s, h * s
            if X + ww <= L or Y + hh <= U or X >= R or Y >= B:
                continue                                    # outside the frame
            if lod and max(ww, hh) < lod:
                continue                                    # too small to read at this zoom
            if kind != "line" and sliced(x, y, w, h, dict(a, kind=kind)):
                continue
            mx, my = x + w / 2, y + h / 2                   # a window of a dropped house goes with it
            if any(dx <= mx <= dx + dw and dy <= my <= dy + dh and (dw, dh) != (w, h) and dw * dh > w * h
                   for dx, dy, dw, dh in dropped):
                continue
            if kind == "text":
                runs = [[_scale_run(r, s) for r in para] for para in a["runs"]]
                kw = {"space_after": 0}
                if a["align"] is not None:
                    kw["align"] = a["align"]
                shp = dk.text(slide, X, Y, ww, hh, runs, **kw)
            elif kind == "rect":                            # clipped to the page: nothing hangs off it
                cx0, cy0, cx1, cy1 = max(X, L), max(Y, U), min(X + ww, R), min(Y + hh, B)
                shp = dk.box(slide, cx0, cy0, max(cx1 - cx0, 0.01), max(cy1 - cy0, 0.01), fill=_flat_fill(a["fill"]),
                             line=a["line"], line_w=a["lw"] * min(max(s, 1.0), 3.0))
                _light(shp, a)
            elif kind == "disc":
                lw = a["lw"] * min(max(s, 1.0), 3.0)
                if X < L or Y < U or X + ww > R or Y + hh > B:      # the part of the circle that shows
                    ring = [(X + ww / 2 * (1 + math.cos(math.pi * i / 48)), Y + hh / 2 * (1 + math.sin(math.pi * i / 48))) for i in range(97)]
                    pts = _clip_polygon(ring[:-1], L, U, R, B)
                    if len(pts) < 3:
                        continue
                    import native_art as na
                    shp = na.poly(slide, pts, fill=a["fill"], angle=a["angle"]) if a["fill"] is not None else None
                    if a["line"] is not None:                       # its rim only where it is round: never along the cut
                        if shp is not None:
                            shp.name = "!!" + key + "_fill" + (_DECOR if a.get("decor") else _CROP)
                        runs = [[(px + L, py + U) for px, py in run] for run in dk._clip_polyline([(px - L, py - U) for px, py in ring], W, H) or []]
                        shp = _polyline(slide, runs, a["line"], lw, False) if runs else shp
                    if shp is None:
                        continue
                else:
                    shp = dk.disc(slide, X, Y, ww, fill=_flat_fill(a["fill"]), line=a["line"], line_w=lw)
                    _light(shp, a)
            elif kind == "poly":
                pts = _clip_polygon([T(*q) for q in a["pts"]], L, U, R, B)
                if len(pts) < 3:
                    continue
                import native_art as na
                shp = na.poly(slide, pts, fill=a["fill"], line=a["line"], line_w=a["lw"] * min(max(s, 1.0), 3.0),
                              angle=a["angle"])
            elif kind == "pic":
                cx0, cy0, cx1, cy1 = max(X, L), max(Y, U), min(X + ww, R), min(Y + hh, B)
                shp = slide.shapes.add_picture(dk._upright(a["path"]), Inches(cx0), Inches(cy0), Inches(cx1 - cx0),
                                               Inches(cy1 - cy0))
                shp.crop_left, shp.crop_top = (cx0 - X) / ww, (cy0 - Y) / hh
                shp.crop_right, shp.crop_bottom = (X + ww - cx1) / ww, (Y + hh - cy1) / hh
            else:
                runs = dk._clip_polyline([(px - L, py - U) for px, py in (T(*q) for q in a["pts"])], W, H)
                runs = [[(px + L, py + U) for px, py in run] for run in runs or []]
                if not runs:
                    continue
                shp = _polyline(slide, runs, a["color"], a["width"] * min(max(s, 0.6), 2.0), a["dash"])
            shp.name = "!!" + key + (_DECOR if a.get("decor") else _CROP)   # the same on every camera
        return T


def _flat_fill(fill):
    return fill[0][1] if isinstance(fill, list) else fill


def _light(shape, a):
    """A lit fill goes on once the shape stands. Clipped at the frame, a rectangle keeps the light of the part that shows."""
    if isinstance(a["fill"], list):
        dk._grad_fill(shape, a["fill"], a["angle"])


def _clip_polygon(q, x0, y0, x1, y1):
    """The part of polygon `q` inside the frame (each edge in turn)."""
    for axis, lim, sign in ((0, x0, 1), (0, x1, -1), (1, y0, 1), (1, y1, -1)):
        out = []
        for a, b in zip(q, q[1:] + q[:1]):
            ia, ib = sign * (a[axis] - lim) >= 0, sign * (b[axis] - lim) >= 0
            if ia != ib:
                t = (lim - a[axis]) / (b[axis] - a[axis])
                m = [a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])]
                m[axis] = lim
                out.append(tuple(m))
            if ib:
                out.append(b)
        q = out
        if len(q) < 3:
            return []
    return q


def _canvas(slide):
    prs = slide.part.package.presentation_part.presentation
    return prs.slide_width / 914400.0, prs.slide_height / 914400.0


def _scale_run(r, s):
    r = list(r)
    r[1] = max(6.0, float(r[1]) * s)
    return tuple(r)


def _polyline(slide, runs, color, width_pt, dash):
    E = lambda v: int(Inches(v))                                   # noqa: E731
    fb = slide.shapes.build_freeform(E(runs[0][0][0]), E(runs[0][0][1]), scale=1.0)
    for k, run in enumerate(runs):
        if k:
            fb.move_to(E(run[0][0]), E(run[0][1]))
        fb.add_line_segments([(E(x), E(y)) for x, y in run[1:]], close=False)
    shp = dk._flat(fb.convert_to_shape(0, 0))
    shp.fill.background()
    shp.line.color.rgb = _rgb(color)
    shp.line.width = Pt(width_pt)
    if dash:
        from pptx.enum.dml import MSO_LINE
        shp.line.dash_style = MSO_LINE.DASH
    return shp


def fit(worlds, frame, only=None, margin=0.05):
    """The camera that shows the drawing as LARGE as `frame` (width, height in inches) allows:

        w.shoot(s, window=(x, y, 6, 5), **sc.fit(w, (6, 5)))

    A list of worlds — one thing in its successive states — gets ONE camera that holds all of them, so nothing drifts out
    of its window and the states compare. `only` names the parts that must be in view (a key, or how keys start: "door");
    without it, everything that is not marked bleed=True. `margin` is the clear share on every side."""
    worlds = [worlds] if isinstance(worlds, World) else list(worlds)
    names = (only,) if isinstance(only, str) else tuple(only or ())
    boxes = [box for w in worlds for kind, key, box, a, _lod in w.items
             if (key.startswith(names) if names else kind == "line" or not a.get("bleed"))]
    if not boxes:
        raise ValueError("fit(): nothing to frame — " + ("no key starts with %s" % ", ".join(names) if names else
                                                         "every item is bleed=True; name the parts with only="))
    x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
    x1, y1 = max(b[0] + b[2] for b in boxes), max(b[1] + b[3] for b in boxes)
    room = 1 - 2 * margin
    return dict(cx=(x0 + x1) / 2, cy=(y0 + y1) / 2,
                view_w=max((x1 - x0) / room, (y1 - y0) / room * frame[0] / frame[1], 1e-6))


def callout(slide, T, point, tx, ty, head, body=None, color=None, w=2.6, font=None, ea=None, size=15):
    """A label at (tx, ty) on the slide with a hairline to `point` in the WORLD (mapped through T, the camera shoot()
    returned) — the museum-plate annotation: the text sits in clear space, the line reaches into the drawing. The line
    starts at the side of the words that faces the point, so it never hangs in the air or runs through them. `size` is the
    heading's (22 on a page that is presented); the line under it is set a step smaller. Returns the text box."""
    import line_words
    ink = _rgb(color) if color is not None else dk.DEEP
    px, py = T(*point)
    w = min(w, _canvas(slide)[0] - tx)                # the label box stays on the page too
    small = 12.5 if size == 15 else max(12.5, round(size * .72))
    face, east = font or dk.FONT, ea or dk.EAFONT
    heads = line_words.fit(head, w - .1, size, face, east, True)
    bodies = line_words.fit(body, w - .1, small, face, east) if body else []
    hh = sum(dk.measure_text([(ln, True)], w, size, font=face) for ln in heads)
    h = hh + sum(dk.measure_text([(ln, False)], w, small, font=face) for ln in bodies) + .06
    tb = dk.text(slide, tx, ty, w, h, [[(ln, size, ink, True, False, font, ea)] for ln in heads]
                 + [[(ln, small, dk.MUTE, False, False, font, ea)] for ln in bodies], space_after=0)
    import display_type as dt
    wide = max(dt.line_width(ln, size, face, east, True) for ln in heads)
    full = max([wide] + [dt.line_width(ln, small, face, east, False) for ln in bodies])
    mid = ty + hh / 2
    if px > tx + full:
        start = (tx + (full if py > ty + hh else wide) + .12, mid)
    elif px < tx:
        start = (tx - .1, mid)
    else:
        start = (min(max(px, tx + .02), tx + full), ty - .04 if py < ty + h / 2 else ty + h + .02)
    ln = slide.shapes.add_connector(1, Inches(start[0]), Inches(start[1]), Inches(px), Inches(py))
    dk._flat(ln)
    ln.line.color.rgb = ink
    ln.line.width = Pt(0.75 if size == 15 else 1.25)
    from pptx.oxml.ns import qn
    end = ln.line._get_or_add_ln().makeelement(qn("a:tailEnd"), {"type": "oval", "w": "med", "len": "med"})
    ln.line._get_or_add_ln().append(end)          # the leader ends in a dot ON the point it names
    return tb


def morph_in(slide, duration=1.8):
    """Morph from the previous slide's camera (fade where Morph is unsupported)."""
    import anim
    anim.morph(slide, duration)
