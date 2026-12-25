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
for literal in ("https://api.x.com/v1/users_{id}/items", "api.x.com/v1/users_{id}", "report_{date}.csv", "~/runs/seed_{n}/log",
                "C:\\data_{id}", "{region}_{date}", "GET /v1/users_{id}"):
    check("an address or a file name is verbatim: %r" % literal, runs(t(s, 1, 1, 8, 1, literal)) == [(literal, None)],
          runs(t(s, 1, 1, 8, 1, literal)))
for face in ("Menlo", "Courier New", "JetBrains Mono"):
    check("code is verbatim in " + face, runs(dk.text(s, 1, 1, 5, 1, [[("a_{i} = xᵢ", 12, dk.DEEP, False, False, face)]]))
          == [("a_{i} = xᵢ", None)])
for txt, sub in (("模型维度d_{model}/头数h/每头", "model"), ("维度d_{model}是512", "model")):
    check("braces beside Chinese are a script: %r" % txt, (sub, "-25000") in runs(t(s, 1, 1, 8, 1, txt)), runs(t(s, 1, 1, 8, 1, txt)))
for txt in ("见报告report_{date}.csv文件", "调用/v1/users_{id}接口"):
    check("a file name beside Chinese is verbatim: %r" % txt, runs(t(s, 1, 1, 8, 1, txt)) == [(txt, None)], runs(t(s, 1, 1, 8, 1, txt)))
check("a longer base takes a braced script", runs(t(s, 1, 1, 5, 1, "O(log_{k} n), head_{i}")) ==
      [("O(log", None), ("k", "-25000"), (" n), head", None), ("i", "-25000")])
check("eˣ + 10ˣ + 2ʰ are exponents", [k for _x, k in runs(t(s, 1, 1, 5, 1, "eˣ + 10ˣ + 2ʰ"))].count("30000") == 3)
check("aˣ + kʳ convert together", [k for _x, k in runs(t(s, 1, 1, 5, 1, "aˣ + kʳ"))].count("30000") == 2)
cs = dk.change_stat(s, 1, 1, 5, 1, "10⁻³", "10⁻⁵")
rs = [(r.text, int(r._r.rPr.get("baseline") or 0), r.font.size.pt) for p in cs.text_frame.paragraphs for r in p.runs]
check("change_stat raises its whole small part", all(b > 0 for _x, b, z in rs if z == 16) and rs[1][1] > rs[0][1]
      and [b for _x, b, z in rs if z == 26] == [0, 30000], rs)
faces = lambda tb: [(r.text, r.font.name, (r._r.rPr.find(qn("a:ea")).get("typeface") if r._r.rPr.find(qn("a:ea")) is not None else None))
                    for p in tb.text_frame.paragraphs for r in p.runs]
keep = dk.FONT, dk.EAFONT
dk.FONT, dk.EAFONT = "Helvetica Neue", "PingFang SC"                  # a Chinese face's √ carries a loose bar and a gap
check("√ in a Chinese line takes the Latin face", faces(t(s, 1, 1, 5, 1, "除以√dₖ后"))[1] == ("√", "Helvetica Neue", "Helvetica Neue"),
      faces(t(s, 1, 1, 5, 1, "除以√dₖ后")))
dk.FONT = "PingFang SC"
check("... and the math face when the deck has no Latin face", faces(t(s, 1, 1, 5, 1, "除以√dₖ后"))[1] == ("√", dk.EQ_MATHFONT, dk.EQ_MATHFONT))
check("... and the words around it keep theirs", {f[1] for f in faces(t(s, 1, 1, 5, 1, "除以√dₖ后")) if f[0] != "√"} == {"PingFang SC"})
check("an empty line still has its run", runs(t(s, 1, 1, 5, 1, "")) == [("", None)])
dk.FONT, dk.EAFONT = keep
mono = dk.text(s, 1, 1, 5, 1, [[("a_{i} = xᵢ", 12, dk.DEEP, False, False, dk.MONO)]])
check("code is verbatim", runs(mono) == [("a_{i} = xᵢ", None)])
dk.table(s, 1, 2, 7, [["Layer", "Cost"], ["Conv", "O(logₖ n)"], ["", "O(n²·d)"]])
cell = next(x for x in s.shapes if x.has_table).table
check("a table cell takes notation", [(r.text, r._r.rPr.get("baseline")) for r in cell.cell(1, 1).text_frame.paragraphs[0].runs]
      == [("O(log", None), ("k", "-25000"), (" n)", None)])
dk.table(s, 1, 4, 7, [["a\vb", "c"], ["1", "2"]])
brk = [x for x in s.shapes if x.has_table][-1].table.cell(0, 0).text_frame.paragraphs[0]
check("a soft break in a cell stays a break", len(brk._p.findall(qn("a:br"))) == 1 and [r.text for r in brk.runs] == ["a", "b"])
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

for ln in ("除以d_k再归一", "误差约10^-3级", "输入x1、x2、x3依次进入", "方差σ^2变大"):
    check("named beside Chinese: %r" % ln, notation(ln)[0] == "ADVISORY", notation(ln))
for ln in ("变量user_id保存", "第3页、第2页", "版本v1、v2、v3", "公式a1b2"):
    check("quiet beside Chinese: %r" % ln, notation(ln)[0] == "PASS", notation(ln))
check("one false hit does not hide a real one", "'dk'" in notation("√dₖ and x1 x2 x3", "√dk, d_k")[1])
for name, ls in (("a handle", ("@x_ai",)), ("a half-year", ("H₂ storage", "H2 2026")), ("T1-weighted", ("T₁ maps", "T1-weighted, T1 加权"))):
    check("quiet on " + name, notation(*ls)[0] == "PASS", notation(*ls))



def copy_tells(ln):
    prs = dk.blank_deck(); t(dk.add_slide(prs), 1, 1, 8, 1, ln)
    return "self-reference" in pf.check_copy_tells(prs)[1].split("no on-slide")[0]


for ln in ("对照模型本次未核对", "局限（二手归纳，未逐条回原文核对）", "本次分享未核对原文的消融部分", "figures not verified against the paper"):
    check("a note about our own checking is named: %r" % ln, copy_tells(ln))
for ln in ("该假设尚未验证", "本次试验未达到主要终点", "本次未达标的门店", "长依赖未专测", "疗效未经大样本验证", "原文第 3 节", "not verified in humans"):
    check("a finding about the subject is not: %r" % ln, not copy_tells(ln))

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



def titled(*boxes, rot=None):
    """The title a page of (y, size, text) boxes ends up with."""
    prs = dk.blank_deck(); dk.add_slide(prs); s = dk.add_slide(prs)
    for i, (y, size, txt) in enumerate(boxes):
        b = t(s, 1, y, 7, .5, txt, size)
        if i == rot:
            b.rotation = 270
    x = saved(prs)[1].slides[1].shapes.title
    return x.text_frame.text if x is not None else None


H = "Revenue grew in every region"
for name, boxes, rot, want in (
        ("a KPI is not the title", [(.3, 54, "24 GB"), (1.2, 26, H)], None, H),
        ("a ghost word leaves it undecided", [(.2, 80, "METHOD"), (.6, 28, H)], None, None),
        ("a rotated side label is not the title", [(.5, 30, "SIDE"), (.6, 26, H)], 0, H),
        ("a part marker over a statement: undecided", [(.4, 20, "Part II"), (2.2, 54, "Why it breaks")], None, None),
        ("a chapter line over a statement: undecided", [(.4, 24, "Chapter two"), (2.2, 36, "The quiet years")], None, None),
        ("one column head among equals is not", [(.8, 20, "Before launch"), (2.5, 20, "After launch")], None, None),
        ("a title over smaller cards is", [(.4, 26, H), (1.6, 18, "First card head"), (3, 14, "body text")], None, H),
        ("a title over a hero number is", [(.4, 24, H), (2, 110, "28.4")], None, H),
        ("a sentence that opens with a number is", [(.4, 24, "8个头各在一个子空间里做注意力"), (2, 14, "头1")], None, "8个头各在一个子空间里做注意力"),
        ("a two-character Chinese title is", [(.4, 28, "结论"), (1.6, 14, "三点")], None, "结论")):
    check(name, titled(*boxes, rot=rot) == want, titled(*boxes, rot=rot))
prs = dk.blank_deck(); s = dk.add_slide(prs)
raw = s.shapes.add_textbox(*(dk.Inches(v) for v in (1, .4, 7, 1.2))); raw.text_frame.text = H
raw.text_frame.paragraphs[0].runs[0].font.size = dk.Pt(28)
body = saved(prs)[1].slides[0].shapes.title._element.find(qn("p:txBody"))
check("a raw heading keeps its top anchor and left edge", body.find(qn("a:bodyPr")).get("anchor") == "t"
      and body.find(qn("a:p")).find(qn("a:pPr")).get("algn") == "l")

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




def glued(build):
    """How many connector ends are attached after a save."""
    prs = dk.blank_deck(); s = dk.add_slide(prs)
    build(s)
    d = saved(prs)[1].slides[0]
    return [(e.tag.split("}")[1], int(e.get("id"))) for e in d._element.iter(qn("a:stCxn"), qn("a:endCxn"))], d


def raw_cx(s, kind, p0, p1):
    return s.shapes.add_connector(kind, *(dk.Inches(v) for v in (*p0, *p1)))


def two(s):
    return dk.box(s, *a, fill=FILL), dk.box(s, *b, fill=FILL)


def elbow(s):
    two(s); raw_cx(s, 2, (3, 1.5), (5, 1.5))


def tilted(s):
    two(s); raw_cx(s, 1, (3, 1.5), (5, 1.5)).rotation = 20


def flipped(s):
    p, _q = two(s); p._element.spPr.find(qn("a:xfrm")).set("flipH", "1"); raw_cx(s, 1, (3, 1.5), (5, 1.5))


def bent(s):
    two(s); raw_cx(s, 1, (2, 2), (2, 3)); raw_cx(s, 1, (2, 3), (6, 3)); raw_cx(s, 1, (6, 3), (6, 2))


def barred(s):
    two(s); dk.box(s, 5, 1, .15, 1, fill=dk.DEEP); raw_cx(s, 1, (3, 1.5), (5, 1.5))


for name, f_ in (("an elbow", elbow), ("a rotated connector", tilted), ("a path bent from three lines", bent)):
    check(name + " is left alone", glued(f_)[0] == [], glued(f_)[0])
got_, d_ = glued(flipped)
check("nothing is attached to a flipped box", d_.shapes[0].shape_id not in [i for _t, i in got_], got_)
check("a line into open space keeps its box end", len(glued(lambda s: (two(s), raw_cx(s, 1, (3, 1.5), (4, 3))))[0]) == 1)
got_, d_ = glued(barred)
check("the arrow takes the box, not its accent bar", [i for _t, i in got_] == [d_.shapes[0].shape_id, d_.shapes[1].shape_id], got_)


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



def under(size, txt, w, over, **kw):
    prs = dk.blank_deck(); s = dk.add_slide(prs)
    t(s, 1, 2, w, size / 60, txt, size)
    over(s)
    f, _d = saved(prs); out = io.StringIO()
    with contextlib.redirect_stdout(out):
        lint_deck.lint(str(f))
    return "OCCLUSION" in out.getvalue()


def pane(alpha=None, declare=False):
    def go(s):
        x = dk.box(s, 1, 2.05, .9, .3, fill=dk.DEEP)
        if alpha:
            c_ = x._element.spPr.find(qn("a:solidFill"))[0]
            c_.append(c_.makeelement(qn("a:alpha"), {"val": str(alpha)}))
        if declare:
            dk.overlap_intent(x, "the plate is meant to cut the word")
    return go


check("an opaque pane over a line is named", under(16, "becomes the weights", 3, pane()))
check("a see-through marker over it is not", not under(16, "becomes the weights", 3, pane(alpha=30000)))
check("a declared overlap is not", not under(16, "becomes the weights", 3, pane(declare=True)))
check("a card over part of a giant year is not", not under(200, "2026", 6, lambda s: dk.box(s, 3.2, 2, 3, 3.4, fill=FILL)))

# ── a repeated icon row ──────────────────────────────────────────────────────────────────────────
from PIL import Image                                                 # noqa: E402
ico = str(pathlib.Path(tempfile.mkdtemp()) / "i.png")
Image.new("RGBA", (64, 64), (200, 30, 30, 255)).save(ico)


def icon_pages(k, joined=False):
    prs = dk.blank_deck()
    for i in range(10):
        s = dk.add_slide(prs); t(s, 1, .4, 8, .6, "Claim %d about the thing" % i, 26)
        for j in range(3 if 1 <= i <= k else 0):
            s.shapes.add_picture(ico, *(dk.Inches(v) for v in (1 + 2.8 * j, 2, .6, .6)))
            t(s, 1 + 2.8 * j, 2.8, 2.4, .5, "point")
        if joined and 1 <= i <= k:
            for j in range(2):
                dk.connector(s, (1.7 + 2.8 * j, 2.3), (3.7 + 2.8 * j, 2.3))
    return pf.check_icon_columns(prs)[0] == "ADVISORY", pf.check_design_tells(prs)[0]


check("three pages of icon columns are named", icon_pages(3) == (True, "PASS"), icon_pages(3))
check("... a sequence joined by arrows is not", icon_pages(3, True)[0] is False)
check("two are not", not icon_pages(2)[0])

# ── soft blocks: a neutral ground, one lead, a pale fill per kind ────────────────────────────────
import warnings                                                       # noqa: E402

import design_plan_record as dpr                                     # noqa: E402
import palette_audit as pa                                           # noqa: E402
import check_talk_time as ctt                                        # noqa: E402

W = "FFFFFF"
floors, warm_ink = [], []
for a in ("5538C8", "2F7F79", "C8643C", "FFD400", "E60000", "00A0FF", "808080", "101010"):
    q = pa.scheme([a, a]); u, k = q["lead"], q["kinds"][0]
    floors.append(pa.ratio(q["ink"], W) >= 12 and min(pa.ratio(q["ink"], x) for x in (u["fill"], u["field"], k["fill"])) >= 7
                  and min(pa.ratio(u["mark"], W), pa.ratio(k["mark"], W), pa.ratio(k["disc"], k["fill"]), pa.ratio(W, k["disc"])) >= 3
                  and min(pa.ratio(u["text"], u["wash"]), pa.ratio(k["text"], k["fill"]), pa.ratio(q["muted"], q["panel"])) >= 4.5
                  and min(pa.ratio(k["on_dark"], q["ink"]), pa.ratio(u["fill"], q["ink"])) >= 4.5)
    r_, _, b_ = (int(q["ink"][n:n + 2], 16) for n in (0, 2, 4))
    warm_ink.append(r_ > b_)
check("every role of a scheme clears its floor, for any lead", all(floors))
check("no lead gives a brown dark page", not any(warm_ink))
many = pa.scheme(["E8862E", "3B82C4", "8B7FD0", "5BAF6A", "D9606A"])
fills = [k["fill"] for k in many["kinds"]]
check("the kinds are equally pale", max(map(pa._lum, fills)) - min(map(pa._lum, fills)) < .08)
check("... and the lead is stronger than any of them", pa._hue(many["lead"]["fill"])[1] > 1.7 * max(pa._hue(f)[1] for f in fills))
check("the ground does not take the lead's hue", many["ground"] == pa.scheme(["5538C8"])["ground"] == W)


def warned(cols):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        dk.palette(len(cols), cols)
    return [str(x.message)[:40] for x in w]


check("palette() accepts a pale set of different hues", warned([many["lead"]["fill"]] + fills) == [])
check("... still names two pale fills of one hue", len(warned(["CFE5F7", "D3E6F6", "F9DADB"])) == 1)
check("... and a pale grey used as a category", len(warned(["CFE5F7", "E4E5E7", "F9DADB"])) == 1)
check("... and two strong near-duplicates", len(warned(["1F5FA8", "2A66B0"])) == 1)


def swatch(line):
    prs = dk.blank_deck(); s = dk.add_slide(prs); dk.set_ground(None)
    dk.slide_background(s, W)
    dk.box(s, 1, 2, .22, .22, fill=dk.RGBColor.from_string("CFE5F7"), line=line and dk.RGBColor.from_string(line))
    d = pathlib.Path(tempfile.mkdtemp()) / "s.pptx"; prs.save(str(d))
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        lint_deck.lint(str(d))
    return "NON-TEXT CONTRAST" in out.getvalue()


check("a pale swatch with no outline is named", swatch(None))
check("... in a clear outline it is not", not swatch("5A97D3"))
check("... a faint outline does not help", swatch("BBD8F0"))

scheme = pa.scheme(["5538C8"])


def pages(fills):
    d = pathlib.Path(tempfile.mkdtemp())
    for i, (bg, card) in enumerate(fills, 1):
        im = Image.new("RGB", (960, 540), "#" + bg)
        if card:
            im.paste("#" + card, (80, 150, 500, 450))
        im.save(d / ("slide%02d.png" % i))
    return str(d)


G, F, TI = scheme["ground"], scheme["lead"]["field"], scheme["lead"]["wash"]
r = pages([(G, TI)] * 3 + [(F, None)] + [(G, TI)] * 2)
check("a hero on a pale field passes", dpr.hero_colour_faults({"slide": 4}, r) == [])
check("a hero with one pale card does not", dpr.hero_colour_faults({"slide": 2}, r) != [])
check("a pale flip counts as built", dpr.ground_faults({"flips": [4]}, r) == [])
check("a flip that was not painted is still named", len(dpr.ground_faults({"flips": [3, 4]}, r)) == 1)


def grounds(cols, rects=False):
    prs = dk.blank_deck()
    for c in cols:
        s = dk.add_slide(prs)
        dk.box(s, 0, 0, 10, 5.625, fill=dk.RGBColor.from_string(c)) if rects else dk.slide_background(s, c)
    return pf._off_family_grounds(prs)


base = ["F6F6F8"] * 6
check("a brown page in a violet deck is named", grounds(base + ["17112B", "341C7A", "2B2620"]) == [(9, "2B2620")])
check("... painted as a full-page box too", grounds(base + ["17112B", "341C7A", "2B2620"], True) == [(9, "2B2620")])
check("one hue at two strengths is a family", grounds(base + ["17112B", "341C7A", "DBDCFE"]) == [])
check("pale fields of different hues are not the brown page", grounds(base + ["FEE4D2", "DDEBFA", "17112B"]) == [])
check("neutral dark pages take no part", grounds(base + ["17112B", "222222"]) == [])
check("a cream deck with navy pages is fine", grounds(["F6F3EC"] * 6 + ["0F1A28", "0F1A28"]) == [])


def labels(words):
    prs = dk.blank_deck(); s = dk.add_slide(prs)
    for i, w in enumerate(words):
        t(s, .3 + .7 * i, 1, .6, .4, w)
    return pf.check_notation(prs)[0]


check("x1 x2 x3 typed flat is named", labels(["x1", "x2", "x3"]) == "ADVISORY")
check("set as subscripts it is not", labels(["x₁", "x₂", "x₃"]) == "PASS")
check("versions, pages and quarters are left alone", labels(["v1", "v2", "v3", "p1", "p2", "p3", "Q1", "Q2", "Q3"]) == "PASS")

s = dk.add_slide(dk.blank_deck()); tb = dk.equation_native(s, 1, 1, 4, .5, r"\lambda_i", size=20)
check("a script is not shrunk a second time", {r.font.size.pt for r in tb.text_frame.paragraphs[0].runs} == {20.0})
# a minus is a minus, not a hyphen: "(b - a)²" was drawn with the short dash of a compound word, beside a full-width plus
s = dk.add_slide(dk.blank_deck()); tb = dk.equation_native(s, 1, 1, 6, .5, r"(b-a)^2 = x^{-1} - \mathrm{T1-w}", size=20)
said = tb.text_frame.text
check("a typed formula's minus is a minus sign", said.startswith("(b\u2212a)2 = x\u22121 \u2212"), said)
check("a hyphen inside upright words stays a hyphen", said.endswith("T1-w"), said)
# ── a formula's letters stand clear of each other (2026-12-24: "O(n² · d)" ran its O into the bracket and its d into the 2) ──
def runs(latex, **kw):
    s = dk.add_slide(dk.blank_deck())
    return list(dk.equation_native(s, 1, 1, 8, .6, latex, size=20, **kw).text_frame.paragraphs[0].runs)


def room(latex, **kw):
    return {r.text: int(r._r.rPr.get("spc", 0)) for r in runs(latex, font="DejaVu Sans", **kw)}      # matplotlib ships this face, with its italic


got = {r.text: (r.font.name, r.font.italic) for r in runs(r"O(n) = \sum_i x")}
check("a maths face has no italic, so its letters take the family's drawn one", got["O"] == got["x"] == ("STIX Two Text", True)
      and got["("][0] == got["Σ"][0] == "STIX Two Math", got)
got = {r.text: r.font.name for r in runs("O(n)", font="Cambria Math")}
check("the same for Cambria Math", got["O"] == "Cambria" and got["("] == "Cambria Math", got)
got = {r.text: r.font.name for r in runs("O(n)", font="Times New Roman")}
check("a face with an italic of its own keeps it", set(got.values()) == {"Times New Roman"}, got)
was = dk._font_substituted
dk._font_substituted = lambda name: name == "STIX Two Text"
got = {r.text: (r.font.name, int(r._r.rPr.get("spc", 0))) for r in runs("O(n)")}
dk._font_substituted = was
check("without that italic here the letter stays in the maths face, with the room its slant takes", got["O"][0] == "STIX Two Math" and got["O"][1] > 50, got)
got = room("f(V)")
check("an italic that leans past its width gets that much room before an upright neighbour", got["f"] > got["V"] > 50, got)
check("before a raised script too", room("V^2")["V"] > 50)
check("not before a lowered one, which sits under the lean", room("V_2")["V"] == 0)
check("not between two italics, which lean alike", room("fV")["f"] == 0)
check("a letter that starts left of its place is given room as well", room("+j")["+"] > 50)
check("letters that do not lean out are left alone", room("a+b")["+"] == 0 and room("(a)")["("] == 0, room("a+b"))
check("a space is room enough", room("f x")["f"] == 0)
got = runs([("pos", "i"), (")", "n"), ("f", "i"), ("(", "n")], font="DejaVu Sans")
check("a word given as one token is not letter-spaced", all(len(r.text) == 1 or not int(r._r.rPr.get("spc", 0)) for r in got)
      and "".join(r.text for r in got) == "pos)f(", [(r.text, r._r.rPr.get("spc")) for r in got])
got = [(r.text, int(r._r.rPr.get("spc", 0))) for r in runs([("a)=", "n"), ("j", "i"), ("V+", "n")], font="DejaVu Sans")]
check("nor are signs given as one token: only the last of them makes room", got[0] == ("a)", 0) and got[1][0] == "=" and got[1][1] > 50, got)
check("an accented letter stays one run", [r.text for r in runs(r"\hat{f}(x)", font="DejaVu Sans")][0] == "f\u0302")

# ── a formula's picture ──
def ink(latex, face, size=28):
    import numpy as np
    from PIL import Image
    p = pathlib.Path(tempfile.mkdtemp()) / "eq.png"
    wh = dk.equation_png([latex] if isinstance(latex, str) else latex, str(p), color="111111", fontsize=size, dpi=150, mathfont=face)
    a = np.asarray(Image.open(p).getchannel("A")) > 90
    assert wh == (a.shape[1], a.shape[0])
    return a


def last_mark(a):
    """The columns of the rightmost mark, cut to their ink."""
    cols = a.any(axis=0).nonzero()[0]
    start = cols[-1]
    while start and a[:, start - 1].any():
        start -= 1
    m = a[:, start:cols[-1] + 1]
    rows = m.any(axis=1).nonzero()[0]
    return m[rows[0]:rows[-1] + 1]


TALL = (r"\dfrac{a}{b}", r"\dfrac{QK^T}{\sqrt{d_k}}", r"\sum_{i=1}^{N}\dfrac{a}{b}", r"\sum_{i=1}^{N}\dfrac{\dfrac{a}{b}}{c}",
        r"\dfrac{\dfrac{a}{b}}{\dfrac{c}{d}}")
def same_mark(a, b):
    """How alike two marks are in form, 1.0 = the same: both on one small soft grid, so a pixel's shift says nothing."""
    import numpy as np
    from PIL import Image, ImageFilter
    a, b = (np.asarray(Image.fromarray((m * 255).astype("uint8")).resize((24, 72)).filter(ImageFilter.GaussianBlur(2)), float) for m in (a, b))
    return float(np.corrcoef(a.ravel(), b.ravel())[0, 1])


for face in ("cm", "stix", "stixsans"):
    wrong = []
    for left, right in (("(", ")"), ("\\{", "\\}"), ("[", "]"), ("\\lfloor", "\\rfloor"), ("\\lceil", "\\rceil"), ("\\langle", "\\rangle")):
        for body in TALL:
            a = ink(r"\left%s\;%s\;\right%s" % (left, body, right), face)
            like = same_mark(last_mark(a), last_mark(a[:, ::-1]))          # a closing mark is the opening one in a mirror
            if like < .8:                                                  # ")" was drawn "!", "}" as ")", "⌋" as "%"
                wrong.append((right, body, round(like, 2)))
    check("tall brackets close as they open ({})".format(face), not wrong, wrong)
for face in ("cm", "stix", "stixsans", "dejavusans"):
    for latex in ("x", r"E = mc^2", [r"a = b", r"\sum_{i=1}^{N} x_i = \dfrac{a}{b} + c + d + e"]):
        a = ink(latex, face)
        cols = a.any(axis=0).nonzero()[0]
        check("the picture is as wide as the formula ({}, {})".format(face, latex), cols[0] < 12 and a.shape[1] - cols[-1] < 12, (a.shape, cols[0], cols[-1]))
check("and one line is always as tall, so a given height sets every formula in one size", ink("x", "cm").shape[0] == ink(r"E = mc^2", "cm").shape[0])
try:
    ink(r"\ ", "cm")
    check("a formula with nothing to draw is an error", False)
except ValueError as e:
    check("a formula with nothing to draw is an error", "empty" in str(e), e)

om = dk.latex_to_omml(r"\frac{b-a}{2} - x^{-1} \mathrm{T1-w}")
check("so it is in an editable equation", om.count("\u2212") == 3 and "T1-w" in om, om[-400:])
check("the notes target is stated in the deck's language", "characters" in ctt.notes_target(20, 15, True)
      and "words" in ctt.notes_target(20, 15, False))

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
