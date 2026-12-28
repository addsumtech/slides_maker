#!/usr/bin/env python3
"""The structured option has forms (the user, 2026-12-27: one structured layout is too few). Held here: each form is its own
arrangement, holds any count of points and steps, any script, size and ground without losing a word or failing the lint; a wrong
or missing value is named with the right ones; and the finished deck is built with the same form."""
from __future__ import annotations
import _hermetic  # noqa: F401,E402 — never read the user's own taste.md / taste ledger
import contextlib, io, json, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import composition_probe as cp
import deckkit as dk
import line_words as lw
import lint_deck
import option_pages as op
import structured_pages as sp
from pptx import Presentation

EN = {"title": "The night the doors swung shut", "subtitle": "How a storm-surge barrier works",
      "points": {"icons": [], "title": "Most days you would not notice it", "nav": "Quiet days", "items": [["Ships pass", "The doors rest in docks"], ["It shuts by itself", "No one gives the order"],
                                                                                                 ["It turns on one joint", "Each door hangs on two arms"]]},
      "steps": {"title": "Shutting it takes four moves", "nav": "The closing", "items": [["Warn", "Every ship is told"], ["Stop", "The channel is empty"],
                                                                                          ["Float out", "The doors swing"], ["Sink", "Water lets them down"]]},
      "chart": {"title": "The water rises twice a day", "nav": "The water", "categories": ["00", "06", "12", "18", "24"],
                "series": [["Outside", [0.4, 0.6, 0.9, 3.1, 0.8]], ["Inside", [0.4, 0.6, 0.8, 2.1, 1.0]]], "takeaway": "The evening is highest", "sample": True}}
LONG = {"title": "What a hospital learns when it lets patients read their own records on the ward", "subtitle": "Findings from the first year, for clinical leads",
        "points": {"icons": [], "title": "Two worries we started with turned out to be smaller than two benefits nobody had predicted", "nav": "Findings", "items": [
            ["Patients corrected the medication list", "Misunderstandings about allergies and earlier prescriptions were noticed by the person who knew best."],
            ["Conversations became shorter", "Ward rounds started from what the patient had already read, so the questions were specific."]]},
        "steps": {"title": "Opening the record happened in three stages, each with its own safeguard", "nav": "How", "items": [
            ["Read-only on request", "A nurse opened the record together with the patient."], ["Bedside tablets for everyone", "Results appeared after the doctor had seen them."],
            ["Notes included", "Clinicians were trained to write for two readers."]]}}
ZH = {"title": "社区图书馆年度工作汇报", "subtitle": "提交理事会的年度总结",
      "points": {"icons": [], "title": "这一年，我们把力气用在四件事上", "nav": "重点工作", "items": [["延长开放", "晚间开到九点，周末不闭馆。"], ["流动书车", "每周两次开进没有分馆的街区。"], ["儿童阅读", "周六上午固定有故事会。"], ["旧书翻新", "破损的书修好再上架。"]]},
      "steps": {"title": "明年的计划分五步走", "nav": "明年计划", "items": [["摸清需求", "走访街区，听读者怎么说。"], ["定下书单", "每个分馆各配一份。"], ["招募志愿者", "春季集中培训一次。"], ["试点运行", "先在两个分馆试三个月。"], ["全面铺开", "总结经验，推到全区。"]]},
      "chart": {"title": "借阅量连续四年上升", "nav": "数据", "categories": ["2023", "2024", "2025", "2026"], "series": [["借阅册数", [12400, 15800, 18900, 23100]]], "takeaway": "流动书车开通后，增长最快", "sample": True}}
LATER = [("points", {"title": "Help", "nav": "Help", "items": [["Animals", "The shift lead"], ["Visitors", "The front desk"], ["Injuries", "The vet on call"], ["Anything else", "The office"]]}),
         ("points", {"title": "What to wear", "nav": "Help", "items": [["Closed shoes", ""], ["Long trousers", ""]]}),
         ("steps", {"title": "Closing the day", "nav": "The round", "items": [["Count the keys", ""], ["Lights", ""], ["Doors", ""], ["Log", ""], ["Sign out", ""]]})]
OPTIONS = {"title": "A heat pump costs more now and lowers the bills", "nav": "Help", "columns": ["Repair the boiler", "Heat pump"], "pick": "Heat pump",
           "rows": [["Work", "Quick", "Two weeks longer"], ["Bills afterwards", "Same as today", "Lower every year"], ["Spare parts", "Weeks to arrive", "In stock"]],
           "takeaway": "The dearer choice is the cheaper one to live with"}
WIDE = {"font_body": "DejaVu Sans", "font_display": "DejaVu Sans"}       # a wide face (Verdana's widths): what a deck without its own face falls back to
CASES = [(EN, (13.333, 7.5), {}), (ZH, (7.5, 13.333), {}), (LONG, (10, 7.5), {"bg": "#14202B", "ink": "#F3F5F7", "mute": "#AEB9C2"}),
         (dict(LONG, chart=dict(EN["chart"], title="Requests to correct a record fell once patients could read it", takeaway="Most came in the first three months")), (7.5, 7.5), WIDE),
         (EN, (10, 5.625), WIDE), (ZH, (7.5, 10), {})]


def plain(form=None, **more):
    ds, bad = op.complete([dict({"name": "Plain", "accent": "#2E7C93"}, **({"form": form} if form else {}), **more)])
    return (ds or [None])[0], bad


def build(d, words=EN, size=(13.333, 7.5)):
    out = Path(tempfile.mkdtemp())
    (out / "words.json").write_text(json.dumps(words), encoding="utf-8")
    (out / "directions.json").write_text(json.dumps([d]), encoding="utf-8")
    with contextlib.redirect_stdout(io.StringIO()):
        op.build_one(out, 0, out, size)
    return out / "option.pptx", json.loads((out / "notes.json").read_text(encoding="utf-8"))


def words_in(pptx):
    texts = []
    for slide in Presentation(str(pptx)).slides:
        for x in slide.shapes:
            texts += [x.text_frame.text] if x.has_text_frame else [c.text for r in x.table.rows for c in r.cells] if x.has_table else []
    return "".join("".join(texts).split())


def held(words):
    yield from (words["title"], words["subtitle"])
    for page in ("points", "steps"):
        yield words[page]["title"]
        for pair in words[page]["items"]:
            yield from pair


def longer(form):
    """The deck built after the pick: more things on a page than the option showed, heads alone, a page of its own, a last page."""
    prs = dk.blank_deck(13.333, 7.5)
    k = sp.use(plain(form, accent="#1F3A6E")[0], prs, LONG)
    k.sections = ["Findings", "The round", "Help"]
    k.cover(LONG)
    for kind, page in LATER:
        getattr(k, kind)(page)
    s, x, y, w, h = k.page("What waiting would cost", at="Help")
    for i, item in enumerate((("Today", "Two people a shift"), ("From May", "Three people a shift"))):
        left = x + i * (w + 0.3) / 2
        k.block(s, left, y, (w - 0.3) / 2, h, k.kinds[i]["fill"])
        k.pair(s, left + 0.3, y, (w - 0.3) / 2 - 0.6, h, item, (28, 20), k.on)
    k.compare(OPTIONS)
    k.chart(dict(EN["chart"], nav="Help"), "Sample data, not real figures")
    k.cover(dict(LONG, title="Thank you", subtitle="Questions go to the office"))
    pptx = Path(tempfile.mkdtemp()) / "deck.pptx"
    prs.save(str(pptx))
    return pptx, [w for _kind, page in LATER for w in [page["title"]] + sum(page["items"], [])] + ["What waiting would cost", "Three people a shift", "Thank you"] + sum(OPTIONS["rows"], [OPTIONS["takeaway"]])


def one(case):
    """One form with one deck: (what is wrong with it, the composition of its pages)."""
    form, i = case
    if i < len(CASES):
        words, size, ground = CASES[i]
        pptx, notes = build(plain(form, **ground)[0], words, size)
        want = list(held(words))
    else:
        (pptx, want), size, notes = longer(form), "longer deck", []
    fails = ["{} {}: {}".format(form, size, n) for n in notes]
    said = words_in(pptx)
    fails += ["{} {}: {!r} is on no page".format(form, size, w) for w in want if "".join(w.split()) not in said]
    for n, slide in enumerate(Presentation(str(pptx)).slides, 1):       # what stands on the page as its heading is its title, read first
        text = [x for x in slide.shapes if x.has_text_frame and x.text_frame.text.strip()]
        if slide.shapes.title is None or slide.shapes.title.top < 0 or text[0] != slide.shapes.title:
            fails.append("{} {}: page {}'s title is not its visible heading, first of its words".format(form, size, n))
        if form == "hub" and n > 1 and i < len(CASES) and size[1] >= size[0]:      # white words stay on the disc they were set on
            disc = max(slide.shapes, key=lambda x: x.width)
            box = lint_deck._rbox(next(b for b in lint_deck._boxes(slide, *size) if b["text"] and slide.shapes.title.text_frame.text[:9] in b["full"]))
            cx, cy, r = (disc.left + disc.width / 2) / 914400, (disc.top + disc.height / 2) / 914400, disc.width / 2 / 914400
            fails += ["{} {}: page {}'s title leaves its disc".format(form, size, n) for x in box[::2] if (x - cx) ** 2 + (box[3] - cy) ** 2 > r * r]
        said_at = [(lint_deck._rbox(b), b["full"][:20]) for b in lint_deck._boxes(slide, *(size if i < len(CASES) else (13.333, 7.5))) if b["text"]]
        fails += ["{} {}: page {}: {!r} runs into {!r}".format(form, size, n, a, b) for j, (p, a) in enumerate(said_at) for q, b in said_at[j + 1:]
                  if min(p[2], q[2]) - max(p[0], q[0]) > 0.03 and min(p[3], q[3]) - max(p[1], q[1]) > 0.06]
        for x in slide.shapes:
            fills = [p.series[i].format.fill.fore_color.rgb for p in x.chart.plots for i in range(len(p.series))] if x.has_chart and x.chart.plots[0].categories.__len__() < 9 else []
            if len(fills) > 1 and dk.contrast_ratio(*fills[:2]) < 1.6:
                fails.append("{} {}: the chart's two series look alike: {}".format(form, size, fills))
    with contextlib.redirect_stdout(io.StringIO()) as out:
        hard = lint_deck.lint(str(pptx), notes_ok=True)
    out = [ln.strip()[:260] for ln in out.getvalue().splitlines() if ln.startswith("  slide")]
    fails += ["{} {}: lint: {}".format(form, size, ln) for ln in out if "] TEXT CONTRAST" in ln or (hard and "[" not in ln[:20])]
    return fails, [cp.signature(str(pptx), p) for p in range(4)] if i == 0 else None


def main():
    fails: list[str] = []

    def check(cond, msg):
        if not cond:
            fails.append(msg)
    names = list(sp.FORMS)
    cases = [(f, i) for f in names for i in range(len(CASES) + 1)]
    with ProcessPoolExecutor(4) as pool:
        for bad, _sig in (got := list(pool.map(one, cases))):
            fails.extend(bad)
    pages = {f: sig for (f, i), (_bad, sig) in zip(cases, got) if i == 0}
    apart = {(a, b): sum(cp.divergence(pages[a][p], pages[b][p]) for p in range(4)) / 4 for i, a in enumerate(names) for b in names[i + 1:]}
    near = sorted(apart, key=apart.get)[:3]
    check(len(names) >= 12 and apart[near[0]] > cp.SAME_COMPOSITION, "no two forms are the same pages: {}".format([(n, round(apart[n], 3)) for n in near]))

    cards = build(plain()[0])[0]
    check([cp.signature(str(cards), i) for i in range(4)] == pages["cards"], "no form named: the cards")
    wrong = plain("accordion")[1]
    check(len(wrong) == 1 and all(n in wrong[0] for n in names), "an unknown form is named, with the ones there are: {}".format(wrong))
    with contextlib.redirect_stdout(io.StringIO()) as out:
        check(op.main(["--forms"]) == 0, "--forms needs no folder")
    check(all(n in out.getvalue() and len(sp.FORMS[n][0].fits) > 30 for n in names), "--forms lists them all, each with what it is for")
    bare = Path(tempfile.mkdtemp())
    (bare / "words.json").write_text(json.dumps({k: {a: b for a, b in v.items() if a != "nav"} if isinstance(v, dict) else v for k, v in EN.items()}), encoding="utf-8")
    (bare / "directions.json").write_text(json.dumps([{"name": "Plain", "accent": "#2E7C93", "form": "sidebar"}]), encoding="utf-8")
    with contextlib.redirect_stdout(io.StringIO()) as out:
        code = op.main([str(bare), "--images", "none"])
    check(code == 2 and "nav" in out.getvalue(), "a form that prints the section names asks for them: {} {}".format(code, out.getvalue()[-400:]))

    def refused(call, *said):
        try:
            call()
        except ValueError as e:
            return all(w in str(e) for w in said)
    k = sp.use(plain("tabs")[0], dk.blank_deck(13.333, 7.5), EN)
    check(refused(lambda: k.points(dict(EN["points"], items=[["a", "b"]] * 6)), "6 items", "2 to 4"), "more than a page holds is refused, not cut")
    check(refused(lambda: k.points(dict(EN["points"], nav="Elsewhere")), "Elsewhere", "k.sections"), "a section nobody listed is named")
    check(refused(lambda: k.compare(dict(OPTIONS, nav="Quiet days", pick="Neither")), "2-4 columns", "pick"), "a pick that is not one of the options is refused")
    k = sp.use(plain("stairs", **WIDE)[0], prs := dk.blank_deck(7.5, 7.5), LONG)
    with contextlib.redirect_stdout(io.StringIO()) as out:
        k.points(dict(LONG["points"], items=LONG["points"]["items"] * 2))
    check(len(k.tight) == 1 and "Two worries" in out.getvalue() and len(prs.slides) == 1, "a page too full for its size is drawn once and named: {}".format(k.tight))
    for f in names:                                              # a long word is set smaller, not cut in two; one that no size holds is named
        k = sp.use(plain(f)[0], dk.blank_deck(13.333, 7.5), EN)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            k.cover(dict(EN, title="Krankenversicherungsbeiträge verständlich erklärt"))
            check(not k.tight, "{}: a long word keeps its line: {}".format(f, k.tight))
            k.steps(dict(EN["steps"], title="Donaudampfschifffahrtsgesellschaftskapitänswitwenversicherungsbeiträge" * 2))
        check(len(k.tight) == 1 and "cut in two" in out.getvalue(), "{}: a word too long for the page is named: {}".format(f, k.tight))
    # the colour the user names is the colour of the title bar, the numbers and the strong fields, wherever white words can stand on it
    for accent, exact in (("#1F3F66", True), ("#3E7D4F", True), ("#333333", True), ("#F5C400", False)):
        d, _ = plain("report", accent=accent)
        k = sp.use(d, prs := dk.blank_deck(13.333, 7.5), EN)
        k.points(EN["points"])
        fills = {str(x.fill.fore_color.rgb) for x in prs.slides[0].shapes if getattr(getattr(x, "fill", None), "type", None) == 1}
        check((accent[1:] in fills) == exact, "an accent of {} fills the title bar {}: {}".format(accent, "as it is" if exact else "in a darker tone", fills))
    d, _ = plain("sidebar", accent="#1F3F66", bg="#14202B", ink="#FFFFFF")
    k = sp.use(d, dk.blank_deck(13.333, 7.5), EN)
    check(dk.contrast_ratio(dk._as_rgb(k.solid), dk.GROUND) >= 3, "on a dark page a dark accent still parts from the page: {}".format(k.solid))

    import icons
    from PIL import Image
    icons.icon_png = lambda name, out, **kw: (Image.new("RGBA", (320, 320), "white").save(out), out)[1]
    k = sp.use(plain()[0], prs := dk.blank_deck(13.333, 7.5), EN)
    k.points(dict(EN["points"], icons=["tabler:a", "tabler:b", "tabler:c"]))
    check(sum(x.shape_type == 13 for x in prs.slides[0].shapes) == 3, "icons named on a page are drawn")
    check(refused(lambda: k.points(dict(EN["points"], icons=["tabler:a"])), "1 icons for 3 items"), "and counted")

    check(lw.cut_cost("社区图书馆年度", 4) > 1 >= lw.cut_cost("社区图书馆年度", 5), "a Chinese noun keeps its last character")
    ja = dict(EN, title="地域の夜間救急をどう立て直すか", points=dict(EN["points"], title="夜の負担は三つの原因から"))
    check("サンプルデータ" in words_in(build(plain()[0], ja)[0]), "a Japanese deck says in Japanese that its figures are a sample")
    for f in fails:
        print("FAIL", f)
    if fails:
        raise SystemExit(1)
    print("closest forms:", ", ".join("{}/{} {:.2f}".format(*n, apart[n]) for n in near))
    print("[test_structured_pages] ok")


if __name__ == "__main__":
    main()
