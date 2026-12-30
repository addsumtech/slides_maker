#!/usr/bin/env python3
"""An option made for the topic may be carried by a drawn thing, a picture, very large type or light over the whole page; no kind has a
reserved place (the user, 2026-12-30: a gala was offered a sports board, a conclusion strip and one drawn thing, because each kind
had its slot). Held here: every one of those routes passes the check that names slips and stamps, light goes onto drawn shapes, the page of one thing said
large, the names of Chinese options, candidates tried on in the user's words, and what a set of own options may not have in common."""
from __future__ import annotations
import _hermetic  # noqa: F401,E402 — never read the user's own taste.md / taste ledger
import contextlib, io, json, re, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
fails: list[str] = []


def check(cond, msg):
    if not cond:
        fails.append(msg)


import deckkit as dk
import lint_deck
import native_art as na
import option_brief
import option_pages as op
import scene as sc
import structured_pages as sp
from PIL import Image
from pptx import Presentation

WORDS = {"title": "同心向上，奔赴新程", "subtitle": "年会暨颁奖晚宴", "moment": {"title": "年度最佳团队", "line": "把不可能的日期变成可能"},
         "points": {"title": "今晚的三件大事", "items": [["回顾", "一起看看这一年"], ["颁奖", "为身边的人鼓掌"], ["抽奖", "好运留到最后"]], "icons": []},
         "steps": {"title": "今晚的流程", "items": [["入场", "签到合影"], ["开场", "致辞与回顾"], ["颁奖", "五个奖项"], ["抽奖", "三轮好运"]]}}
TOKEN = {"bg": "#14060A", "ink": "#FFF3DC", "accent": "#E8B04A", "font_display": "Arial", "font_body": "Arial", "cover": "low-left", "skeleton": "full-bleed"}
td = Path(tempfile.mkdtemp())
(td / "words.json").write_text(json.dumps(WORDS), encoding="utf-8")
Image.new("RGB", (1600, 900), (60, 20, 30)).save(td / "plate.jpg")
HEAD = '''import math, random
import deckkit as dk
import native_art as na
W, H = 13.333, 7.5
def setup(prs):
    dk.set_palette(deep="FFF3DC", mute="E9CFA0", font="Arial", display="Arial")
    dk.set_ground("14060A")
def lines(s, w, x, y, wide, big, ink="FFF3DC"):
    dk.text(s, x, y, wide, big / 72 * 1.5, [[(w["title"], big, dk._as_rgb(ink), True, False)]])
    for i, (a, b) in enumerate(w["items"] if isinstance(w.get("items"), list) else []):
        dk.text(s, x + 3.0 * i, 5.4, 2.8, .7, [[(a, 28, dk._as_rgb(ink), True, False)]])
'''
MODULES = {
    # very large type on strong colour, another field on every page
    "type": HEAD + '''
def page(s, w, c=[0]):
    c[0] += 1
    dk.slide_background(s, ("C8102E", "E8590C", "7A1FA2", "0B7285")[c[0] % 4])
    lines(s, w, .6, 1.2, 12.2, 96, "FFFFFF")
cover = moment = points = steps = page
''',
    # a picture made for the occasion, words on it
    "picture": HEAD + '''
from pathlib import Path
def page(s, w):
    dk.picture(s, str(Path(__file__).parent / "plate.jpg"), 0, 0, W, H, fit="cover", alt="")
    na.shade(dk.box(s, 0, 0, 8, H, fill="14060A"), na.haze("14060A", .8), 0)
    lines(s, w, .7, 1.4, 7, 60)
cover = moment = points = steps = page
''',
    # sparks over the whole page: many small marks, none of them a drawing
    "sparks": HEAD + '''
def page(s, w):
    r = random.Random(4)
    for _ in range(260):
        x, y, d = r.uniform(0, W - .1), r.uniform(0, 4.6), r.choice((.03, .05, .08))
        na.disc(s, x + d, y + d, d, r.choice(("FFD98A", "FF8A5B", "FFFFFF")))
    lines(s, w, .7, 4.4, 12, 44)
cover = moment = points = steps = page
''',
    # words on a coloured page and nothing else: still no option
    "slips": HEAD + '''
def page(s, w):
    dk.slide_background(s, "C8102E")
    lines(s, w, .7, .6, 12, 32, "FFFFFF")
    for i in range(3):
        dk.box(s, 1 + 4 * i, 2.4, 3.4, 2.2, fill="F6C667")
cover = moment = points = steps = page
''',
    # a handful of dots is no light show
    "dots": HEAD + '''
def page(s, w):
    for i in range(30):
        na.disc(s, .4 + .42 * i, .4, .1, "FFD98A")
    lines(s, w, .7, 1.6, 12, 32)
cover = moment = points = steps = page
'''}
for name, code in MODULES.items():
    (td / (name + ".py")).write_text(code, encoding="utf-8")


def build(d, words=WORDS, size=(13.333, 7.5)):
    out = Path(tempfile.mkdtemp())
    (td / "words.json").write_text(json.dumps(words), encoding="utf-8")
    (td / "directions.json").write_text(json.dumps([d]), encoding="utf-8")
    with contextlib.redirect_stdout(io.StringIO()):
        op.build_one(td, 0, out, size)
    return out / "option.pptx", json.loads((out / "notes.json").read_text(encoding="utf-8"))


# 1. what carries a page, and the slips that still carry nothing
made = {}
for name, way in (("type", "type"), ("picture", "picture"), ("sparks", "pattern"), ("slips", None), ("dots", None)):
    made[name], notes = build(dict(TOKEN, name=name, draw=name + ".py"))
    ways = [op.carried_by(s) for s in Presentation(str(made[name])).slides]
    nothing = [n for n in notes if "no drawing on" in n or "the drawing is small" in n]
    check(len(ways) == 4 and all((way in w) if way else not w for w in ways), "{}: measured as {}".format(name, ways))
    check(bool(nothing) is (way is None), "{}: {}".format(name, notes))
check(any("very large type" in n and "picture made" in n for n in build(dict(TOKEN, name="slips", draw="slips.py"))[1]), "the fault names the other ways out")

# 2. light: a fill may be stops, on the page and in a World, and a drawing without any is told so
prs = dk.blank_deck(13.333, 7.5)
s = dk.add_slide(prs)
w = sc.World()
w.rect("wall", 0, 0, 10, 5, fill=na.lit("B5121B"), bleed=True)
w.disc("medal", 2, 1, 2, fill=na.metal("D9A441"), angle=0)
w.poly("fold", na.curve((5, 1), (7, 0), (8, 3), (6, 4)), fill=na.haze("FFFFFF"))
w.poly("flat", [(1, 1), (2, 1), (2, 2)], fill="FFFFFF")
w.shoot(s, cx=5, cy=2.5, view_w=10)
check(["gradFill" in x._element.xml for x in s.shapes] == [True, True, True, False], "lit shapes carry their stops, a flat one stays flat")
pts = na.curve((0, 0), (1, 0), (2, 1), (2, 2), (2, 3), (1, 4), (0, 4))
check(pts[0] == (0, 0) and pts[24] == (2, 2) and pts[-1] == (0, 4) and len(pts) == 49, "a curve runs through its anchors: {}".format((pts[0], pts[24], pts[-1], len(pts))))
try:
    na.curve((0, 0), (1, 1), (2, 2))
    check(False, "an unfinished bend is an error")
except ValueError as e:
    check("three for every bend" in str(e), "and says how: {}".format(e))
dark, light = dk.blank_deck(13.333, 7.5), dk.blank_deck(13.333, 7.5)
for deck, fill in ((dark, "8FA878"), (light, na.lit("8FA878"))):
    p = dk.add_slide(deck)
    for i in range(24):
        na.poly(p, [(.2 + i * .5, 1), (.5 + i * .5, .6), (.6 + i * .5, 1.4)], fill=fill)
    deck.save(str(td / "leaves.pptx"))
    check(bool(op.unlit(td / "leaves.pptx")) is (deck is dark), "a drawing of flat shapes is named, a lit one is not")
from PIL import Image
shot, deck = td / "stage.png", dk.blank_deck(13.333, 7.5)
Image.effect_noise((1600, 900), 60).convert("RGB").save(shot)
for x, wide, focus in ((0, 13.333, (.5, .5)), (0, 13.333, (.5, .5)), (6.8, 6.533, (.8, .5)), (0, 2.0, (.5, .5)), (3, 2.0, (.5, .5))):
    dk.picture(dk.add_slide(deck), shot, x, 0, wide, 7.5 if wide > 2 else 1.125, fit="cover", focus=focus, alt="")      # a pathlib.Path is a path
deck.save(str(td / "views.pptx"))
check(op.same_view(td / "views.pptx") == [[1, 2]], "one view on two pages is named; another part of the picture, or a small one, is not: {}".format(op.same_view(td / "views.pptx")))

# 3. words across several fields are judged by none of them, and not by the page behind them
for cols, seen in ((["FF6B4A", "FFC93C", "FF7EB6", "35D0BA", "B79CFF"], False), ([], True), (["1E0E3F"], True),
                   (["1E0E3F"] * 3, True), (["FFC93C"] * 3, False)):
    prs = dk.blank_deck(13.333, 7.5)
    dk.set_ground("1E0E3F")
    s = dk.add_slide(prs)
    for i, c in enumerate(cols):
        dk.box(s, i * 13.333 / len(cols), 0, 13.333 / len(cols), 7.5, fill=c)
    dk.text(s, 1, 3, 11, 1.2, [[("Tonight we applaud ourselves", 60, dk._as_rgb("1E0E3F"), True, False)]])
    said = [f["text"] for f in sp.findings(prs) if "INVISIBLE" in f["text"]]
    check(bool(said) is seen, "{} fields behind dark words on a dark page: {}".format(len(cols), said))
dk.set_ground("FFFFFF")

# 4. the page of one thing said large: every kind of option has it, once, second; not every deck
for d in ({"vl": "starlit"}, {"vl": "poster"}, {"name": "S", "form": "report", "rationale": "r", "accent": "#B5121B"}, {"name": "S", "rationale": "r", "accent": "#F2C230", "bg": "#101820"},
          {"dna": "swiss"}):
    for size in ((13.333, 7.5), (7.5, 13.333)):
        pptx, notes = build(op.complete([d])[0][0], size=size)
        slides = list(Presentation(str(pptx)).slides)
        text = "".join(x.text_frame.text for x in slides[1].shapes if x.has_text_frame).replace("\n", "").replace("\v", "")
        big = max(r.font.size.pt for x in slides[1].shapes if x.has_text_frame for p in x.text_frame.paragraphs for r in p.runs if r.font.size)
        said = [f["text"][:120] for f in sp.findings(Presentation(str(pptx))) if f["slide"] == 2 and f["text"].startswith(("INVISIBLE", "LOW CONTRAST", "OVERFLOW", "OFF"))
                and "TEXT: '02'" not in f["text"]]                # a preset's own faint page numeral, on every page of it
        check(len(slides) == 4 and "年度最佳团队" in "".join(text.split()) and big >= 40 and notes == [] and said == [],
              "{} at {}: {} pages, {:g} pt, {} {}".format(d, size, len(slides), big, notes, said))
check(op.pages_of({k: v for k, v in WORDS.items() if k != "moment"}) == ["cover", "points", "steps"], "without the words there is no such page")
check(any("moment" in x for x in op.word_faults(dict(WORDS, moment="Prize"))) and op.word_faults(WORDS) == [], "its shape is checked: {}".format(op.word_faults(dict(WORDS, moment="Prize"))))
nav = build(op.complete([{"name": "S", "form": "sidebar", "rationale": "r", "accent": "#B5121B"}])[0][0],
            dict(WORDS, points=dict(WORDS["points"], nav="今晚"), steps=dict(WORDS["steps"], nav="流程")))[1]
check(not any("moment" in n for n in nav), "it is in no section, so a contents rail asks no name for it: {}".format(nav))

# figures still to come: bars of one length with a dash, no result to read
blank = dict(WORDS, chart={"title": "Days waiting", "categories": ["A", "B", "C"], "series": [["Days", [1, 1, 1]]], "sample": True})
for d in ({"vl": "tally"}, {"name": "S", "form": "brief", "rationale": "r", "accent": "#2F5BD0"}):
    pptx, notes = build(op.complete([d])[0][0], blank)
    xml = next(x.chart for s in Presentation(str(pptx)).slides for x in s.shapes if x.has_chart)._chartSpace.xml
    check(notes == [] and "\u2013" in xml, "{}: values to come print as a dash: {}".format(d, notes))
check(sp.value_fmt({"series": [["n", [3, 3]]]}) is None and sp.value_fmt({"sample": True, "series": [["n", [3, 4]]]}) is None, "real or unlike values print as they are")

# 5. names in any script: one file each, and never over another
nd = Path(tempfile.mkdtemp()) / "_directions"
with contextlib.redirect_stdout(io.StringIO()):
    codes = [op.start(nd, n) for n in ("星光舞台", "烟花之夜", "2026 年会", "星光舞台")]
files = [d["draw"] for d in json.loads((nd / "directions.json").read_text(encoding="utf-8"))]
check(codes == [0, 0, 0, 2] and len(set(files)) == 3 and all((nd / f).is_file() for f in files), "three names, three files, the fourth is the first again: {} {}".format(codes, files))
for f in files:
    compile((nd / f).read_text(encoding="utf-8"), f, "exec")

# 6. what own options may not have in common
folder = Path(tempfile.mkdtemp())
(folder / "pages").mkdir()
for letter, name in zip("ABC", ("type", "type", "picture")):
    (folder / "pages" / (letter + ".pptx")).write_bytes(made[name].read_bytes())
own = [{"name": n, "draw": n + ".py"} for n in "ABC"]
got = op.alike(folder, own, [("drawn", ["x.jpg"], [])] * 3)
check(any(g.startswith("A and B put things in the same places") for g in got) and not any("C" in g.split(" put")[0] for g in got), "two of them are one layout: {}".format(got))
check(op.alike(folder, [own[0], {"vl": "poster"}, {"name": "S", "form": "report"}], [("drawn", ["x.jpg"], [])] * 3) == [], "ready-made ones are not compared here")

# ... nor their colours; and which kinds of options make a set (the user, 2026-12-30: watched, three looks; read, two and a structured one;
# of the looks one at most is ready-made)
def plate(name, rgb, band):
    im = Image.new("RGB", (160, 90), rgb)
    im.paste(band, (0, 0, 160, 25))
    im.save(folder / "pages" / name)
    return ("drawn", [name], [])
RED, GOLD, INK, PAPER = (178, 24, 32), (214, 160, 40), (12, 20, 60), (246, 244, 238)
shown = [plate("r1.jpg", RED, GOLD), plate("r2.jpg", RED, GOLD), plate("n.jpg", INK, GOLD), plate("p1.jpg", PAPER, INK), plate("p2.jpg", PAPER, GOLD)]
def same_colours(i, j, **kw):
    return [g for g in op.alike(folder, [{"name": "a", "vl": "x", "draw": "a.py"}, {"name": "b", "vl": "y"}], [shown[i], shown[j]], **kw) if "same colours" in g]
check(len(same_colours(0, 1)) == 1 and same_colours(0, 1)[0].startswith("A and B"), "two in red and gold are one idea: {}".format(same_colours(0, 1)))
check(not same_colours(0, 2) and not same_colours(3, 4), "red beside midnight blue is not, and white paper is nobody's colour")
check(not same_colours(0, 1, asked="our red and gold"), "colours the user asked for are shared by every option")
NEW, VL, FORM = {"draw": "a.py"}, {"vl": "tally"}, {"form": "report"}
ON, QUIET = dict(VL, draw="b.py"), {"dna": "swiss"}
for use, sets in (("watched: a gala", {(0, 0, 0): "", (0, 0, 1): "", (0, 3, 0): "", (0, 0, 2): "C: a deck that is watched", (0, 1, 1): "B, C: one ready-made look",
                                       (0, 1, 4): "B, C: one ready-made look", (0, 3, 3): "B, C: one option at most is drawn on", (0, 1): "A, B: 2 options"}),
                  ("read: a review", {(0, 0, 2): "", (0, 1, 2): "", (0, 3, 2): "", (0, 0, 1): "A, B, C: none is structured", (0, 2, 2): "B, C: one structured deck is enough",
                                      (1, 1, 2): "A, B: one ready-made look", (0, 2): "A, B: 2 options"}),
                  ("Asked: \"only structured ones\"", {(2, 2, 2): "", (1, 1, 1): "", (0, 1): ""})):
    for kinds, want in sets.items():
        got = op.mix_faults([(NEW, VL, FORM, ON, QUIET)[i] for i in kinds], {"use": use})
        check(len(got) == bool(want) and all(g.startswith(want) for g in got), "{} {}: {}".format(use, kinds, got))
same = {"bg": "#F6F5F0", "accent": "#2E7C93", "font_display": "Arial", "font_body": "Arial", "cover": "low-left", "skeleton": "full-bleed"}
built_own = [dict(same, name=n, draw=n + ".py", pages={"files": ["pages/x.jpg"], "faults": []}) for n in "abc"]
import directions_diversity as dd
check(not dd.check(built_own)["flagged"], "drawn pages are compared as pages: the tokens --new wrote for all of them say nothing")
check(len(dd.check([dict(d, vl="tally") for d in built_own])["flagged"]) == 3 and len(dd.check([{k: v for k, v in d.items() if k != "pages"} for d in built_own])["flagged"]) == 3,
      "on one ready-made look, or not built yet, they still are")
check(len(op.complete([{"vl": ["poster"]}, {"dna": {"a": 1}}])[1]) == 2, "a name that is no name is said, not raised")
use_dir = Path(tempfile.mkdtemp()) / "_directions"
use_dir.mkdir()
(use_dir / "directions.json").write_text(json.dumps([{"vl": "tally"}, {"vl": "starlit"}]), encoding="utf-8")
fit = {"language": "none", "nearest": "starlit", "why": "made for a quiet evening"}
check(op.recorded_fit(use_dir) is None, "no record beside the options: nothing is recorded")
(use_dir.resolve().parent / ".deck-gates.json").write_text(json.dumps({"direction_gate": {"native_fit": fit}}), encoding="utf-8")
check(op.recorded_fit(use_dir) == fit and dd.none_fits_fault(built_own, op.recorded_fit(use_dir)) is None and dd.none_fits_fault(built_own),
      "a reason already on record is not asked for again")
check(all(".deck-gates.json" in t and '"direction_gate"' in t for t in (dd.none_fits_fault(built_own), option_brief.brief("a gala"))),
      "the file the reason goes into is named: a run kept it in one of its own, which nothing reads")
for use in (None, "party", "watched", "read: ", "asked: x"):
    (use_dir / "words.json").write_text(json.dumps(dict(WORDS, **({"use": use} if use else {}))), encoding="utf-8")
    told = io.StringIO()
    with contextlib.redirect_stdout(told):
        code = op.main([str(use_dir), "--images", "none"])
    check(code == 2 and "say what the pages are for" in told.getvalue(), "use = {!r} settles no set: {}".format(use, told.getvalue()[:200]))

# 7. the screen that holds the method: whole on every host, the occasion in it, every file and command it names is there
for ask, wants in (("公司年会，300 人，晚上", ("register — stage", "each award")), ("quarterly review for the board", ("register — readout",)), ("something for my cat", ("no kind of deck is recognised",))):
    text = option_brief.brief(ask)
    check(len(text) < 10000 and all(x in text.lower() for x in wants), "{!r}: {} characters {}".format(ask, len(text), [x for x in wants if x not in text.lower()]))
import generate_images_codex as gic
have, said = gic._have_codex, []
for tool in (True, False):
    gic._have_codex = lambda tool=tool: tool
    said.append(option_brief.brief("公司年会"))
gic._have_codex = have
check("A WATCHED deck\n     has one option like this" in said[0] and "none was found here" in said[1] and "has one option like this" not in said[1],
      "a picture made for the occasion is asked for where a free image tool is, and only there")
import purposes
import vl_specs
check(set(option_brief.STARTS) == {p.name for p in purposes.PURPOSES}, "every kind of deck has its start: {}".format(set(option_brief.STARTS) ^ {p.name for p in purposes.PURPOSES}))
check(all(n in vl_specs.load() for _u, looks in option_brief.STARTS.values() for n in (re.findall("`(\\w+)`", looks) if isinstance(looks, str) else looks)), "and names looks that exist")
check(all(u in (option_brief.WATCHED, option_brief.READ) or "WATCHED" in u and "READ" in u for u, _l in option_brief.STARTS.values()), "and says which it is, or what decides")
for ask, use, looks in (("公司年会晚宴，有年度回顾", "is WATCHED.", "None was made for a lively evening"), ("季度汇报，硬件部门", "is READ.", "tally, broadsheet (this kind of deck), circuit (\"硬件\")"),
                        ("a product launch", "on a stage is WATCHED", "interface, poster"), ("Bereavement leave, a talk", "Say which", "go through the library before you say none fits"),
                        ("apply for funding", "is READ.", "journal, drafting (this kind of deck); a start")):          # "app" is no word of it
    got = option_brief.start(ask)
    check(use in got[0] and looks in got[1], "{!r} starts from: {}".format(ask, got))
import memory
was, memory.recall = memory.recall, lambda step: {"nogos": ["No same bottom strip on every page"], "last_look": "journal paper, Georgia"}
told, memory.recall = option_brief.brief("a review"), lambda step: {"nogos": [], "last_look": ""}
check("TURNED DOWN: No same bottom strip" in told and "journal paper" in told and "TURNED DOWN" not in option_brief.brief("a review"),
      "what the user vetoed before is on the screen, and nothing when they vetoed nothing")
memory.recall = was
helped = io.StringIO()
with contextlib.redirect_stdout(helped), contextlib.suppress(SystemExit):
    op.main(["--help"])
for flag in ("--brief", "--looks", "--try", "--new", "--on", "--like", "--forms", "--images"):
    check(flag in helped.getvalue() and (flag == "--brief" or flag in text), "{} is a command, and the screen names it".format(flag))
check((ROOT / "scripts/generate_images_codex.py").is_file() and all(callable(getattr(na, n)) for n in ("lit", "metal", "haze", "shade", "curve", "radial_glow")), "what it names exists")

# 8. the library in one picture, and candidates tried on
with contextlib.redirect_stdout(io.StringIO()) as said:
    check(op.main([str(nd), "--looks"]) == 0 and Image.open(nd / "looks.jpg").width > 2000, "--looks writes one picture")
check(all("  " + n in said.getvalue() for n in vl_specs.load()), "and says what each was made for")
with contextlib.redirect_stdout(io.StringIO()) as said:
    check(op.main([str(nd), "--try", "starlit"]) == 1, "nothing to try on without words.json")
    (nd / "words.json").write_text(json.dumps(WORDS), encoding="utf-8")
    check(op.main([str(nd), "--try", "starlit,nope"]) == 2 and "nope" in said.getvalue(), "an unknown name is named")
import render_deck as rd
if rd.find_soffice():
    before = (nd / "directions.json").read_bytes()
    with contextlib.redirect_stdout(io.StringIO()) as said:
        code = op.main([str(nd), "--try", "starlit,report"])
    check(code == 0 and "1  starlit" in said.getvalue() and "2  report" in said.getvalue() and Image.open(nd / "try.jpg").height > 500, "two on one sheet: {}".format(said.getvalue()[-300:]))
    check((nd / "directions.json").read_bytes() == before, "trying on changes no option")

print("\n".join("FAIL " + f for f in fails) if fails else "", end="")
print("[test_option_routes] {}".format("FAILED: {} problem(s)".format(len(fails)) if fails else "ok"))
sys.exit(1 if fails else 0)
