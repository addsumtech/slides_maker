#!/usr/bin/env python3
"""A page composed inside a visual language, on every ground of every language: a page can turn (new_slide(ground=)) and the
next one is untouched by it, a kind of thing keeps its hue on every page, and the title can leave the header spot. A template
deck looked flat beside a bespoke one because none of this was possible inside a language (user, 2026-12-23). One worker per
ground; prints `N passed, 0 failed`."""
import _hermetic  # noqa: F401,E402 — never read the user's own taste.md / taste ledger
import colorsys, contextlib, io, os, re, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import deckkit as dk, native_art as na, visual_languages as vl

WORK = Path(tempfile.mkdtemp(prefix="vlcompose_"))
ZH, EN = "四成五的缺货其实就在后仓", "Half of the empty shelves are already in the back room"


def _use(L, g, size=(13.333, 7.5)):
    prs = dk.blank_deck(*size)
    return prs, vl.use(L, prs, ground=g)


def _hue(c):
    h, _l, s = colorsys.rgb_to_hls(*(v / 255 for v in dk._as_rgbc(c)))
    return h * 360 if s > 0.12 else None


def _off(a, b):
    return 0 if _hue(a) is None or _hue(b) is None else min(abs(_hue(a) - _hue(b)), 360 - abs(_hue(a) - _hue(b)))


def _page(k, **kw):
    """One composed page: a headline, three kinds of thing with words on them, words in their colours."""
    s = k.new_slide(ground=kw.pop("ground", None))
    x, y, w, h = k.frame(s, **dict(dict(title=ZH, source="自测样本，2026 年"), **kw))
    for i, b in enumerate(k.blocks(3, lead=1)):
        dk.box(s, x + i * w / 3, y, w / 3 - 0.15, 0.6 * h, fill=b.fill, line=b.edge, line_w=1)
        k.text(s, x + i * w / 3 + 0.1, y, w / 3 - 0.35, 0.6 * h, "在架", 18, b.ink, True, anchor="middle")
        k.text(s, x + i * w / 3, y + 0.62 * h, w / 3 - 0.15, 0.3 * h, "11%", 20, b.text, True, "numeral")
    return s


def _shapes(s):
    return re.sub(r'(id|r:embed)="[^"]*"', "", "".join(sh._element.xml for sh in s.shapes))


def job(a):
    import design_plan_record as dpr, lint_deck
    L, g = a
    why = []

    def check(ok, what):
        if not ok:
            why.append(what)
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        # the page after a turned one is the page it would have been
        _p, k = _use(L, g)
        k.new_slide(); plain = _shapes(_page(k)); kinds = k.blocks(3)
        for turn in ("flip", "field") + tuple(vl.VARIANTS[L]):
            _p, k = _use(L, g)
            k.new_slide(ground=turn)
            turned, ground, there = k.blocks(3), dk.THEME["ground"], k.blocks(3, lead=0)
            for i, b in enumerate(turned):
                check(dk.contrast_ratio(b.ink, b.fill) >= 4.4, "{}: words on kind {} read".format(turn, i + 1))
                check(dk.contrast_ratio(b.text, ground) >= 4.4, "{}: words in kind {}'s colour read".format(turn, i + 1))
            if L != "poster":
                check(all(_off(a_.edge, b_.edge) <= 45 or _off(a_.edge, ground) < 30 for a_, b_ in zip(kinds, turned)),
                      "{}: a kind keeps its hue, unless the ground is that hue ({} -> {})".format(
                          turn, [str(b.edge) for b in kinds], [str(b.edge) for b in turned]))
            check(dk.contrast_ratio(there[0].ink, there[0].fill) >= 4.4, "{}: words on the strong colour read".format(turn))
            check(_shapes(_page(k)) == plain, "the page after a {} page is unchanged by it".format(turn))
        check(len(k.blocks(1, lead=0)) == 1, "the strong colour alone")
        # the paper a picture may run to: around the figure's room, inside whatever sheet or border the language drew
        for size in ((13.333, 7.5), (7.5, 10.0)):
            _p, k = _use(L, g, size)
            s = k.new_slide(); own = k.paper            # before k.frame(): a page drawn from edge to edge starts here
            (x, y, w, h), (px, py, pw, ph) = k.frame(s, title=ZH, source="自测样本"), k.paper
            if L in ("topo", "drafting", "chalkboard", "herbarium", "airmail", "pixel") or (L, g) == ("recipe", "light"):
                check(own[0] > 0.1 and own[1] > 0.1 and own[0] + own[2] < size[0] - 0.1 and own[1] + own[3] < size[1] - 0.1,
                      "a new page's paper stops at the border it draws: {}".format(own))
            for sh in s.shapes:                           # a frame's line stays whole beside a drawing that runs to the paper's edge
                b = dk._bbox_in(sh)
                if b and b[0] > 0.02 and dk._has_line(sh) and abs(b[0] - own[0]) < 0.02 and abs(b[2] - own[2]) < 0.04:
                    check(own[0] - b[0] >= sh.line.width / 914400 / 2 - 1e-3, "the paper stops inside its frame's line: {} {}".format(own, b))
            if L in ("topo", "calendar"):                 # ticks down the sides, wood grain: marks on the page, not its edge
                check(own[1] < 0.3, "scattered marks are not taken for a sheet: {}".format(own))
            check(px <= x and py <= y and px + pw >= x + w and py + ph >= y + h and pw >= 0.85 * size[0] and ph >= 0.7 * size[1],
                  "the paper holds the figure's room: {} in {}".format((x, y, w, h), k.paper))
            for sh in s.shapes:
                b = dk._bbox_in(sh)
                if b and not sh.is_placeholder and size[0] * 0.8 <= b[2] < size[0] * 0.985 and size[1] * 0.7 <= b[3] < size[1] * 0.985:
                    check(px >= b[0] - 0.01 and px + pw <= b[0] + b[2] + 0.01, "a picture on the paper stays on the sheet")
        scale = k.ramp(5, kinds[1].edge, k.color("ground"), kinds[0].edge)
        check(len(scale) == 5 and str(scale[2]) == str(k.color("ground")) and str(scale[4]) == str(kinds[0].edge), "a scale ends on its kinds")
        # a soft block keeps its colour's own strength in its own hue: a warm paper cancelled a cool one (blue on kraft: #929291)
        paper = k.color("ground")
        for c in map(dk._as_rgbc, dk.theme_series(4)):
            (_, a, b_), (_, u, v) = dk._oklab(c), dk._oklab(dk._wash(c, paper, 0.5))
            own = (a * a + b_ * b_) ** 0.5
            check(own < 0.04 or (a * u + b_ * v) / own >= 0.25 * own, "{} softened on {} is still that colour".format(c, paper))
        try:
            k.new_slide(ground="nowhere"); check(False, "an unknown ground is refused")
        except ValueError:
            pass
        # the turned pages really turn, and the moved headlines are where the gate looks for them
        prs, k = _use(L, g)
        _page(k); home = dk._as_rgbc(k.P["ground"])
        _page(k, ground="flip"); flip = dk._as_rgbc(k.P["ground"])
        _page(k, ground="field", headline="hero")
        _page(k, headline="rail", title=EN, stat="45%", takeaway="Nobody looked")
        _page(k, headline="none", kicker="试点")
        _page(k, headline="hero", title="Half of it is in the back room")
        if L != "poster":
            lum = lambda c: (0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]) / 255
            from brand_kit import lab
            far = sum((p - q) ** 2 for p, q in zip(lab(tuple(home)), lab(tuple(flip)))) ** 0.5
            check(lum(flip) - lum(home) >= 0.12 if vl.REGISTRY[L]["grounds"][g]["dark"] else far >= 14,
                  "a flipped page turns against the deck ({} -> {})".format(home, flip))
        out, buf = str(WORK / "{}_{}.pptx".format(L, g)), io.StringIO()
        prs.save(out)
        faults = dpr.headline_faults({"pages": {3: "hero", 4: "rail", 5: "none", 6: "hero"}}, out)
        check(not faults, "headline pages: {}".format(faults[:1]))
        with contextlib.redirect_stdout(buf):
            lint_deck.lint(out, static_ok=True)
        bad = [ln.strip()[:120] for ln in buf.getvalue().splitlines()
               if re.search(r"slide \d+", ln) and "[declared]" not in ln and re.search("INVISIBLE|CONTRAST|OVERLAP|OVERFLOW|OFF_CANVAS", ln)
               and "[warn]" not in ln]
        check(not bad, "the composed pages read: {}".format(bad[:2]))
    return L, g, why


def stock_pages(L):
    """A language's standard page is recognisable as one (every shape carries the tag; recipe left a card out), and the
    lint names a deck whose content pages are nearly all standard — never one whose pages are composed."""
    import lint_deck
    why = []
    for composed in (0, 3):
        prs, k = _use(L, "light")
        k.cover(k.new_slide(), title="Bread")
        for i in range(5):
            if i < composed:
                _page(k)
            else:
                k.points(k.new_slide(), title=EN, items=[("One", "a"), ("Two", "b"), ("Three", "c")])
        k.closing(k.new_slide(), title="Thanks")
        noise = [f[:3] for f in dk._motif_faults(prs) if f[2] in ("TEXT_OVER_MOTIF", "UNNAMED_REPEATED_MARK")] if not composed else []
        if noise:
            why.append("the language's own page is warned about its own drawing: {}".format(noise[:2]))
        if L == "topo" and not composed:                 # words of the author's own across the contours are still named
            dk.text(prs.slides[0], 7.5, 3, 4, 0.6, [[("Placed by hand", 20, dk.DEEP, True, False)]])
            if not any(f[2] == "TEXT_OVER_MOTIF" for f in dk._motif_faults(prs)):
                why.append("words set by hand across the language's drawing are not named")
        loose = [sh.name[:60] for sh in prs.slides[5].shapes if not sh.is_placeholder and dk.vl_name(sh) != L]
        out, buf = str(WORK / "{}_stock{}.pptx".format(L, composed)), io.StringIO()
        prs.save(out)
        with contextlib.redirect_stdout(buf):
            lint_deck.lint(out, static_ok=True)
        said = [ln for ln in buf.getvalue().splitlines() if "STANDARD PAGES" in ln]
        if loose:
            why.append("a standard page has a shape without the tag: {}".format(loose[:1]))
        if bool(said) != (composed == 0) or said and "--example vl_compose --in {}".format(L) not in said[0]:
            why.append("{} of 5 content pages composed: {}".format(composed, said or "no advice"))
    return L, "standard", why


def measured(L):
    """The deck statistics read what is ON a language's page: the sheet the language draws its page on is the page,
    and the title is the one the author gave, not a small line above it."""
    import lint_deck
    why = []
    prs, k = _use(L, "light")
    s = k.new_slide()
    x, y, w, h = k.frame(s, title="The real title of the page", headline="none")
    k.text(s, x, y, w, 0.4, "A SMALL LINE ABOVE", 16)
    k.text(s, x, y + 0.6, w, 1.0, "The real title\nof the page", 40, bold=True, role="display")
    st = lint_deck._slide_stats(s, lint_deck._boxes(s, 13.333, 7.5), 13.333, 7.5)
    if st["ink_cov_nopic"] > 0.5 or st["boxy"]:
        why.append("an empty page reads {:.0%} full, boxy {}".format(st["ink_cov_nopic"], st["boxy"]))
    if " ".join(st["title_txt"].split()) != "The real title of the page":
        why.append("the title was read as {!r}".format(st["title_txt"]))
    dk.box(s, x, y + 1.8, w, h - 1.8, fill="446688")
    st = lint_deck._slide_stats(s, lint_deck._boxes(s, 13.333, 7.5), 13.333, 7.5)
    if not st["boxy"]:
        why.append("the author's own large panel is no longer counted")
    # a hill as wide as the page is a picture made of shapes; labels centred on one another show no left edge
    s = k.new_slide()
    na.poly(s, [(0, 7.5), (0, 4), (6, 2), (13.333, 5), (13.333, 7.5)], fill="88AA66")
    for dx, dy, t in ((0, 0, "1854"), (-0.1, 0.55, "The Laws of Thought")):
        k.text(s, 5 + dx, 0.9 + dy, 2 - 2 * dx, 0.4, t, 16, align="center")
    st = lint_deck._slide_stats(s, lint_deck._boxes(s, 13.333, 7.5), 13.333, 7.5)
    if st["ink_cov_nopic"] > 0.5 or st["boxy"] or st["edge_pairs"]:
        why.append("a drawn hill read {:.0%} full, boxy {}; centred labels: {}".format(st["ink_cov_nopic"], st["boxy"], st["edge_pairs"]))
    return L, "measured", why


def main():
    ok = bad = 0
    with ProcessPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as ex:
        jobs = [ex.submit(job, (L, g)) for L in vl.LANGS for g in vl.VARIANTS[L]]
        jobs += [ex.submit(stock_pages, L) for L in vl.NATIVE]
        jobs += [ex.submit(measured, L) for L in vl.LANGS]
        for L, g, why in (j.result() for j in jobs):
            if why:
                bad += 1
                print("FAIL: {}/{}: {}".format(L, g, "; ".join(why[:4])))
            else:
                ok += 1
    if dk._wash("2A4B9B", "FFFFFF", 0.5) != dk._blend("2A4B9B", "FFFFFF", 0.5):
        bad += 1
        print("FAIL: a colour softened on white is not the plain mix")
    print("{} passed, {} failed".format(ok, bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
