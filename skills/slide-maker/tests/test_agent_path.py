"""What stopped real runs, or let a fault through until after the reviews: three audited runs with different briefs, 2026-12-29.

Every case is one an agent met: a page fault first named at hand-off, a one-slide request asked for eight records, a plan sent
back for its asterisks, a tool that took `--help` for a file name. Each is checked on inputs the fix was not written from."""
import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path[:0] = [str(ROOT / "tests"), str(SCRIPTS)]
import _hermetic  # noqa: E402,F401
import blind_read  # noqa: E402,F401
import check_purpose  # noqa: E402
import composition_probe  # noqa: E402
import deck_gates  # noqa: E402
import deck_versions  # noqa: E402
import deckkit as dk  # noqa: E402
import design_plan_record as dpr  # noqa: E402
import dispatch_brief  # noqa: E402
import fetch_images  # noqa: E402
import lint_deck  # noqa: E402
import render_deck  # noqa: E402
import written_reason  # noqa: E402
from pptx.chart.data import CategoryChartData  # noqa: E402
from pptx.enum.chart import XL_CHART_TYPE  # noqa: E402
from pptx.util import Inches  # noqa: E402

TMP = Path(tempfile.mkdtemp(prefix="agent-path-"))
PASS, FAIL = [], []


def check(ok, name, got=""):
    (PASS if ok else FAIL).append(name)
    print("  {} {}{}".format("ok  " if ok else "FAIL", name, "" if ok else "  <- {}".format(str(got)[:300])))


def case(name):
    """A case whose code is missing or crashes is a failure, not the end of the run."""
    def run(fn):
        try:
            fn()
        except Exception as exc:                                       # noqa: BLE001
            check(False, name, "{}: {}".format(type(exc).__name__, exc))
    return run


def tool(script, *args):
    r = subprocess.run([sys.executable, str(SCRIPTS / script), *map(str, args)], capture_output=True, text=True, encoding="utf-8", errors="replace",
                       cwd=TMP, stdin=subprocess.DEVNULL, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    return r.returncode, r.stdout + r.stderr


def linted(prs, name="x"):
    path = TMP / (name + ".pptx")
    prs.save(str(path))
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        lint_deck.lint(str(path), notes_ok=True)
    return out.getvalue()


# ─────────────────────────────────────────────── said with the render, not after the reviews
def pages(folder, titles, record):
    """A deck of plain pages with the look the record promises missing from every one of them."""
    folder.mkdir(parents=True, exist_ok=True)
    prs = dk.blank_deck(13.333, 7.5)
    for t in titles:
        s = dk.add_slide(prs)
        dk.text(s, 0.7, 0.5, 11, 0.8, [[(t, 28, dk.DEEP, True, False)]])
        dk.text(s, 0.7, 2, 11, 1, [[("One short sentence that explains the page.", 18, dk.DEEP, False, False)]])
    path = folder / "deck.pptx"
    prs.save(str(path))
    if record is not None:
        (folder / ".deck-gates.json").write_text(json.dumps(record), encoding="utf-8")
    return str(path)


PLAN = {"grounds": {"flips": [3, 5]}, "hero": {"slide": 4}, "file": "design_plan.md"}
TITLES = ["Overview", "Method", "Results", "Peak", "Costs", "Outlook"]


@case("page faults are named with the render")
def _():
    path = pages(TMP / "early", TITLES, {"delivery": "presented", "design_plan": {"boldness": "bold", "plan_file": PLAN}})
    from PIL import Image
    (TMP / "early" / "render").mkdir()
    for i in range(1, 7):                                              # what the render leaves: six pages on one white ground
        Image.new("RGB", (640, 360), "white").save(TMP / "early" / "render" / "slide{:02d}.png".format(i))
    render_deck._SECTIONS_RUN[:], before = ["kept"], {"kept": "as it was"}
    render_deck._NOT_CHECKED.clear()
    render_deck._NOT_CHECKED.update(before)
    got = " | ".join(m for _s, m in render_deck.early_page_faults(path))
    check(render_deck._SECTIONS_RUN == ["kept"] and render_deck._NOT_CHECKED == before, "the early look leaves the hand-off's own ledger as it was",
          (render_deck._SECTIONS_RUN, render_deck._NOT_CHECKED))
    render_deck._SECTIONS_RUN.clear()
    render_deck._NOT_CHECKED.clear()
    check("hero page (slide 4)" in got and "planned flip on slide 3" in got and "planned flip on slide 5" in got,
          "a small hero and both unpainted grounds are named together, in one go", got)


@case("no record, no complaint")
def _():
    check(render_deck.early_page_faults(pages(TMP / "bare", TITLES, None)) == [], "a deck that is no run of this skill is left alone")
    (TMP / "bare" / ".deck-gates.json").write_text("{not json", encoding="utf-8")
    check(render_deck.early_page_faults(str(TMP / "bare" / "deck.pptx")) == [], "a broken record does not break the render")


# ─────────────────────────────────────────────── a job of one page
@case("a one-slide job")
def _():
    for n in (1, 2):
        d = TMP / "job{}".format(n)
        d.mkdir()
        rc, out = tool("deck_gates.py", "init", d, "--slides", n)
        g = json.loads((d / ".deck-gates.json").read_text(encoding="utf-8"))
        waived = [k for k in ("design_plan", "blind_read") if (g.get(k) or {}).get("waived_category") == "tiny-ask"]
        check(rc == 0 and waived == ["design_plan", "blind_read"] and "critic" in g and len(g["content"]["slides"]) == n,
              "{} slide(s): plan and blind read are waived, sources and critic stay".format(n), (rc, waived, sorted(g)))
    d = TMP / "job9"
    d.mkdir()
    tool("deck_gates.py", "init", d, "--slides", 9)
    check("waived" not in json.loads((d / ".deck-gates.json").read_text(encoding="utf-8"))["design_plan"], "nine slides get the full record")
    small = {"design_plan": {"waived": "one page", "waived_category": "tiny-ask"}}
    check([bool(written_reason.small_job_fault(small, n)) for n in (1, 3, 4, 20)] == [False, False, True, True],
          "the small-job waiver is refused on a deck of more than three slides")
    rc, out = tool("deck_gates.py", "check", TMP / "job1")
    check(rc != 0 and "<" in out, "template text nobody replaced is listed", out)


# ─────────────────────────────────────────────── plans as people write them
@case("a dressed plan")
def _():
    for text in ("**grounds:** flips 4, 8 — the peak and the ask", "`grounds: flips 4, 8 — the peak and the ask`",
                 "| grounds | flips 4, 8 — the peak and the ask |", "grounds: flips 4, 8 — the peak and the ask"):
        got = dpr.parse_grounds(text)
        check(sorted((got or {}).get("flips") or []) == [4, 8], "read: " + text[:34], got)
    for text, want in (("hero: slide 6 — 72 %", 6), ("**hero:** Folie 6 — 72 %", 6), ("hero: 第 6 页 — 72 %", 6), ("hero: diapositive 6 — 72 %", 6)):
        check((dpr.parse_hero(text) or {}).get("slide") == want, "read: " + text, dpr.parse_hero(text))
    letters = "abcdefghijklmnopqrs"
    check(dpr._checks_answered("## Self-verify\n" + " · ".join(c + " pass" for c in letters)) == set(letters), "all checks answered on one line")
    check(dpr._checks_answered("## Notes\na pass is needed at the door") == set(), "a sentence is not an answered check")


@case("a path with a note")
def _():
    plan = TMP / "content plan.md"
    plan.write_text("# plan", encoding="utf-8")
    for line in ("- content plan: `{}` (approved 14:20)", "- content plan: {} (approved 14:20)", "- content plan: {}"):
        brief = TMP / "brief.md"
        brief.write_text("# Brief\n\n## Approved plans\n" + line.format(plan) + "\n", encoding="utf-8")
        got = [v for v in dispatch_brief._plans(str(brief)).values() if v]
        check(got == [str(plan)], "read: " + line, got)


@case("any language")
def _():
    for code in ("de", "pt-BR", "zh-Hans", "sw", "EN_us"):
        rc, out = tool("deck_gates.py", "interview", TMP / "iv", "--lang", code)
        check(out.count("?") + out.count("？") >= 3 and "invalid choice" not in out, "the interview in " + code, out[:200])


@case("purpose words")
def _():
    path = pages(TMP / "purpose", ["Aims", "Practice", "Close"], None)
    got = check_purpose.check(path, "thesis defense", extra_terms={"no such section": ["x"]})[0]
    check("no such section" in str(got) and "UNKNOWN SECTION NAME" in str(got), "a section name nothing reads is named, with the ones that exist", got)


@case("a genre by its registered name")
def _():
    import purposes
    bad = [p.name for p in purposes.PURPOSES if getattr(purposes.match(p.name), "name", None) != p.name]
    check(not bad, "every genre the registry lists is recognised by that name", bad)
    rec = {"interview": {"goal": "support a decision", "picks": [{"axis": "angle", "value": "grow the training budget"}, {"axis": "purpose", "value": "work_status"}]}}
    got = purposes.match(check_purpose.recorded_purpose(rec))
    check(getattr(got, "name", None) == "work_status", "and it beats loose words in the other answers", got and got.name)
    check(purposes.match("defense against floods") is None or purposes.match("defense against floods").name != "defense", "an ordinary word is not taken for one")
    probs = [check_purpose.check(pages(TMP / "p{}".format(n), TITLES[:n], None), "thesis defense")[0] for n in (1, 2, 6)]
    check([bool(p) for p in probs] == [False, False, True], "one or two slides are not asked for a whole defence's sections", [len(p) for p in probs])


@case("one page read, one answer")
def _():
    d = TMP / "one"
    pages(d, TITLES[:1], {"content": {"slides": [{"slide": 1, "takeaway": "Overview of the method"}]}})
    from PIL import Image
    (d / "render").mkdir()
    Image.new("RGB", (640, 360), "white").save(d / "render" / "slide01.png")
    keys = [k for k, _q in blind_read.QUESTIONS]
    (d / "a.json").write_text(json.dumps(dict({k: "" for k in keys}, claim="An overview of the method")), encoding="utf-8")
    rc, out = tool("blind_read.py", "compare", d, "--answers", d / "a.json")
    check("expected a list" not in out and "finding(s)" in out, "is accepted without a list round it", (rc, out[-300:]))


@case("a source line")
def _():
    said = []
    for text in ("Source: Annual report 2025", "Annual report 2025", "Quelle: Jahresbericht"):
        s = dk.add_slide(dk.blank_deck(13.333, 7.5))
        dk.source_note(s, text)
        said.append(s.shapes[-1].text_frame.text)
    check(said == ["Source: Annual report 2025"] * 2 + ["Source: Jahresbericht"], "says its label once", said)
    s = dk.add_slide(dk.blank_deck(13.333, 7.5))
    dk.source_note(s, "Hoja de resultados", label="Fuente", as_of="2025")
    check("as of" not in s.shapes[-1].text_frame.text and "2025" in s.shapes[-1].text_frame.text, "and no English beside a label in another language")


@case("numbers on a chart")
def _():
    from pptx import Presentation
    want = {"es": ("Ventas del año por línea", "La vajilla ganó 61,2 y los hoteles perdieron 6,9 mil euros", True),
            "de": ("Umsatz nach Sparte", "Geschirr brachte 61,2 und Hotels verloren 6,9 Tausend", True),
            "es-MX": ("Ventas del año por línea", "La vajilla ganó 61.2 y los hoteles perdieron 6.9 mil pesos en el año", False),
            "en": ("Sales by line", "Tableware made 61.2 and hotels lost 6.9 thousand", False),
            "zh": ("各产品线的结果", "餐具盈利 61.2 万，酒店亏损 6.9 万", False)}
    got = {}
    for k, (title, words, _comma) in want.items():
        prs = dk.blank_deck(13.333, 7.5)
        s = dk.add_slide(prs)
        dk.title_bar(s, title)
        dk.text(s, 1, 5.5, 11, 1, [[(words, 16, dk.DEEP, False, False)]])
        dk.native_chart(s, 1, 1.6, 10, 3.6, ["A", "B"], [("x", [61.2, -6.9])], kind="column", value_fmt="0.0", value_labels=True)
        prs.save(str(TMP / "n.pptx"))
        ch = [x.chart for x in Presentation(str(TMP / "n.pptx")).slides[0].shapes if x.has_chart][0]
        got[k] = {c.startswith("[$-") for c in ch._chartSpace.xpath(".//c:numFmt/@formatCode") if c != "General"}
    check(got == {k: {v[2]} for k, v in want.items()}, "follow the notation of the words around it, though nobody named the language", got)


@case("what a component draws passes the skill's own checks")
def _():
    import designed_charts as dc, sigs
    ORNAMENT = {"chalk_box", "scallop", "starfield_png", "ui_window", "squiggle", "mark", "vertical_title"}      # composed by hand, on a ground of their own
    prs, on, keep = dk.blank_deck(13.333, 7.5), {}, os.getcwd()
    os.chdir(TMP)
    try:
        for name in sigs.EXAMPLES:
            if name in ORNAMENT:
                continue
            try:
                code = sigs.placed_example(name, "swiss").split('x, y, w, h = rs.ground(s, k.name, role="content", index=1)')[1]
            except (ValueError, IndexError):
                continue                                                    # nothing to place, or a page of a visual language
            s = dk.add_slide(prs)
            dk.title_bar(s, "Page {}: what {} shows".format(len(prs.slides), name.replace("_", " ")))
            x, y, w, h = dk.content_band(s)
            s.notes_slide.notes_text_frame.text = "Say what the page shows; the figures come from the annual report."
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    exec(compile(code.replace("k.new_slide()", "dk.add_slide(prs)"), name, "exec"),
                         {"dk": dk, "dc": dc, "s": s, "prs": prs, "x": x, "y": y, "w": w, "h": h})
                on[prs.slides.index(s) + 1] = name
            except FileNotFoundError:
                pass                                                        # an example that places the reader's own picture
        said = ["{}: {}".format(on.get(f[0]), f[2]) for f in dk.lint_layout(prs, verbose=False) if f[0] in on]
        prs.save("parts.pptx")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            lint_deck.lint("parts.pptx", static_ok=True)
    finally:
        os.chdir(keep)
    for line in buf.getvalue().splitlines():
        m = re.search(r"slide (\d+): (?:\[warn\] )?([A-Z][A-Z -]+)", line)
        if m and "[stats]" not in line and int(m.group(1)) in on and "UNSOURCED" not in line:
            said.append("{}: {}".format(on[int(m.group(1))], m.group(2).strip()))
    check(len(on) > 45 and not said, "{} components, each on an ordinary page".format(len(on)), said[:12])


@case("circles and blocks")
def _():
    import math
    bad = []
    for names in (["Fast", "Cheap"], ["Fast", "Cheap", "Good"], ["Regulatory approval", "Patients enrolled in time"],
                  ["Regulatory approval", "Patients enrolled in time", "Funding for two years"], ["旧系统覆盖", "新系统覆盖", "两套都要的客户"]):
        for w, h in ((4.1, 2.9), (3.0, 2.9), (12, 5)):
            s = dk.add_slide(dk.blank_deck(13.333, 7.5))
            dk.venn(s, 0.5, 0.5, w, h, names)
            rings = [(b[0] + b[2] / 2, b[1] + b[3] / 2, b[2] / 2) for b in (dk._bbox_in(x) for x in s.shapes if not x.text_frame.text)]
            for x in (x for x in s.shapes if x.text_frame.text):
                l, t, iw, ih = dk._ink_rect(x, dk._bbox_in(x))[0]
                if l < 0.45 or l + iw > 0.55 + w or t < 0.45 or t + ih > 0.55 + h:
                    bad.append((names[0], w, "off its area", x.text_frame.text))
                for cx, cy, r in rings:
                    if math.hypot(max(l - cx, cx - l - iw, 0), max(t - cy, cy - t - ih, 0)) < r - 0.02:
                        bad.append((names[0], w, "on a circle", x.text_frame.text))
    check(not bad, "a set's name stands clear of every circle, long, short or Chinese, wide or narrow", bad[:4])
    s = dk.add_slide(dk.blank_deck(13.333, 7.5))
    dk.iso_prism(s, 5, 5, 1.2, 0.8, 1.0, "3E6E9E")
    left, right, top = [dk._bbox_in(x) for x in s.shapes]
    check(abs(left[1] + left[3] - 5) < 0.02 and abs(right[1] + right[3] - 5) < 0.02 and abs(left[0] + left[2] - 5) < 0.02 and abs(right[0] - 5) < 0.02,
          "a block's two sides meet at the near edge, its lowest point", [[round(v, 2) for v in b] for b in (left, right, top)])
    s = dk.add_slide(dk.blank_deck(13.333, 7.5))
    dk.iso_bars(s, 1, 1, 8, 4, [10, 90, 40], labels=["a", "b", "c"])
    face = [dk._bbox_in(x) for x in s.shapes if "FREEFORM" in str(x.shape_type)]
    mid = [min(face[i][0], face[i + 1][0]) / 2 + max(face[i][0] + face[i][2], face[i + 1][0] + face[i + 1][2]) / 2 for i in (0, 3, 6)]
    words = {x.text_frame.text: dk._bbox_in(x) for x in s.shapes if x.has_text_frame and x.text_frame.text}
    check(all(abs(words[k][0] + words[k][2] / 2 - m) < 0.02 for k, m in zip(("10", "90", "40", "a", "b", "c"), mid * 2)), "a value and a name stand over the middle of their bar")


@case("a caption close under a big figure")
def _():
    prs = dk.blank_deck(13.333, 7.5)
    for top, words in ((4.62, "147 台全部完工仍缺"), (4.0, "147 台全部完工仍缺")):
        s = dk.add_slide(prs)
        dk.title_bar(s, "即使全部完工，仍差 33 台")
        dk.text(s, 8.5, 2.6, 4.2, 2.2, [[("33", 136, dk.DEEP, True, False)]])
        dk.text(s, 8.5, top, 4.2, 0.4, [[(words, 16, dk.DEEP, False, False)]])
    s = dk.add_slide(prs)
    dk.title_bar(s, "Two numbers")
    x, y, w, h = dk.content_band(s)
    dk.stat_row(s, x, y, w, [("8", "x", "faster"), ("99", "%", "coverage")], fig_size=40)
    path = str(TMP / "fig.pptx")
    prs.save(path)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        lint_deck.lint(path, static_ok=True)
    hit = [n for n in (1, 2) if re.search(r"slide {}: TEXT COLLISION".format(n), buf.getvalue())]
    check(hit == [2], "touches nothing below the figure's foot, and is named on it", (hit, buf.getvalue()[:300]))
    said = [f for f in dk.lint_layout(prs, verbose=False) if f[0] == 3 and f[2] == "HEADLINE_CROWDED"]
    check(not said, "and a figure with its caption is not a headline with its text", said)


@case("one section, one name")
def _():
    import option_pages as op
    words = {"title": "T", "subtitle": "S", "points": {"title": "P", "items": [["a", ""], ["b", ""]], "nav": ["a", "b"]},
             "steps": {"title": "S", "items": [["a", ""], ["b", ""], ["c", ""]], "nav": "How"}}
    said = op.word_faults(words)
    check(len(said) == 1 and "ONE name" in said[0], "a list where one name belongs is said in words, not a TypeError at the build", said)


@case("a source under every figure")
def _():
    import preflight_check as pf
    prs = dk.blank_deck(13.333, 7.5)
    for i in range(8):
        s = dk.add_slide(prs)
        dk.title_bar(s, "Finding number {} in words".format(i))
        dk.text(s, 0.6, 6.6, 8, 0.3, [[("来源：中期情况说明（截至 2026 年 6 月底）", 10, dk.DEEP, False, False)]])
        dk.text(s, 9, 0.2, 4, 0.3, [[("Team Alpha" if i % 2 else "Quelle: Jahresbericht", 10, dk.DEEP, False, False)]])
    said = pf.check_design_tells(prs)[1]
    check("same small label" in said and "Team Alpha" in said and "来源" not in said, "is not a machine habit; a running team name is", said)


@case("a result against the deck")
def _():
    import counter_evidence as ce
    prs = dk.blank_deck(13.333, 7.5)
    for words in ("Der Anteil liegt bei 57,5 %", "Nur Worte auf dieser Seite, 1.234 Fälle"):
        s = dk.add_slide(prs)
        dk.text(s, 1, 1, 10, 1, [[(words, 20, dk.DEEP, False, False)]])
    dk.text(s, 1, 3, 3, 2, [[("28", 90, dk.DEEP, True, False)]])
    path = str(TMP / "against.pptx")
    prs.save(path)

    def said(ev, where):
        return ce.notes({"arc": {"chosen": "A", "candidates": [{"name": "A", "shape": "contribution-first", "evidence": ["c1"]}]},
                         "counter_evidence": [{"claim": "c1", "evidence": ev, "source": "S. 4", "in_deck": where}]}, path)
    fine = [said(*row) for row in (("nur 57,5 % sind zufrieden, 28 klagen (Studie 2018)", "shown on slides 1 and 2"), ("the method loses", "slide 1"),
                                   ("41 % lost", "omitted — outside the question this deck answers"), ("48 people", "in the notes of slide 2"))]
    check(not any(fine), "found on a named slide, spoken, or left out with a reason", fine)
    check("57,5" in " ".join(said("nur 57,5 % sind zufrieden", "第2页")) or "57.5" in " ".join(said("nur 57,5 % sind zufrieden", "第2页")),
          "a figure that is not on the slide the ledger names is said", said("nur 57,5 % sind zufrieden", "第2页"))


@case("rounds of review")
def _():
    import validate_review as vr
    d = TMP / "rounds"
    d.mkdir()
    gates = d / ".deck-gates.json"
    for i, r in enumerate((None, 2, 3)):
        p = d / "r{}.json".format(i)
        p.write_text(json.dumps(dict({"verdict": "consent", "findings": []}, **({"round": r} if r else {}))), encoding="utf-8")
        vr.record_gate("critic", json.loads(p.read_text(encoding="utf-8")), str(p), str(d))
    got = json.loads(gates.read_text(encoding="utf-8"))["critic"]
    check((got.get("rounds"), got["reviews_seen"]) == (3, 3), "are read from the reviews that number themselves", got)


@case("the type of a chart")
def _():
    from pptx import Presentation
    from pptx.util import Pt
    prs = dk.blank_deck(13.333, 7.5)
    for size in (None, 18):
        s = dk.add_slide(prs)
        ch = dk.native_chart(s, 1, 1.6, 10, 3.6, ["A", "B"], [("x", [3, 4])], kind="bar", value_labels=True)
        ch = getattr(ch, "chart", ch)
        if size:
            ch.font.size = Pt(size)
    prs.save(str(TMP / "type.pptx"))
    got = [x.chart.plots[0].series[0].data_labels.font.size.pt for sl in Presentation(str(TMP / "type.pptx")).slides for x in sl.shapes if x.has_chart]
    check(got == [12.0, 18.0], "reaches the numbers on its bars", got)


@case("a line, or a column for each")
def _():
    import structured_pages as sp
    from pptx.enum.chart import XL_CHART_TYPE as X
    scale = (["Jan", "Feb", "Mar"], ["Nov", "Dec", "Jan", "Feb"], ["Mar", "Jun", "Sep", "Dec"], ["Januar", "Februar", "März"], ["янв", "фев", "мар"],
             ["Q1", "Q2", "Q3"], ["2015", "2018", "2024"], ["2021/22", "2022/23", "2023/24"], ["5月1日", "5月2日", "5月3日"], ["0 mg", "5 mg", "20 mg"],
             ["0,5 m", "1 m", "2 m"], ["5 天", "10 天", "30 天"], ["08:00", "08:30", "09:00"])
    names = (["城东", "城西", "河口", "新安"], ["Group 1", "Group 2", "Group 3"], ["iPhone 12", "iPhone 13", "iPhone 14"], ["18–24", "25–34", "35–44"],
             ["1号楼", "2号楼", "3号楼"], ["Marketing", "Development", "Support"], ["Maya", "Julia", "Sepp"], ["Mars", "Jupiter", "Saturn"], [])
    wrong = [c for c in scale if not dk.on_one_scale(c)] + [c for c in names if dk.on_one_scale(c)]
    check(not wrong, "points of one scale are told from names", wrong)
    prs = dk.blank_deck(13.333, 7.5)
    got = [dk.native_chart(dk.add_slide(prs), 1, 1.6, 10, 3.6, c, [("x", [3, 4, 5, 6][:len(c)])]).chart_type for c in (names[0], scale[0])]
    check(got == [X.COLUMN_CLUSTERED, X.LINE_MARKERS], "and an agent that names no kind gets the right one", got)
    states = ["State {}".format(q) for q in "ABCDEFGHIJKL"]
    form = lambda cats: sp.chart_form({"categories": cats, "series": [["x", list(range(len(cats)))]]})
    cats, series, kind = form(states)
    check(kind == "bar" and cats[-1] == "State A" and series[0][1][-1] == 0 and form(["Jan", "Feb", "Mar"])[2] == "column"
          and form([str(y) for y in range(2010, 2024)])[2] == "line", "twelve names are twelve bars read from the top, fourteen years a line", (kind, cats, series))


@case("the hand-off says what to write")
def _():
    d = TMP / "words"
    pages(d, TITLES, {"provenance": {"claims": [{"claim": "<the claim>", "verdict": "<CONFIRMED|WRONG|…>", "url": "<primary-source URL>"}]},
                      "design_plan": {"direction_gate": "n/a - tiny ask"}})
    rc, out = tool("render_deck.py", "--gate-check", d / "deck.pptx")
    check("delete the `provenance`" in " ".join(out.split()), "the template's own claim row gets the advice for a deck built from the user's material", out[-900:])
    err = io.StringIO()
    with contextlib.redirect_stderr(err), contextlib.suppress(SystemExit):
        render_deck._direction_gate({"direction_gate": {"candidates": "none"}}, str(d))
    check("n/a - <locked template" in err.getvalue(), "a choice that was never staged is told how to be recorded", err.getvalue()[:300])


@case("measured versions of a page")
def _():
    prs = dk.blank_deck(13.333, 7.5)
    for blocks in (((1, 1, 11, 5),), ((1, 1, 3, 2), (5, 1, 3, 2), (9, 1, 3, 2)), ((1, 1, 2, 6), (4, 5, 8, 2))):
        s = dk.add_slide(prs)
        for x, y, w, h in blocks:
            dk.box(s, x, y, w, h, fill=dk.BLUE)
    prs.save(str(TMP / "probe.pptx"))
    d = TMP / "comp"
    d.mkdir()
    (d / ".deck-gates.json").write_text("{}", encoding="utf-8")
    rc, out = tool("composition_probe.py", "compare", TMP / "probe.pptx", "--slides", "1,2,3", "--record", d)
    rec = json.loads((d / ".deck-gates.json").read_text(encoding="utf-8")).get("design_plan", {}).get("composition", {})
    check(rc == 0 and [v["label"] for v in rec.get("variants", [])] == ["A", "B", "C"], "the measurements are written by the tool that made them", (rc, out[-200:]))
    try:
        composition_probe.signature(str(TMP / "probe.pptx"), -1)
        check(False, "slide 0 is refused")
    except SystemExit as exc:
        check("from 1" in str(exc), "slide 0 is refused in words", exc)


# ─────────────────────────────────────────────── drawing part of a deck
@case("numbered pages")
def _():
    prs = dk.blank_deck(13.333, 7.5)
    from lxml import etree
    for i in range(3):
        s = dk.add_slide(prs)
        dk.text(s, 0.7, 0.5, 11, 0.8, [[("Page about topic {}".format(i + 1), 28, dk.DEEP, True, False)]])
        box = dk.text(s, 12, 6.9, 1, 0.4, [[("0", 12, dk.DEEP, False, False)]])
        box = box if hasattr(box, "_element") else s.shapes[-1]
        r = box._element.find(".//{http://schemas.openxmlformats.org/drawingml/2006/main}r")
        r.tag = "{http://schemas.openxmlformats.org/drawingml/2006/main}fld"
        r.set("id", "{B6F15528-21DE-4FAA-801E-634DDDAF4B2B}")
        r.set("type", "slidenum")
    d = TMP / "numbered"
    d.mkdir()
    prs.save(str(d / "deck.pptx"))
    if render_deck.find_soffice():
        rc, out = tool("render_deck.py", d / "deck.pptx", "--slides", "2")
        made = sorted(p.name for p in (d / "render").glob("slide*.png"))
        check(rc == 0 and made == ["slide02.png"], "one page of a deck with slide numbers is drawn on its own", (rc, made, out[-200:]))
    else:
        print("  skip  no LibreOffice here")


@case("the build script")
def _():
    d = TMP / "script"
    (d / "sub").mkdir(parents=True)
    (d / "make_it.py").write_text("print(1)", encoding="utf-8")
    was = os.getcwd()
    os.chdir(TMP)
    try:
        got = render_deck._find_build_script(str(d / "deck.pptx"), {"build_script": "make_it.py"})
    finally:
        os.chdir(was)
    got = got[0] if isinstance(got, tuple) else got
    check(got and os.path.realpath(str(got)) == os.path.realpath(str(d / "make_it.py")), "a relative script name is looked up beside the deck", got)


# ─────────────────────────────────────────────── files made without the kit
def chart(vals, invert=None, low=None, kind=XL_CHART_TYPE.COLUMN_CLUSTERED):
    prs = dk.blank_deck(13.333, 7.5)
    data = CategoryChartData()
    data.categories = ["a", "b", "c"]
    data.add_series("x", vals)
    c = dk.add_slide(prs).shapes.add_chart(kind, Inches(1), Inches(1), Inches(8), Inches(5), data).chart
    for e in list(c._chartSpace.iter("{http://schemas.openxmlformats.org/drawingml/2006/chart}invertIfNegative")):
        e.getparent().remove(e)
    if invert is not None:
        c.plots[0].series[0].invert_if_negative = invert
    if low is not None:
        c.value_axis.minimum_scale = low
    return linted(prs)


@case("charts made by hand")
def _():
    check("HOLLOW NEGATIVE BARS" in chart([4, -2, 3]), "bars PowerPoint would draw white are named")
    check("HOLLOW" not in chart([4, -2, 3], invert=False) + chart([4, 2, 3]), "bars that are right are not")
    check("CUT BAR AXIS" in chart([90, 95, 98], low=80), "a bar axis that does not start at zero is named")
    check("CUT BAR AXIS" not in chart([90, 95, 98], low=0) + chart([90, 95, 98], low=80, kind=XL_CHART_TYPE.LINE_MARKERS), "a whole axis or a line chart is not")


@case("sideways photos")
def _():
    from PIL import Image
    im = Image.new("RGB", (400, 300), "red")
    for turn, angle in ((6, 90), (3, 180), (1, 0)):
        ex = im.getexif()
        ex[274] = turn
        im.save(TMP / "side.jpg", exif=ex)
        said = []
        for rot in (0, angle):
            prs = dk.blank_deck(13.333, 7.5)
            p = dk.add_slide(prs).shapes.add_picture(str(TMP / "side.jpg"), Inches(1), Inches(1), Inches(4))
            p.rotation = rot
            said.append("SIDEWAYS PHOTO" in linted(prs))
        check(said == [turn != 1, False], "camera turn {}: named unless the slide turns it back".format(turn), said)


@case("layout lint on ordinary drawings")
def _():
    prs = dk.blank_deck(13.333, 7.5)
    s = dk.add_slide(prs)
    dk.title_bar(s, "Three steps lead from the order to the door")
    from pptx.enum.shapes import MSO_SHAPE
    for i in range(3):
        a = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(1 + 4 * i), Inches(3), Inches(1), Inches(0.6))
        a.fill.solid()
        a.fill.fore_color.rgb = dk.BLUE
    with contextlib.redirect_stdout(io.StringIO()):
        got = [g for g in dk.lint_layout(prs) or [] if g[2] == "UNNAMED_REPEATED_MARK"]
    check(got == [], "a row of arrows says what it is", got)

    def crowded(title_size, title_y, card_y, head, gap, eyebrow=False):
        """The headline the lint measured, on a page with one card: its head at 28pt, a line `gap` inches under the head."""
        prs = dk.blank_deck(7.5, 13.333)
        s = dk.add_slide(prs)
        dk.text(s, 0.6, title_y, 6.3, 0.45, [[("Order now" if eyebrow else "Most days you would not notice it", title_size, dk.DEEP, True, False)]])
        dk.box(s, 0.55, card_y, 6.4, 3.0, fill=dk.TINT)
        dk.text(s, 0.9, card_y + 0.3, 5.7, 0.5, [[(head, 28, dk.DEEP, True, False)]])
        dk.text(s, 0.9, card_y + 0.75 + gap, 5.7, 0.4, [[("The doors rest in their docks", 20, dk.DEEP, False, False)]])
        with contextlib.redirect_stdout(io.StringIO()):
            return [g[3] for g in dk.lint_layout(prs) or [] if g[2] == "HEADLINE_CROWDED"]
    check(crowded(26, 0.6, 2.0, "Ships pass", -0.04) == [], "the head of a card is not the page's headline, though it is set larger",
          crowded(26, 0.6, 2.0, "Ships pass", -0.04))
    near = crowded(26, 0.6, 0.72, "Ships pass", 0.4)
    check(near and "Most days" in near[0], "and the real title is the one that is measured", near)
    hero = crowded(12, 0.6, 1.4, "The night the doors shut", -0.04, eyebrow=True)
    check(hero and "The night" in hero[0], "while a title set on a card, under a small label, is still the headline", hero)
    hits = {}
    import structured_pages as sp
    import test_structured_pages as forms
    for f in sp.FORMS:
        for size in ((13.333, 7.5), (7.5, 13.333)):
            with contextlib.redirect_stdout(io.StringIO()):
                d, w = forms.plain(f)[0], forms.EN
                prs = dk.blank_deck(*size)
                k = sp.use(d, prs, w)
                k.cover(w)
                k.points(w["points"])
                k.steps(w["steps"])
                bad = [g[2] for g in dk.lint_layout(prs) or [] if g[1] == "CRITICAL"]
            if bad:
                hits[f, size[0]] = bad
    check(not hits, "no form of the structured option is refused by the layout lint, wide or tall", hits)


# ─────────────────────────────────────────────── numbers, words, files
@case("versions of a German deck")
def _():
    def deck(name, line):
        prs = dk.blank_deck(13.333, 7.5)
        s = dk.add_slide(prs)
        dk.text(s, 1, 1, 10, 1, [[("Der Anteil stieg", 28, dk.DEEP, True, False)]])
        dk.text(s, 1, 3, 10, 1, [[(line, 18, dk.DEEP, False, False)]])
        prs.save(str(TMP / name))
        return deck_versions.read_deck(TMP / name)[0]
    a, b = deck("v1.pptx", "Anteil 3,5 % bei 1.234,5 Mio. €"), deck("v2.pptx", "Anteil 3,7 % bei 1.234,5 Mio. €")
    check(a["numbers"] == ["3,5%", "1.234,5"], "3,5 % is one number", a["numbers"])
    got = deck_versions.compare(a, b)
    check([c[:2] for c in got["num_changed"]] == [("3,5%", "3,7%")] and not got["num_added"] + got["num_removed"], "and its change is one change", got)


@case("a short deck")
def _():
    prs = dk.blank_deck(13.333, 7.5)
    dk.text(dk.add_slide(prs), 1, 1, 10, 1, [[("A page with few words", 28, dk.DEEP, True, False)]])
    got = " ".join(lint_deck.scale_drift(prs, {"body": 18}))
    check(not re.search(r"only (\d+) of \1 ", got), "a short deck is not told that 21 of 21 characters are too few", got)


@case("no page of a private network is fetched")
def _():
    import urllib.error
    ask = getattr(fetch_images, "_check_public")
    for url in ("file:///etc/hosts", "http://127.0.0.1/a.jpg", "http://169.254.169.254/latest", "http://[::ffff:10.0.0.1]/a", "http://printer.local/a"):
        try:
            ask(url)
            check(False, "refused: " + url)
        except urllib.error.URLError:
            check(True, "refused: " + url)
    ask("https://8.8.8.8/a.jpg")
    was = fetch_images._TRANSPORT
    try:
        fetch_images._TRANSPORT = lambda url, timeout=0, binary=False: b"<!DOCTYPE html><title>404</title>"
        fetch_images._download("https://example.org/a.jpg", TMP / "a.jpg")
        check(False, "a web page is not saved as a photo")
    except urllib.error.URLError:
        check(not (TMP / "a.jpg").exists(), "a web page is not saved as a photo")
    finally:
        fetch_images._TRANSPORT = was


@case("the drawing starter")
def _():
    import scene
    for args in ((), ("--on", "editorial")):
        d = TMP / ("new" + "".join(args))
        d.mkdir()
        rc, out = tool("option_pages.py", d, "--new", "My Look", *args)
        src = "".join(f.read_text(encoding="utf-8") for f in d.glob("*.py"))
        w = scene.World()
        shown = re.findall(r"w\.(poly|rect|disc|line)\(((?:[^()]|\([^()]*\))*)\)", src)
        names = dict(points=[(0, 0), (1, 0), (1, 1)], x=1, y=1, wide=2, high=2, left=1, top=1, across=2, lead="112233", ink="112233")
        bad = []
        for fn, given in shown:
            given = re.sub(r"\"RRGGBB\"", "'112233'", given).replace("[(x, y), ...]", "[(0, 0), (1, 0), (1, 1)]").replace("fill=...", "fill='112233'")
            try:
                eval("w.{}({})".format(fn, given), {"w": w}, names)
            except Exception as exc:                                   # noqa: BLE001
                bad.append((fn, given, str(exc)))
        check(rc == 0 and {f for f, _g in shown} == {"poly", "rect", "disc", "line"} and not bad, "the calls it shows run as shown " + " ".join(args), (rc, out[-200:], shown, bad))


@case("every text file is read as UTF-8")
def _():
    import ast
    loose = []
    for f in sorted(SCRIPTS.glob("*.py")):
        for n in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
            if not isinstance(n, ast.Call):
                continue
            kw = {k.arg for k in n.keywords}
            name = getattr(n.func, "attr", getattr(n.func, "id", ""))
            owner = getattr(getattr(n.func, "value", None), "id", "")
            text = (name == "read_text" and not n.args) or (name == "write_text" and len(n.args) < 2) \
                or (owner == "subprocess" and {"text", "universal_newlines"} & kw)
            if name == "open" and isinstance(n.func, ast.Name) and None not in kw:
                mode = n.args[1] if len(n.args) > 1 else next((k.value for k in n.keywords if k.arg == "mode"), None)
                text = "b" not in str(getattr(mode, "value", "r"))
            if text and "encoding" not in kw:
                loose.append("{}:{}".format(f.name, n.lineno))
    check(not loose, "no script reads a file or a program in the machine's own code page (a Chinese Windows reads GBK)", loose)


@case("--help")
def _():
    from concurrent.futures import ThreadPoolExecutor
    empty = TMP / "help"
    empty.mkdir()
    names = [f.name for f in sorted(SCRIPTS.glob("*.py")) if re.search(r"^if __name__ == .__main__.", f.read_text(encoding="utf-8"), re.M)]

    def ask(n):
        r = subprocess.run([sys.executable, str(SCRIPTS / n), "--help"], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=empty,
                           stdin=subprocess.DEVNULL, timeout=120)
        return n, r.returncode, len(r.stdout)
    with ThreadPoolExecutor(4) as pool:
        bad = [g for g in pool.map(ask, names) if g[1] != 0 or g[2] < 40]
    check(not bad and not list(empty.iterdir()), "all {} scripts answer --help and do nothing else".format(len(names)), bad)


shutil.rmtree(TMP, ignore_errors=True)
print("\n{} passed, {} failed".format(len(PASS), len(FAIL)))
sys.exit(1 if FAIL else 0)
