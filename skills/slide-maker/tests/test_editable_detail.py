#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Notation, titles, tables and arrows that stay right and stay editable.

Measured 2026-12-22 on finished bench decks: a build script flattened QKᵀ and dₖ to "QKT" and "dk" because
the kit forbade Unicode scripts and offered text() no other way; every slide sat on the Blank layout with no
title; result tables were loose text boxes; arrows were attached to nothing; and a label ran under a row of
tiles with the lint green. Each is built here once, with the clean twin that must stay quiet.

Run:  python3 tests/test_editable_detail.py
"""
import _hermetic  # noqa: F401,E402
import contextlib
import io
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))

from pptx import Presentation                                         # noqa: E402
from pptx.oxml.ns import qn                                           # noqa: E402

import anim                                                           # noqa: E402
import deckkit as dk                                                  # noqa: E402
import lint_deck                                                      # noqa: E402
import preflight_check as pf                                          # noqa: E402
from deckkit import RGBColor                                          # noqa: E402

PASS, FAIL = [], []
FILL = RGBColor(0xDD, 0xE8, 0xF5)


def check(name, cond, detail=""):
    (PASS if cond else FAIL).append(name)
    print(("  ok   " if cond else "  FAIL ") + name + (("  — " + str(detail)) if detail and not cond else ""))


def t(s, x, y, w, h, txt, size=16, **kw):
    return dk.text(s, x, y, w, h, [[(txt, size, dk.DEEP, False, False)]], **kw)


def runs(tb):
    return [(r.text, r._r.rPr.get("baseline")) for p in tb.text_frame.paragraphs for r in p.runs]


def saved(prs, passes=1):
    f = pathlib.Path(tempfile.mkdtemp()) / "d.pptx"
    for _ in range(passes):
        prs.save(str(f))
    return f, Presentation(str(f))


# ── notation ─────────────────────────────────────────────────────────────────────────────────────
s = dk.add_slide(dk.blank_deck())
check("QKᵀ/√dₖ becomes real scripts", runs(t(s, 1, 1, 5, 1, "QKᵀ/√dₖ")) ==
      [("QK", None), ("T", "30000"), ("/√d", None), ("k", "-25000")])
check("10⁻³ shifts sign and digit together", runs(t(s, 1, 1, 5, 1, "10⁻³ mol")) ==
      [("10", None), ("−3", "30000"), (" mol", None)])
check("braces cover a script Unicode lacks", runs(t(s, 1, 1, 5, 1, "d_{model} = 512")) ==
      [("d", None), ("model", "-25000"), (" = 512", None)])
for plain in ("120 m² in 2019", "[tʰa]", "file_name {x}", "面积 30 m³", "東京の人口", "مرحبا بالعالم", " "):
    check("left as typed: %r" % plain, runs(t(s, 1, 1, 5, 1, plain)) == [(plain, None)], runs(t(s, 1, 1, 5, 1, plain)))
mono = dk.text(s, 1, 1, 5, 1, [[("a_{i} = xᵢ", 12, dk.DEEP, False, False, dk.MONO)]])
check("code is verbatim", runs(mono) == [("a_{i} = xᵢ", None)])
dk.table(s, 1, 2, 7, [["Layer", "Cost"], ["Conv", "O(logₖ n)"], ["", "O(n²·d)"]])
cell = next(x for x in s.shapes if x.has_table).table
check("a table cell takes notation", [(r.text, r._r.rPr.get("baseline")) for r in cell.cell(1, 1).text_frame.paragraphs[0].runs]
      == [("O(log", None), ("k", "-25000"), (" n)", None)])
check("an empty cell stays empty", not cell.cell(2, 0).text_frame.paragraphs[0].runs)


def notation(*lines):
    prs = dk.blank_deck()
    for ln in lines:
        t(dk.add_slide(prs), 1, 1, 8, 1, ln)
    return pf.check_notation(prs)


check("dₖ here and dk there is named", notation("scale by √dₖ", "divide by √dk")[0] == "ADVISORY")
check("CO₂ here and CO2 there is named", "'CO2'" in notation("CO₂ falls", "CO2 rises")[1])
check("typed-out d_k is named", notation("scale by d_k")[0] == "ADVISORY")
for name, ls in (("consistent scripts", ("√dₖ", "QKᵀ and dₖ")), ("no scripts at all", ("the dk file", "CO2")),
                 ("identifiers", ("run my_func", "D_MODEL = 512", "user_id")), ("a longer word", ("dₖ", "the dkim record")),
                 ("Chinese", ("约 673 公里", "三国 220 年"))):
    check("quiet on " + name, notation(*ls)[0] == "PASS", notation(*ls))

# ── titles ───────────────────────────────────────────────────────────────────────────────────────
prs = dk.blank_deck()
s1 = dk.add_slide(prs); dk.title_bar(s1, "Sales rose in every region", "Results"); t(s1, 1, 2, 5, 1, "body")
s2 = dk.add_slide(prs); t(s2, 1, 2.4, 8, 1, "慢，是一种生产力", 40); t(s2, 1, 3.6, 8, .5, "成都", 14)
s3 = dk.add_slide(prs); t(s3, 1, 2.4, 8, 1, "673 km", 60); t(s3, 1, 3.6, 8, .5, "of track", 14)
s4 = dk.add_slide(prs); t(s4, 1, 1, 8, .6, "A title set", 32); t(s4, 1, 1.6, 8, .6, "in two boxes", 32)
s5 = dk.add_slide(prs); dk.a11y_title(s5, "Said once"); t(s5, 1, .5, 8, .6, "Said once", 30)
box0 = [(x.left, x.top, x.width, x.height) for x in s1.shapes]
f, d = saved(prs, passes=2)
got = [(x.slide_layout.name, x.shapes.title.text_frame.text if x.shapes.title is not None else None) for x in d.slides]
check("the visible title is the slide's title", got[0] == ("Title Only", "Sales rose in every region"), got[0])
check("a statement line is the title wherever it sits", got[1] == ("Title Only", "慢，是一种生产力"), got[1])
check("a big number is not a title", got[2] == ("Blank", None), got[2])
check("a title split over boxes is left alone", got[3] == ("Blank", None), got[3])
check("a declared title is kept", got[4][1] == "Said once" and sum(
    1 for e in d.slides[4]._element.iter(qn("p:ph"))) == 1, got[4])
check("nothing moved", [(x.left, x.top, x.width, x.height) for x in d.slides[0].shapes] == box0)
check("two saves, one title", sum(1 for e in d.slides[0]._element.iter(qn("p:ph"))) == 1)

# ── arrows ───────────────────────────────────────────────────────────────────────────────────────
prs = dk.blank_deck(); s = dk.add_slide(prs)
a, b, c = (1, 1, 2, 1), (5, 1, 2, 1), (5, 4, 2, .8)
for r in (a, b, c):
    dk.box(s, *r, fill=FILL, round=(r is a))
dk.connect_boxes(s, a, b)
dk.connector(s, (1.3, 2.6), (3.3, 3.1))
dk.connect_boxes(s, a, c)                                             # docks off both midpoints
_f, d = saved(prs, passes=2)
ids = [x.shape_id for x in d.slides[0].shapes]
cx = [x._element for x in d.slides[0].shapes if x._element.tag == qn("p:cxnSp")]
ends = [[(e.tag.split("}")[1], int(e.get("id")), int(e.get("idx"))) for e in x.iter(qn("a:stCxn"), qn("a:endCxn"))] for x in cx]
check("an arrow is attached to both boxes", ends[0] == [("stCxn", ids[0], 3), ("endCxn", ids[1], 1)], ends)
check("free ends stay free", ends[1] == [] and ends[2] == [], ends)


# ── drawn tables ─────────────────────────────────────────────────────────────────────────────────
def grid(rows, rule=True, sizes=None):
    prs = dk.blank_deck(); s = dk.add_slide(prs)
    for i, r in enumerate(rows):
        for j, v in enumerate(r):
            t(s, 1 + 2 * j, 1 + .5 * i, 1.8, .4, v, (sizes or [14] * 9)[i])
    if rule:
        dk.box(s, 1, 1.45, 5.8, .02, fill=dk.DEEP)
    return pf.check_drawn_tables(prs)[0]


data = [["Model", "BLEU", "Cost"], ["base", "27.3", "3.3"], ["big", "28.4", "23"], ["GNMT", "26.3", "180"]]
check("a drawn data table is named", grid(data) == "ADVISORY")
check("a list of names is not a table", grid([["a", "b", "c"], ["热", "串", "麻"], ["钟", "龙", "夫"]]) == "PASS")
check("a strip of figures is not a table", grid([["Q1", "Q2", "Q3"], ["25", "53", "28"], ["+4", "+5", "+7"]],
                                                sizes=[10, 28, 11]) == "PASS")
prs = dk.blank_deck(); dk.table(dk.add_slide(prs), 1, 1, 6, data)
check("a native table is not named", pf.check_drawn_tables(prs)[0] == "PASS")


# ── text under later shapes ──────────────────────────────────────────────────────────────────────
def covered(tile_y, tile_h, before=False):
    prs = dk.blank_deck(); s = dk.add_slide(prs)
    tiles = lambda: [dk.box(s, 1 + .22 * k, tile_y, .17, tile_h, fill=FILL) for k in range(12)]
    if before:
        tiles()
    t(s, 1, 2, 3, .3, "becomes the weights it is", 13)
    if not before:
        tiles()
    f, _d = saved(prs)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        lint_deck.lint(str(f))
    return "OCCLUSION" in out.getvalue()


check("tiles over the middle of a line are named", covered(2.08, .14))
check("tiles behind the text are fine", not covered(2.08, .14, before=True))
check("tiles just under the line are fine", not covered(2.27, .14))

# ── a repeated icon row ──────────────────────────────────────────────────────────────────────────
from PIL import Image                                                 # noqa: E402
ico = str(pathlib.Path(tempfile.mkdtemp()) / "i.png")
Image.new("RGBA", (64, 64), (200, 30, 30, 255)).save(ico)


def icon_pages(k):
    prs = dk.blank_deck()
    for i in range(10):
        s = dk.add_slide(prs); t(s, 1, .4, 8, .6, "Claim %d about the thing" % i, 26)
        for j in range(3 if 1 <= i <= k else 0):
            s.shapes.add_picture(ico, *(dk.Inches(v) for v in (1 + 2.8 * j, 2, .6, .6)))
            t(s, 1 + 2.8 * j, 2.8, 2.4, .5, "point")
    return "icon columns" in pf.check_design_tells(prs)[1]


check("three pages of icon columns are named", icon_pages(3))
check("two are not", not icon_pages(2))

# ── a directional wipe ───────────────────────────────────────────────────────────────────────────
s = dk.add_slide(dk.blank_deck()); bd = anim.Build(s)
with bd.step():
    dk.box(s, 1, 1, 1, 1, fill=FILL)
with bd.step(wipe="left"):
    dk.connector(s, (2, 1.5), (4, 1.5))
bd.apply()
xml = dk._serialize_part(s._element).decode()
check("only the step that asks is wiped", xml.count('filter="wipe(left)"') == 1 and xml.count('filter="fade"') == 1
      and xml.count('presetID="22" presetClass="entr" presetSubtype="8"') == 1)
try:
    with bd.step(wipe="sideways"):
        pass
    check("an unknown edge raises", False)
except ValueError:
    check("an unknown edge raises", True)

print("\neditable detail: %d ok, %d failed" % (len(PASS), len(FAIL)))
sys.exit(1 if FAIL else 0)
