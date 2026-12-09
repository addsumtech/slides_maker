#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""design_plan_record.py — the art director's Design plan is a FILE the gate re-reads, not a summary.

Measured 2026-11-07: in eight real runs of the current skill not one opened agents/slide-design.md —
the agents typed the design_plan fields themselves — while three of four runs of the older skill read
it, and the older skill won a blind design comparison on three or four of four briefs. The gate
already required the fields; nothing required the art director. What this suite holds the script to:

  · a plan carrying slide-design.md's Output sections (English or Chinese headings) and its
    self-verify checks validates; one missing a section or most of the checks does not, by name;
  · `record` writes design_plan.plan_file (path · sha256 · dispatched) and keeps every other field;
  · the gate finds nothing wrong with a recorded, dispatched plan, and names the fault when the
    record is missing, the file changed after recording, or a self-authored plan has no allowed
    waiver category.

Run:  python3 tests/test_design_plan_record.py
"""
import _hermetic  # noqa: F401,E402
import json
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
SCRIPTS = HERE.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))
import design_plan_record as DPR  # noqa: E402

PASS, FAIL = [], []


def check(name, cond, detail=""):
    (PASS if cond else FAIL).append(name)
    print(("  ok   " if cond else "  FAIL ") + name + ("" if cond else "  %s" % (detail,)))


CHECKS = "\n".join("- **(%s)** passes — reason" % c for c in "abcdefghijklmnopqrs")
PLAN_EN = ("# Design plan\n\n### Design language\nconcept: a ledger\n\n### Deck rhythm\nquiet-loud-quiet\ngrounds: flips 4, 8 — the two turns of the argument\nhero: slide 6 — the 86% that the deck exists for\nheadlines: hero 3; none 7 — the claim and the number\nworld: none — no-physical-centre: a ledger has no place to film\n\n"
           "### Per-slide design\n| 1 | cover |\n\n### Form ledger + diversity gate\ncards: 2\n\n"
           "### Design self-verify\n" + CHECKS + "\n")
PLAN_ZH = ("# 设计方案\n\n## 设计语言\n概念：账本\n\n## 整体节奏\n静-响-静\n底色：翻转 5、9 — 两个转折\n高潮页：第 6 页 — 86%\n标题位置：hero 3；none 7 — 主张与数字\n世界：无 — no-physical-centre：账本没有可拍的地方\n\n## 逐页设计\n| 1 | 封面 |\n\n"
           "## 形式台账\n卡片 2\n\n## 设计自检\n" + CHECKS + "\n")

print("── validate")
check("an English plan with every Output section validates", DPR.validate(PLAN_EN) == [], DPR.validate(PLAN_EN))
check("a Chinese plan with every Output section validates", DPR.validate(PLAN_ZH) == [], DPR.validate(PLAN_ZH))
no_rhythm = PLAN_EN.replace("### Deck rhythm\nquiet-loud-quiet\ngrounds: flips 4, 8 — the two turns of the argument\nhero: slide 6 — the 86% that the deck exists for\nheadlines: hero 3; none 7 — the claim and the number\nworld: none — no-physical-centre: a ledger has no place to film\n\n", "")
check("a missing section is named", any("deck rhythm" in f.lower() for f in DPR.validate(no_rhythm)),
      DPR.validate(no_rhythm))
few = PLAN_EN.replace(CHECKS, "\n".join("- (%s) ok" % c for c in "abcde"))
check("a plan carrying 5 of the 19 self-verify checks is refused",
      any("self-verify" in f.lower() for f in DPR.validate(few)), DPR.validate(few))
check("an empty file is refused", DPR.validate("") != [])

print("── record + gate")
TMP = pathlib.Path(tempfile.mkdtemp(prefix="dpr-"))
deck = TMP / "deck"
deck.mkdir()
(deck / ".deck-gates.json").write_text(json.dumps({"design_plan": {"boldness": "bold", "palette": "p"}}),
                                       encoding="utf-8")
plan = TMP / "design-plan.md"
plan.write_text(PLAN_EN, encoding="utf-8")
r = subprocess.run([sys.executable, str(SCRIPTS / "design_plan_record.py"), str(plan), "--deck", str(deck),
                    "--dispatched"], capture_output=True, text=True)
g = json.loads((deck / ".deck-gates.json").read_text(encoding="utf-8"))
pf = (g.get("design_plan") or {}).get("plan_file") or {}
check("record exits 0", r.returncode == 0, r.stdout + r.stderr)
check("record writes path, sha256 and dispatched", pf.get("dispatched") is True and len(pf.get("sha256", "")) == 64
      and pf.get("path"), pf)
check("record keeps the other design_plan fields", g["design_plan"].get("boldness") == "bold")
check("gate: a recorded, dispatched plan has no fault", DPR.gate_faults(g["design_plan"], str(deck)) == [],
      DPR.gate_faults(g["design_plan"], str(deck)))
check("gate: no plan_file is a fault that says how to record one",
      any("design_plan_record.py" in f for f in DPR.gate_faults({"boldness": "x"}, str(deck))))
kept = deck / ".slide-maker" / "design-plan.md"
check("record keeps a copy of the plan inside the deck's hidden folder", kept.exists() and pf.get("path") ==
      ".slide-maker/design-plan.md", pf.get("path"))
plan.unlink()                         # the scratchpad copy is wiped (a real test build hit this, 2026-11-27)
check("gate: deleting the original plan file does not break the record", DPR.gate_faults(g["design_plan"], str(deck)) == [],
      DPR.gate_faults(g["design_plan"], str(deck)))
kept.write_text(PLAN_EN + "\nedited later\n", encoding="utf-8")
check("gate: a plan edited after recording is a fault",
      any("changed" in f for f in DPR.gate_faults(g["design_plan"], str(deck))))
kept.write_text(PLAN_EN, encoding="utf-8")
plan.write_text(PLAN_EN, encoding="utf-8")
self_auth = dict(g["design_plan"], plan_file=dict(pf, dispatched=False))
check("gate: a self-authored plan without an allowed waiver is a fault",
      any("no-dispatch-on-host" in f for f in DPR.gate_faults(self_auth, str(deck))))
ok_waiver = dict(g["design_plan"], plan_file=dict(pf, dispatched=False, waived="host has no subagent tool",
                                                   waived_category="no-dispatch-on-host"))
check("gate: a self-authored plan with no-dispatch-on-host + a reason passes",
      DPR.gate_faults(ok_waiver, str(deck)) == [], DPR.gate_faults(ok_waiver, str(deck)))
bad = subprocess.run([sys.executable, str(SCRIPTS / "design_plan_record.py"), str(TMP / "nope.md"), "--deck",
                      str(deck), "--dispatched"], capture_output=True, text=True)
check("record on a missing file is a clear error, not a traceback",
      bad.returncode != 0 and "Traceback" not in bad.stderr, bad.stderr[-300:])

print("── the ground plan (light/dark pacing)")
check("grounds: flips parsed", DPR.parse_grounds(PLAN_EN) == {"flips": [4, 8], "why": "the two turns of the argument"},
      DPR.parse_grounds(PLAN_EN))
check("底色：翻转 parsed", DPR.parse_grounds(PLAN_ZH).get("flips") == [5, 9], DPR.parse_grounds(PLAN_ZH))
single = PLAN_EN.replace("grounds: flips 4, 8 — the two turns of the argument",
                         "grounds: single — visual-language: the kit's paper is the look")
check("grounds: single with a category parsed", DPR.parse_grounds(single).get("single") == "visual-language",
      DPR.parse_grounds(single))
no_g = PLAN_EN.replace("grounds: flips 4, 8 — the two turns of the argument\n", "")
check("a plan with no grounds line is refused", any("grounds" in f for f in DPR.validate(no_g)), DPR.validate(no_g))
lone = PLAN_EN.replace("flips 4, 8", "flips 4")
check("a lone flip is refused (flips come as a family)", any("family" in f for f in DPR.validate(lone)),
      DPR.validate(lone))
badcat = PLAN_EN.replace("grounds: flips 4, 8 — the two turns of the argument", "grounds: single — easier: one ground")
check("single with an unknown category is refused", any("category" in f for f in DPR.validate(badcat)),
      DPR.validate(badcat))

from PIL import Image
rd = TMP / "render"
rd.mkdir()
for i in range(1, 11):
    Image.new("L", (96, 54), 20 if i in (4, 8) else 235).save(rd / ("slide%02d.png" % i))
check("built flips match the plan: no fault", DPR.ground_faults({"flips": [4, 8]}, str(rd)) == [],
      DPR.ground_faults({"flips": [4, 8]}, str(rd)))
f = DPR.ground_faults({"flips": [4, 6]}, str(rd))
check("a planned flip the deck does not carry is named", any("slide 6" in x for x in f), f)
check("single ground: nothing to measure", DPR.ground_faults({"single": "conservative"}, str(rd)) == [])
check("no renders: no fault (not checked)", DPR.ground_faults({"flips": [4, 8]}, str(TMP / "nowhere")) == [])
dd = TMP / "render-dark"                          # a dark deck (ground 0.10): white flips refused, a lifted tone passes
dd.mkdir()
for i in range(1, 11):
    Image.new("L", (96, 54), {4: 235, 8: 85, 9: 40}.get(i, 26)).save(dd / ("slide%02d.png" % i))
f = DPR.ground_faults({"flips": [4, 8]}, str(dd))
check("a dark deck's flip to near-white is refused, naming it", len(f) == 1 and "slide 4" in f[0] and "near-white" in f[0], f)
check("a dark deck's lifted mid-tone flip passes", DPR.ground_faults({"flips": [8]}, str(dd)) == [],
      DPR.ground_faults({"flips": [8]}, str(dd)))
f = DPR.ground_faults({"flips": [9]}, str(dd))
check("a dark deck's flip barely off its ground is not built", any("slide 9" in x and "not built" in x for x in f), f)
many = PLAN_EN.replace("grounds: flips 4, 8", "grounds: flips 3, 4, 6, 8")
check("more than three flips are refused", any("at most 3" in x for x in DPR.validate(many)), DPR.validate(many))

print("── the hero page (one moment of type drama)")
check("hero: slide parsed", DPR.parse_hero(PLAN_EN) == {"slide": 6, "why": "the 86% that the deck exists for"},
      DPR.parse_hero(PLAN_EN))
check("高潮页：第 N 页 parsed", DPR.parse_hero(PLAN_ZH).get("slide") == 6, DPR.parse_hero(PLAN_ZH))
no_h = PLAN_EN.replace("hero: slide 6 — the 86% that the deck exists for\n", "")
check("a plan with no hero line is refused", any("hero" in f for f in DPR.validate(no_h)), DPR.validate(no_h))
img = PLAN_EN.replace("hero: slide 6 — the 86% that the deck exists for", "hero: none — image-led: the mascot page carries it")
check("hero: none with an allowed category validates", DPR.validate(img) == [], DPR.validate(img))
bad_h = PLAN_EN.replace("hero: slide 6 — the 86% that the deck exists for", "hero: none — modest: no")
check("hero: none with an unknown category is refused", any("hero" in f for f in DPR.validate(bad_h)), DPR.validate(bad_h))

from pptx import Presentation
from pptx.util import Inches, Pt


def deck_with_tops(tops):
    pr = Presentation()
    for pt in tops:
        sl = pr.slides.add_slide(pr.slide_layouts[6])
        tb = sl.shapes.add_textbox(Inches(1), Inches(1), Inches(8), Inches(3))
        r = tb.text_frame.paragraphs[0].add_run()
        r.text, r.font.size = "x", Pt(pt)
    path = TMP / ("tops_%d.pptx" % len(list(TMP.glob("tops_*.pptx"))))
    pr.save(path)
    return str(path)


strong = deck_with_tops([60, 28, 28, 30, 28, 120, 28, 28, 40])
flat = deck_with_tops([44, 28, 28, 30, 28, 40, 28, 28, 40])
check("a hero page at 4x the deck's typical top size passes", DPR.hero_faults({"slide": 6}, strong) == [],
      DPR.hero_faults({"slide": 6}, strong))
f = DPR.hero_faults({"slide": 6}, flat)
check("a hero page barely bigger than the rest is named, with a target size", f and "slide 6" in f[0] and "pt" in f[0], f)
check("hero: none measures nothing", DPR.hero_faults({"none": "image-led"}, flat) == [])


from PIL import Image


def render_dir(colours, tag):
    d = TMP / ("hero_render_" + tag)
    d.mkdir(exist_ok=True)
    for i, (ground, field) in enumerate(colours, 1):
        im = Image.new("RGB", (960, 540), ground)
        if field:
            im.paste(field[0], (0, 0, int(960 * field[1]), 540))
        im.save(d / ("slide%02d.png" % i))
    return str(d)


CREAM, INK = (246, 240, 228), (40, 30, 30)
quiet = render_dir([(CREAM, ((200, 60, 40), 0.15))] * 5, "quiet")
painted = render_dir([(CREAM, ((200, 60, 40), 0.15))] * 2 + [(INK, None)] + [(CREAM, None)] * 2, "painted")
field = render_dir([(CREAM, None)] * 2 + [(CREAM, ((200, 60, 40), 0.7))] + [(CREAM, None)] * 2, "field")
f = DPR.hero_colour_faults({"slide": 3}, quiet)
check("a hero on the deck's own quiet ground is named, with the share it needs", f and "slide 3" in f[0] and "55%" in f[0], f)
check("a hero painted on a deep ground passes", DPR.hero_colour_faults({"slide": 3}, painted) == [])
check("a hero with a colour field over most of the page passes", DPR.hero_colour_faults({"slide": 3}, field) == [])
check("no renders, nothing measured", DPR.hero_colour_faults({"slide": 3}, str(TMP / "nowhere")) == [])
check("grounds: single — world is a decision the plan may take (one ground is fine)",
      "world" in DPR.SINGLE_GROUND and "evidence" in DPR.SINGLE_GROUND)

SELF = {"dispatched": False, "waived_category": "no-dispatch-on-host", "waived": "host cannot dispatch"}
check("no-dispatch-on-host with a critic review on record is a contradiction",
      "CAN" in DPR.dispatch_contradiction(SELF, {"verdict": "consent", "reviews": ["r1.json"]}))
check("no-dispatch-on-host with a critic loop that hit its cap is a contradiction",
      DPR.dispatch_contradiction(SELF, {"waived_category": "cap-reached-majors-open", "open": ["x"]}) != "")
check("no-dispatch-on-host with the critic also waived no-dispatch-on-host is consistent",
      DPR.dispatch_contradiction(SELF, {"waived_category": "no-dispatch-on-host", "inline_ran": True}) == "")
check("a dispatched plan is never a contradiction",
      DPR.dispatch_contradiction({"dispatched": True}, {"reviews": ["r1.json"]}) == "")

print("\n%d passed, %d failed" % (len(PASS), len(FAIL)))
sys.exit(1 if FAIL else 0)
