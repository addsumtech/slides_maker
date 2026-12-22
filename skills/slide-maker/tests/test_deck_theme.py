#!/usr/bin/env python3
"""A blank_deck() deck saves with its OWN theme and master, not python-pptx's stock Office ones.

Measured 2026-12-01: a from-scratch deck shipped on the stock theme (Calibri, Office-blue accent1) with a 4:3 master
whose body placeholder ended 6.7 in down a 5.625 in page. In PowerPoint, New Slide came out Calibri on Office blue
running off the page, and Design > Variants recoloured nothing. `deckkit._deck_theme` (run by the save of every
blank_deck deck) writes the built slides' look into the theme and master, and leaves the slides themselves alone."""
from __future__ import annotations
import _hermetic  # noqa: F401,E402 — never read the user's own taste.md / taste ledger
import re, sys, tempfile, zipfile, warnings
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
warnings.simplefilter("ignore")
fails: list[str] = []


def check(cond, msg):
    if not cond:
        fails.append(msg)


import deckkit as dk
from pptx import Presentation
from pptx.dml.color import RGBColor as C

td = Path(tempfile.mkdtemp())
INK, ACC = C(0x1C, 0x1A, 0x17), C(0xB5, 0x2E, 0x4A)


def build(ground, w=13.333, h=7.5, paint=(True, True, True)):
    prs = dk.blank_deck(w, h)
    for i, p in enumerate(paint):
        s = dk.add_slide(prs)
        if p:
            dk.slide_background(s, ground)
        ink = INK if sum(ground) > 380 else C(0xEE, 0xEE, 0xEE)
        dk.text(s, 0.6, 0.4, 8, 0.9, [[("Title of page %d" % (i + 1), 32, ink, True, False)]])
        dk.text(s, 0.6, 1.6, 8, 1.5, [[("A body line that carries most of the characters on this page, %d." % i,
                                         16, ink, False, False)]])
        dk.box(s, 0.6, 3.4, 3.0, 1.0, fill=ACC)
    return prs


def parts(path):
    z = zipfile.ZipFile(str(path))
    slides = {n: z.read(n) for n in z.namelist() if re.match(r"ppt/slides/slide\d+\.xml$", n)}
    return z.read("ppt/theme/theme1.xml").decode(), z.read("ppt/slideMasters/slideMaster1.xml").decode(), slides


def slot(theme, name):
    m = re.search(r"<a:%s><a:srgbClr val=\"(\w+)\"" % name, theme)
    return m.group(1) if m else None


# 1. a light deck: ground/ink/accent/faces land in the theme; the slides are byte-identical to an unhooked save
paper = C(0xFA, 0xF6, 0xEE)
p1 = td / "light.pptx"; build(paper).save(str(p1))
raw0 = build(paper); p0 = td / "light-raw.pptx"
dk._deck_titles(raw0); dk._deck_glue(raw0)               # save's own passes over the slides (test_editable_detail.py)
type(raw0).save(raw0, str(p0))                           # the class's save: no theme pass
t, m, sl = parts(p1)
check(slot(t, "lt1") == "FAF6EE" and slot(t, "dk1") == "1C1A17", "light deck: lt1/dk1 = ground/ink, got %s/%s"
      % (slot(t, "lt1"), slot(t, "dk1")))
check(slot(t, "accent1") == "B52E4A", "light deck: accent1 = the deck's accent, got %s" % slot(t, "accent1"))
check('name="slide-maker deck"' in t, "the theme is renamed (it is no longer the stock Office theme)")
check(re.search(r'<a:minorFont><a:latin typeface="%s"' % re.escape(dk.FONT), t) is not None,
      "the body face is the deck's (%s)" % dk.FONT)
check('bg1="lt1"' in m and 'tx1="dk1"' in m, "light deck keeps the standard colour map")
check(sl == parts(p0)[2], "the slides' XML is untouched by the theme pass")
check(re.search(r'<p:titleStyle><a:lvl1pPr[^>]*algn="l"', m) is not None, "the master title is left-aligned like the deck's")
check(re.search(r'<p:titleStyle>.*?sz="3200"[^>]*b="1"', m, re.S) is not None, "master title 32 pt bold, as measured")
check(re.search(r'<p:bodyStyle><a:lvl1pPr.*?sz="1600"', m, re.S) is not None, "master body 16 pt, as measured")

# 2. a dark deck: the colour map flips so the master background (bg1) is the dark ground
night = C(0x0C, 0x13, 0x20)
p2 = td / "dark.pptx"; build(night).save(str(p2))
t, m, _ = parts(p2)
check(slot(t, "dk1") == "0C1320" and 'bg1="dk1"' in m and 'tx1="lt1"' in m,
      "dark deck: dk1 = ground and bg1 maps to dk1, got dk1=%s" % slot(t, "dk1"))

# 3. a slide that inherits the master background keeps its colour: the theme's ground is what it shows now (white)
p3 = td / "mixed.pptx"; build(night, paint=(True, False, True)).save(str(p3))
t, m, _ = parts(p3)
check(('bg1="lt1"' in m and slot(t, "lt1") == "FFFFFF") or ('bg1="dk1"' in m and slot(t, "dk1") == "FFFFFF"),
      "an inheriting slide keeps its white background")

# 4. geometry: every master/layout placeholder lies on the canvas, on both stock canvas sizes
for w, h in ((10.0, 5.625), (13.333, 7.5)):
    prs = build(paper, w, h)
    p = td / ("geo-%s.pptx" % w); prs.save(str(p))
    q = Presentation(str(p))
    W, H = q.slide_width, q.slide_height
    for owner in [q.slide_masters[0]] + list(q.slide_layouts):
        for sh in owner.placeholders:
            check(sh.left >= 0 and sh.top >= 0 and sh.left + sh.width <= W + 2 and sh.top + sh.height <= H + 2,
                  "%sx%s: %s / %s lies on the canvas" % (w, h, owner.name, sh.name))

# 5. saving again changes nothing (no double stretch); two builds give the same bytes
prs = build(paper); a, b = td / "a.pptx", td / "b.pptx"
prs.save(str(a)); prs.save(str(b))
check(parts(a)[:2] == parts(b)[:2], "a second save of the same deck writes the same theme and master")
check(parts(a)[:2] == parts(p1)[:2], "two builds of one deck write the same theme and master")

# 6. New Slide (Title and Content) inherits the deck's look, and an empty deck still saves
prs = Presentation(str(p1))
s = prs.slides.add_slide(prs.slide_layouts[1])
s.shapes.title.text = "Added in PowerPoint"
check(s.shapes.title.top + s.shapes.title.height <= prs.slide_height, "New Slide's title sits on the page")
e = td / "empty.pptx"; dk.blank_deck().save(str(e))
check(e.exists(), "an empty blank_deck saves")

# 7. a deck NOT made by blank_deck (a user's template, a plain Presentation) is never rewritten
raw = Presentation(); raw.slides.add_slide(raw.slide_layouts[6]); r = td / "raw.pptx"; raw.save(str(r))
check('name="Office Theme"' in parts(r)[0], "a plain Presentation keeps its own theme")

print("\n".join("FAIL " + f for f in fails) if fails else "", end="")
print("[test_deck_theme] {}".format("FAILED: {} problem(s)".format(len(fails)) if fails else "ok"))
sys.exit(1 if fails else 0)
