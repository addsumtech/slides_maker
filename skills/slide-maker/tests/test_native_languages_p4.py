#!/usr/bin/env python3
"""The second set of NATIVE visual languages (P4): starlit, broadsheet, journal, tally, chalkboard — registered like
the first four, every page × ground × canvas × script composes, nothing leaves the page or trips PowerPoint, and the
words only the caller can give are never invented."""
from __future__ import annotations
import _hermetic  # noqa: F401,E402 — never read the user's own taste.md / taste ledger
import contextlib, io, re, sys, tempfile, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import deckkit as dk
import visual_languages as vl
import ooxml_safety as ox

ok, bad = [], []
def check(cond, why):
    (ok if cond else bad).append(why)
# Face-precise checks (as test_visual_languages): a Chinese line count is only measurable with the CJK faces the kit
# names. The ubuntu CI runner has none of them — SimSun / Microsoft YaHei resolve to a DejaVu stand-in with no CJK
# glyphs — so those checks record a SKIP there, printed at the end, instead of failing on the stand-in's widths.
FACES_HERE = sys.platform == "darwin" and not any(dk._font_substituted(f) for f in (
    "Songti SC", "Hiragino Sans GB", "Georgia", "Times New Roman", "Arial", "Arial Black", "Trebuchet MS"))
skipped = []
def check_mac(cond, why):
    if FACES_HERE:
        check(cond, why)
    else:
        skipped.append(why)

def lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

def cr(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)

EMU = 914400.0
def rect_of(sh):
    return (sh.left / EMU, sh.top / EMU, sh.width / EMU, sh.height / EMU)
def texts(s):
    """The page's visible text boxes (not the off-page title kept for screen readers)."""
    return [sh for sh in s.shapes if getattr(sh, "has_text_frame", False) and sh.text_frame.text.strip() and sh.top >= 0]
def txt_of(sh):
    """A text box's words as one string: display text is set one paragraph per measured line, so join them back."""
    ps = [p_.text for p_ in sh.text_frame.paragraphs]
    return ("" if dk._has_cjk("".join(ps)) else " ").join(ps)
def use(name, W=13.333, H=7.5, ground="light"):
    prs = dk.blank_deck(W, H)
    with contextlib.redirect_stdout(io.StringIO()):
        k = vl.use(name, prs, ground=ground)
    return prs, k

td = Path(tempfile.mkdtemp())
PHOTO = str(vl.ASSETS / "photo" / "hall-repair.jpg")
CANVASES = {"16:9": (13.333, 7.5), "4:3": (10.0, 7.5), "portrait": (7.5, 13.333)}
COPY = {
    "en": dict(kicker="A guide for the room", title="Bring it broken, take it home working",
               subtitle="Once a month, on the corner", number="3", label="evenings a month", note="Short enough to fit around work.",
               quote="The visitor holds the screwdriver; the volunteer only guides.", attribution="How every repair begins",
               body="Screwdrivers, a soldering iron and thread, shared on every bench.", caption="Photo: the hall on a Tuesday",
               line="Bring a neighbour.",
               items=[("Share the tools", "One bench, many hands"), ("Open the door", None), ("Keep it local", "Walk, don't drive")]),
    "zh": dict(kicker="茶事", title="一盏茶的时间", subtitle="慢下来，看见日常", number="3", label="泡，滋味最浓",
               note="头泡醒茶，三泡正好", quote="茶有两种姿态，浮与沉", attribution="茶室题记", body="器净，心先静。",
               caption="摄于茶室", line="下次再见", items=[("洗盏", "器净，心先静"), ("候汤", "水沸，如蟹眼"), ("分茶", "浅斟，留七分")]),
    "ja": dict(kicker="茶の時間", title="一服のお茶", subtitle="ゆっくり、日常を見る", number="3", label="煎目がいちばん",
               note="一煎目で目覚め、三煎目で整う", quote="茶には浮くと沈むがある", attribution="茶室の記", body="器を清め、心を静める。",
               caption="茶室にて", line="またお会いしましょう", items=[("器を清める", None), ("湯を沸かす", "蟹の目のように"), ("茶を注ぐ", None)]),
    "ko": dict(kicker="차 이야기", title="차 한 잔의 시간", subtitle="천천히, 일상을 보다", number="3", label="번째가 가장 진하다",
               note="첫 잔은 깨우고 셋째 잔은 맞춘다", quote="차에는 뜨는 것과 가라앉는 것이 있다", attribution="다실의 기록",
               body="그릇을 씻고 마음을 고른다.", caption="다실에서", line="다음에 또 만나요", items=[("그릇 씻기", None), ("물 끓이기", None)]),
}
# per language: the extras each page takes in the matrix (filled by Tasks 4–8; a missing language is a KeyError)
EXTRAS = {}


def build_matrix(name, ground, cname, lang):
    W, H = CANVASES[cname]
    T = COPY[lang]
    prs, k = use(name, W, H, ground)
    ex = EXTRAS[name](lang, len(T["items"]))
    pages = [("cover", dict(kicker=T["kicker"], title=T["title"], subtitle=T["subtitle"])),
             ("section", dict(number="02", kicker=T["kicker"], title=T["title"])),
             ("image_text", dict(kicker=T["kicker"], title=T["title"], body=T["body"], caption=T["caption"], image=PHOTO)),
             ("points", dict(kicker=T["kicker"], title=T["title"], items=T["items"])),
             ("quote", dict(quote=T["quote"], attribution=T["attribution"])),
             ("data", dict(number=T["number"], label=T["label"], note=T["note"])),
             ("closing", dict(title=T["title"], line=T["line"]))]
    for page, fields in pages:
        fields.update(ex.get(page, {}))
        getattr(k, page)(k.new_slide(), **fields)
    p = td / "m_{}_{}_{}_{}.pptx".format(name, ground, cname, lang)
    prs.save(str(p))
    return p, prs


def assert_matrix(name):
    for ground in vl.VARIANTS[name]:
        for cname in CANVASES:
            for lang in COPY:
                tag = "{}/{}/{}/{}".format(name, ground, cname, lang)
                try:
                    p, prs = build_matrix(name, ground, cname, lang)
                except vl.VLTextOverflow as e:
                    check(False, "{}: ordinary copy refused: {}".format(tag, e)); continue
                with contextlib.redirect_stdout(io.StringIO()):
                    crit = [f for f in dk.lint_layout(prs, verbose=False) if f[1] == "CRITICAL"]
                check(not crit, "{}: no critical layout fault: {}".format(tag, [(c[0], c[2], c[3][:70]) for c in crit[:2]]))
                check(ox.xml_findings(str(p)) == [], "{}: PowerPoint-safe: {}".format(tag, ox.xml_findings(str(p))[:2]))
                check(ox.beyond_page(prs) == [], "{}: nothing past the page: {}".format(tag, ox.beyond_page(prs)[:2]))
                check('vert="eaVert"' not in "".join(
                    zipfile.ZipFile(str(p)).read(n).decode("utf-8") for n in zipfile.ZipFile(str(p)).namelist()
                    if re.match(r"ppt/slides/slide\d+\.xml$", n)), "{}: no vertical setting in P4".format(tag))


def assert_palettes(name):
    for g, V in vl.VARIANTS[name].items():
        p = V["palette"]
        for key in ("ink", "mute"):
            check(cr(p[key], p["ground"]) >= 4.5, "{}/{} {} on ground".format(name, g, key))
            check(cr(p[key], p["panel"]) >= 4.5, "{}/{} {} on its panel (rs.card)".format(name, g, key))
        for t in p["text_accents"]:
            check(cr(t, p["ground"]) >= 4.5, "{}/{} text accent {} on ground".format(name, g, t))
            check(cr(t, p["panel"]) >= 4.5, "{}/{} text accent {} on its panel".format(name, g, t))


# ── shared helpers (Task 3) ──
import vl_native2 as v2
check(v2.lang_of("Abstract text") == "en" and v2.lang_of("摘要") == "zh" and v2.lang_of("要旨です") == "ja"
      and v2.lang_of("초록") == "ko", "lang_of reads the script of the page's own words")
check(v2.label("abstract", "고른다") == "초록" and v2.label("figure", "一服のお茶").format(1) == "図 1"
      and v2.label("inside", "Bring it") == "Inside", "structural labels follow the words' script (Review Focus 3)")
check(v2.caps("year in review") == "YEAR IN REVIEW" and v2.caps("年度回顾") == "年度回顾", "caps() leaves CJK alone")
check(v2.meet((0, 0, 1, 1), (0.5, 0.5, 1, 1)) and not v2.meet((0, 0, 1, 1), (2, 2, 1, 1)), "meet() is rect overlap")
for bad_tags in (["a"], ["a", "", "c"], "abc", ["a", "b", "c", "d"]):
    try:
        v2.tags_of({"tags": bad_tags}, 3, "broadsheet")
        check(False, "tags={!r} for 3 points is refused".format(bad_tags))
    except ValueError as e:
        check("tags" in str(e), "tags={!r} for 3 points is refused".format(bad_tags))
check(v2.tags_of({}, 3, "tally") is None and v2.tags_of({"tags": ["A", "B", "C"]}, 3, "tally") == ["A", "B", "C"],
      "no tags= draws no tags; one per point is kept")
for bad_inside in ([], ["a"] * 5, ["a", " "], "a"):
    try:
        v2.inside_lines(bad_inside)
        check(False, "inside={!r} is refused".format(bad_inside))
    except ValueError:
        check(True, "inside={!r} is refused".format(bad_inside))
# memo: given words are remembered by REASSIGNING (a failed layout's state restore must undo them)
class _K: pass
kk = _K(); kk.memo = {}
before = kk.memo
check(v2.memo(kk, {"masthead": "The Weekly"}, "masthead") == "The Weekly" and kk.memo is not before
      and before == {}, "memo() remembers by reassigning the dict, never mutating it")
check(v2.memo(kk, {}, "masthead") == "The Weekly" and v2.memo(kk, {}, "edition", fallback="x") == "x",
      "memo() returns the remembered words, else the fallback")
# raise_initial / end_mark on a real text box
prs = dk.blank_deck(13.333, 7.5); s = dk.add_slide(prs)
tb = dk.text(s, 1, 1, 4, 1, [[("Anything that switches on", 18, dk.DEEP, False, False, "Georgia")]])
h0 = tb.height
added = v2.raise_initial(tb, face="Times New Roman")
r0, r1 = tb.text_frame.paragraphs[0].runs[:2]
check(r0.text == "A" and r1.text == "nything that switches on" and r0.font.size.pt > 2 * r1.font.size.pt
      and tb.height > h0 and added > 0, "raise_initial enlarges the first letter IN its line and grows the box")
tb2 = dk.text(s, 1, 3, 4, 1, [[("器净，心先静", 18, dk.DEEP, False, False, "Georgia")]])
check(v2.raise_initial(tb2) == 0.0 and len(tb2.text_frame.paragraphs[0].runs) == 1, "no raised initial on CJK")
tb3 = dk.text(s, 1, 5, 4, 1, [[("Bring a neighbour. ■", 18, dk.DEEP, False, False, "Georgia")]])
check(v2.end_mark(tb3, "A32018") and tb3.text_frame.paragraphs[-1].runs[-1].text == "■"
      and str(tb3.text_frame.paragraphs[-1].runs[-1].font.color.rgb) == "A32018", "end_mark sets ■ in its own accent run")
# _flow exposes the sizes it planned
with contextlib.redirect_stdout(io.StringIO()):
    kx = vl.use("ink", dk.blank_deck(13.333, 7.5))
_r, _d = vl._flow(kx, kx.new_slide(), "cover", (1, 1, 8, 4), [("title", "A title")], anchor="top", align="l")
check(set(getattr(_d, "sizes", {})) == {"title"} and _d.sizes["title"] > 9, "_flow's draw carries the sizes it planned")
# stack(): groups one under another with their own gap, an empty group skipped, centred when asked
_sr, _sd = v2.stack(kx, kx.new_slide(), "cover", 1.0, 8.0, 1.0, 6.5,
                    [([("title", "A title")], 0.6), ([], 0.3), ([("subtitle", "A line under it")], 0.0)], anchor="middle")
check(set(_sr) == {"title", "subtitle"} and _sr["subtitle"][1] - (_sr["title"][1] + _sr["title"][3]) >= 0.59
      and abs((_sr["title"][1] - 1.0) - (6.5 - (_sr["subtitle"][1] + _sr["subtitle"][3]))) < 0.05,
      "stack(): the gap after a group is kept, an empty group is skipped, the stack is centred: {}".format(_sr))
# stack(anchor="middle" | "bottom") is the plan anchor="top" makes, moved down: a stack that fits from the top fits
# centred and at the foot too, at the same sizes. pixel's 3:4 cover was refused centred though it fitted from the top:
# the joint plan set the title at 57.7pt in three lines (2.95in), planned alone it took 49.4pt in two (1.71in); the
# centring pass kept reserving the joint heights under the kicker but moved it down by half the SHORTER real room, and
# left the kicker a 0.14in column ("column is 0.14in … kicker"). A generated corpus (8 languages × 5 canvases × en / zh
# / ja / ko / digits × 4 windows) found 37 such refusals and 2 shrunk kickers (16 → 10.3pt); "bottom" was silently top.
import vl_native as _vn0


def _stack_or_err(k_, groups_, x_, w_, y0_, y1_, anchor_, start_):
    try:
        r_, d_ = v2.stack(k_, k_.new_slide(), "cover", x_, w_, y0_, y1_, groups_, anchor=anchor_, align="c", start=start_)
        return r_, [dict(getattr(dd, "sizes", {})) for dd in d_]
    except vl.VLTextOverflow as e_:
        return e_


def _moved_plan(top_, got_, want_):
    """'' when got_ is top_'s plan moved down by want_ (same sizes, same boxes), else why not."""
    if isinstance(got_, Exception):
        return "refused: " + str(got_)[:90]
    (rt_, zt_), (rg_, zg_) = top_, got_
    if zg_ != zt_ or set(rg_) != set(rt_):
        return "planned again: {} vs {}".format(zg_, zt_)
    dys_ = [rg_[f_][1] - rt_[f_][1] for f_ in rt_]
    if any(abs(rg_[f_][i_] - rt_[f_][i_]) > 1e-6 for f_ in rt_ for i_ in (0, 2, 3)) or max(dys_) - min(dys_) > 1e-6:
        return "boxes changed: {}".format({f_: tuple(round(v_, 3) for v_ in rg_[f_]) for f_ in rg_})
    return "" if abs(dys_[0] - want_) < 0.005 else "moved {:.3f}in, want {:.3f}in".format(dys_[0], want_)


with contextlib.redirect_stdout(io.StringIO()):
    kp = vl.use("pixel", dk.blank_deck(7.5, 10), ground="arcade")
_sp = _vn0.ctx(kp)[2]
_pg = [([("kicker", "Spring game jam")], 0.14 * _sp), ([("title", "Build a game in one weekend")], 0.24 * _sp),
       ([("subtitle", "Teams of three, one theme, Friday to Sunday")], 0.0)]
_top = _stack_or_err(kp, _pg, 0.6, 6.3, 1.69, 6.92, "top", {"title": 64})
check(not isinstance(_top, Exception), "pixel 3:4 cover: the stack fits from the top ({})".format(_top))
if not isinstance(_top, Exception):
    _ft = max(v_[1] + v_[3] for v_ in _top[0].values())
    for _an, _want in (("middle", (6.92 - _ft) / 2.0), ("bottom", 6.92 - _ft)):
        _why = _moved_plan(_top, _stack_or_err(kp, _pg, 0.6, 6.3, 1.69, 6.92, _an, {"title": 64}), _want)
        check(not _why, "pixel 3:4 cover: stack(anchor={!r}) is the top plan moved {:.2f}in down (the column the kicker "
                        "was refused in, 0.14in) — {}".format(_an, _want, _why or "ok"))
_bad6, _n6 = [], 0
_COPY6 = {"en": ("Spring game jam", "Build a game in one weekend", "Teams of three, one theme, Friday to Sunday"),
          "zh": ("春季游戏创作营", "一个周末，做出一款游戏", "三人一组，一个主题，周五到周日"),
          "ko": ("봄 게임 잼", "주말 동안 게임 하나 만들기", "세 명이 한 팀, 주제 하나, 금요일부터 일요일까지"),
          "digits": ("2026", "1,250,000 visitors in 12 months", "Up 38% from 905,000 in 2025")}
for _ln6 in ("pixel", "chalkboard", "starlit"):
    for _W6, _H6 in ((10.0, 7.5), (7.5, 7.5), (7.5, 10.0)):
        with contextlib.redirect_stdout(io.StringIO()):
            _k6 = vl.use(_ln6, dk.blank_deck(_W6, _H6))
        _s6 = _vn0.ctx(_k6)[2]
        for _c6, (_a6, _b6, _t6) in _COPY6.items():
            _g6 = [([("kicker", _a6)], 0.14 * _s6), ([("title", _b6)], 0.24 * _s6), ([("subtitle", _t6)], 0.0)]
            # the last window runs into the footer band (H - 0.55in): moved down, the words still stop above it
            for _y0, _y1 in ((0.20 * _H6, 0.62 * _H6), (0.05 * _H6, 0.45 * _H6), (0.10 * _H6, _H6 - 0.3)):
                for _st6 in (None, {"title": 64 * _s6}):
                    _tp6 = _stack_or_err(_k6, _g6, 0.08 * _W6, 0.84 * _W6, _y0, _y1, "top", _st6)
                    if isinstance(_tp6, Exception):
                        continue
                    _n6 += 1
                    _ft6 = max(v_[1] + v_[3] for v_ in _tp6[0].values())
                    _use6 = min(_y1, _H6 - vl._FOOT)
                    for _an, _want in (("middle", min((_y1 - _ft6) / 2.0, _use6 - _ft6)), ("bottom", _use6 - _ft6)):
                        _why = _moved_plan(_tp6, _stack_or_err(_k6, _g6, 0.08 * _W6, 0.84 * _W6, _y0, _y1, _an, _st6),
                                           max(0.0, _want))
                        if _why:
                            _bad6.append("{} {}x{} {} [{:.2f},{:.2f}] {}: {}".format(_ln6, _W6, _H6, _c6, _y0, _y1, _an, _why))
check(_n6 >= 100 and not _bad6, "stack(): every one of {} stacks that fit from the top fits centred and at the foot, "
      "at the same sizes, moved down by the room it leaves ({} not: {})".format(_n6, len(_bad6), _bad6[:3]))
try:
    v2.stack(kp, kp.new_slide(), "cover", 0.6, 6.3, 1.69, 6.92, _pg, anchor="center")
    check(False, "stack(anchor='center') is refused, not silently set from the top")
except ValueError as _e6:
    check("anchor" in str(_e6), "stack(anchor='center') is refused, not silently set from the top ({})".format(_e6))
# a deck that never picks a native language still imports nothing new
import subprocess
probe = subprocess.run([sys.executable, "-c",
    "import sys; sys.path.insert(0, 'scripts'); import contextlib, io, deckkit as dk, visual_languages as vl\n"
    "with contextlib.redirect_stdout(io.StringIO()):\n"
    "    k = vl.use('collage', dk.blank_deck(13.333, 7.5)); k.new_slide()\n"
    "print(sorted(m for m in ('vl_native', 'vl_native2', 'native_art') if m in sys.modules))"],
    capture_output=True, text=True, cwd=str(ROOT))
check(probe.stdout.strip() == "[]", "an image-led deck imports no native module: {!r}".format(probe.stdout.strip()))

# ── per language (Tasks 4–8 append their sections below this line) ──

# ── starlit 星夜 ──
EXTRAS["starlit"] = lambda lang, n: {}
check("starlit" in vl.NATIVE and set(vl.VARIANTS["starlit"]) == {"light", "dawn"}, "starlit is native, two grounds")
assert_palettes("starlit")
assert_matrix("starlit")
POINTS4 = [("We shipped slower", "and broke less"), ("We listened more", "to the people who use it"),
           ("We kept the team", "through a hard spring"), ("We wrote it all down", None)]
def segs_of(s):
    return [sh for sh in s.shapes if sh._element.tag.endswith("}cxnSp")]
def crosses(seg, rect, n=24):
    x0, y0, x1, y1 = seg.begin_x / EMU, seg.begin_y / EMU, seg.end_x / EMU, seg.end_y / EMU
    return any(rect[0] + 0.02 < x0 + (x1 - x0) * t / n < rect[0] + rect[2] - 0.02 and
               rect[1] + 0.02 < y0 + (y1 - y0) * t / n < rect[1] + rect[3] - 0.02 for t in range(n + 1))
for W, H in ((13.333, 7.5), (10.0, 7.5), (7.5, 7.5), (7.5, 13.333), (10.0, 5.625)):
    prs, k = use("starlit", W, H)
    s = k.new_slide()
    k.points(s, kicker="Year in review", title="Four things we learned", items=POINTS4)
    stars = [sh for sh in s.shapes if sh._element.xpath(".//a:prstGeom[@prst='ellipse']")
             and not sh._element.xpath(".//a:gradFill") and sh.width / EMU < 0.3]
    check(len(stars) == 4, "starlit {}x{}: one star per point ({})".format(W, H, len(stars)))
    check(len(segs_of(s)) == 3, "starlit {}x{}: one line joins the stars in order ({})".format(W, H, len(segs_of(s))))
    hit = [(txt_of(sh)[:20]) for g in segs_of(s) for sh in texts(s) if crosses(g, rect_of(sh))]
    check(not hit, "starlit {}x{}: no constellation line crosses words (Review Focus 4): {}".format(W, H, hit[:3]))
# long Chinese copy on a short page falls to the 2x2 ring: still one star per point, no line through words
LONGZH = [("共享工具", "一抽屉螺丝刀可以供三张桌子同时使用。"), ("敞开大门", "不用预约，不收费，不问是什么东西。"),
          ("步行可达", "步行十分钟是我们坚持的距离。"), ("记下每次修理", "每张桌一本笔记，就是明年的培训手册。")]
import vl_native as _vn
for W, H in ((10.0, 5.625), (7.5, 7.5), (13.333, 7.5)):
    prs, k = use("starlit", W, H)
    s = k.new_slide()
    _vn._ALT[0] = 2                       # the ring is the LAST layout: drive it directly, every canvas
    try:
        _vn.COMPOSERS["starlit"]["points"](k, s, dict(title="长文案", items=LONGZH), None)
    finally:
        _vn._ALT[0] = 0
    hit = [txt_of(sh)[:12] for g in segs_of(s) for sh in texts(s) if crosses(g, rect_of(sh))]
    check(len(segs_of(s)) == 3 and not hit, "starlit {}x{}: the ring layout's lines never cross words: {}".format(W, H, hit[:3]))
# the constellation sits in the room under the title, not crowded against it (sample render, 2026-10-08: the lower
# half of the page was empty)
for W, H in ((13.333, 7.5), (10.0, 7.5)):
    prs, k = use("starlit", W, H)
    s = k.new_slide()
    k.points(s, title="Three things we learned", items=POINTS4[:3])
    tb = [sh for sh in texts(s) if txt_of(sh) == "Three things we learned"][0]
    star_ys = [sh.top / EMU + sh.height / EMU / 2 for sh in s.shapes if sh._element.xpath(".//a:prstGeom[@prst='ellipse']")
               and not sh._element.xpath(".//a:gradFill") and sh.width / EMU < 0.3]
    lab = [sh.top / EMU + sh.height / EMU for sh in texts(s) if txt_of(sh) != "Three things we learned"]
    above, below = min(star_ys) - (tb.top + tb.height) / EMU, (H - 0.6) - max(lab)
    check(abs(above - below) < 0.8, "starlit {}x{}: the constellation is centred under the title (above {:.2f}, below {:.2f})".format(
        W, H, above, below))
# the quote mark sits close over its quote (sample render: a 110pt mark's line box left ~1in of air between them)
prs, k = use("starlit")
s = k.new_slide(); k.quote(s, quote="We measured the year in conversations, not in launches.", attribution="The letter")
mk = [sh for sh in texts(s) if txt_of(sh) == "“"][0]
qt = [sh for sh in texts(s) if txt_of(sh).startswith("We measured")][0]
check((qt.top - mk.top) / EMU <= 1.45, "starlit: the quote mark sits close over the quote ({:.2f}in)".format((qt.top - mk.top) / EMU))
# the moon never sits on words; the sky is ONE picture per page (the new_slide sky is replaced, not orphaned)
for W, H in ((13.333, 7.5), (7.5, 7.5), (7.5, 13.333)):
    prs, k = use("starlit", W, H)
    for page, kw in (("cover", dict(kicker="Year in review", title="What this year taught us about building slowly and well",
                                    subtitle="A letter to the team")),
                     ("closing", dict(title="Thank you for this year", line="See you in the spring"))):
        s = k.new_slide()
        getattr(k, page)(s, **kw)
        moon = [rect_of(sh) for sh in s.shapes if sh._element.xpath(".//a:prstGeom[@prst='ellipse']")
                and not sh._element.xpath(".//a:gradFill") and sh.width / EMU > 0.5]
        words = [rect_of(sh) for sh in texts(s)]
        check(not any(v2.meet(a, b) for a in moon for b in words), "starlit {}x{} {}: the moon is clear of words".format(W, H, page))
        imgs = [r for r in s.part.rels.values() if r.reltype.endswith("/image")]
        check(len(imgs) == 1, "starlit {}x{} {}: one sky picture on the page, no orphan ({})".format(W, H, page, len(imgs)))
# the number is set in the lining numeral face, never Georgia
prs, k = use("starlit")
s = k.new_slide()
k.data(s, number="2026", label="the year we slowed down")
big = max(texts(s), key=lambda sh: sh.text_frame.paragraphs[0].runs[0].font.size.pt)
check(big.text_frame.paragraphs[0].runs[0].font.name == "Times New Roman", "starlit: the figure is in Times New Roman")
# an ordinary page (Review Focus 2): new_slide paints the sky, rs.ground keeps its content rect clear of stars
import register_surface as rs
prs, k = use("starlit")
s = k.new_slide()
x, y, w, h = rs.ground(s, k.name, role="content", index=4)
check(s._element.find(".//{http://schemas.openxmlformats.org/drawingml/2006/main}blip") is not None and w > 5 and h > 3,
      "starlit: an ordinary page gets the sky and a content rect ({:.1f}x{:.1f})".format(w, h))
check(len([r for r in s.part.rels.values() if r.reltype.endswith("/image")]) == 1, "starlit: the ordinary page has one sky")
# a page composed by hand on new_slide(): its words are only known at save, and the sky is painted again around them
import numpy as np
_P, _A, _R = ("{http://schemas.openxmlformats.org/%s}" % n for n in ("presentationml/2006/main", "drawingml/2006/main", "officeDocument/2006/relationships"))
def sky_of(prs):
    """The last page as saved: where its background picture is not the plain ground, that ground, and how many pictures the page holds."""
    from PIL import Image
    from pptx import Presentation
    buf = io.BytesIO(); prs.save(buf); buf.seek(0)
    sl = list(Presentation(buf).slides)[-1]
    a = np.asarray(Image.open(io.BytesIO(sl.part.related_part(sl._element.cSld.find(_P + "bg").find(".//" + _A + "blip").get(_R + "embed")).blob)).convert("RGB"))
    return (a != a[0, 0]).any(2), "%02X%02X%02X" % tuple(a[0, 0]), len([r for r in sl.part.rels.values() if r.reltype.endswith("/image")])

for W, H in ((13.333, 7.5), (7.5, 13.333)):
    for ground in (None, "dawn"):
        what = "starlit {}x{} {}: ".format(W, H, ground or "night")
        prs, k = use("starlit", W, H)
        k.new_slide()
        s = k.new_slide(ground)
        R = [(0.7, 0.6, W - 1.4, 1.3), (0.7, H - 3.0, W - 1.4, 2.4)]
        for r in R:
            dk.text(s, *r, [k.runs("Words nobody had written yet when the sky was painted", 28, k.color("ink"))])
        dk.text(s, W / 2 - 1.2, H / 2 - 0.2, 2.4, 0.4, [k.runs("on its side", 18, k.color("ink"))]).rotation = 90
        dk.native_chart(s, 0.8, 2.2, 2.2, H - 5.6, ["a", "b"], [("n", [1, 2])])
        R += [(W / 2 - 0.2, H / 2 - 1.2, 0.4, 2.4), (0.8, 2.2, 2.2, H - 5.6)]
        lit, base, n = sky_of(prs); q = lit.shape[1] / W
        hit = [tuple(round(v, 1) for v in r) for r in R if lit[int(r[1] * q):int((r[1] + r[3]) * q), int(r[0] * q):int((r[0] + r[2]) * q)].any()]
        check(not hit and n == 1, what + "no painted star under hand-set words, turned words or a chart ({} hit, {} pictures)".format(hit, n))
        check(lit.sum() > 500, what + "the page keeps its sky around them")
        check(base == (vl.VARIANTS["starlit"]["dawn"] if ground else vl.LANGS["starlit"])["palette"]["ground"].upper(), what + "the second sky is on the page's own ground ({})".format(base))
        check((sky_of(prs)[0] == lit).all(), what + "saving twice gives the same sky")
prs, k = use("starlit")
s = k.new_slide()
dk.slide_background(s, "FFFFFF")
prs.save(io.BytesIO())
check(s._element.cSld.find(_P + "bg").find(".//" + _A + "blip") is None, "starlit: a page whose author replaced the sky does not get it back at save")
# a printed board in a language with no light ground: auto keeps the default and SAYS it prints dark (Task 3 ruling)
_g, _why = vl._auto_ground("starlit", dk.blank_deck(8.27, 11.69))
check(_g == "light" and "has none" in _why and "dark" in _why,
      "starlit on an A4 print board: auto keeps the default ground and says it prints dark ({})".format(_why))
_g, _why = vl._auto_ground("ink", dk.blank_deck(8.27, 11.69))
check(_g == "light" and "dark" not in _why, "ink on an A4 print board: the plain light-ground note ({})".format(_why))


# ── broadsheet 报纸头版 ──
EXTRAS["broadsheet"] = lambda lang, n: {
    "cover": {"masthead": {"en": "The Weekly", "zh": "街坊周报", "ja": "週刊まちなか", "ko": "동네 주간"}[lang],
              "edition": {"en": "No. 12", "zh": "第 12 期", "ja": "第12号", "ko": "제12호"}[lang],
              "inside": [COPY[lang]["items"][i][0] for i in range(min(n, 3))]},
    "points": {"tags": [COPY[lang]["kicker"][:6] or "A"] * n}}
check("broadsheet" in vl.NATIVE and set(vl.VARIANTS["broadsheet"]) == {"light", "salmon"}, "broadsheet: two grounds")
assert_palettes("broadsheet")
assert_matrix("broadsheet")
def strip_texts(s):
    """The words of the masthead strip: every text box drawn before the strip's second rule (its hairline) — the
    strip is drawn first on every broadsheet page."""
    out, rules = [], 0
    for sh in s.shapes:
        if sh._element.tag.endswith("}cxnSp"):
            rules += 1
            if rules == 2:
                break
        elif getattr(sh, "has_text_frame", False) and txt_of(sh).strip() and sh.top >= 0:
            out.append(txt_of(sh))
    return out
# the masthead: masthead= is remembered; else the cover's kicker names the paper; else no name — never invented
prs, k = use("broadsheet")
s1 = k.new_slide(); k.cover(s1, kicker="The Corner Paper", title="Every street needs a night for fixing things")
s2 = k.new_slide(); k.quote(s2, quote="The visitor holds the screwdriver.", attribution="Volunteer handbook")
check("The Corner Paper" in strip_texts(s1) and "The Corner Paper" in strip_texts(s2),
      "broadsheet: with no masthead=, the cover's kicker names the paper on every page ({})".format(strip_texts(s2)))
check("THE CORNER PAPER" not in [txt_of(sh) for sh in texts(s1)],
      "broadsheet: ...and is not repeated above the headline")
s3 = k.new_slide(); k.section(s3, number="2", title="The evening", masthead="Repair Weekly", edition="No. 3")
s4 = k.new_slide(); k.data(s4, number="3", label="evenings a month")
check("Repair Weekly" in strip_texts(s4) and "NO. 3" in strip_texts(s4), "broadsheet: masthead= and edition= hold for later pages")
check(any(t == "PAGE 4" for t in strip_texts(s4)), "broadsheet: the page number is the slide's own ({})".format(strip_texts(s4)))
prs, k = use("broadsheet")
s = k.new_slide(); k.cover(s, title="Every street needs a night for fixing things")
check(strip_texts(s) == ["PAGE 1"], "broadsheet: no masthead, no kicker → no name, no date, only the page ({})".format(strip_texts(s)))
prs, k = use("broadsheet")
s = k.new_slide(); k.cover(s, title="每条街，都需要一个修东西的夜晚", masthead="街坊修理周报")
check("第1版" in [t.replace(" ", "") for t in strip_texts(s)],   # CJK spacing: the renderer spaces 第1版
      "broadsheet: a Chinese paper numbers its pages 第 n 版 ({})".format(strip_texts(s)))
# a long CJK masthead on 4:3 and square fits or is refused — never runs into the headline (Review Focus 1)
for W, H in ((10.0, 7.5), (7.5, 7.5)):
    prs, k = use("broadsheet", W, H)
    s = k.new_slide()
    try:
        k.cover(s, title="每条街，都需要一个修东西的夜晚", masthead="社区修理网络与街坊工具图书馆联合出版的每周通讯")
    except vl.VLTextOverflow:
        check(True, "broadsheet {}x{}: an unfittable masthead is refused".format(W, H)); continue
    with contextlib.redirect_stdout(io.StringIO()):
        crit = [f_ for f_ in dk.lint_layout(prs, verbose=False) if f_[1] == "CRITICAL"]
    check(not crit, "broadsheet {}x{}: a long CJK masthead never runs into the headline: {}".format(W, H, crit[:2]))
# columns: a raised initial opens a Latin body of two or more lines, none on CJK; rules between columns never cross words
for W, H in ((13.333, 7.5), (10.0, 7.5), (7.5, 13.333)):
    prs, k = use("broadsheet", W, H)
    s = k.new_slide()
    k.points(s, title="How a repair evening works", tags=["The idea", "The evening", "Next"],
             items=[("Bring it broken", "Anything that switches on, unzips, rattles or wobbles is welcome at the door, "
                                        "and nobody is ever turned away."),
                    ("Fix it together", "A volunteer sits beside you and explains each step, but your own hands do all "
                                        "of the work."),
                    ("Take it home", "What could not be fixed tonight goes on a list, and someone brings the right part "
                                     "next month.")])
    firsts = [sh.text_frame.paragraphs[0].runs[0] for sh in texts(s) if txt_of(sh).startswith(("Anything", "A volunteer", "What"))]
    check(len(firsts) == 3 and all(len(r.text) == 1 and r.font.size.pt > 30 for r in firsts),
          "broadsheet {}x{}: each Latin column opens on a raised initial".format(W, H))
    hit = [g for g in segs_of(s) for sh in texts(s) if crosses(g, rect_of(sh))]
    check(not hit, "broadsheet {}x{}: no column rule crosses words".format(W, H))
# short columns (the library page's demo copy, 2026-10-22): a ONE-line body is set plain — a raised initial on one line
# reads as a typo ("S ay what is broken") — and the head with its columns sits balanced between the masthead strip
# and the page foot instead of filling the top half and leaving 40% of the page empty under it
SHORT = [("Sign in", "Say what is broken"), ("Sit down", "A volunteer joins you"), ("Fix it", "You hold the screwdriver")]
LONG4 = [("Share the tools", "One drawer of screwdrivers feeds three tables."),
         ("Open the door", "No booking, no fee, no questions about the object."),
         ("Keep it walkable", "Ten minutes on foot is the limit we keep."),
         ("Write every repair down", "A notebook per bench becomes next year's manual.")]


def bs_gaps(W, H, items, title):
    prs, k = use("broadsheet", W, H)
    strip = v2.bs_strip(k, k.new_slide(), {})              # where the page's own strip ends (drawn on a spare slide)
    s = k.new_slide()
    k.points(s, kicker="Three steps", title=title, items=items)
    head = min(sh.top for sh in texts(s) if sh.top >= 0 and txt_of(sh) in (title, "Three steps", "THREE STEPS")) / EMU
    bodies = [sh for sh in texts(s) if txt_of(sh) in [b for _h, b in items]]
    foot = max((sh.top + sh.height) / EMU for sh in texts(s) if sh.top >= 0)
    return head - strip, (H - 0.6) - foot, bodies          # the head's top is its kicker's


for W, H in ((13.333, 7.5), (10.0, 7.5)):
    above, below, bodies = bs_gaps(W, H, SHORT, "How every repair begins")
    check(len(bodies) == 3 and all(len(sh.text_frame.paragraphs[0].runs[0].text) > 1 for sh in bodies),
          "broadsheet {}x{}: short bodies open plain, all of them alike ({})".format(
              W, H, [sh.text_frame.paragraphs[0].runs[0].text for sh in bodies]))
    check(below <= 0.25 * H and above >= 0.5,
          "broadsheet {}x{}: short columns sit balanced on the page ({:.2f}in above the head, {:.2f}in under the "
          "columns)".format(W, H, above, below))
    check(above <= below + 0.2, "broadsheet {}x{}: the block sits at the optical centre, not low ({:.2f} above, "
                                "{:.2f} below)".format(W, H, above, below))
above, below, _b = bs_gaps(10.0, 7.5, LONG4, "Why every street deserves a place to fix what it owns")
check(above <= 0.2, "broadsheet 10x7.5: columns that fill the page stay under the strip ({:.2f}in above)".format(above))
prs, k = use("broadsheet")
s = k.new_slide()
k.points(s, title="修理之夜怎么进行", items=[("带着坏东西来", "能开机的都欢迎。"), ("一起动手修", "动手的是你。")])
check(all(len(sh.text_frame.paragraphs[0].runs) >= 1 and sh.text_frame.paragraphs[0].runs[0].font.size.pt < 30
          for sh in texts(s) if txt_of(sh).startswith(("能开机", "动手"))), "broadsheet: no raised initial on CJK")
for bad_kw in (dict(tags=["a"]), dict(inside=["x"])):
    prs, k = use("broadsheet")
    try:
        k.points(k.new_slide(), title="x", items=["a", "b"], **bad_kw)
        check(False, "broadsheet.points({}) is refused".format(bad_kw))
    except (ValueError, TypeError):
        check(True, "broadsheet.points({}) is refused (wrong count / a cover-only extra)".format(bad_kw))
# lint measures a DECLARED raised initial as it renders: the first line at the initial's size, every other line at the
# body's (its conservative every-line-at-the-largest-run model read a 3-line column with a 41pt initial as 8 lines)
prs = dk.blank_deck(13.333, 7.5); s = dk.add_slide(prs)
BODY = "Anything that switches on, unzips or wobbles is welcome; nobody is turned away at the door."
plain_tb = dk.text(s, 1.0, 0.5, 2.6, 2.0, [[(BODY, 18, dk.DEEP, False, False, "Georgia")]])
plain_h = dk._ink_rect(plain_tb, (1.0, 0.5, 2.6, 2.0))[0][3]
init_tb = dk.text(s, 5.0, 0.5, 2.6, 2.0, [[(BODY, 18, dk.DEEP, False, False, "Georgia")]])
v2.raise_initial(init_tb, face="Times New Roman")
bb = (init_tb.left / EMU, init_tb.top / EMU, init_tb.width / EMU, init_tb.height / EMU)
init_h = dk._ink_rect(init_tb, bb)[0][3]
check("+initial" in init_tb.name or init_tb.name.startswith("deckkit-initial"), "raise_initial declares the initial ({})".format(init_tb.name))
check(init_h <= plain_h + (2.3 - 1.0) * 18 * 1.25 / 72 + 18 * 1.25 / 72 + 0.05,       # + at most the one line its width pushes
      "lint reads a declared initial as one taller line ({:.2f} vs plain {:.2f})".format(init_h, plain_h))
undecl = dk.text(s, 9.0, 0.5, 2.6, 2.0, [[("A", 41.4, dk.DEEP, True, False, "Times New Roman"), (BODY[1:], 18, dk.DEEP, False, False, "Georgia")]])
und_h = dk._ink_rect(undecl, (9.0, 0.5, 2.6, 2.0))[0][3]
check(und_h > 1.6 * init_h, "an UNDECLARED mixed-size paragraph keeps lint's conservative measure ({:.2f})".format(und_h))
# long column bodies on a 4:3 page: the raised initial never makes lint read the column past the page (lint sizes every
# line of a paragraph at its largest run — the generality corpus found three OFF_CANVAS on 4:3); the words always set
LONGB = [("Share the tools", "One drawer of screwdrivers feeds three tables."),     # the generality corpus's copy
         ("Open the door", "No booking, no fee, no questions about the object."),
         ("Keep it walkable", "Ten minutes on foot is the limit we keep."),
         ("Write every repair down", "A notebook per bench becomes next year's manual.")]
for W, H in ((10.0, 7.5), (10.0, 5.625), (7.5, 7.5)):
    prs, k = use("broadsheet", W, H)
    k.points(k.new_slide(), title="Why every street deserves a place to fix what it owns", items=LONGB)
    with contextlib.redirect_stdout(io.StringIO()):
        crit = [f_ for f_ in dk.lint_layout(prs, verbose=False) if f_[1] == "CRITICAL"]
    check(not crit, "broadsheet {}x{}: long columns stay on the page under lint's measure: {}".format(W, H, [(c[2], c[3][:50]) for c in crit[:2]]))
# the front-page headline size is the cover's: an inside page's title is a section head (sample render: 80pt on points)
prs, k = use("broadsheet")
for page, kw in (("points", dict(title="How a repair evening works", items=["a", "b"])),
                 ("image_text", dict(title="The hall on a Tuesday", body="Benches and tools.", image=PHOTO))):
    s = k.new_slide(); getattr(k, page)(s, **kw)
    t = [sh for sh in texts(s) if txt_of(sh) == kw["title"]][0]
    check(t.text_frame.paragraphs[0].runs[0].font.size.pt <= 48, "broadsheet {}: the title is a section head, not the cover's headline ({}pt)".format(
        page, t.text_frame.paragraphs[0].runs[0].font.size.pt))
# the closing ends on the ■ end mark, in the accent
prs, k = use("broadsheet")
s = k.new_slide(); k.closing(s, title="See you next week", line="Bring a neighbour.")
last = texts(s)[-1].text_frame.paragraphs[-1].runs[-1]
check(last.text == "■" and str(last.font.color.rgb) == vl.VARIANTS["broadsheet"]["light"]["palette"]["text_accents"][0],
      "broadsheet: the closing ends on ■ in the accent")
# an ordinary page (Review Focus 2) carries the strip; its content rect starts under it
import register_surface as rs
prs, k = use("broadsheet")
k.cover(k.new_slide(), title="Every street", masthead="Repair Weekly")
s = k.new_slide()
x, y, w, h = rs.ground(s, k.name, role="content", index=2)
check("Repair Weekly" in strip_texts(s) and y >= max(sh.top / EMU + sh.height / EMU for sh in texts(s)),
      "broadsheet: an ordinary page carries the masthead strip and its content starts under it ({:.2f})".format(y))

# ── journal 学术期刊 ──
EXTRAS["journal"] = lambda lang, n: {
    "cover": {"authors": {"en": "A. One · B. Two", "zh": "作者一 · 作者二", "ja": "著者一 · 著者二", "ko": "저자 1 · 저자 2"}[lang],
              "abstract": COPY[lang]["subtitle"] + " " + COPY[lang]["body"]},
    "points": {"margin": COPY[lang]["note"]}}
check("journal" in vl.NATIVE and set(vl.VARIANTS["journal"]) == {"light", "green"}, "journal: two grounds")
assert_palettes("journal")
assert_matrix("journal")
def head_texts(s):
    """The running head's words: text boxes above the first rule of the page."""
    rule = min((sh.top / EMU for sh in s.shapes if sh._element.tag.endswith("}cxnSp")), default=0)
    return [txt_of(sh) for sh in texts(s) if sh.top / EMU < rule]
# the running head: running= remembered; else the cover title on one line; else the page number alone
prs, k = use("journal")
k.cover(k.new_slide(), title="Learning to reconstruct undersampled cardiac MRI")
s = k.new_slide(); k.closing(s, title="Questions")
check(head_texts(s) == ["Learning to reconstruct undersampled cardiac MRI", "2"],
      "journal: the cover title runs at the head of later pages, with the page number ({})".format(head_texts(s)))
s = k.new_slide(); k.closing(s, title="Questions", running="Lab meeting · reconstruction")
s2 = k.new_slide(); k.quote(s2, quote="Measure twice.", attribution="A reviewer")
check(head_texts(s2)[0] == "Lab meeting · reconstruction", "journal: running= holds for later pages")
LONG = "A very long article title about learning to reconstruct undersampled cardiac magnetic resonance imaging " * 3
prs, k = use("journal", 7.5, 7.5)
k.cover(k.new_slide(), title="Short")
k.memo = dict(k.memo, _title=LONG)
s = k.new_slide(); k.closing(s, title="Thank you")
check(head_texts(s) == ["2"], "journal: a remembered title too long for one line leaves the page number alone ({})".format(head_texts(s)))
try:
    k.closing(k.new_slide(), title="Thank you", running=LONG)
    check(False, "journal: an explicit running= that cannot fit is refused")
except vl.VLTextOverflow:
    check(True, "journal: an explicit running= that cannot fit is refused (Review Focus 1)")
# the abstract label appears only with abstract=, in the words' own script (Review Focus 3)
for abstract, want in (("We ask whether a learned reconstruction keeps fine edges.", "ABSTRACT"),
                       ("我们想知道学习重建能否保住细小的边缘。", "摘要"), ("학습 재구성이 가는 경계를 지키는지 묻는다.", "초록"),
                       ("学習再構成が細い縁を保てるかを問う。", "要旨")):
    prs, k = use("journal")
    s = k.new_slide(); k.cover(s, title="A title", abstract=abstract)
    check(want in [txt_of(sh) for sh in texts(s)], "journal: abstract= is labelled {!r}".format(want))
prs, k = use("journal")
s = k.new_slide(); k.cover(s, title="A title", subtitle="A talk for the lab")
check(not any(t in ("ABSTRACT", "摘要") for t in (txt_of(sh) for sh in texts(s))),
      "journal: a subtitle is never labelled Abstract")
# figures are numbered over the deck's figure pages; kicker= overrides; the figure is whole (contain)
prs, k = use("journal")
labels_ = []
for kw in (dict(title="Error across acceleration"), dict(title="Edges at 8×", kicker="Figure S2"), dict(title="Third")):
    s = k.new_slide(); k.image_text(s, image=PHOTO, body="A caption.", **kw)
    labels_.append([txt_of(sh) for sh in texts(s) if txt_of(sh).upper().startswith("FIGURE")][0])
check(labels_ == ["FIGURE 1", "FIGURE S2", "FIGURE 3"], "journal: figures number themselves; kicker= overrides ({})".format(labels_))
pic = [sh for sh in s.shapes if sh.shape_type == 13][0]
check(pic.crop_left == 0 and pic.crop_right == 0 and pic.crop_top == 0 and pic.crop_bottom == 0,
      "journal: the figure is placed whole, never cropped")
prs, k = use("journal")
s = k.new_slide(); k.image_text(s, image=PHOTO, title="一服のお茶", body="図の説明。")
check(any(txt_of(sh).replace(" ", "") == "図1" for sh in texts(s)), "journal: a Japanese figure reads 図 1")
# section: § only before a numeral or roman numeral
for num, want in (("2", "§ 2"), ("IV", "§ IV"), ("Part two", "Part two")):
    prs, k = use("journal")
    s = k.new_slide(); k.section(s, number=num, title="Method")
    check(want in [txt_of(sh) for sh in texts(s)], "journal: section number {!r} → {!r}".format(num, want))
# margin= sits beside the list (under it in portrait), under its Note label
for W, H in ((13.333, 7.5), (7.5, 13.333)):
    prs, k = use("journal", W, H)
    s = k.new_slide()
    k.points(s, title="What we set out to test", items=[("The question", "Edges at high acceleration?"), ("The check", None)],
             margin="Every figure is labelled with its source.")
    tt = [txt_of(sh) for sh in texts(s)]
    check("NOTE" in tt and "Every figure is labelled with its source." in tt, "journal {}x{}: the margin note and its label".format(W, H))
# an ordinary page (Review Focus 2) carries the running head; its content rect starts under it
import register_surface as rs
prs, k = use("journal")
k.cover(k.new_slide(), title="Learning to reconstruct")
s = k.new_slide()
x, y, w, h = rs.ground(s, k.name, role="content", index=2)
check(head_texts(s)[:1] == ["Learning to reconstruct"] and y > 0.6, "journal: an ordinary page carries the running head")

# ── tally 数据账本 ──
EXTRAS["tally"] = lambda lang, n: {"points": {"tags": ["A{}".format(i + 1) for i in range(n)]},
                                   "data": {"total": "12"}}
check("tally" in vl.NATIVE and set(vl.VARIANTS["tally"]) == {"light", "night"}, "tally: two grounds")
assert_palettes("tally")
for g, V in vl.VARIANTS["tally"].items():
    p = V["palette"]
    check(cr(p["chip_ink"], p["lime"]) >= 4.5, "tally/{}: pill ink on the lime pill".format(g))
    check(cr(p["text_accents"][0], p["track"]) >= 3.0, "tally/{}: the bar's fill reads against its track (3:1, a graphic)".format(g))
assert_matrix("tally")
import vl_native2 as v2
check([v2.num_value(t) for t in ("12", "1,250", "98.6%", " 40 ", "$4.2M", "3–5", "1,25", "")] ==
      [12.0, 1250.0, 98.6, 40.0, None, None, None, None], "tally: num_value reads plain and percent numbers only")
# total= draws the right share, or is refused by name (Review Focus 5)
for num, total, frac in (("12", "40", 0.30), ("1,250", "5,000", 0.25), ("98.6%", "100%", 0.986)):
    prs, k = use("tally")
    s = k.new_slide(); k.data(s, number=num, label="of the whole", total=total)
    bars = sorted((sh.width / EMU for sh in s.shapes if sh._element.xpath(".//a:prstGeom[@prst='roundRect']")
                   and sh.height / EMU < 0.3 and sh.width / EMU > 0.3), reverse=True)
    check(len(bars) == 2 and abs(bars[1] / bars[0] - frac) < 0.01,
          "tally: {} of {} fills {:.0%} of the bar ({})".format(num, total, frac, [round(b, 2) for b in bars]))
    tt = [txt_of(sh) for sh in texts(s)]
    check(num in tt and total in tt, "tally: both numbers stand at the bar's ends")
for num, total in (("$4.2M", "10"), ("50", "40"), ("12", "0"), ("12%", "40")):
    prs, k = use("tally")
    try:
        k.data(k.new_slide(), number=num, label="x", total=total)
        check(False, "tally: number={!r} total={!r} is refused".format(num, total))
    except ValueError as e:
        check("total" in str(e), "tally: number={!r} total={!r} is refused by name".format(num, total))
prs, k = use("tally")
s = k.new_slide(); k.data(s, number="$4.2M", label="budget")
check(not [sh for sh in s.shapes if sh._element.xpath(".//a:prstGeom[@prst='roundRect']")], "tally: no total → no bar")
# ledger rows: a rule above each row and one closing the ledger; tags in one-line pills inside the page
for W, H in ((13.333, 7.5), (10.0, 7.5), (7.5, 13.333), (7.5, 7.5)):
    prs, k = use("tally", W, H)
    s = k.new_slide()
    k.points(s, kicker="Q3 review", title="Three lines on the ledger", tags=["MEMBERS", "LOANS", "REPAIRS"],
             items=[("New members joined", "Mostly through word of mouth"), ("Tools went out on loan", "Drills and ladders"),
                    ("Items came back repaired", None)])
    check(len(segs_of(s)) == 4, "tally {}x{}: three rows, four rules ({})".format(W, H, len(segs_of(s))))
    pills = [sh for sh in texts(s) if txt_of(sh) in ("MEMBERS", "LOANS", "REPAIRS", "Q3 review")]
    check(len(pills) == 4 and all(p.text_frame.word_wrap is False for p in pills), "tally {}x{}: tags and kicker in pills".format(W, H))
    hit = [g for g in segs_of(s) for sh in texts(s) if crosses(g, rect_of(sh))]
    check(not hit, "tally {}x{}: no ledger rule crosses words".format(W, H))
# a kicker too long for a pill is set as plain words, never dropped; a tag too long for its pill is refused by name
prs, k = use("tally")
s = k.new_slide()
LONGK = "A quarterly review of the neighbourhood lending library network and all its volunteers across the city"
k.cover(s, kicker=LONGK, title="The lending library")
check(any(txt_of(sh) == LONGK for sh in texts(s)), "tally: a long kicker is kept as plain words")
try:
    k.points(k.new_slide(), title="x", items=["a", "b"], tags=["x" * 400, "y"])   # wider than the page at the floor
    check(False, "tally: a tag too long for its pill is refused")
except vl.VLTextOverflow as e:
    check("tag" in str(e), "tally: a tag too long for its pill is refused by name")
# the grid is the background picture; an ordinary page gets it
import register_surface as rs
prs, k = use("tally")
s = k.new_slide()
rect = rs.ground(s, k.name, role="content", index=2)
check(s._element.find(".//{http://schemas.openxmlformats.org/drawingml/2006/main}blip") is not None and rect[2] > 5,
      "tally: an ordinary page is on the grid")

# the measure leaves headroom: LibreOffice set "Three lines on the ledger" (11.39in of Arial Black, measured to fit an
# 11.41in box) on two lines, drawn over the first ledger row; P4 measures in 97% of a column and draws at its full width
prs, k = use("tally")
s = k.new_slide()
k.points(s, kicker="Q3 review", title="Three lines on the ledger", tags=["Members", "Loans", "Repairs"],
         items=[("New members joined", "Mostly through word of mouth"), ("Tools went out on loan", "Drills and ladders"),
                ("Items came back repaired", "Fixed at the monthly evening")])
tt = [sh for sh in texts(s) if txt_of(sh) == "Three lines on the ledger"][0]
row = [sh for sh in texts(s) if txt_of(sh) == "New members joined"][0]
sz = tt.text_frame.paragraphs[0].runs[0].font.size.pt
check(dk.measure_text([("Three lines on the ledger", False)], tt.width / EMU * 0.97, sz, font="Arial Black") <= tt.height / EMU + 0.02
      and row.top >= tt.top + tt.height, "tally: the title holds its words with headroom and the first row starts under it")
import vl_native2 as _v2h
_r, _d = _v2h.flow(k, k.new_slide(), "cover", (1.0, 1.0, 8.0, 3.0), [("title", "A title")], anchor="top")
check(abs(_r["title"][0] - 1.0) < 1e-6 and abs(_r["title"][2] - 8.0) < 0.01 and hasattr(_d, "sizes"),
      "P4 flow: rects report the full column while the words were measured in 97% of it ({})".format(_r["title"]))

# ── chalkboard 黑板报 ──
EXTRAS["chalkboard"] = lambda lang, n: {"points": {"ordered": True}}
check("chalkboard" in vl.NATIVE and set(vl.VARIANTS["chalkboard"]) == {"light", "slate"}, "chalkboard: two grounds")
assert_palettes("chalkboard")
assert_matrix("chalkboard")
def arrows(s):
    """Chalk arrow heads: a one-pass three-point chalk path (a box is five points, an underline eleven)."""
    return [sh for sh in s.shapes if sh._element.xpath(".//a:custGeom") and len(sh._element.xpath(".//a:lnTo")) == 2]
STEPS = [("Catch the light", "Chlorophyll traps its energy"), ("Take in water and CO₂", "Roots drink, leaves breathe in"),
         ("Make sugar and oxygen", "Sugar stays, oxygen goes out")]
for W, H in ((13.333, 7.5), (10.0, 7.5), (7.5, 13.333), (7.5, 7.5)):
    for ordered in (False, True):
        prs, k = use("chalkboard", W, H)
        s = k.new_slide()
        k.points(s, title="Three things a leaf does", items=STEPS, ordered=ordered)
        check(len(arrows(s)) == (2 if ordered else 0),
              "chalkboard {}x{} ordered={}: arrows only when the caller says the points are in order ({})".format(
                  W, H, ordered, len(arrows(s))))
        # every point's words sit inside its own chalk box (a box is a 5-point path: its bbox is the box)
        boxes = [rect_of(sh) for sh in s.shapes if sh._element.xpath(".//a:custGeom") and len(sh._element.xpath(".//a:lnTo")) == 4]
        heads = [rect_of(sh) for sh in texts(s) if txt_of(sh) in [h.replace("₂", "2") for h, _l in STEPS]]
        inside = [any(b[0] - 0.05 <= t[0] and t[0] + t[2] <= b[0] + b[2] + 0.05 and b[1] - 0.05 <= t[1] and
                      t[1] + t[3] <= b[1] + b[3] + 0.05 for b in boxes) for t in heads]
        check(len(heads) == 3 and all(inside), "chalkboard {}x{}: each head sits inside its chalk box ({})".format(W, H, inside))
try:
    prs, k = use("chalkboard")
    k.points(k.new_slide(), title="x", items=["a", "b"], ordered="yes")
    check(False, "chalkboard: ordered= that is not a bool is refused")
except TypeError:
    check(True, "chalkboard: ordered= that is not a bool is refused")
# no doodle without doodle=; with it, one picture, clear of every word
prs, k = use("chalkboard")
s = k.new_slide(); k.cover(s, kicker="Science · lesson 3", title="How photosynthesis works", subtitle="A leaf is a tiny factory")
check(not [sh for sh in s.shapes if sh.shape_type == 13], "chalkboard: no doodle= → no drawing on the cover")
s = k.new_slide(); k.cover(s, kicker="Science · lesson 3", title="How photosynthesis works", doodle="lucide:sun")
pics = [rect_of(sh) for sh in s.shapes if sh.shape_type == 13]
check(len(pics) == 1 and not any(v2.meet(pics[0], rect_of(t)) for t in texts(s)), "chalkboard: the doodle is drawn, clear of the words")
# the kicker's chalk box hugs its words (one line: measured), and the eraser smudges keep clear of every word
for W, H in ((13.333, 7.5), (7.5, 7.5)):
    prs, k = use("chalkboard", W, H)
    s = k.new_slide(); k.cover(s, kicker="科学课 · 第 3 讲", title="光合作用是怎么回事", subtitle="一片叶子，就是一座小工厂")
    kb = [rect_of(sh) for sh in s.shapes if sh._element.xpath(".//a:custGeom") and len(sh._element.xpath(".//a:lnTo")) == 4]
    check(kb and kb[0][2] < 0.5 * W, "chalkboard {}x{}: the kicker box hugs its words ({:.2f}in)".format(W, H, kb[0][2] if kb else -1))
    for page, kw in (("quote", dict(quote="一片叶子就是一座小工厂。", attribution="科学课笔记")),
                     ("data", dict(number="6", label="个二氧化碳分子", note="和 6 个水分子一起，做出一个葡萄糖分子。"))):
        s = k.new_slide(); getattr(k, page)(s, **kw)
        smudges = [rect_of(sh) for sh in s.shapes if sh._element.xpath(".//a:prstGeom[@prst='ellipse']") and sh._element.xpath(".//a:gradFill")]
        check(not any(v2.meet(a, rect_of(t)) for a in smudges for t in texts(s)),
              "chalkboard {}x{} {}: eraser smudges keep clear of the words".format(W, H, page))
# the kicker's chalk box holds its words: a CJK kicker with spaces and a middle dot rendered wider than the Latin-face
# measure (sample render: "科学课 · 第 3 讲" ran past its box) — every CJK character an em, every other at least 0.55 em
prs, k = use("chalkboard")
s = k.new_slide(); k.cover(s, kicker="科学课 · 第 3 讲", title="光合作用是怎么回事")
kt = [sh for sh in texts(s) if txt_of(sh).replace(" ", "") == "科学课·第3讲"][0]   # CJK spacing may drop "第 3 讲"'s
ksz = kt.text_frame.paragraphs[0].runs[0].font.size.pt
floor_w = sum(1.0 if dk._has_cjk(ch) else 0.55 for ch in "科学课 · 第 3 讲") * ksz / 72.0
kb = [rect_of(sh) for sh in s.shapes if sh._element.xpath(".//a:custGeom") and len(sh._element.xpath(".//a:lnTo")) == 4][0]
check(kb[2] >= floor_w + 0.1, "chalkboard: the kicker box holds a CJK kicker ({:.2f}in for {:.2f}in of words)".format(kb[2], floor_w))
# a Chinese body that wraps breaks at its clause mark, never leaving one character on the last line (sample render:
# "根吸水，叶子吸二氧化 / 碳")
prs, k = use("chalkboard")
s = k.new_slide()
k.points(s, title="叶子做的三件事", items=[("吸收阳光", "叶绿素抓住光的能量"), ("吸进水和二氧化碳", "根吸水，叶子吸二氧化碳"),
                                         ("做出糖和氧气", "糖留给植物，氧气放出来")])
paras = {tuple(p_.text for p_ in sh.text_frame.paragraphs) for sh in texts(s)}
check_mac(("根吸水，", "叶子吸二氧化碳") in paras and ("糖留给植物，", "氧气放出来") in paras,
      "chalkboard: a wrapping Chinese body breaks at its clause ({})".format(sorted(paras)[:6]))
# an ordinary page is a framed board; its content rect sits inside the frame
import register_surface as rs
prs, k = use("chalkboard")
s = k.new_slide()
x, y, w, h = rs.ground(s, k.name, role="content", index=2)
frame = [rect_of(sh) for sh in s.shapes if not getattr(sh, "has_text_frame", False) or not sh.text_frame.text.strip()]
check(len(frame) >= 5 and x > 0.14 and x + w < 13.333 - 0.14 and y + h < 7.5 - 0.14,
      "chalkboard: an ordinary page is a framed board; content inside the frame")

# image pages with realistic long copy build on every canvas (the corpus covers the six text pages; the stress render
# found broadsheet's image page refused on a square board)
LONGIT = {"en": dict(kicker="Annual review of the repair network", title="Why every street deserves a place to fix what it already owns",
                     body="Screwdrivers, a soldering iron and thread, shared on every bench.", caption="The hall on a Tuesday"),
          "zh": dict(kicker="社区修理网络 · 年度回顾", title="为什么每条街道都值得拥有一个修理自己物品的地方",
                     body="工作台上有螺丝刀、烙铁和针线，大家共用。", caption="周二晚上的会场")}
for name in ("starlit", "broadsheet", "journal", "tally", "chalkboard"):
    for W, H in ((10.0, 5.625), (10.0, 7.5), (7.5, 7.5), (8.27, 11.69)):
        for lang, T in LONGIT.items():
            prs, k = use(name, W, H)
            try:
                ex = ({"masthead": "街坊修理周报" if lang == "zh" else "The Repair Weekly", "edition": "No. 12"} if name == "broadsheet"
                      else {"running": "社区修理网络年度回顾" if lang == "zh" else "Repair network review"} if name == "journal" else {})
                k.image_text(k.new_slide(), image=PHOTO, **T, **ex)
                with contextlib.redirect_stdout(io.StringIO()):
                    crit = [f_ for f_ in dk.lint_layout(prs, verbose=False) if f_[1] == "CRITICAL"]
                check(not crit, "{} {}x{} {}: a long image page has no critical fault: {}".format(name, W, H, lang, crit[:1]))
            except vl.VLTextOverflow as e:
                check(False, "{} {}x{} {}: a long image page was refused: {}".format(name, W, H, lang, str(e)[:100]))

# Chinese with clause marks breaks only at them (stress render: a square board's quote read "…只在旁边指 / 导，…"); a short
# Chinese head stays on one line rather than leaving one character alone ("记下每次修 / 理"); four chalk boxes too narrow
# for their heads give way to the grid
prs, k = use("chalkboard", 7.5, 7.5)
s = k.new_slide()
k.quote(s, quote="来访者握着螺丝刀，志愿者只在旁边指导，这就是整个夜晚的意义所在。", attribution="志愿者手册")
qp = [tuple(p_.text for p_ in sh.text_frame.paragraphs) for sh in texts(s) if "螺丝刀" in txt_of(sh)][0]
check(len(qp) > 1 and all(p_.endswith(("，", "。")) for p_ in qp), "a Chinese quote that wraps breaks only at its clause marks: {}".format(qp))
for name in ("broadsheet", "starlit"):
    prs, k = use(name, 10.0, 7.5)
    s = k.new_slide()
    k.points(s, title="修理之夜", items=[("共享工具", "一抽屉螺丝刀。"), ("敞开大门", "不用预约。"), ("步行可达", "十分钟。"), ("记下每次修理", "每张桌一本笔记。")])
    hd = [sh for sh in texts(s) if txt_of(sh) == "记下每次修理"][0]
    sz = hd.text_frame.paragraphs[0].runs[0].font.size.pt
    check_mac(hd.height / EMU <= sz / 72.0 * 1.6 + 0.08, "{}: a short Chinese head stays on one line ({:.2f}in at {}pt)".format(name, hd.height / EMU, sz))
prs, k = use("chalkboard", 10.0, 7.5)
s = k.new_slide()
k.points(s, title="修理之夜", items=[("共享工具", "一抽屉螺丝刀可以供三张桌子同时使用。"), ("敞开大门", "不用预约，不收费。"),
                                     ("步行可达", "步行十分钟是我们坚持的距离。"), ("记下每次修理", "每张桌一本笔记。")])
heads = [sh for sh in texts(s) if txt_of(sh) in ("共享工具", "敞开大门", "步行可达", "记下每次修理")]
check(all(h_.height / EMU <= h_.text_frame.paragraphs[0].runs[0].font.size.pt / 72.0 * 1.6 + 0.08 for h_ in heads),
      "chalkboard 4:3: no head wraps in a too-narrow box (the grid takes over)")

# ── found by the docs-only (non-Claude-style) run, 2026-10-09 ──
# running= given on the journal COVER is remembered (it was dropped: the cover draws no running head)
prs, k = use("journal")
k.cover(k.new_slide(), title="A long article title about learning to reconstruct", running="Repair review")
s = k.new_slide(); k.closing(s, title="Questions")
check(head_texts(s)[:1] == ["Repair review"], "journal: running= given on the cover holds for later pages ({})".format(head_texts(s)))
# an extra on a page that does not draw it is refused NAMING the pages that do
prs, k = use("broadsheet")
try:
    k.points(k.new_slide(), title="x", items=["a", "b"], inside=["The idea"])
    check(False, "broadsheet.points(inside=…) is refused")
except TypeError as e:
    check("cover" in str(e), "an extra on the wrong page names where it belongs: {}".format(str(e)[:160]))
# a total that is 0, or a negative number, is refused with its own reason
for num, total, why in (("0", "0", "greater than 0"), ("-5", "40", "non-negative")):
    prs, k = use("tally")
    try:
        k.data(k.new_slide(), number=num, label="x", total=total)
        check(False, "tally: number={} total={} is refused".format(num, total))
    except ValueError as e:
        check(why in str(e), "tally: number={} total={} is refused saying {!r}: {}".format(num, total, why, str(e)[:120]))
# the page functions document the second set's words (sigs prints the docstring and signature)
import inspect as _insp
doc = vl.Kit.cover.__doc__ or ""
check(all(w in doc for w in ("masthead=", "running=", "total=", "doodle=", "ordered=")),
      "Kit page docstrings name the second set's words")
check("**extras" in str(_insp.signature(vl.Kit.cover)), "Kit page signatures show that extras are accepted")
# the kit's own furniture does not overlap itself (the board frame's bars met at the corners; two smudges overlapped)
prs, k = use("chalkboard")
s = k.new_slide(); k.quote(s, quote="A leaf is a tiny factory.", attribution="Science notes")
fr = [rect_of(sh) for sh in s.shapes if "wooden frame" in (sh.name or "")]
check(len(fr) >= 4 and not any(v2.meet(a, b, -0.001) for i, a in enumerate(fr) for b in fr[i + 1:]),
      "chalkboard: the frame's bars do not overlap each other ({})".format(len(fr)))
sm = [rect_of(sh) for sh in s.shapes if sh._element.xpath(".//a:prstGeom[@prst='ellipse']") and sh._element.xpath(".//a:gradFill")]
check(not any(v2.meet(a, b) for i, a in enumerate(sm) for b in sm[i + 1:]), "chalkboard: eraser smudges do not overlap each other")
# a figure sits at the top-left of its area, not floating in the middle (a portrait photo left dead space on both sides)
prs, k = use("journal")
s = k.new_slide(); k.image_text(s, image=PHOTO, title="Figure test", body="A caption.")
pic = [sh for sh in s.shapes if sh.shape_type == 13][0]
check(abs(pic.left / EMU - 0.07 * 13.333) < 0.02, "journal: the figure aligns to its area's left edge ({:.2f})".format(pic.left / EMU))
# the points of one page share one size (a Chinese chalk box's body was set smaller than its neighbours')
prs, k = use("chalkboard")
s = k.new_slide()
k.points(s, title="修理一盏台灯", items=[("拔掉插头", "先断电。"), ("拆下灯罩", "取下灯罩和灯头外壳。"), ("换上新线", "旧线剪掉。"),
                                        ("装回去试", "装好以后，最后一步才插电。")])
szs = {sh.text_frame.paragraphs[0].runs[0].font.size.pt for sh in texts(s) if txt_of(sh).startswith(("先断电", "取下灯罩", "旧线", "装好以后"))}
check(len(szs) == 1, "chalkboard: every box's body is set at one size ({})".format(sorted(szs)))
# display text keeps the breaks it was measured with, so the wider (headroom) box cannot re-wrap it into a lone word
prs, k = use("broadsheet")
s = k.new_slide(); k.image_text(s, image=PHOTO, title="Mending a lamp, one volunteer at a time", body="Volunteers sit beside you.")
tp = [tuple(p_.text for p_ in sh.text_frame.paragraphs) for sh in texts(s) if txt_of(sh).replace("\n", " ").startswith("Mending")][0]
check(len(tp) >= 2 and len(tp[-1].split()) > 1, "broadsheet: a wrapping title is set in its measured lines, no lone last word ({})".format(tp))

# the kit measures the WEIGHT that renders: Kit.run sets CJK display type bold where the Latin face has no CJK (tally's
# Arial Black, ea_heavy), and bold is wider — measured light, "用 GPT-5 做 3 件事" planned one line, the lint (and the
# render) set two and it ran into the line under it (the font simulation, 2026-10-09)
prs, k = use("tally")
for t in ("用 GPT-5 做 3 件事", "预算 budget", "本季 Q3 收入"):
    face = k.ea_face("display", t)
    lh = 60 / 72.0 * dk._LINT_LINE_H * dk.CJK_LS
    worst = [(w / 100.0, dk._measure_lines([(t, True)], 60, w / 100.0 - vl._INSET, font=face))
             for w in range(300, 900, 7)]
    short = [(w, n) for w, n in worst if vl._field_height(k, "title", t, 60, w) + 1e-6 < n * lh + 0.06]
    check(not short, "tally: a CJK title is measured at the bold weight it renders in ({!r}: short at {})".format(t, short[:2]))
# a display field set in its measured lines is ONE block: no paragraph spacing between its lines, which nothing
# measured — dk.text's default 6pt space-after, copied to each line, grew a 5-line title 0.33in past its box and put
# chalk underlines and rules through its last words (final review, 2026-10-09)
LONGQ = "We came for the tools and stayed for the people who keep showing up, week after week, to fix what we had made in the spring."
for name in ("starlit", "broadsheet", "journal", "tally", "chalkboard"):
    prs, k = use(name)
    for page, kw in (("quote", dict(quote=LONGQ, attribution="A volunteer")),
                     ("closing", dict(title="Every street needs a night for fixing the things we had made in the spring together", line="Bring a neighbour."))):
        s = k.new_slide(); getattr(k, page)(s, **kw)
        multi = [sh for sh in texts(s) if len(sh.text_frame.paragraphs) > 1]
        spaced = [(txt_of(sh)[:24], p_.space_before, p_.space_after) for sh in multi for p_ in sh.text_frame.paragraphs
                  if (p_.space_after or 0) or (p_.space_before or 0)]
        check(not spaced, "{} {}: a display field's lines carry no paragraph spacing ({})".format(name, page, spaced[:2]))
# a running= given on the cover is the caller's words for every page: one that cannot fit is refused ON THE COVER,
# never dropped silently from the pages after it (final review, 2026-10-09: later pages drew the page number alone)
LONGRUN = "基于深度学习的欠采样心脏磁共振电影成像重建方法及其在临床多中心数据上的系统性评估与比较研究"
for W, H in ((10.0, 7.5), (7.5, 7.5)):
    prs, k = use("journal", W, H)
    try:
        k.cover(k.new_slide(), title="心脏电影重建", running=LONGRUN)
        refused = False
    except vl.VLTextOverflow:
        refused = True
    if W < 10:                          # 0.66 of 7.5in cannot hold it even at the floor; 10in holds it at 10pt
        check(refused, "journal {}x{}: a running= on the cover that cannot fit is refused on the cover".format(W, H))
    if not refused:
        try:
            k.points(k.new_slide(), title="方法", items=[("数据", "多中心。"), ("模型", "展开网络。")])
            later = "drawn" if any(LONGRUN[:6] in txt_of(sh) for sh in texts(k.prs.slides[-1])) else "dropped"
        except vl.VLTextOverflow:
            later = "refused"
        check(later == "drawn", "journal {}x{}: a remembered running= that fit the cover is drawn on later pages ({})".format(W, H, later))
# kanji alone is Chinese OR Japanese: a structural label whose own words are kanji-only takes the deck's language
# when the deck's words carry kana (final review, 2026-10-09: a Japanese cover's sidebar read 本期, a figure 图 1)
prs, k = use("broadsheet")
s = k.new_slide(); k.cover(s, title="修理の夜の作り方", subtitle="道具を持って集まる夜", inside=["概要", "当日", "数字"])
check(any(txt_of(sh) == "目次" for sh in texts(s)), "broadsheet: a Japanese cover's Inside sidebar is 目次 ({})".format(
    [txt_of(sh) for sh in texts(s) if len(txt_of(sh)) <= 3]))
prs, k = use("journal")
k.cover(k.new_slide(), title="心臓シネMRIの再構成", running="再構成の研究")
s = k.new_slide(); k.image_text(s, image=PHOTO, title="再構成誤差")
check(any(txt_of(sh).startswith("図") for sh in texts(s)) and not any(txt_of(sh).startswith("图") for sh in texts(s)),
      "journal: a Japanese deck's kanji-only figure page is labelled 図 ({})".format([txt_of(sh) for sh in texts(s)][:6]))
prs, k = use("journal")
k.cover(k.new_slide(), title="心脏电影重建")
s = k.new_slide(); k.image_text(s, image=PHOTO, title="重建误差")
check(any(txt_of(sh).replace(" ", "").startswith("图1") for sh in texts(s)), "journal: a Chinese deck's figure stays 图 1")
# a short Chinese label stays on one line rather than leaving a bracketed tail alone ("…的订单 / （单）", the docs-only run)
prs, k = use("tally")
s = k.new_slide(); k.data(s, number="1,240", label="本季按时送达的订单（单）", note="按签收记录统计。")
lp = [tuple(p_.text for p_ in sh.text_frame.paragraphs) for sh in texts(s) if "送达" in txt_of(sh)][0]
lb = [sh for sh in texts(s) if "送达" in txt_of(sh)][0]
check_mac(lb.height / EMU <= lb.text_frame.paragraphs[0].runs[0].font.size.pt / 72.0 * 1.7 + 0.08,
      "tally: a short Chinese label stays on one line ({}, {:.2f}in)".format(lp, lb.height / EMU))
# a chalk circle is round: enough points that no facet shows on a large ring (it read as a polygon with a notch)
prs, k = use("chalkboard")
s = k.new_slide(); k.data(s, number="4", label="steps")
rings = [sh for sh in s.shapes if sh._element.xpath(".//a:custGeom") and len(sh._element.xpath(".//a:lnTo")) > 20]
check(rings and min(len(sh._element.xpath(".//a:lnTo")) for sh in rings) >= 100, "chalkboard: a large chalk ring has ≥100 points")

# a fresh deck in each language is clean under the delivery lint (lint_deck): the kit's own furniture — the moon's
# two discs, chalk corner marks on a photo, a smudge on a chalk stroke, a number tight in its tab — is declared or
# spaced, never left for the author to explain (the docs-only run found chalkboard decks with 30 findings)
import lint_deck as _ld
for name in ("starlit", "broadsheet", "journal", "tally", "chalkboard"):
    for cname, lang in (("16:9", "en"), ("4:3", "zh")):
        p_, _prs = build_matrix(name, list(vl.VARIANTS[name])[0], cname, lang)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            hard = _ld.lint(str(p_), static_ok=True)
        (check if lang == "en" else check_mac)(hard == 0, "{} {} {}: a fresh deck has no hard lint finding ({})".format(name, cname, lang, hard))

# ── what an agent reading only the docs needs (Task 9) ──
ref = (ROOT / "references" / "visual-languages.md").read_text(encoding="utf-8")
for n in ("starlit", "broadsheet", "journal", "tally", "chalkboard"):
    check("`{}`".format(n) in ref and "→ `{}`".format(n) in ref, "the reference documents {} and when to offer it".format(n))
for ex in ("masthead=", "edition=", "inside=", "tags=", "running=", "authors=", "abstract=", "margin=", "total=", "doodle=",
           "ordered="):
    check(ex in ref, "the reference documents {}".format(ex))
import sigs
for fn in ("starfield_png", "radial_glow", "horizon_glow", "crescent", "ring", "polyline", "chalk_path", "chalk_box",
           "chalk_ellipse", "chalk_underline", "chalk_arrow", "board_frame", "chip", "chip_width", "share_bar", "vl_extras"):
    check(fn in sigs.EXAMPLES, "sigs.py --example {} has a runnable scaffold".format(fn))
skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
check(all(n in skill for n in ("starlit", "broadsheet", "journal", "tally", "chalkboard")), "SKILL.md names the nine native languages")

for line in ok:
    print("  ok   " + line)
if skipped:
    print("  skip {} face-precise check(s): this machine lacks the faces they were measured with (e.g. {!r})".format(
        len(skipped), skipped[0][:80]))
for line in bad:
    print("  FAIL " + line)
print("\n{} passed, {} failed".format(len(ok), len(bad)))
sys.exit(1 if bad else 0)
