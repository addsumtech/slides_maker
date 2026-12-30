#!/usr/bin/env python3
"""The direction options are REAL slides, at least one of them drawn for the topic (the user, 2026-12-24: the invented option
was a motif on generic boxes, so it always looked weaker than a ready-made template). Held here: the inputs are checked in
one go, an option that is only boxes is named, a drawn one and a template with a drawn page build, both hand-off gates read the
record — and the faults the first real pages showed: titles cut inside words, long axes in shreds, line names on one another."""
from __future__ import annotations
import _hermetic  # noqa: F401,E402 — never read the user's own taste.md / taste ledger
import contextlib, io, json, shutil, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
fails: list[str] = []


def check(cond, msg):
    if not cond:
        fails.append(msg)


import deckkit as dk
import directions_diversity as dd
import line_words as lw
import option_pages as op
import scene as sc
import visual_languages as vl
from pptx.oxml.ns import qn

WORDS = {"title": "The night the doors swung shut", "subtitle": "How a storm-surge barrier works",
         "points": {"title": "Most days you would not notice it", "items": [["Ships pass", "The doors rest in docks"], ["It shuts by itself", "No one gives the order"],
                                                                            ["It turns on one joint", "Each door hangs on two arms"]]},
         "steps": {"title": "Shutting it takes four moves", "items": [["Warn", "Every ship is told"], ["Stop", "The channel is empty"],
                                                                      ["Float out", "The doors swing"], ["Sink", "Water lets them down"]]},
         "chart": {"title": "The water rises twice a day", "categories": ["00", "06", "12", "18", "24"],
                   "series": [["Outside", [0.4, 0.6, 0.9, 3.1, 0.8]], ["Inside", [0.4, 0.6, 0.8, 2.1, 1.0]]], "takeaway": "The evening is highest", "sample": True}}
ZH = {"title": "海水涨到三米的那一夜", "subtitle": "一座挡潮闸怎样关上",
      "points": {"title": "平时你注意不到它，要紧时它自己关门", "items": [["平时不挡船", "门停在船坞里"], ["到三米自动关", "没有人下命令"]]},
      "steps": {"title": "关上它，要从四小时前开始", "items": [["提前 4 小时", "通知船只"], ["用半小时", "门浮起来"], ["再用两小时", "沉到河底"]]}}
NUM = dict(ZH, points=dict(ZH["points"], icons=[]))                            # the user wants no icons: numbers stand there
DRAWN = {"name": "Doors", "bg": "#F6F5F0", "ink": "#1F2E35", "accent": "#2E7C93", "font_display": "Arial", "font_body": "Arial",
         "cover": "low-left", "skeleton": "full-bleed"}

# 1. the inputs: everything wrong, in one go
check(op.word_faults(WORDS) == [] and op.word_faults(ZH) == [], "good words pass, with or without a chart")
bad = op.word_faults({"title": "x", "steps": {"title": "s", "items": [["a", "b"]]}, "chart": {"title": "c", "categories": ["1", "2"], "series": [["n", [1]]]}})
check(len(bad) >= 5 and any("subtitle" in b for b in bad) and any("points" in b for b in bad) and any("takes 3 to 5" in b for b in bad)
      and any("one value per category" in b for b in bad), "every fault of words.json at once: {}".format(bad))
check(any("source" in b for b in op.word_faults(dict(WORDS, chart=dict(WORDS["chart"], sample=False)))), "figures need a source, or say they are a sample")
ds, wrong = op.complete([{"vl": "broadsheet"}, {"dna": "swiss", "name": "Mine"}])
check(not wrong and ds[0]["bg"] and ds[1]["name"] == "Mine" and ds[1]["bg"], "a ready-made option needs only its name: {} {}".format(wrong, [d.get("name") for d in ds]))
check(len(json.dumps(ds)) < 5000, "and the list stays small enough to read: {}".format(len(json.dumps(ds))))
check(len(op.complete([{"vl": "nope"}, {"dna": "nope"}, {"name": "q"}])[1]) == 3, "an unknown name, and a token without its fields, are each named")
ds, wrong = op.complete([dict(DRAWN, bg="F6F5F0", accents=["2E7C93", "#D9602B"])])
check(not wrong and ds[0]["bg"] == "#F6F5F0" and ds[0]["accents"] == ["#2E7C93", "#D9602B"], "a colour without its # is the same colour: {}".format(ds))
check("#RRGGBB" in "".join(op.complete([dict(DRAWN, accent="navy")])[1]), "a colour that is no hex is named, with the notation")

# 2. drawn, or only said to be
td = Path(tempfile.mkdtemp())
(td / "words.json").write_text(json.dumps(WORDS), encoding="utf-8")
shutil.copy(ROOT / "references/examples/option_drawn_example.py", td / "doors.py")
(td / "boxes.py").write_text('''import deckkit as dk
def page(s, w):
    dk.text(s, 1, 0.7, 11, 1, [[(w["title"], 32, dk.DEEP, True, False)]])
    for i, (head, line) in enumerate(w.get("items", []) if isinstance(w.get("items"), list) else []):
        dk.box(s, 1 + 3 * i, 2, 2.8, 3, fill="EEEEEE")
        dk.text(s, 1.1 + 3 * i, 2.2, 2.6, 1, [[(head, 20, dk.DEEP, True, False)]])
cover = points = steps = chart = page
''', encoding="utf-8")
(td / "stamps.py").write_text('''import deckkit as dk
import native_art as na
def page(s, w):
    dk.text(s, 1, 0.7, 11, 1, [[(w["title"], 32, dk.DEEP, True, False)]])
    for i, (head, line) in enumerate(w["items"] if isinstance(w.get("items"), list) else [(w.get("subtitle") or w["takeaway"], "")]):
        na.poly(s, [(9, 2 + i), (9.5, 1.6 + i), (10, 2 + i), (9.9, 2.4 + i), (9.5, 2.6 + i), (9.1, 2.4 + i)], fill="8FA878")
        dk.text(s, 1, 2 + i, 7, .8, [[(head + " " + line, 18, dk.DEEP, False, False)]])
cover = points = steps = chart = page
''', encoding="utf-8")
(td / "steps_only.py").write_text('''import math
import native_art as na
def steps(s, w, k):
    x, y, wide, high = k.frame(s, title=w["title"])
    for i, (head, line) in enumerate(w["items"]):                       # a leaf that opens
        r = 1.35
        na.poly(s, [(x + 1.35 + i * 2.8 + r * math.sin(t / 8 * math.pi) * (.55 + .15 * i), y + 1.4 - r * math.cos(t / 8 * math.pi)) for t in range(16)], fill="A32018")
        k.text(s, x + i * 2.8, y + 2.9, 2.6, 0.5, head, 20)
''', encoding="utf-8")
(td / "cards.py").write_text('''import math
import deckkit as dk
import native_art as na
def card(x, y, w, h, r=.12):
    return [(cx + r * math.cos(math.radians(a + 30 * j)), cy + r * math.sin(math.radians(a + 30 * j))) for cx, cy, a in
            ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)) for j in range(4)]
def page(s, w):
    dk.text(s, 1, 0.5, 11, 1, [[(w["title"], 32, dk.DEEP, True, False)]])
    for i, (head, line) in enumerate(w["items"] if isinstance(w.get("items"), list) else [(w.get("subtitle") or w["takeaway"], "")]):
        na.poly(s, card(1 + 2.9 * i, 1.8, 2.7, 3.6), fill="E0703A")
        na.poly(s, card(1.3 + 2.9 * i, 2.4, 1.9, 1), fill="FFFFFF")
        dk.text(s, 1 + 2.9 * i, 5.6, 2.7, .8, [[(head, 18, dk.DEEP, False, False)]])
cover = points = steps = chart = page
''', encoding="utf-8")
(td / "forgets.py").write_text((td / "steps_only.py").read_text().replace("head, 20", "'step', 20"), encoding="utf-8")


def build(d, words=WORDS, size=(13.333, 7.5)):
    out = Path(tempfile.mkdtemp())
    (td / "words.json").write_text(json.dumps(words), encoding="utf-8")
    (td / "directions.json").write_text(json.dumps([d]), encoding="utf-8")
    with contextlib.redirect_stdout(io.StringIO()):
        op.build_one(td, 0, out, size)
    return out / "option.pptx", json.loads((out / "notes.json").read_text(encoding="utf-8"))


from pptx import Presentation
pptx, notes = build(dict(DRAWN, draw="doors.py"))
check(notes == [] and len(Presentation(str(pptx)).slides) == 4, "the worked example is a drawn option without a fault: {}".format(notes))
_, notes = build(dict(DRAWN, draw="boxes.py"))
check(any("no drawing" in n for n in notes), "boxes and words are not a drawing: {}".format(notes))
_, notes = build(dict(DRAWN, draw="stamps.py"))
check(any("the drawing is small" in n and "cover" in n and "steps" in n for n in notes), "a drawing the size of a stamp is named: {}".format(notes))
_, notes = build(dict(DRAWN, draw="cards.py"))
check(any("no drawing on cover" in n for n in notes) and any("the same picture stands beside every item" in n and "points and steps" in n for n in notes),
      "a card with rounded corners is a card, and one picture four times says nothing: {}".format(notes))
_, notes = build(dict(vl.direction("broadsheet"), draw="steps_only.py"))
check(notes == [], "a template with one page drawn on it builds: {}".format(notes))
_, notes = build(dict(vl.direction("broadsheet"), draw="forgets.py"))
check(any("not on the page" in n and "Float out" in n for n in notes), "words left off a drawn page are named: {}".format(notes))
for d, words, size in (({"dna": "swiss"}, ZH, (13.333, 7.5)), ({"name": "Structured", "rationale": "r", "accent": "2E7C93"}, NUM, (7.5, 13.333)),
                       ({"vl": "tally"}, WORDS, (10, 7.5))):
    pptx, notes = build(op.complete([d])[0][0], words, size)
    n = len(list(Presentation(str(pptx)).slides))
    check(notes == [] and n == len(op.pages_of(words)), "{} builds {} pages at {}: {}".format(d, n, size, notes))

# the structured option: one icon and one colour per point, kept from the cover to the points page
from PIL import Image
png = td / "i.png"
Image.new("RGBA", (64, 64), (255, 255, 255, 255)).save(png)
plain_token = op.complete([{"name": "Structured", "rationale": "r", "accent": "#7A4E9E"}])
check(plain_token[1] == [] and op.kind(plain_token[0][0]) == "structured", "a name and an accent are enough: {}".format(plain_token[1]))
import presets
alike = [n for key, names in (("vl", vl.LANGS), ("dna", presets.PRESETS)) for n in names
         if dd.check(op.complete([{key: n}, dict(plain_token[0][0])])[0])["flagged"]]
# one brand colour, two decks: the page drawn for the topic and the structured one; a second plain one in it is a recolouring
ours = plain_token[0][0]
drawn = dict(ours, name="Drawn", draw="x.py", cover="low-left", skeleton="full-bleed")
check(not dd.check([drawn, ours])["flagged"] and dd.check([dict(drawn, draw=None), ours])["flagged"]
      and dd.check([dict(ours, name="Same", draw="x.py"), ours])["flagged"], "a drawn option may share the brand colour, a recolouring may not")
check(alike == [], "it can stand beside every ready-made look: {}".format(alike))
icons = dict(ZH, points=dict(ZH["points"], icons=[str(png)] * len(ZH["points"]["items"])))
pptx, notes = build(plain_token[0][0], icons)
slides = list(Presentation(str(pptx)).slides)
fills = [[str(x.fill.fore_color.rgb) for x in s.shapes if x.shape_type == 1 and x.width > 1800000 and x.height > 900000] for s in slides[:2]]
n = len(ZH["points"]["items"])
check(notes == [] and all(sum(x.shape_type == 13 for x in s.shapes) == n for s in slides[:2]), "an icon for every point, on both pages: {}".format(notes))
check(fills[0] == fills[1] and len(set(fills[0])) == n, "each point keeps a colour of its own from page to page: {}".format(fills))
_, notes = build(plain_token[0][0], ZH)
check(any("icons" in x for x in notes), "words without icons are named: {}".format(notes))
_, notes = build(plain_token[0][0], dict(ZH, points=dict(ZH["points"], icons=[str(png)])))
check(any("1 icons for" in x for x in notes), "and a wrong number of them: {}".format(notes))
import icons as icon_lib
from urllib.error import HTTPError, URLError
keep = icon_lib.icon_png
for cause, faults in ((HTTPError("u", 404, "Not Found", None, None), True), (URLError("offline"), False)):
    def gone(*_a, _cause=cause, **_k):
        raise RuntimeError("could not fetch") from _cause
    icon_lib.icon_png = gone
    _, notes = build(plain_token[0][0], icons)
    check(bool(notes) is faults, "a name nobody has is a fault, no network is not: {}".format(notes))
icon_lib.icon_png = keep
dark, _ = build(dict(plain_token[0][0], bg="#16202A", ink="#F3F1EA"), dict(NUM, chart=WORDS["chart"]))
ch = next(x.chart for s in Presentation(str(dark)).slides for x in s.shapes if x.has_chart)
check(sum(ch.category_axis.tick_labels.font.color.rgb) > 500, "a chart on a dark ground has light labels")

pptx, _ = build(vl.direction("wayfinding"), dict(ZH, subtitle="工单量、三类高频问题与一张工单的处理路径"))
sub_ = [[p.text for p in x.text_frame.paragraphs] for x in Presentation(str(pptx)).slides[0].shapes if x.has_text_frame and "工单量" in x.text_frame.text]
check(sub_ and all(p != ["工单量、", "三类高频问题与一张工单的处理路径"] for p in sub_), "nor on a cover's sign: {}".format(sub_))
for d in ({"vl": "tally"}, {"dna": "swiss"}):
    pptx, _ = build(op.complete([d])[0][0], dict(WORDS, chart=dict(WORDS["chart"], series=[["Tickets", [1680, 1720, 1730, 2610, 1840]]])))
    ch = next(x.chart for s in Presentation(str(pptx)).slides for x in s.shapes if x.has_chart)
    check("#,##0" in ch._chartSpace.xml, "thousands carry their separator ({})".format(d))

# 3. both hand-off gates read the record
real = lambda made, **kw: dict({"made": made, "files": ["pages/A-1.jpg"], "faults": []}, **kw)      # noqa: E731
drawn, quiet = dict(DRAWN, draw="doors.py"), dict(DRAWN, name="Quiet")
check(dd.pages_fault([dict(drawn, pages=real("drawn")), dict(quiet, pages=real("plain"))]) is None, "a set built as real pages passes")
check("drawn for this topic" in (dd.pages_fault([dict(quiet, pages=real("plain"))]) or ""), "a set with nothing drawn does not")
on_look = dict(vl.direction("broadsheet"), draw="steps_only.py")
check(dd.pages_fault([dict(on_look, pages=real("language", drawn=True)), dict(quiet, pages=real("plain"))]) is None and not dd.check([on_look, quiet])["no_bespoke"],
      "pages drawn for the topic on a ready-made look count")
check("drawn for this topic" in (dd.pages_fault([dict(vl.direction("broadsheet"), pages=real("language"))]) or ""), "the look alone does not")
check("Quiet" in (dd.pages_fault([dict(drawn, pages=real("drawn")), quiet]) or ""), "nor one shown half in sketches")
check("no drawing" in (dd.pages_fault([dict(drawn, pages=real("drawn", faults=["no drawing"]))]) or ""), "nor one shown with a printed fault")
for f in ("render_deck.py", "codex_delivery_gate.py"):
    check("pages_fault(" in (ROOT / "scripts" / f).read_text(encoding="utf-8"), f + " holds it")

# 4. a heading breaks between its words
unit = lambda s: sum(1.0 if ord(c) > 0x2E7F else 0.55 for c in s)                                  # noqa: E731
check(lw.faulty(["海水涨到三", "米的那一夜"]) and lw.faulty(["海水涨到三米", "的那一夜"]) and not lw.faulty(["海水涨到", "三米的那一夜"]),
      "a number keeps its unit and a line does not start with a particle")
got = lw.choose("海水涨到三米的那一夜", 2, unit, 8)
check(got and "".join(got) == "海水涨到三米的那一夜" and not lw.faulty(got), "two whole-word lines: {}".format(got))
if lw.word_starts("鹿特丹市区"):
    check(lw.faulty(["北京的人", "工智能大会"]), "with ICU a cut word is seen")
    japanese = {("提出書類がそろっているか、提出期限を守っているか", 12): ["提出書類が", "そろっているか、", "提出期限を守っているか"],
                ("相談先が分からず、救急外来に来てしまう。", 9): ["相談先が分からず、", "救急外来に", "来てしまう。"],
                ("お客様からのお問い合わせに答える窓口", 8): ["お客様からの", "お問い合わせに", "答える窓口"],
                ("データベースの移行に必要な作業をまとめて確認してください", 7): ["データベースの", "移行に必要な", "作業をまとめて", "確認して", "ください"]}
    import display_type
    real, display_type.line_width = display_type.line_width, lambda s, *a, **k: len(s)
    for (words, wide), want in japanese.items():
        check(lw.fit(words, wide / .98, 20, "x") == want, "Japanese breaks before a phrase, not inside one: {}".format(lw.fit(words, wide / .98, 20, "x")))
    display_type.line_width = real
real_icu, lw._icu = lw._icu, lambda: None
lw.word_starts.cache_clear()
check(lw.faulty(["海水涨到三", "米的那一夜"]) and lw.choose("海水涨到三米的那一夜", 2, unit, 8), "without ICU the grammar rules still hold")
lw._icu = real_icu
lw.word_starts.cache_clear()
got = lw.choose("工单量、三类高频问题与一张工单的处理路径", 2, unit, 17)
check(got and len(got[0]) > 5 and not lw.faulty(got), "a comma after three characters does not make a line of its own: {}".format(got))
got = lw.choose("退款到哪了 · 怎么换套餐 · 为什么被退出登录", 3, unit, 12)
check(got and not any(ln.startswith("·") for ln in got), "a dot between phrases does not start a line: {}".format(got))
check(lw.choose("关上它，要从四小时前开始", 2, unit, 9) == ["关上它，", "要从四小时前开始"], "a clause of its own still does")
own = ["为什么每条街道都值得拥有一个修理自己物品的地方，", "而不是随手扔掉"]
check(lw.stub(["工单量、", "三类高频问题与一张工单的处理路径"]) and lw.stub(["把门打开，", "来的人自然会告诉你这条街真正缺少的东西是什么。"]),
      "a short first line is a stub")
check(not lw.stub(own) and lw.stub(own, last=True), "a short last clause is a line of its own, unless the caller says no")
import vl_native2 as v2
for look in ("chalkboard", "wayfinding", "vinyl"):
    pt = []
    for words in ("来的人自然会告诉你这条街真正缺少的东西是什么，而不是价格。", "来的人自然会告诉你这条街真正缺少的东西是什么样的而不是价格。"):
        k = vl.use(look, dk.blank_deck(13.333, 7.5))
        s = k.new_slide()
        k.quote(s, quote=words, attribution="志愿者手册")
        pt.append(max(r.font.size.pt for x in s.shapes if x.has_text_frame for p in x.text_frame.paragraphs for r in p.runs if r.font.size))
    check(pt[0] > 0.8 * pt[1], "{}: a quote is not shrunk to give its last clause a line of its own ({})".format(look, pt))
    t_, z_ = v2._clause_break(k, "title", "".join(own), 11.0, {"title": 40})
    check(t_.split("\n") == own, "{}: a title breaks at its last clause ({})".format(look, t_))
check(lw.choose("internationalisation", 2, unit, 6) is None, "a Latin word is never cut")
check(" ".join(lw.fit("How the harbour closed in one night", 4.0, 40, "Arial", bold=True)) == "How the harbour closed in one night",
      "fit() returns the same words in lines")

# 5. charts: a long sequence is thinned, names never; two series never share a colour; names at line ends stand apart
prs = dk.blank_deck(13.333, 7.5)


def axis(cats, kind="line", w=11.0):
    ch = dk.native_chart(dk.add_slide(prs), 1, 1, w, 4, cats, [("a", list(range(len(cats))))], kind=kind, smooth=False)
    return [e.get("val") for e in ch.category_axis._element.findall(qn("c:tickLblSkip"))]


times = ["{:02d}:{:02d}".format(h, m) for h in range(24) for m in (0, 30)]
check(axis(times) and int(axis(times)[0]) >= 2, "forty-eight clock times are thinned: {}".format(axis(times)))
check(axis(["Station " + c for c in "abcdefghijklmnop"]) == [] and axis([str(y) for y in range(2012, 2024)]) == [] and axis(times, "bar") in ([], ["1"]),
      "names, a dozen years and the rows of a bar chart keep every label")
dk.set_palette(accents=["E2231A"])
ch = dk.native_chart(dk.add_slide(prs), 1, 1, 8, 4, ["1", "2"], [("a", [1, 2]), ("b", [2, 1])], kind="line")
cols = [str(s.format.line.color.rgb) for s in ch.series]
check(cols[0] != cols[1], "a register with one accent still tells two series apart: {}".format(cols))
prs = dk.blank_deck(13.333, 7.5)
k = vl.use("calendar", prs)
s = k.new_slide()
k.chart(s, title="t", categories=[str(y) for y in range(2010, 2020)], series=[("North", list(range(1, 11))), ("South", [10.2 - 0.02 * i for i in range(10)])], lead=0)
ch = next(x for x in s.shapes if x.has_chart).chart
off = [float(e.get("val")) for e in ch._chartSpace.xpath(".//c:dLbl/c:layout/c:manualLayout/c:y")]
check(len(off) == 2 and off[0] * off[1] < 0, "lines that end together have their names moved apart, one each way: {}".format(off))

# 6. scene.World draws any outline, cut at the window
s = dk.add_slide(prs)
w = sc.World()
w.poly("leaf", [(-5, 0), (5, -4), (15, 0), (5, 4)], fill="8FA878", bleed=True)
w.shoot(s, cx=5, cy=0, view_w=10, window=(2, 1, 6, 3))
box = s.shapes[-1]
x0, y0, x1, y1 = (v / 914400.0 for v in (box.left, box.top, box.left + box.width, box.top + box.height))
check(x0 >= 1.99 and y0 >= 0.99 and x1 <= 8.01 and y1 <= 4.01 and x1 - x0 > 5.9, "the outline fills the window and stays in it: {}".format((x0, y0, x1, y1)))


def disc_world(x):
    w = sc.World()
    w.rect("sky", -100, -100, 300, 300, fill="DDE6CF", bleed=True)
    w.disc("ball", x, 0, 2, fill="D9602B")
    return w


cam = sc.fit([disc_world(0), disc_world(8)], (5, 5), margin=.1)
check(abs(cam["cx"] - 5) < 1e-6 and abs(cam["view_w"] - 12.5) < 1e-6, "one camera holds every state, and the ground does not count: {}".format(cam))
check(sc.fit(disc_world(0), (5, 5), only="sky", margin=0)["view_w"] == 300, "only= names the parts to hold")
try:
    sc.fit(disc_world(0), (5, 5), only="moon")
    check(False, "a part that is not there is an error")
except ValueError as e:
    check("moon" in str(e), "and says which: {}".format(e))
for part, tx, ty, side in (((9, 1), 1, 3, "right"), ((1, 1), 10, 3, "left"), ((1, 1), 5.6, 6, "above"), ((1, 1), 5.6, .4, "below")):
    s = dk.add_slide(prs)
    T = disc_world(0).shoot(s, cx=1, cy=1, view_w=13.333)
    sc.callout(s, T, part, tx, ty, "The ball", "What it is", size=22, w=2.4)
    ln = next(x for x in s.shapes if "<p:cxnSp" in x._element.xml)
    bx, by = ln.begin_x / 914400.0, ln.begin_y / 914400.0
    ok = {"right": tx + .8 < bx < tx + 2.4, "left": bx < tx, "above": by < ty, "below": by > ty + .4}[side]
    check(ok and abs(ln.end_x / 914400.0 - T(*part)[0]) < .01, "the leader leaves the words on the side of its part ({}): {}".format(side, (bx, by)))

# 7. a new option is listed, and a preset claims nothing about the document
nd = Path(tempfile.mkdtemp()) / "_directions"
with contextlib.redirect_stdout(io.StringIO()) as said:
    check(op.start(nd, "Tide gauge") == 0 and op.start(nd, "Tide gauge") == 2, "--new writes once and never overwrites")
ds = json.loads((nd / "directions.json").read_text(encoding="utf-8"))
check(len(ds) == 1 and ds[0]["draw"] == "tide_gauge.py" and op.complete(ds)[1] == [] and "words.json" in said.getvalue(), "--new lists the option: {}".format(ds))
kit = {"__file__": str(nd / "tide_gauge.py")}
exec(compile((nd / "tide_gauge.py").read_text(encoding="utf-8"), "tide_gauge.py", "exec"), kit)
check(all(n in kit for n in ("icons", "random", "HERE", "na", "sc")) and kit["HERE"] == nd, "the file --new writes runs, and has at hand what its kit names")
with contextlib.redirect_stdout(io.StringIO()):
    check(op.start(nd, "Front page", "broadsheet") == 0 and op.start(nd, "Lost", "nope") == 2, "--on starts pages on a ready-made look, and knows its names")
ds = json.loads((nd / "directions.json").read_text(encoding="utf-8"))
check(len(ds) == 2 and ds[1]["vl"] == "broadsheet" and ds[1]["name"] == "Front page" and not (nd / "lost.py").exists(), "and lists it: {}".format(ds[-1]))
code = (nd / "front_page.py").read_text(encoding="utf-8")
(td / "front_page.py").write_text(code.replace('raise NotImplementedError("draw the thing the steps happen to")', """import math
    w.poly("leaf", [(math.sin(t / 8 * math.pi) * (4 + step), -9 * math.cos(t / 8 * math.pi)) for t in range(16)], fill=lead, line=ink)
    return w"""), encoding="utf-8")
_, notes = build(dict(ds[1]))
check(notes == [], "its steps page works as soon as the thing is drawn: {}".format(notes))
pptx, _ = build(op.complete([{"dna": "consulting"}])[0][0])
check("CONFIDENTIAL" not in "".join(x.text_frame.text for s in Presentation(str(pptx)).slides for x in s.shapes if x.has_text_frame), "nobody said it was confidential")
pptx, _ = build(op.complete([{"vl": "herbarium"}])[0][0], dict(ZH, chart=dict(WORDS["chart"], title="水位一天涨两次")))
plates = [x.text_frame.text for s in Presentation(str(pptx)).slides for x in s.shapes if x.has_text_frame and ("PL." in x.text_frame.text or "图版" in x.text_frame.text)]
check(len(plates) == 4 and all("图版" in p for p in plates), "a Chinese deck's plate numbers are Chinese on every page: {}".format(plates))

# 8. the user has named the look: one option, and nothing to compare it with
one, _ = op.complete([{"name": "Structured", "accent": "#2F5BD0"}])
check(dd.set_faults(dd.check(one), one, "none") == [], "one direction is no set: {}".format(dd.set_faults(dd.check(one), one, "none")))
two, _ = op.complete([{"name": "Structured", "accent": "#2F5BD0"}, {"dna": "swiss"}])
check(len(dd.set_faults(dd.check(two), two, "none")) >= 2, "two are, and are held to all of it")
for spec in ({"name": "Structured", "accent": "#2F5BD0"}, {"dna": "consulting"}, {"vl": "journal"}):
    solo = Path(tempfile.mkdtemp())
    fit = {"language": "none", "nearest": "tally", "why": "the user named another look"}
    (solo / "words.json").write_text(json.dumps(dict(WORDS, points=dict(WORDS["points"], icons=[]), native_fit=fit)), encoding="utf-8")
    (solo / "directions.json").write_text(json.dumps([spec]), encoding="utf-8")
    with contextlib.redirect_stdout(io.StringIO()) as said:
        code = op.main([str(solo), "--images", "none"])
    said = said.getvalue()
    if code == 1 and "LibreOffice is not installed" in said:
        break
    check(code == 0 and "✗" not in said and "user supplied the look" in said and "file://" in said, "a look the user named is shown, with what to record ({}): {} {}".format(spec, code, said[-900:]))
    check(json.loads((solo / "directions.json").read_text(encoding="utf-8"))[0]["pages"]["native_fit"] == fit, "what words.json says about the ready-made looks is left with the options, where both gates read it")

for f_ in fails:
    print("FAIL", f_)
if fails:
    raise SystemExit(1)
print("[test_option_pages] ok")
