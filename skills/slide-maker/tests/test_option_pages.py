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
check(len(op.complete([{"vl": "nope"}, {"dna": "nope"}, {"name": "q"}])[1]) == 3, "an unknown name, and a token without its fields, are each named")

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
(td / "steps_only.py").write_text('''import deckkit as dk
def steps(s, w, k):
    x, y, wide, high = k.frame(s, title=w["title"])
    for i, (head, line) in enumerate(w["items"]):
        dk.disc(s, x + i * 2.5, y + 0.4, 0.5, fill="A32018")
        k.text(s, x + i * 2.5, y + 1.1, 2.3, 0.5, head, 20)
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
_, notes = build(dict(vl.direction("broadsheet"), draw="steps_only.py"))
check(notes == [], "a template with one page drawn on it builds: {}".format(notes))
_, notes = build(dict(vl.direction("broadsheet"), draw="forgets.py"))
check(any("not on the page" in n and "Float out" in n for n in notes), "words left off a drawn page are named: {}".format(notes))
for d, words, size in (({"dna": "swiss"}, ZH, (13.333, 7.5)), (dict(DRAWN, name="Quiet", font_display="Georgia"), ZH, (7.5, 13.333)),
                       ({"vl": "tally"}, WORDS, (10, 7.5))):
    pptx, notes = build(op.complete([d])[0][0], words, size)
    n = len(list(Presentation(str(pptx)).slides))
    check(notes == [] and n == len(op.pages_of(words)), "{} builds {} pages at {}: {}".format(d, n, size, notes))

# 3. both hand-off gates read the record
real = lambda made, **kw: dict({"made": made, "files": ["pages/A-1.jpg"], "faults": []}, **kw)      # noqa: E731
drawn, quiet = dict(DRAWN, draw="doors.py"), dict(DRAWN, name="Quiet")
check(dd.pages_fault([dict(drawn, pages=real("drawn")), dict(quiet, pages=real("plain"))]) is None, "a set built as real pages passes")
check("drawn for this topic" in (dd.pages_fault([dict(quiet, pages=real("plain"))]) or ""), "a set with nothing drawn does not")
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
real_icu, lw._icu = lw._icu, lambda: None
lw.word_starts.cache_clear()
check(lw.faulty(["海水涨到三", "米的那一夜"]) and lw.choose("海水涨到三米的那一夜", 2, unit, 8), "without ICU the grammar rules still hold")
lw._icu = real_icu
lw.word_starts.cache_clear()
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
check(axis(["Station " + c for c in "abcdefghijklmnop"]) == [] and axis([str(y) for y in range(2012, 2024)]) == [] and axis(times, "bar") == [],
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

for f_ in fails:
    print("FAIL", f_)
if fails:
    raise SystemExit(1)
print("[test_option_pages] ok")
