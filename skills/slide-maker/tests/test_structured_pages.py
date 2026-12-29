#!/usr/bin/env python3
"""The structured option has forms (the user, 2026-12-27: one structured layout is too few). Held here: each form is its own
arrangement, holds any count of points and steps, any script, size and ground without losing a word or failing the lint; a wrong
or missing value is named with the right ones; and the finished deck is built with the same form."""
from __future__ import annotations
import _hermetic  # noqa: F401,E402 — never read the user's own taste.md / taste ledger
import contextlib, inspect, io, json, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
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


OWN = '''import structured_pages as sp


class Form(sp.FORMS["brief"][0]):
    """Two sides face each other: a field of colour on each half, the title in the band between them and the top."""
    fits = "for and against"

    def cover(self, words):
        s, m, W, H, u = self.new(words["title"])
        w, h = (W / 2, H) if self.wide else (W, H / 2)
        self.fill(s, 0, 0, w, h, self.lead["fill"])
        self.fill(s, W - w, H - h, w, h, self.solid)
        tw = W - 4 * m
        z = self.heading(tw - u, words["title"], (44, 38, 34, 30), 3)
        t, b = self.tall_as(tw - u, words["title"], z, True), self.tall_as(tw - u, words["subtitle"], 20)
        self.fill(s, 2 * m, (H - t - b - 1.2 * u) / 2, tw, t + b + 1.2 * u, "FFFFFF", why="the title stands between the two sides")
        y = self.put(s, 2 * m + u / 2, (H - t - b - 0.2 * u) / 2, tw - u, words["title"], z, self.on, True, self.head, self.dk.PP_ALIGN.CENTER)
        self.put(s, 2 * m + u / 2, y + 0.2 * u, tw - u, words["subtitle"], 20, self.sch["muted"], align=self.dk.PP_ALIGN.CENTER)

    def page(self, title, at=0, gap=0.3):
        s, m, W, H, u = self.new(title)
        z = self.heading(W - 2 * m, title)
        t = self.tall_as(W - 2 * m, title, z, True)
        self.fill(s, 0, 0, W / 2, t + 0.9 * u, self.lead["field"])
        self.fill(s, W / 2, 0, W / 2, t + 0.9 * u, self.lead["fill"])
        self.put(s, m, 0.45 * u, W - 2 * m, title, z, self.on, True, self.head)
        return s, m, t + 1.2 * u, W - 2 * m, H - t - 1.75 * u

    def points(self, page):
        if not self.wide:
            return super().points(page)
        s, x, y, w, h = self.page(page["title"], self.section(page, 4))
        u, n, g = self.u, len(page["items"]), 0.25 * self.u
        rows = (n + 1) // 2
        bw, bh = (w - g) / 2, (h - g * (rows - 1)) / rows
        z = self.size(bw - 1.9 * u, bh - 0.3 * u, page["items"])
        for i, item in enumerate(page["items"]):
            wide = w if i == n - 1 and n % 2 else bw
            bx, by = x + (i % 2) * (bw + g), y + i // 2 * (bh + g)
            self.block(s, bx, by, wide, bh, self.kinds[i]["fill"])
            self.mark(s, bx + 0.3 * u, by + (bh - u) / 2, u, page, i, self.kinds[i]["disc"])
            self.pair(s, bx + 1.6 * u, by, wide - 1.9 * u, bh, item, z, self.on)
'''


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


def letters(b):
    """Where the letters of a box stand, as the lint reads them: without the empty part of the first and the last line."""
    left, top, right, foot = lint_deck._rbox(b)
    over, under = lint_deck._ink_trim(lint_deck._frame(b))
    return left, top + over, right, foot - under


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
        said_at = [(letters(b), b["full"][:20]) for b in lint_deck._boxes(slide, *(size if i < len(CASES) else (13.333, 7.5))) if b["text"]]
        fails += ["{} {}: page {}: {!r} runs into {!r}".format(form, size, n, a, b) for j, (p, a) in enumerate(said_at) for q, b in said_at[j + 1:]
                  if min(p[2], q[2]) - max(p[0], q[0]) > 0.03 and min(p[3], q[3]) - max(p[1], q[1]) > 0]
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
    for accent, exact in (("#7A1F2B", True), ("#2E7C93", False)):        # a dark one carries whole panels and pages too
        d, _ = plain("sidebar", accent=accent)
        check((sp.use(d, dk.blank_deck(13.333, 7.5), EN).solid == accent[1:]) == exact, "the dark panel of a deck in {}".format(accent))
    d, _ = plain("sidebar", accent="#1F3F66", bg="#14202B", ink="#FFFFFF")
    k = sp.use(d, dk.blank_deck(13.333, 7.5), EN)
    check(dk.contrast_ratio(dk._as_rgb(k.solid), dk.GROUND) >= 3, "on a dark page a dark accent still parts from the page: {}".format(k.solid))

    # a form the agent wrote for one deck: tried like the thirteen before anyone sees it, and found again by the finished deck
    here = Path(tempfile.mkdtemp())
    direction, bad = op.complete([{"name": "Sides", "form": "sides.py", "accent": "#7A4E9E", "cover": "split-vertical", "skeleton": "split"}])
    check(not bad, "a form in a file of its own is accepted: {}".format(bad))
    check("cover, skeleton" in "".join(op.complete([{"name": "Sides", "form": "sides.py", "accent": "#7A4E9E"}])[1]), "and says where its own ink sits")

    def tried(case):
        code, words, size = case
        folder = Path(tempfile.mkdtemp())
        (folder / "sides.py").write_text(code, encoding="utf-8")
        (folder / "words.json").write_text(json.dumps(words), encoding="utf-8")
        (folder / "directions.json").write_text(json.dumps(direction), encoding="utf-8")
        run = subprocess.run([sys.executable, op.__file__, str(folder), "--build", "0", "--out", str(folder), "--size", "{}x{}".format(*size)],
                             capture_output=True, text=True)
        return json.loads((folder / "notes.json").read_text(encoding="utf-8")) if run.returncode == 0 else [run.stderr[-600:]]
    wide, two = (13.333, 7.5), dict(EN, points=dict(EN["points"], items=EN["points"]["items"][:2]))
    renamed = 'import structured_pages as sp\nclass Form(sp.FORMS["report"][0]):\n    pass\n'
    corner = OWN.replace("bh = (w - g) / 2, (h - g * (rows - 1)) / rows", "bh = (w - g) / 2, (h - g * 2) / 3")
    fixed = OWN.replace("rows = (n + 1) // 2", 'rows = (n + 1) // 2 if page["items"][2] else 0')
    lost = OWN.replace("bh, item, z, self.on)", 'bh, ("Point", item[1]), z, self.on)')
    across = OWN.replace(', why="the title stands between the two sides"', "")
    hollow = OWN + """
    def steps(self, page):
        s, x, y, w, h = self.page(page["title"], self.section(page, 5))
        n, u = len(page["items"]), self.u
        bw = (w - 0.2 * u * (n - 1)) / n
        z = self.size(bw - 0.4 * u, 0.4 * h, page["items"], 16)
        for i, item in enumerate(page["items"]):
            self.fill(s, x + i * (bw + 0.2 * u), y, bw, h, self.kinds[0]["fill"])
            self.pair(s, x + i * (bw + 0.2 * u) + 0.2 * u, y + 0.1 * u, bw - 0.4 * u, 0.4 * h, item, z, self.on, at=0)
"""
    borrowed = OWN[:OWN.index("    def cover(")] + OWN[OWN.index("    def page("):]
    inner = OWN[:OWN.index("    def page(")]                      # all of the idea on the cover, the pages as in `cards`
    pale = borrowed.replace("    def page(", """    def cover(self, words):
        s, m, W, H, u = self.new(words["title"])
        self.put(s, m, 0.4 * H, 0.4 * W, words["title"], 32, bold=True, face=self.head)
        self.ring(s, 0.75 * W, H / 2, 2 * u, 0.4 * u, [self.lead["field"]] * 4)

    def page(""", 1)
    idle = OWN + """
    def steps(self, page):
        s, x, y, w, h = self.page(page["title"], self.section(page, 5))
        n, u = len(page["items"]), self.u
        self.ring(s, x + h / 2, y + h / 2, h / 2, 0.3 * h, [self.lead["fill"]] * n)
        z = self.size(w - h - u, h / n - 0.1 * u, page["items"], 24)
        for i, item in enumerate(page["items"]):
            self.pair(s, x + h + u, y + i * h / n, w - h - u, h / n, item, z, self.on)
"""
    foot = OWN.replace("        return s, m, t + 1.2 * u,", """        self.fill(s, 0, H - 0.5 * u, W, 0.5 * u, self.deep)
        for i, name in enumerate(("For", "Against", "Your vote")):
            self.put(s, i * W / 3, H - 0.5 * u, W / 3, name, 14, "FFFFFF", h=0.5 * u)
        return s, m, t + 1.2 * u,""")
    dead = OWN.replace("        return s, m, t + 1.2 * u,", """        self.ring(s, W - m - 0.4 * u, H - 0.45 * u, 0.4 * u, 0.15 * u,
                  [self.deep if i == 9 else self.lead["field"] for i in range(3)])
        return s, m, t + 1.2 * u,""").replace("H - t - 1.75 * u", "H - t - 2.2 * u")
    stood = """import structured_pages as sp
class Form(sp.FORMS["cards"][0]):
    fits = "a routine"
    def page(self, title, at=0, gap=0.3):
        return self.crest(title, "ring", at, gap)
    def cover(self, words):
        s, m, W, H, u = self.new(words["title"])
        b = self.put(s, m, 0.3 * H, 0.45 * W, words["title"], 36, bold=True, face=self.head)
        self.put(s, m, b, 0.45 * W, words["subtitle"], 20)
        self.figure(s, "ring", 0.57 * W, 0.14 * H, 0.36 * W, 0.72 * H, len(words["steps"]["items"]), words["steps"])
    def steps(self, page):
        return self.relation(page, "ring")
"""
    assert len({OWN, corner, fixed, lost, across, hollow, borrowed, pale, dead, idle, foot}) == 11
    with ThreadPoolExecutor(4) as pool:                           # each is a build of its own, so they run side by side
        fine, chinese, upright, renamed, corner, fixed, lost, across, hollow, borrowed, inner, pale, marked, dead, lit, idle, foot, told, stood = pool.map(tried, [
            (OWN, EN, wide), (OWN, ZH, (10, 5.625)), (OWN, LONG, (7.5, 13.333)), (renamed, EN, wide), (corner, two, wide), (fixed, EN, wide),
            (lost, EN, wide), (across, EN, wide), (hollow, EN, wide), (borrowed, EN, wide),
            (inner, EN, wide), (pale, EN, wide),
            (pale.replace('[self.lead["field"]] * 4)', '[self.deep] * 4)'), EN, wide), (dead, EN, wide),
            (dead.replace("== 9", '== self.lit(at)'), EN, wide), (idle, EN, wide), (foot, EN, wide),
            (foot.replace("s, m, W, H, u = self.new(title)", "s, m, W, H, u = self.new(title); self.to_the_foot(s)"), EN, wide), (stood, ZH, wide)])
    check(not stood, "a form in a dozen lines on a ready relation passes: {}".format(stood))
    check(not fine + chinese + upright, "a form that holds what the ready ones hold passes, in any language and size: {}".format(fine + chinese + upright))
    check(len(renamed) == 1 and '"report"' in renamed[0], "a ready form under another name is called by its own: {}".format(renamed))
    check(any("empty band" in n and "Most days" in n for n in corner), "a page left half empty is named: {}".format(corner))
    check(len(fixed) == 1 and "2 points" in fixed[0] and "IndexError" in fixed[0] and "sides.py line" in fixed[0],
          "a form that only holds three points is named, with its line: {}".format(fixed))
    check(any("not on the page" in n and "Ships pass" in n for n in lost), "words left off are named: {}".format(lost))
    check(any("across each other" in n and "why=" in n for n in across) and not any("more words" in n for n in across),
          "shapes that cross are not called too many words: {}".format(across))
    check(len(borrowed) == 1 and "the cover of `brief`" in borrowed[0], "a ready form's cover is not taken for its own: {}".format(borrowed))
    check(len(inner) == 1 and "only the cover says" in inner[0], "a shape that only the cover has is named: {}".format(inner))
    check(any("nothing on it" in n for n in idle), "a large shape beside the steps with nothing on it is named: {}".format(idle))
    check(any("to_the_foot" in n for n in foot) and not any("more words" in n for n in foot) and not told,
          "a band at the foot is not called too many words, and passes once it is declared: {} {}".format(foot, told))
    check(len(dead) == 1 and "says nothing there" in dead[0] and not lit, "a small shape that never changes is named, one that lights the "
          "part is not: {} {}".format(dead, lit))
    check(any("pale shape" in n for n in pale) and not any("pale shape" in n for n in marked),
          "a cover whose shape is pale and says nothing is named, a strong one is not: {} {}".format(pale, marked))
    check(any("blocks are" in n for n in hollow), "tall blocks with their words at the top are named: {}".format(hollow))
    (here / "sides.py").write_text(OWN, encoding="utf-8")
    keep = sys.argv[0]
    sys.argv[0] = str(here / "build.py")                          # the finished deck: the file stands beside its build script
    k = sp.use(direction[0], prs := dk.blank_deck(13.333, 7.5), EN)
    sys.argv[0] = keep

    def verdict(p):
        s, x, y, w, _h = k.page(p["title"])
        k.put(s, x, y, w, p["say"], 48, bold=True, face=k.head)
    k.fitted(verdict, {"title": "What we heard", "say": "Both sides want fewer lorries"})
    check(len(prs.slides) == 1 and not k.tight + k.thin and "fewer lorries" in prs.slides[0].shapes[-1].text_frame.text, "a page drawn for this deck is sized like the others")

    def top_only(p):                                              # a page drawn for one deck fills its room, or is named while it is built
        s, x, y, w, h = k.page(p["title"])
        for i, item in enumerate(p["items"]):
            k.pair(s, x + i * w / 2, y, w / 2 - 0.3, 0.3 * h, item, (24, 18), k.on)
    with contextlib.redirect_stdout(io.StringIO()) as out:
        k.fitted(top_only, dict(two["points"], title="Half a page"))
    check(len(k.thin) == 1 and "'Half a page'" in out.getvalue() and "empty band" in k.thin[0], "a page of this deck left half empty is named: {}".format(k.thin))
    ready = sp.use(plain("sidebar", **WIDE)[0], dk.blank_deck(7.5, 13.333), EN)
    ready.sections = ["Help"]
    ready.points(dict(LATER[1][1]))
    check(not ready.tight + ready.thin, "a ready page with little on it is left alone: {}".format(ready.thin))
    # the six relations: any count, page shape and frame keeps every word, at a size a room can read, and leaves no page half empty
    five = {"title": "How the barrier's year goes round", "items": (EN["points"]["items"] + EN["steps"]["items"])[:5]}
    grid = {"stages": ["Spring", "Storm"], "cells": [["Look", "Shut"], ["", "Watch"], ["Paint", ""]]}
    for form, size in (("cards", (13.333, 7.5)), ("hub", (13.333, 7.5)), ("house", (10, 7.5)), ("cards", (7.5, 13.333))):
        r = sp.use(plain(form, **WIDE)[0], dk.blank_deck(*size), EN)
        for kind in sp.FORMS["cards"][0].RELATIONS:
            for n, more in [(3, {}), (5, {})] + ([(3, grid)] if kind == "lanes" else []):
                page = dict(five, items=five["items"][:n], **more, **({"sides": ["For", "Against"]} if kind == "sides" else {}))
                r.relation(page, kind)
                s = list(r.prs.slides)[-1]
                runs = [(q.text, q.font.size.pt / r.u) for x in s.shapes if x.has_text_frame for p in x.text_frame.paragraphs for q in p.runs]
                said, where = re.sub(r"\s", "", "".join(a for a, _z in runs)), "{} on {} {}: {} of {}".format(kind, form, size, n, "a grid" if more else "items")
                check(all(re.sub(r"\s", "", a) in said for i in page["items"] for a in i), where + " loses words")
                check(not r.tight + r.thin + sp.empty(s, size), "{}: {}".format(where, r.tight + r.thin + sp.empty(s, size)))
                check(min(z for a, z in runs if len(a) > 2) >= 11, "{}: type too small to read".format(where))
    check(refused(lambda: r.relation(five, "wheel"), "wheel", "ring"), "an unknown relation is refused with the ones there are")
    check(refused(lambda: r.relation(five, "sides"), "name the two sides"), "two sides need their names")
    check(refused(lambda: r.relation(dict(five, items=five["items"][:1]), "ring"), "takes 2 to 5"), "one item is no relation")
    check(refused(lambda: r.relation(dict(five, stages=["Spring"]), "lanes"), "go together"), "stages without cells are refused")

    with tempfile.TemporaryDirectory() as where:                  # a form of its own stands on a relation in one line
        Path(where, "year.py").write_text("""import structured_pages as sp
class Form(sp.FORMS["cards"][0]):
    fits = "a year"
    def steps(self, page):
        return self.relation(page, "ring")
""", encoding="utf-8")
        y = sp.use(dict(plain("cards", **WIDE)[0], form="year.py"), dk.blank_deck(13.333, 7.5), EN, folder=where)
        y.steps(five)
        # beside a column of its own: side by side while that keeps the usual size, one under the other where that sets them larger
        for share, rows in ((0.7, 1), (0.42, 4)):
            Path(where, "aside.py").write_text("""import structured_pages as sp
class Form(sp.FORMS["cards"][0]):
    fits = "a column at the right"
    def page(self, title, at=0, gap=0.3):
        s, x, y, w, h = super().page(title, at, gap)
        return s, x, y, {} * w, h
""".format(share), encoding="utf-8")
            a = sp.use(dict(plain("cards", **WIDE)[0], form="aside.py"), dk.blank_deck(13.333, 7.5), EN, folder=where)
            a.steps(EN["steps"])
            tops = {q.top for q in a.prs.slides[0].shapes if q.has_text_frame and q.text_frame.text in [i[0] for i in EN["steps"]["items"]]}
            check(len(tops) == rows, "four steps in {:.0%} of the width stand in {} rows, not {}".format(share, len(tops), rows))
    check(len(y.prs.slides) == 1 and not y.tight, "steps() that returns a relation draws one page: {} slides, {}".format(len(y.prs.slides), y.tight))
    # whatever ready form it starts from, a page() of its own is the frame of every page
    with tempfile.TemporaryDirectory() as where:
        for form in sp.FORMS:
            Path(where, "framed.py").write_text("""import structured_pages as sp
class Form(sp.FORMS["{}"][0]):
    fits = "a frame of its own"
    def page(self, title, at=0, gap=0.3):
        s, m, W, H, u = self.new(title)
        self.dk.overlap_intent(self.dk.box(s, m, 0.4 * u, 0.3 * u, 0.6 * u, fill=self.deep), "the mark of this frame")
        self.put(s, m + 0.5 * u, 0.4 * u, 0.7 * W, title, 20, bold=True, face=self.head)
        return s, m, 1.5 * u, W - 2 * m, H - 2.1 * u
""".format(form), encoding="utf-8")
            b = sp.use(dict(plain(form, **WIDE)[0], form="framed.py"), dk.blank_deck(13.333, 7.5), EN, folder=where)
            b.points(EN["points"]), b.steps(EN["steps"]), b.chart(EN["chart"], "a source"), b.compare(OPTIONS), b.relation(EN["steps"], "road")
            bare = [i for i, s in enumerate(b.prs.slides) if not any("the mark of this frame" in q.name for q in s.shapes)]
            check(len(b.prs.slides) == 5 and not bare, "a frame of its own on `{}` is left out on pages {}".format(form, bare))
    y.sections = ["One", "Two", "Three"]
    small = [len([q for q in y.crest("A title", "ring", at)[0].shapes if "part of the ring" in q.name]) for at in (0, "Two")]
    y.large = "ring"
    small.append(len([q for q in y.crest("A title", "ring", "Two")[0].shapes if "part of the ring" in q.name]))
    y.large = "road"
    small.append(len([q for q in y.crest("A title", "ring", "Two")[0].shapes if "part of the ring" in q.name]))
    y.large = None
    check(small == [0, 3, 0, 3], "the small shape stands by the title of a page that has a section, but not beside the same one large: {}".format(small))
    s = y.new("lit")[0]
    y.figure(s, "ring", 1, 1, 2, 2, 4, lit=2)
    fills = [str(x.fill.fore_color.rgb) for x in s.shapes if not x.has_text_frame or not x.text_frame.text]
    check(fills.count(str(dk._as_rgb(y.deep))) == 1, "one part of a small ring is lit: {}".format(fills))
    check(refused(lambda: sp.use(dict(direction[0], form="gone.py"), prs, EN), "gone.py", "beside directions.json"), "a missing file is named, with where it was looked for")
    with contextlib.redirect_stdout(io.StringIO()) as out:
        check(op.main([str(here / "new"), "--new", "Two sides", "--like", "split"]) == 0 and op.main([str(here / "new"), "--new", "X", "--like", "nope"]) == 2, "--like starts one")
    made = (here / "new" / "two_sides.py").read_text(encoding="utf-8")
    compile(made, "two_sides.py", "exec")
    check("class _Split" in made and 'sp.FORMS["split"]' in made, "from the ready form it names")
    spots = k.ring(k.new("Ring")[0], 4, 4, 2, 0.5, ["2E7C93"] * 4)
    check([(x > 4, y > 4) for x, y in spots] == [(True, False), (True, True), (False, True), (False, False)], "a ring runs clockwise from the top: {}".format(spots))
    for call, args in re.findall(r"self\.(\w+)\(([^()]*(?:\([^()]*\)[^()]*)*)", made):      # the kit its author is told about is the kit there is
        known = {p for c in sp.Form.__mro__ if call in vars(c) for p in inspect.signature(vars(c)[call]).parameters}
        check(known, "the starter names self.{}(), which does not exist".format(call))
        check(set(re.findall(r"(\w+)=", args)) <= known, "self.{}() does not take what the starter gives it: {}".format(call, args))
    import icons
    from PIL import Image
    icons.icon_png = lambda name, out, **kw: (Image.new("RGBA", (320, 320), "white").save(out), out)[1]
    k = sp.use(plain()[0], prs := dk.blank_deck(13.333, 7.5), EN)
    k.points(dict(EN["points"], icons=["tabler:a", "tabler:b", "tabler:c"]))
    check(sum(x.shape_type == 13 for x in prs.slides[0].shapes) == 3, "icons named on a page are drawn")
    check(refused(lambda: k.points(dict(EN["points"], icons=["tabler:a"])), "1 icons for 3 items"), "and counted")

    # the page's colour is chosen alone: words, quiet fields and an accent of the same colour follow it
    check(sp.defaults({"accent": "#2E7C93"}) == {**sp.STRUCTURED, "accent": "#2E7C93", "cover": sp.FORMS["cards"][1], "skeleton": sp.FORMS["cards"][2]}, "a white page keeps its colours")
    own_ink = {"bg": "#14202B", "ink": "#FFE9B0", "mute": "#AEB9C2", "accent": "#2E7C93"}
    check({k: v for k, v in sp.legible(own_ink).items()} == own_ink, "words that can be read keep the colour they were given")
    for i, ground in enumerate(("#F7F3EA", "#14202B", "#12332B", "#8FA3AD", "#F28C28", "#2E7C93", "#0B0B0B")):
        for form in list(sp.FORMS)[i % 3::3]:
            for accent in ("#2E7C93", ground):
                d = plain(form, bg=ground, accent=accent)[0]
                k = sp.form_class(d)(prs := dk.blank_deck(13.333, 7.5), d, EN)
                k.sections = [str(EN[p].get("nav") or EN[p]["title"]) for p in ("points", "steps", "chart")] + [OPTIONS["nav"]]
                k.cover(EN), k.points(EN["points"]), k.steps(EN["steps"]), k.chart(EN["chart"], "a source"), k.compare(OPTIONS), k.relation(EN["steps"], "ring")
                path = Path(tempfile.mkdtemp(), "ground.pptx")
                prs.save(str(path))
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    lint_deck.lint(str(path), notes_ok=True)
                faint = [ln.strip() for ln in out.getvalue().splitlines() if "INVISIBLE TEXT" in ln or "LOW CONTRAST" in ln]
                check(not faint, "`{}` on {} with the accent {}: {}".format(form, ground, accent, faint[:3]))
                parts = dk.contrast_ratio(dk._as_rgb(d["accent"].lstrip("#")), dk._as_rgb(ground.lstrip("#")))
                check(accent != ground or ground == "#F7F3EA" or parts >= 3, "an accent like its page {} must part from it: {:.2f}".format(ground, parts))

    lit = [sp.form_class(d)(dk.blank_deck(13.333, 7.5), d, EN) for d in (plain("split", bg="#14202B", accent=a)[0] for a in ("#F2A516", "#2E7C93"))]
    check(lit[0].band != lit[0].deep and lit[1].band == lit[1].deep, "on a dark page a bright accent makes no brown fields, and a deep one keeps its own")
    icon = str(Path(tempfile.mkdtemp(), "white.png"))
    Image.new("RGBA", (64, 64), "white").save(icon)
    for k, ink in zip(lit, ("dark", "white")):                  # the rings and discs of a bright accent are that accent, with dark ink in them
        for kind in k.RELATIONS:
            k.relation(dict(EN["steps"], pngs=[icon] * len(EN["steps"]["items"]), sides=["For", "Against"]), kind)
        k.number(s := k.new("Discs")[0], 1, 2, 1, 0, k.deep)
        fills = {str(q.fill.fore_color.rgb) for page in k.prs.slides for q in page.shapes if q.shape_type in (1, 5) and q.fill.type == 1}
        check((str(k.accent) in fills) and (k.deep == str(k.accent) or k.deep not in fills), "{}: the shapes are the user's colour, not a brown: {}".format(k.accent, sorted(fills)))
        said = next(r.font.color.rgb for q in s.shapes if q.has_text_frame and q.text_frame.text == "1" for r in q.text_frame.paragraphs[0].runs)
        seen = {Image.open(io.BytesIO(q.image.blob)).convert("RGB").getpixel((9, 9)) for page in k.prs.slides for q in page.shapes if q.shape_type == 13}
        dark = {dk.contrast_ratio("%02X%02X%02X" % c, dk.WHITE) > 7 for c in seen}
        check(dark == {ink == "dark"} and (str(said) == "FFFFFF") == (ink == "white"), "{}: {} numbers and icons in them: {} {}".format(k.accent, ink, said, seen))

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
