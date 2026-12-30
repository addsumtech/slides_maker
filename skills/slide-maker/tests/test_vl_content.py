#!/usr/bin/env python3
"""The visual languages' figure pages (k.frame / chart / table / process, vl_content.py) on inputs nobody tuned them on:
every ground at 13.333in, the other canvases on a rotating ground, English, Chinese and long copy.

A page must BUILD, hand back a usable rect inside the page, keep its words inside the page, keep every colour readable
(lint: no INVISIBLE / CONTRAST finding), and carry nothing PowerPoint repairs. Refusals name what to change."""
from __future__ import annotations
import _hermetic  # noqa: F401,E402 — never read the user's own taste.md / taste ledger
import contextlib, io, os, re, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import deckkit as dk
import visual_languages as vl
import vl_content

E = 914400
SHORT = {
    "chart": dict(kicker="Evidence", title="Out-of-stock time fell from 11% to 4%", categories=["Before", "Week 4", "Week 8"],
                  series=[("Out of stock", [0.11, 0.07, 0.04])], lead=2, value_fmt="0%", stat="4 in 5",
                  takeaway="Four in five gaps are now filled the same day", source="Test data, eight weeks"),
    "table": dict(title="自注意力的串行步数不随序列变长", rows=[["层类型", "计算量", "串行步数"], ["自注意力", "O(n²·d)", "O(1)"],
                                                ["循环层", "O(n·d²)", "O(n)"]], lead=0, takeaway="代价在单层：序列很长时变贵",
                  source="测试数据"),
    "process": dict(title="缺货到补货，只剩一次确认", steps=[("拍摄", "每 15 分钟一次"), ("标记", "空位或错放"), ("补货", "确认即可")], lead=2),
    "frame": dict(title="A page for a figure you draw yourself", stat="71%", takeaway="Hardware is already in the cost"),
}
LONG = {
    "chart": dict(kicker="Annual review of the repair network",
                  title="Paying stores grew every quarter while trials stayed level and almost nobody left the service",
                  categories=["Q1 2025", "Q2 2025", "Q3 2025", "Q4 2025", "Q1 2026", "Q2 2026"],
                  series=[("Paying", [3, 6, 9, 14, 19, 26]), ("On trial", [5, 6, 6, 7, 7, 8]), ("Left", [1, 1, 1, 1, 2, 1])], lead=0,
                  takeaway="Twenty-six stores pay today, and three more are in talks for the autumn",
                  source="Internal records, October 2026; a store counts from its first paid month"),
    "table": dict(title="为什么每条街道都值得拥有一个修理自己物品的地方，而不是随手扔掉",
                  rows=[["方案", "面向谁", "多久看一次", "价格"], ["自助修理点", "步行十分钟内的居民", "每周三次", "免费，零件自理"],
                        ["上门维修", "整个城市", "随叫随到", "按次收费"], ["厂家售后", "保修期内的机主", "工作日", "保修期内免费"],
                        ["直接更换", "所有人", "随时", "一台新机的价钱"]], lead=0, stat="1,250 件",
                  takeaway="一年里没有被扔掉的物品，按门口登记的数量统计", source="志愿者手册与门口登记表，2026"),
    "process": dict(title="From a broken lamp at the door to a working one on the way home",
                    steps=[("Sign in", "Write the object and its fault in the bench notebook"), ("Diagnose", "Find the fault together"),
                           ("Repair", "The visitor holds the screwdriver"), ("Test", "Ten minutes on the bench"),
                           ("Write it down", "The note becomes next year's manual")], lead=2, stat="98.6%",
                    takeaway="Most objects go home working the same evening", source="Door register, 2026"),
    "frame": dict(kicker="社区修理网络 · 年度回顾", title="十二个月的夜晚、工作台和借来的工具教会我们的事", stat="1,250,000",
                  takeaway="按门口登记的数量统计，逐件称重后得到的公斤数", source="门口登记表，2026"),
}
CANVAS = [(10.0, 5.625), (10.0, 7.5), (7.5, 7.5), (8.27, 11.69)]


def job(a):
    """One language on one ground and canvas: every page, short or long copy; returns its faults."""
    L, g, W, H, which = a
    why = []
    os.chdir(tempfile.mkdtemp(prefix="vlc_"))
    prs = dk.blank_deck(W, H)
    with contextlib.redirect_stdout(io.StringIO()):
        k = vl.use(L, prs, ground=g)
    before = str(dk.THEME["ground"])
    stand_in = sys.platform != "darwin" and any(dk._font_substituted(k.face(r)) for r in ("display", "body"))
    pages = []
    for page, f in (SHORT if which == "short" else LONG).items():
        if W == H and which == "long":         # beside this much copy a 7.5in square holds four short steps and three rows
            f = dict(f, **({"steps": [("Sign in", "Name the fault"), ("Diagnose", "Find it together"), ("Repair", "You hold the tool"),
                                      ("Test", "Ten minutes")]} if page == "process" else {"rows": f["rows"][:4]} if page == "table" else {}))
        s = k.new_slide()
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                x, y, w, h = getattr(k, page)(s, **f)
        except vl.VLTextOverflow as e:
            if not stand_in:              # wider stand-in faces may refuse the longest copy, by name, which is right there
                why.append("{}: refused ({})".format(page, str(e)[:140]))
            pages.append(page)
            continue
        pages.append(page)
        if not (x >= 0 and y > 0 and x + w <= W + 0.01 and y + h <= H + 0.01 and w > 0.3 * W and h >= 0.99):
            why.append("{}: the figure's rect is {:.1f},{:.1f} {:.1f}x{:.1f} on {}x{}".format(page, x, y, w, h, W, H))
        for sh in s.shapes:
            if sh.has_text_frame and sh.text_frame.text.strip() and sh.top is not None and sh.top >= 0:
                r, b = (sh.left + sh.width) / E, (sh.top + sh.height) / E
                if sh.left < 0 or r > W + 0.02 or b > H + 0.02:
                    why.append("{}: {!r} runs off the page".format(page, sh.text_frame.text[:30]))
        said = " ".join(sh.text_frame.text for sh in s.shapes if sh.has_text_frame)
        for n in ("title", "takeaway", "stat"):
            if f.get(n) and re.sub(r"\s", "", f[n]).lower() not in re.sub(r"\s", "", said).lower():
                why.append("{}: the {} is not on the page as given".format(page, n))
    if which == "short":                      # a step's third item is its picture: whole, on the page, clear of the words
        from PIL import Image
        for nm, size in (("tall.png", (120, 200)), ("wide.png", (260, 120))):
            Image.new("RGB", size, (90, 90, 90)).save(nm)
        s = k.new_slide()
        with contextlib.redirect_stdout(io.StringIO()):
            k.process(s, title="From a gap to a restock", lead=1, takeaway="Nobody walks the aisle", steps=[
                ("Shoot", "One camera per aisle", "tall.png"), ("标记", "模型标出空位或错放的商品", "wide.png"), ("Restock", "One tap", "tall.png")])
        pages.append("pictures")
        box = lambda q: (q.left / E, q.top / E, (q.left + q.width) / E, (q.top + q.height) / E)      # noqa: E731
        pics = [box(q) for q in s.shapes if q.shape_type == 13 and (q.name or "") and q._element.xpath("./p:nvPicPr/p:cNvPr/@descr")[:1]
                in (["Shoot"], ["标记"], ["Restock"])]
        words = [box(q) for q in s.shapes if q.has_text_frame and re.search(r"Shoot|标记|Restock|One |模型", q.text_frame.text)]
        if len(pics) != 3 or any(p[0] < 0 or p[1] < 0 or p[2] > W or p[3] > H or min(p[2] - p[0], p[3] - p[1]) < 0.2 for p in pics):
            why.append("pictures: {} of 3 whole on the page ({})".format(len(pics), pics))
        if any(min(p[2], q[2]) - max(p[0], q[0]) > 0.04 and min(p[3], q[3]) - max(p[1], q[1]) > 0.04 for p in pics for q in words):
            why.append("pictures: a picture lies on the words")
    s = k.new_slide()
    if str(dk.THEME["ground"]) != before and L != "poster":
        why.append("the next page keeps the last page's sheet colour")
    prs.save("d.pptx")
    import lint_deck, ooxml_safety as ox
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
        lint_deck.lint("d.pptx", static_ok=True)
    for l in buf.getvalue().splitlines():
        m = re.search(r"slide (\d+)", l)
        if m and "[warn]" not in l and "[declared]" not in l and ("INVISIBLE" in l or "CONTRAST" in l):
            why.append("{}: {}".format(pages[int(m.group(1)) - 1] if int(m.group(1)) <= len(pages) else "?", l.strip()[:150]))
    return "{}/{} {:g}x{:g} {}".format(L, g, W, H, which), sorted(set(why))


MIXED = {        # Chinese with Latin words, figures and half-width marks, typed with spaces — as people type it
    "chart": dict(title="四个模型里, ConvNeXt 集成的 Top-1 最高", categories=["ResNet 基线", "ViT 集成", "Swin 大模型", "ConvNeXt 集成"],
                  series=[("Top-1", [76.1, 79.4, 81.2, 83.5])], lead=3, stat="83.5", takeaway="在 3 个数据集上都比最好的 CNN 高出 2 个点左右",
                  source="测试数据, 2026"),
    "process": dict(title="从 API 到上线, 一共 4 步", lead=2,
                    steps=[("采集", "把 API 返回值写入 Redis, 每 5 分钟一次"), ("清洗", "去掉 3% 的空行, 合并重复的 ID"),
                           ("训练", "在 8 块 GPU 上训练 12 小时左右"), ("上线", "先给 10% 用户, 再逐步放开")]),
}


def mixed(L):
    """A page is planned on the words the file holds: a line measured as typed ("得到 n×n 分数") and drawn normalised
    ("得到n×n分数") broke elsewhere and left one character alone on the last line, in 21 of 30 languages (2026-12-22)."""
    why, seen = [], set()
    prs = dk.blank_deck(13.333, 7.5)
    with contextlib.redirect_stdout(io.StringIO()):
        k = vl.use(L, prs)
    real = vl._break_lines

    def spy(k_, field, text, size, w):
        seen.add((field, text))
        return real(k_, field, text, size, w)
    vl._break_lines = spy
    try:
        slides = {}
        for page, f in MIXED.items():
            s = slides[page] = k.new_slide()
            with contextlib.redirect_stdout(io.StringIO()):
                getattr(k, page)(s, **f)
    finally:
        vl._break_lines = real
    body = {"chart": ("page_take", [MIXED["chart"]["takeaway"]]), "process": ("step_line", [b for _a, b in MIXED["process"]["steps"]])}
    stand_in = any(dk._font_substituted(f) for f in (k.face("body"), k.ea_face("body", "中")))
    for page, (field, words) in body.items():
        frames = {sh.text_frame.text: sh for sh in slides[page].shapes if sh.has_text_frame}
        for t in words:
            sh = frames.get(dk.as_set(t))
            if sh is None:
                why.append("{}: {!r} is not drawn as deckkit.as_set gives it: {}".format(page, t, list(frames)))
            elif not stand_in and vl._ends_alone(k, field, sh.text_frame.text, sh.text_frame.paragraphs[0].runs[0].font.size.pt,
                                                 sh.width / E):
                why.append("{}: {!r} ends on a line of one character".format(page, sh.text_frame.text))
        why += ["{}: measured {!r}, which the page does not draw".format(page, t) for f_, t in seen
                if f_ == field and t not in frames and t in words]
    # a quote's clauses: judged at the size they are set at ("一个只用 attention 的模 / 型，", seen on tally and herbarium)
    s = k.new_slide()
    with contextlib.redirect_stdout(io.StringIO()):
        k.quote(s, quote="一个只用 attention 的模型，在 WMT 2014 上拿到 28.4 分", attribution="测试数据, 2017")
    for sh in s.shapes:
        if sh.has_text_frame and "attention" in sh.text_frame.text and not stand_in:
            why += ["quote: {!r} leaves a character alone".format(q.text) for q in sh.text_frame.paragraphs
                    if q.runs and vl._widowed(k, "quote", q.text, q.runs[0].font.size.pt, sh.width / E)]
    # words that crowd a step's picture are set a little smaller before the row of steps is given up for cells
    from PIL import Image
    pic = os.path.join(tempfile.mkdtemp(prefix="vlc_"), "p.png")
    Image.new("RGB", (300, 300), "#333355").save(pic)
    s = k.new_slide()
    with contextlib.redirect_stdout(io.StringIO()):
        k.process(s, title="每 15 分钟看一次货架，缺货直接推到店长手机", kicker="产品", lead=2, takeaway="不需要有人走过道去找缺口", source="测试数据",
                  steps=[("拍摄", "每条过道一台 $40 相机，15 分钟一次", pic), ("标记", "模型标出空位或错放的商品", pic),
                         ("提醒", "缺货消息推到店长手机", pic), ("补货单", "补货单已经起草好，店长确认即可", pic)])
    tops = {sh.top for sh in s.shapes if sh.shape_type == 13 and sh.height < 3 * E and abs(sh.width - sh.height) < 9000}
    if len(tops) != 1 and not stand_in:
        why.append("four short steps with pictures stand in {} rows, not one".format(len(tops)))
    ch = next(sh.chart for sh in slides["chart"].shapes if getattr(sh, "has_chart", False) and sh.has_chart)
    fr = ch.category_axis._element.xpath(".//c:txPr//a:defRPr")[0]
    faces = [fr.xpath("./a:{}/@typeface".format(n)) for n in ("latin", "ea")]
    if faces != [[dk.numeral_face(k.face("body"), fallback=k.face("body"))], [k.ea_face("body", "集成")]]:
        why.append("the axis names are set in {} — their Latin belongs in the body face, their Chinese in the East-Asian one".format(faces))
    dk.set_theme(None)
    return L, why


def procs(a):
    """A look's own process page (vl_process.py) on one ground and canvas: 2 to 5 steps, the lead anywhere or nowhere, short copy,
    long copy, heads alone, Chinese; it draws the short ones itself and hands over what its form has no room for."""
    L, g, W, H = a
    import lint_deck
    import vl_content as vc
    from PIL import Image
    why, calls, real = [], [], vc.draw_process
    os.chdir(tempfile.mkdtemp(prefix="vlc_"))
    Image.linear_gradient("L").save("p.png")
    en = [("Book", "Online or by phone"), ("Drop off", "Before nine, at any shop"), ("Repair", "Two days at most"), ("Test", "Ten minutes"), ("Pick up", "We write")]
    zh = [("入场签到", "在星光墙前合影"), ("致辞回顾", "一起看看这一年"), ("年度颁奖", "为身边的人鼓掌"), ("幸运抽奖", "好运留到最后")]
    own = [dict(steps=en[:2]), dict(steps=en[:3], lead=2), dict(steps=zh, lead=0, takeaway="抽奖券请留在手里"), dict(steps=en, lead=3), dict(steps=en),
           dict(steps=[(h, None) for h, _l in en[:4]], lead=1)]
    over = [dict(steps=LONG["process"]["steps"], lead=4, takeaway=LONG["process"]["takeaway"]), dict(steps=en + [("Pay", "By card")]),
            dict(steps=[(h, ln, "p.png") for h, ln in en[:3]])]
    prs = dk.blank_deck(W, H)
    vc.draw_process = lambda *q, **kw: (calls.append(1), real(*q, **kw))[1]
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            k = vl.use(L, prs, ground=g)
            for i, f in enumerate(own + over):
                s, before = k.new_slide(), len(calls)
                k.process(s, title="Three visits, no waiting", **f)
                if i < len(own) and len(calls) > before:
                    why.append("page {}: the row of cards was drawn, not its own page".format(i + 1))
                if i > len(own) and len(calls) == before:
                    why.append("page {}: {} steps with pictures or more than five are not the cards'".format(i + 1, len(f["steps"])))
                texts = [q for q in s.shapes if q.has_text_frame and q.text_frame.text.strip() and q.top >= 0]     # the outline title sits above it
                said = re.sub(r"\s", "", " ".join(q.text_frame.text for q in texts)).lower()
                miss = [t for st in f["steps"] for t in st[:2] if t and re.sub(r"\s", "", t).lower() not in said]
                if miss or L != "starlit" and not all(str(j + 1) in said for j in range(len(f["steps"]))):       # starlit counts by its moon
                    why.append("page {}: missing {} or a number".format(i + 1, miss))
                if any(q.left < 0 or q.left + q.width > (W + .02) * E or q.top + q.height > (H + .02) * E for q in texts):
                    why.append("page {}: words run off the page".format(i + 1))
            faults = dk.lint_layout(prs, verbose=False)
    except vl.VLTextOverflow as e:
        return "{}/{} {:g}x{:g}".format(L, g, W, H), ["refused: {}".format(e)]
    finally:
        vc.draw_process = real
    if sys.platform == "darwin" or not any(dk._font_substituted(k.face(r)) for r in ("display", "body")):
        why += ["slide {}: {} {}".format(n, code, msg[:90]) for n, sev, code, msg in faults if sev == "CRITICAL" or code.startswith("TEXT_")]
    prs.save("d.pptx")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
        lint_deck.lint("d.pptx", static_ok=True)
    why += [ln.strip()[:150] for ln in buf.getvalue().splitlines() if re.search(r"slide \d", ln) and not re.search(r"\[(warn|declared)\]", ln) and ("INVISIBLE" in ln or "CONTRAST" in ln)]
    dk.set_theme(None)
    return "{}/{} {:g}x{:g}".format(L, g, W, H), sorted(set(why))


def marks(L):
    """The bars of a language's chart: still a native chart whose data can be edited, the lead bar told apart from the rest, and
    nothing in the file PowerPoint would repair, whatever the bars are made of."""
    import vl_content as vc
    import ooxml_safety as ox
    from pptx.chart.data import CategoryChartData
    from pptx.oxml.ns import qn
    os.chdir(tempfile.mkdtemp(prefix="vlc_"))
    why, own = [], L == "bricks" or L in vc._MATERIAL
    one = [("Repairs", [40, 52, -6, 81])]
    many = [("Shop", [62, 60, 55, 51]), ("Online", [31, None, 47, 58]), ("Phone", [20, 19, 17, 16])]
    prs = dk.blank_deck(13.333, 7.5)
    with contextlib.redirect_stdout(io.StringIO()):
        k = vl.use(L, prs, ground=list(vl.VARIANTS[L])[-1])
        for f in (dict(series=one, lead=3), dict(series=one, lead=0, kind="bar"), dict(series=many, lead=1), dict(series=many[:1] + many[2:], lead=0, kind="column_stacked"),
                  dict(series=one), dict(series=many, lead=1, kind="line")):
            s = k.new_slide()
            k.chart(s, title="Repairs doubled in a year", categories=["Q1", "Q2", "Q3", "Q4"], **f)
            ch = next(sh.chart for sh in s.shapes if getattr(sh, "has_chart", False) and sh.has_chart)
            data = CategoryChartData()
            data.categories = ["Q1", "Q2", "Q3", "Q4"]
            for n, v in f["series"]:
                data.add_series(n, [None if q is None else q + 1 for q in v])
            ch.replace_data(data)                             # what "Edit Data" does: the marks keep what they are made of
            many_, line = len(f["series"]) > 1, f.get("kind") == "line"
            sps = ch._chartSpace.xpath(".//c:ser/c:spPr" if many_ or f.get("lead") is None else ".//c:ser/c:dPt/c:spPr")
            fills = [next((e for e in sp if e.tag != qn("a:ln")), None) for sp in sps]
            if line:
                if any(e is not None and e.tag in (qn("a:pattFill"), qn("a:gradFill"), qn("a:blipFill")) for e in fills):
                    why.append("a line chart was given a bar's material")
                continue
            looks = [re.sub(r'r:embed="\w+"', lambda m: str(hash(ch.part.related_part(m.group(0)[9:-1]).blob)), ox.etree.tostring(e).decode()) for e in fills]
            if f.get("lead") is not None and (len(looks) < 2 or looks.count(looks[f["lead"]]) != 1):
                why.append("{}: the lead bar is not told apart".format(f.get("kind") or "column"))
            if not own and any(e.tag != qn("a:solidFill") for e in fills):
                why.append("a language with no material of its own keeps plain colour")
        prs.save("d.pptx")
    dk.set_theme(None)
    return L, why + ox.xml_findings("d.pptx")


def main():
    ok, bad = [], []

    def check(cond, why):
        (ok if cond else bad).append(why)
    jobs = []
    for i, L in enumerate(vl.LANGS):
        gs = list(vl.VARIANTS[L])
        jobs += [(L, g, 13.333, 7.5, ("short", "long")[j % 2]) for j, g in enumerate(gs)]
        W, H = CANVAS[i % len(CANVAS)]
        jobs.append((L, gs[i % len(gs)], W, H, "short" if i % 2 else "long"))
    for L in vl_own(False):                                  # a language's own pages meet every canvas
        jobs += [(L, "light", W, H, c) for W, H in CANVAS for c in ("short", "long")]
    jobs.append(("drafting", "light", 10.0, 5.625, "short"))  # its source stands beside the title block, over the footer band
    jobs = list(dict.fromkeys(jobs))
    with ProcessPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as ex:
        for name, why in ex.map(job, jobs, chunksize=2):
            check(not why, "{}: figure pages build, fit and read ({} faults: {})".format(name, len(why), why[:3]))
        own = [(L, g, W, H) for L in vl_own(True) for g, (W, H) in zip(vl.VARIANTS[L], ((13.333, 7.5), (10.0, 5.625)))]
        for name, why in ex.map(procs, own):
            check(not why, "{}: its own process page ({} faults: {})".format(name, len(why), why[:3]))
        for name, why in ex.map(marks, vl.LANGS, chunksize=4):
            check(not why, "{}: its bars stay native, editable and safe ({} faults: {})".format(name, len(why), why[:3]))
        for name, why in ex.map(mixed, vl.LANGS, chunksize=2):
            check(not why, "{}: Chinese with Latin in it is planned as it is drawn ({} faults: {})".format(name, len(why), why[:3]))

    # refusals name what to change; the chart and the table stay native
    prs = dk.blank_deck(13.333, 7.5)
    with contextlib.redirect_stdout(io.StringIO()):
        k = vl.use("tally", prs)
    for page, f, words in (("chart", dict(title="t"), "categories="), ("chart", dict(title="t", categories=["a"], series=[("s", [1, 2])]), "one value per category"),
                           ("chart", dict(title="t", categories=["a", "b"], series=[("s", [1, 2])], lead=5), "lead="),
                           ("table", dict(title="t", rows=[["a"]]), "rows="), ("process", dict(title="t", steps=["one"]), "2 to 8"),
                           ("frame", dict(stat="4"), "title="), ("frame", dict(title="t", side="top"), "side=")):
        s = k.new_slide()
        try:
            getattr(k, page)(s, **f)
            check(False, "{}({}) is refused".format(page, sorted(f)))
        except ValueError as e:
            check(words in str(e), "{} refuses naming {!r}: {}".format(page, words, str(e)[:120]))
    try:
        k.frame(k.new_slide(), title="t", subtitle="x")
        check(False, "an unknown field is refused")
    except TypeError as e:
        check("subtitle" in str(e) and "takeaway" in str(e), "an unknown field is refused, naming the ones the page takes")
    sq = dk.blank_deck(7.5, 7.5)
    with contextlib.redirect_stdout(io.StringIO()):
        ks = vl.use("boardgame", sq)
    s = ks.new_slide(); n0 = len(s.shapes)
    try:
        ks.process(s, **dict(LONG["process"], steps=[("Step", "Write the object and its fault in the bench notebook")] * 8))
        check(False, "eight wordy steps on a small square are refused, not squeezed")
    except vl.VLTextOverflow as e:
        check(("split" in str(e) or "shorten" in str(e)) and len(s.shapes) == n0,
              "a page that cannot hold its steps says so and leaves the slide as it was: {}".format(str(e)[:120]))
    with contextlib.redirect_stdout(io.StringIO()):
        k = vl.use("tally", prs)
    s = k.new_slide()
    with contextlib.redirect_stdout(io.StringIO()):
        k.chart(s, **SHORT["chart"])
        s2 = k.new_slide(); k.table(s2, **SHORT["table"])
    check(any(getattr(sh, "has_chart", False) and sh.has_chart for sh in s.shapes), "the chart is a native, editable chart")
    check(any(getattr(sh, "has_table", False) and sh.has_table for sh in s2.shapes), "the table is a native, editable table")
    from pptx.enum.chart import XL_TICK_LABEL_POSITION as TL
    for vals in ([-12, -4, 3, 9], [0, 0, 0, 0]):
        s = k.new_slide()
        with contextlib.redirect_stdout(io.StringIO()):
            k.chart(s, title="Profit", categories=["Q1", "Q2", "Q3", "Q4"], series=[("Profit", vals)])
        ch = next(sh.chart for sh in s.shapes if getattr(sh, "has_chart", False) and sh.has_chart)
        check((ch.category_axis.tick_label_position == TL.LOW) == (min(vals) < 0) and ch.value_axis.maximum_scale != 0,
              "bars under zero do not cross the category names, and an all-zero chart keeps a real axis ({})".format(vals))
    with contextlib.redirect_stdout(io.StringIO()):
        ks = vl.use("starlit", prs)
        for vals in ([40, 52, -6, 81], [40, 52, 6, 81]):
            s = ks.new_slide()
            ks.chart(s, title="Profit", categories=["Q1", "Q2", "Q3", "Q4"], series=[("Profit", vals)], lead=3)
            xml = next(sh.chart for sh in s.shapes if getattr(sh, "has_chart", False) and sh.has_chart)._chartSpace.xml
            check(("gradFill" in xml) == (min(vals) > 0), "a bar under the line does not fade out at its value ({})".format(vals))
    # five steps on a 4:3 page: every electron stays in its own tile, and a pixel path is a path or absent
    small = dk.blank_deck(10, 7.5)
    five = [("Ask", "One line"), ("Look", "One line"), ("Mend", "One line"), ("Test", "One line"), ("Hand over", "One line")]
    with contextlib.redirect_stdout(io.StringIO()):
        s = (kp := vl.use("periodic", small)).new_slide()
        kp.process(s, title="Five steps", steps=five, lead=3)
    boxes = [(sh.left, sh.left + sh.width) for sh in s.shapes if sh.height > 2.4 * 914400 and sh.width < 2.4 * 914400]
    rings = [(sh.left, sh.left + sh.width) for sh in s.shapes if 0.3 * 914400 < sh.width < 1.6 * 914400 and abs(sh.width - sh.height) < 9144 * 2 and not (sh.has_text_frame and sh.text_frame.text)]
    check(len(set(boxes)) == 5 and rings and all(any(a <= l and r <= b for a, b in boxes) for l, r in rings), "periodic, 4:3: each atom inside its tile ({} tiles, {} rings)".format(len(set(boxes)), len(rings)))
    # a value over a column: on one line with its unit, clear of its neighbours, or carried by a value axis
    from pptx.oxml.ns import qn
    for shown, want in ((("0.0\" km/h\"", 113.3), "113.3 km/h"), (("0.0%", 0.256), "25.6%"), (("#,##0", 1234567), "1,234,567"),
                        (("0.0,,\"M\"", 1234567), "1.2M"), ((None, 12.0), "12")):
        check(vl_content._shown(shown[1], shown[0]) == want, "a number format is read as Excel prints it: {} -> {}".format(shown, want))
    names, kmh = "Alpha Bravo Charlie Delta Echo Foxtrot Golf Hotel".split(), [113.3, 127.7, 146.4, 118.2, 131.5, 122.8, 140.1, 109.9]
    for size, n, labels in (((13.333, 7.5), 8, True), ((7.5, 7.5), 6, True), ((7.5, 7.5), 8, False)):
        with contextlib.redirect_stdout(io.StringIO()):
            p2 = dk.blank_deck(*size); k2 = vl.use("interface", p2); s = k2.new_slide()
            k2.chart(s, title="Speed at the bend", categories=names[:n], series=[("km/h", kmh[:n])], value_fmt='0.0" km/h"', lead=1,
                     takeaway="Most drivers brake after the sign, not before it.")
        gf = next(sh for sh in s.shapes if getattr(sh, "has_chart", False) and sh.has_chart)
        dls = list(gf.chart._chartSpace.iter(qn("c:dLbls"))); slot = gf.width / E * 0.96 / n
        wide = [vl_content.line_w("146.4 km/h", int(d.find(qn("c:txPr")).find(".//" + qn("a:defRPr")).get("sz")) / 100, k2.face("body")) for d in dls]
        check(bool(dls) == labels and gf.chart.value_axis.visible != labels and all(w_ <= slot for w_ in wide),
              "{} columns on a {:g}in page: values {} ({} in, {:.2f} apart)".format(n, size[0], "on the marks, clear of each other" if labels else "on an axis", wide, slot))
        check(all(b_.get("wrap") == "none" for d in dls for b_ in d.iter(qn("a:bodyPr"))), "a value and its unit are one line")
    b = k.blocks(3, lead=0)
    check(len(b) == 3 and all(dk.contrast_ratio(i, f) >= 4.5 for f, _e, i in b), "k.blocks: every block carries an ink that reads on it")
    dk.set_theme(None)
    for w in bad:
        print("FAIL:", w)
    print("{} passed, {} failed".format(len(ok), len(bad)))
    return 1 if bad else 0


def vl_own(process):
    """The languages whose own process page stands in vl_process.py (`process`), or those with other pages of their own."""
    import vl_content, vl_native  # noqa: F401
    return sorted(L for L, pages in vl_native.CONTENT.items() if any((fn.__module__ == "vl_process") == process for fn in pages.values()))


if __name__ == "__main__":
    sys.exit(main())
