"""A worked example of an option DRAWN for its topic (option_pages.py, "draw"). Copy the METHOD, never the look.

The topic: one night at a storm-surge barrier. The one thing a stranger would recognise: two curved doors on long arms
that turn shut across a river. It is drawn ONCE, from its real dimensions in metres (looked up: arms 237 m, doors 210 m
long and 15 m thick, channel 360 m), as a scene.World that takes the door's position as an argument. Then every page is
the same place through another camera, and each page's own work is done by the drawing:

  cover    the doors shut against the sea, filling the page       one camera, state = 1
  points   the same place by day, each point set ON its part      a wider camera, state = 0, a leader to each part
  steps    the doors a little further shut each time              the same camera in a row of windows, state = 0 .. 1
  chart    the measured levels, drawn as the water they are       real numbers, no drawing of them needed

What makes it work for any topic: real proportions, one drawing with a state, words where the drawing leaves room, no
boxes round text, three or four soft hues each meaning one thing (sea, river, land, the moving part), and ONE LIGHT: it comes
from the sea side, so water, doors and hulls run from bright to dark the same way (na.lit, na.haze) and the doors throw a shadow.
"""
import math
import random

import deckkit as dk
import line_words
import native_art as na
import scene as sc

PAPER, INK, MUTE, SIGNAL = "F6F5F0", "1F2E35", "55666D", "D9602B"
DAY = dict(land="DDE6CF", field="B9CBA0", bank="EAE6DB", sea="A9CBD8", river="CBE0E6", door="FFFFFF", arm="5D7078", line="3A4D55", glint="F2FAFB", deep="8FB9C9")
NIGHT = dict(land="16272C", field="2C4A4C", bank="24393F", sea="205366", river="173A47", door="FBF7EA", arm="C9D3D2", line="0E1C21", glint="4F8A9C", deep="0F3140")
ARM, THICK, LONG, JOINT, HALF = 237.0, 15.0, 210.0, 187.0, 180.0              # metres; HALF: half the channel's width


def setup(prs):
    dk.set_palette(deep=INK, slate=INK, mute=MUTE, blue="2E7C93", teal="2E7C93", magenta=SIGNAL, tint="E3ECEE",
                   accents=["2E7C93", SIGNAL, "8FA878"], font="Arial", display="Arial")
    dk.set_ground(PAPER)


def barrier(shut, c, ships=(), calm=()):
    """The place from above, in metres: x runs from the sea (left) to the city, y across the river. `shut` 0..1. No wave runs
    through `calm`, [(from x, to x), ...]: small words stand there."""
    w = sc.World()
    w.rect("land", -3000, -1500, 6000, 3000, fill=c["land"], bleed=True)
    for i in range(64):                                                         # fields behind the dykes, each a tone apart
        x, y = -1250 + (i // 4) * 128 + 9 * (i % 3), (212 + 92 * (i % 4 // 2)) * (1 if i % 2 else -1) - 40
        w.poly("field%d" % i, [(x, y), (x + 118, y - 8), (x + 122, y + 76), (x + 4, y + 82)], bleed=True, decor=True,
               fill=str(dk._blend(c["land"], c["field"], .12 + .16 * (i * 7 % 5))))
    w.rect("river", -3000, -HALF, 6000, 2 * HALF, fill=na.lit(c["river"], .25, .16), angle=90, bleed=True)
    start = math.radians(-54 + 55.2 * shut)                                     # asleep in its dock .. across the channel

    def at(side, angle, r):
        return -r * math.cos(angle), side * (JOINT - r * math.sin(angle))
    arc = [start + LONG / ARM * i / 24 for i in range(25)]
    if shut >= 1:                                                               # the sea stands against the doors
        edge = [at(1, a, ARM + THICK) for a in arc]
        w.poly("sea", [(-3000, HALF)] + edge + [(x, -y) for x, y in reversed(edge)] + [(-3000, -HALF)], bleed=True, angle=0,
               fill=[(0, c["deep"], 1), (.72, c["deep"], 1), (.93, c["sea"], 1), (1, c["glint"], 1)])       # it piles up, bright, against the doors
    r = random.Random(4)                                                        # the same waves in every shot
    for i in range(54):                                                         # long low waves, over sea and river: one to a cell, anywhere in it
        x, y, far = -1150 + (i % 9 + r.random()) * 211, 12 - HALF + (i // 9 + r.random()) * 55, r.uniform(60, 145)
        if any(a < x + far and x < b for a, b in calm):
            continue
        w.poly("wave%d" % i, na.curve((x, y), (x + far * .3, y - 7), (x + far * .7, y - 7), (x + far, y), (x + far * .7, y + 2), (x + far * .3, y + 2), (x, y)),
               fill=na.haze(c["glint"], .5), angle=90, bleed=True, decor=True)
    for x, y in ships:
        w.poly("ship%d" % len(w.items), [(x, y - 20), (x + 240, y - 20), (x + 290, y), (x + 240, y + 20), (x, y + 20)], fill=na.lit("4B5E66"),
               angle=90, bleed=True)
        for i in range(11):
            w.rect("box%d" % len(w.items), x + 10 + i * 20, y - 15, 17, 30, fill=na.lit(("E7B9A0", "B7CBB0", "EBD9A8")[i % 3], .3, .2), decor=True)
    for side, name in ((1, "south"), (-1, "north")):
        dock = [at(side, math.radians(a), ARM + 34) for a in range(-60, 3, 3)] + [at(side, math.radians(a), ARM - 20) for a in range(2, -61, -3)]
        w.poly("dock_" + name, dock, fill=na.lit(c["bank"], .3, .12), angle=90, line=c["line"], line_w=.5, bleed=True)
        for j, share in enumerate((.1, .9)):                                    # each door hangs on two braced arms
            foot, a = at(side, start, 14), start + LONG / ARM * share
            left, right = at(side, a - .035, ARM), at(side, a + .035, ARM)
            brace = [tuple(foot[q] + ((left, right)[i % 2][q] - foot[q]) * i / 12 for q in (0, 1)) for i in range(2, 13)]
            for k, pts in enumerate(([foot, left], [foot, right], brace)):
                w.line("arm_%s_%d_%d" % (name, j, k), pts, c["arm"], 1.4 if k < 2 else .75)
        w.poly("shade_" + name, [at(side, a, ARM - 1) for a in arc] + [at(side, a, ARM - 22) for a in reversed(arc)],
               fill=na.haze("0B1A20", .45), angle=0, bleed=True, decor=True)     # the shadow the door throws on the river
        w.poly("door_" + name, [at(side, a, ARM + THICK) for a in arc] + [at(side, a, ARM) for a in reversed(arc)], fill=na.lit(c["door"], .4, .22), angle=0,
               line=c["line"], line_w=1.0, bleed=True)
        w.disc("joint_" + name, -10, side * JOINT - 10, 20, fill=na.lit(SIGNAL))
    return w


def say(s, x, y, w, words, size, color=INK, bold=False):
    """Words at a measured height; a heading breaks between its words. Returns the y under them."""
    lines = line_words.fit(words, w - .1, size, dk.FONT, dk.EAFONT, bold)
    h = sum(dk.measure_text([(ln, bold)], w, size) for ln in lines) + .05
    dk.text(s, x, y, w, h, [[(ln, size, color, bold, False)] for ln in lines], space_after=0)
    return y + h


def cover(s, w):
    barrier(1, NIGHT).shoot(s, cx=-230, view_w=960, cy=0)
    y = say(s, .75, 2.4, 6.0, w["title"], 50, "FFFFFF", True)
    say(s, .78, y + .2, 5.2, w["subtitle"], 19, "D5E4E6")


def points(s, w):
    T = barrier(0, DAY, ships=[(-560, -70)], calm=[(-900, -650), (10, 300)]).shoot(s, cx=-300, view_w=1330, cy=0)
    say(s, .7, .5, 7.4, w["title"], 27, INK, True)
    parts = [(-560, -70), (-215, 262), (-5, -JOINT), (0, 0)]                    # the part each point is about: ship, door, joint
    places = [(.75, 2.75, 3.1), (3.4, 6.0, 4.0), (9.9, 2.9, 2.9), (9.9, 4.6, 2.9)]
    for (head, line), part, (x, y, wide) in zip(w["items"], parts, places):
        sc.callout(s, T, part, x, y, head, line, w=wide, size=22)                # the words, and a line from them to the part


def steps(s, w):
    say(s, .7, .55, 11.8, w["title"], 30, INK, True)
    n = len(w["items"])
    wide = (13.333 - 1.4 - .17 * (n - 1)) / n
    shut = [max(0, i - 1) / (n - 2) for i in range(n)]                          # the first two moves happen before the doors stir
    camera = sc.fit([barrier(v, DAY) for v in shut], (wide, 3.9), only=("door", "joint"))      # one camera that holds every state
    for i, (head, line) in enumerate(w["items"]):
        x = .7 + i * (wide + .17)
        barrier(shut[i], DAY, ships=[(-330, -60)] if i == 0 else ()).shoot(s, window=(x, 1.5, wide, 3.9), **camera)
        say(s, x, say(s, x, 5.62, wide, head, 22, SIGNAL if i == n - 1 else INK, True) + .05, wide - .1, line, 16)


def chart(s, w):
    """The first series as water, the others as lines over it; the highest moment is named on the curve."""
    say(s, .7, .5, 11.8, w["title"], 30, INK, True)
    name, first = w["series"][0]
    n, top, base, high = len(first), 1.9, 6.3, max(max(v) for _n, v in w["series"])
    X = lambda i: .7 + 11.9 * i / (n - 1)                                       # noqa: E731
    Y = lambda v: base - (base - top) * v / high                                # noqa: E731
    na.poly(s, [(X(0), base)] + [(X(i), Y(v)) for i, v in enumerate(first)] + [(X(n - 1), base)],
            fill=na.lit("A9CBD8", .1, .25))
    for _name, vals in w["series"][1:]:
        na.polyline(s, [(X(i), Y(v)) for i, v in enumerate(vals)], INK, w=1.75)
    k = first.index(max(first))
    na.disc(s, X(k), Y(first[k]), .14, SIGNAL)
    side = -3.3 if k > n / 2 else .2
    dk.text(s, X(k) + side, Y(first[k]) - .4, 3.1, .4, [[("{} {:g}".format(name, first[k]), 18, INK, True, False)]], space_after=0,
            align=dk.PP_ALIGN.RIGHT if side < 0 else dk.PP_ALIGN.LEFT)
    for i in range(0, n, max(1, round(n / 8))):
        dk.text(s, X(i) - .6, base + .06, 1.2, .3, [[(str(w["categories"][i]), 12, MUTE, False, False)]], space_after=0, align=dk.PP_ALIGN.CENTER)
    if w.get("takeaway"):
        say(s, .7, 1.12, 11.8, w["takeaway"], 18, MUTE)
    say(s, .7, 6.95, 11.8, w["source"], 12, MUTE)
