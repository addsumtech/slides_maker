#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The safe band was unsafe against the deck's own default chrome.

SKILL.md's cure for hand-picked y-coordinates is `content_band()`: ask for the safe rect instead
of guessing a number. That helper returned a CONSTANT top of 1.15in — which is `title_bar()`'s
bottom edge (1.100) plus a 0.05in gap, and correct only for a title with NO kicker. Add a kicker
and the title box ends at 1.240 while the band still starts at 1.150, so the first content block
lands 0.09in INSIDE the title rule.

That was shipping in this skill's own worked example — the file SKILL.md tells every single-author
build to copy — and no gate saw it: `TEXT_OVERLAP` measures text against TEXT, and a title rule is
geometry. It was found by rendering the example and looking at the PNG.

The fix measures the tagged title chrome instead of assuming it. What this suite pins:

  · the no-kicker case returns the y title_bar() itself returns, 0.12in under the title chrome, in the case
    the constant was tuned for, so it is a precision fix and not a silent re-layout of every deck;
  · the kicker case clears its chrome;
  · a corner `register_mark` is chrome-height geometry in the title zone and must NOT push the
    band down — which is why only TAGGED title chrome is measured, not "whatever is near the top";
  · an explicit `top=` still wins (a deck with its own `style.py` title treatment), and a slide
    with no chrome yet still falls back to the documented constant.

Run:  python3 tests/test_content_band.py
"""
import _hermetic  # noqa: F401,E402 — never read the user's own taste.md / taste ledger
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
SCRIPTS = HERE.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

import deckkit as dk                                                  # noqa: E402

E = 914400.0
PASS, FAIL = [], []


def check(name, cond, detail=""):
    (PASS if cond else FAIL).append(name)
    print(("  ok   " if cond else "  FAIL ") + name
          + (("  — " + str(detail)) if detail and not cond else ""))


def slide(**kw):
    prs = dk.blank_deck()
    s = dk.add_slide(prs)
    if kw.get("title", True):
        dk.title_bar(s, kw.get("text", "One idea per slide"), kicker=kw.get("kicker", ""))
    return prs, s


def chrome_bottom(s):
    return max((sh.top + sh.height) / E for sh in s.shapes)


def main():
    print("content band")

    # ---- the regression itself: the band must clear the chrome it sits under ----------
    for kicker in ("section", "method", ""):
        _, s = slide(kicker=kicker)
        top = dk.content_band(s)[1]
        bot = chrome_bottom(s)
        check("kicker=%-8r band top %.3f clears chrome bottom %.3f" % (kicker, top, bot),
              top >= bot - 1e-9, "overlaps by %.3fin" % (bot - top))

    # ...and it must clear a title that WRAPS to two lines, which moves the rule down.
    _, s = slide(kicker="section",
                 text="A sentence-length assertion title that is long enough to wrap onto a "
                      "second line in the title band")
    check("a two-line title still clears", dk.content_band(s)[1] >= chrome_bottom(s) - 1e-9,
          (dk.content_band(s)[1], chrome_bottom(s)))

    # ---- one answer to "where does the content start": title_bar's returned y, and columns() and rows() ----
    for kicker, text in (("", "One idea per slide"), ("section", "One idea per slide"), ("", "A sentence-length assertion title that is long enough to wrap onto a second line in the band")):
        _, s = slide(title=False)
        y = dk.title_bar(s, text, kicker=kicker)
        got = [dk.content_band(s)[:2], dk.columns(2, slide=s)[0][:2], dk.rows(2, slide=s)[0][:2]]
        check("content_band, columns and rows start at the y title_bar returns, flush with it",
              all(abs(g[1] - y) < 2e-3 and abs(g[0] - got[0][0]) < 1e-9 for g in got), (y, got))
    L, R = dk.columns(2, slide=s)
    check("the outer margins stay equal", abs(L[0] - (dk._slide_size(s)[0] - R[0] - R[2])) < 1e-9, (L, R))

    # ---- only TAGGED chrome is measured ------------------------------------------------
    _, s = slide(kicker="")
    dk.register_mark(s, "arcs", corner="tr", size=2.0)      # tall, top-right, NOT a title
    check("a corner register mark does not push the band down",
          abs(dk.content_band(s)[1] - 1.22) < 1e-9, dk.content_band(s)[1])

    _, s = slide(kicker="")
    dk.box(s, 0, 0, 10, 5.625, fill=dk.DEEP)                # a full-bleed ground
    check("a full-bleed background does not push the band down",
          abs(dk.content_band(s)[1] - 1.22) < 1e-9, dk.content_band(s)[1])

    # ---- the escapes still work --------------------------------------------------------
    _, s = slide(title=False)
    check("a slide with no chrome falls back to the documented constant",
          abs(dk.content_band(s)[1] - dk.TITLE_BAND_DEFAULT) < 1e-9, dk.content_band(s)[1])

    _, s = slide(kicker="section")
    check("an explicit top= still wins (a deck with its own title treatment)",
          abs(dk.content_band(s, top=2.0)[1] - 2.0) < 1e-9)

    # ---- the rest of the rect is untouched ---------------------------------------------
    _, s = slide(kicker="section")
    x, y, w, h = dk.content_band(s)
    w_in, h_in = dk._slide_size(s)
    left = min(sh.left for sh in s.shapes if sh.name == dk.CHROME_TITLE) / 914400
    check("the content starts under the title's first letter, and its right edge mirrors that",
          abs(x - left) < 1e-3 and abs(w - (w_in - 2 * left)) < 2e-3, (x, w, left))
    _, bare = slide(title=False)
    check("a slide with no title of this library keeps the gutter",
          abs(dk.content_band(bare)[0] - dk.GUTTER) < 1e-9 and abs(dk.content_band(bare, top=2.0)[2] - (w_in - 2 * dk.GUTTER)) < 1e-9)
    check("the bottom edge still clears the footer band",
          abs((y + h) - (h_in - dk.FOOTER_BAND - 0.15)) < 1e-9, y + h)
    check("footer_gap= is still honoured",
          abs(sum(dk.content_band(s, footer_gap=0.5)[1::2]) - (h_in - dk.FOOTER_BAND - 0.5)) < 1e-9)

    # ---- and the whole point: a block placed at the band top must not overlap the title -
    _, s = slide(kicker="section")
    band = dk.content_band(s)
    dk.bullet(s, band[0], band[1], 5.5, [("Few words ", "per point"),
                                         ("Diagrams ", "over text")], size=17)
    prs = s.part.package.presentation_part.presentation
    bad = [f for f in dk.lint_layout(prs, verbose=False) if f[1] == "CRITICAL"]
    check("a bullet block at the band top passes the build-time gate", bad == [], bad)

    # ---- chrome_band: the same problem, for chrome this library did NOT draw -----------
    # `archetypes.py` builds the direction-gate previews for ARBITRARY style modules, so their
    # title geometry is unknown by construction. It opened content at a hand-picked y=1.55 for
    # every direction. Measured on a direction with a 34pt title and a larger kicker, chrome ends
    # at 1.830 — so 1.55 lands 0.28in inside the title, on the very slide the user approves the
    # whole deck from.
    def big_title(s):                             # a direction with a taller title treatment
        dk.text(s, 0.6, 0.34, 8.8, 0.42, [[("ARCHETYPE", 15, dk.BLUE, True, False)]],
                space_after=0)
        dk.text(s, 0.6, 0.86, 8.8, 0.95, [[("How content slides read", 34, dk.DEEP, True, False)]],
                space_after=0)
        dk.box(s, 0.62, 1.78, 1.4, 0.05, fill=dk.BLUE)

    _, s = slide(title=False)
    big_title(s)
    top = dk.chrome_band(s)[1]
    check("chrome_band clears a title treatment it has never seen",
          top >= chrome_bottom(s) - 1e-9, (top, chrome_bottom(s)))
    check("...which the old hand-picked 1.55 did not", chrome_bottom(s) > 1.55, chrome_bottom(s))

    _, s = slide(kicker="section")                # deckkit's own chrome: the two must agree
    check("chrome_band agrees with content_band on deckkit's own chrome",
          abs(dk.chrome_band(s)[1] - dk.content_band(s)[1]) < 1e-9,
          (dk.chrome_band(s)[1], dk.content_band(s)[1]))

    # the exclusions, each of which would otherwise wreck the band
    _, s = slide(title=False)
    dk.box(s, 0, 0, 10, 5.625, fill=dk.DEEP)                      # a full-bleed ground
    dk.title_bar(s, "A title", kicker="k")
    dk.footer(s, "tag", page=2)                                   # bottom chrome
    dk.register_mark(s, "arcs", corner="tr", size=2.0)            # a corner device
    band = dk.chrome_band(s)
    check("a full-bleed ground, a footer and a corner motif are all ignored",
          abs(band[1] - dk.content_band(s)[1]) < 1e-9, (band[1], dk.content_band(s)[1]))
    check("...so the band still has real height", band[3] > 3.0, band[3])

    _, s = slide(title=False)
    check("an empty slide falls back to the documented constant",
          abs(dk.chrome_band(s)[1] - dk.TITLE_BAND_DEFAULT) < 1e-9, dk.chrome_band(s)[1])

    # ---- a 2-line CJK title: the accent rule sits below its LAST line, at CJK line height ---------
    # Two real runs (Claude and docs-only Codex) both shipped titles the rule struck through: the
    # wrap was measured right (2 lines), but the rule was placed at 1.2 × em per line while a CJK
    # face renders ~1.38 × em (macOS, measured from pixels) to ~1.45 × em (Noto Sans CJK).
    from pptx.util import Emu

    def _rule_and_title(s):
        boxes = [sh for sh in s.shapes if not sh.has_text_frame or not sh.text_frame.text.strip()]
        rule = min((sh for sh in boxes if Emu(sh.height).inches < 0.06), key=lambda sh: sh.top)
        title = max((sh for sh in s.shapes if sh.has_text_frame and sh.text_frame.text.strip()),
                    key=lambda sh: len(sh.text_frame.text))
        return rule, title

    _saved_ea = (dk.EAFONT, dk.EADISPLAY)
    for fn, ea in (("title_bar", None), ("editorial_header", None),
                   ("title_bar", "Hiragino Sans GB"), ("editorial_header", "Hiragino Sans GB")):
        dk.EAFONT = dk.EADISPLAY = ea                  # Hiragino: metrics read ~1.0 em, renders ~1.38
        _, s = slide(title=False)
        t = "北岸新区站均骑行量全市最低，新增站点应优先投向北岸新区（测算）"
        if fn == "title_bar":
            dk.title_bar(s, t, kicker="2025 年度运营")
        else:
            dk.editorial_header(s, "2025 年度运营", t)
        rule, title = _rule_and_title(s)
        sz = max(r.font.size.pt for p in title.text_frame.paragraphs for r in p.runs if r.font.size)
        n = dk.measure_lines([(t, True)], sz, Emu(title.width).inches)
        need = Emu(title.top).inches + n * sz / 72.0 * 1.40
        check("{} ({}): a {}-line CJK title's rule sits below the last line at CJK line height".format(
                  fn, ea or "no EA face", n),
              n >= 2 and Emu(rule.top).inches >= need, (n, round(Emu(rule.top).inches, 3), round(need, 3)))
    dk.EAFONT, dk.EADISPLAY = _saved_ea
    _, s = slide(title=False)
    dk.title_bar(s, "One idea per slide", kicker="k")
    rule, title = _rule_and_title(s)
    check("a one-line Latin title keeps its rule exactly where it was (0.54 + 0.62)",
          abs(Emu(rule.top).inches - 1.16) < 0.005, Emu(rule.top).inches)

    print("\n{} passed, {} failed".format(len(PASS), len(FAIL)))
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
