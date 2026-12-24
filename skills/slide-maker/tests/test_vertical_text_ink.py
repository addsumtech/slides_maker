#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Vertical text is measured where it is set: down the box, columns right to left.

The build-time ruler (`deckkit._ink_rect`) read `bodyPr vert="eaVert"` as horizontal text in a one-em-wide box: every
character a line of its own, 1.34 em apart, so a column of n characters measured n x 1.34 em long instead of n. Measured
on a real page (2026-12-23): a 4-character label at 24pt inks 1.33in and was read as 1.79in, so a leader that starts
below the label was a CRITICAL RULE_THROUGH_TEXT and `strict=True` refused to save a correct page. The delivery lint
has read these columns as turned text since 2026-10-22; both gates now take the turn from `rotgeom.text_turn`.

Every case compares vertical text with its HORIZONTAL TWIN (the same words in the frame turned back), so nothing here
depends on which faces the machine has.

Run:  python3 tests/test_vertical_text_ink.py
"""
import _hermetic  # noqa: F401,E402 — never read the user's own taste.md / taste ledger
import contextlib
import io
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))

import deckkit as dk                                                  # noqa: E402
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN                       # noqa: E402
from pptx.oxml.ns import qn                                           # noqa: E402

PASS, FAIL = [], []
ZH, INK = "东坡八首", dk.RGBColor(0x1C, 0x1A, 0x17)
INSETS = dict(margin_left=.05, margin_top=.02, margin_right=.09, margin_bottom=.04)


def check(name, cond, detail=""):
    (PASS if cond else FAIL).append(name)
    print(("  ok   " if cond else "  FAIL ") + name + (("  — " + str(detail)) if detail and not cond else ""))


def _slide():
    prs = dk.blank_deck(13.333, 7.5)
    return prs, prs.slides.add_slide(prs.slide_layouts[6])


def _put(s, x, y, w, h, words, size, vert=None, align=None, anchor=None, insets=None, wrap=True):
    tb = dk.text(s, x, y, w, h, [[(words, size, INK, False, False, "Arial", "Songti SC")]], space_after=0)
    tf = tb.text_frame
    tf.word_wrap = wrap
    for k_, v in (insets or INSETS).items():
        setattr(tf, k_, dk.Inches(v))
    for p in tf.paragraphs:
        p.alignment = align
    if anchor is not None:
        tf.vertical_anchor = anchor
    if vert:
        tf._txBody.find(qn("a:bodyPr")).set("vert", vert)
    return tb


def _ink(tb):
    return dk._ink_rect(tb, dk._bbox_in(tb))


def _twin(s, x, y, w, h, words, size, vert, **kw):
    """The ink the same words have when set horizontally in the turned-back frame, turned into place."""
    i = INSETS
    if vert == "vert270":
        ins = dict(margin_left=i["margin_bottom"], margin_top=i["margin_left"], margin_right=i["margin_top"], margin_bottom=i["margin_right"])
    else:
        ins = dict(margin_left=i["margin_top"], margin_top=i["margin_right"], margin_right=i["margin_bottom"], margin_bottom=i["margin_left"])
    (a, b, c, d), _n, _m = _ink(_put(s, 0, 0, h, w, words, size, insets=ins, **kw))
    return (x + b, y + h - a - c, d, c) if vert == "vert270" else (x + w - b - d, y + a, d, c)


def _codes(prs):
    with contextlib.redirect_stdout(io.StringIO()):
        return [(f[1], f[2]) for f in dk.lint_layout(prs, strict=False) or []]


def main():
    near = lambda a, b: all(abs(p - q) < 2e-3 for p, q in zip(a, b))   # noqa: E731
    long_ = "春江欲入户，雨势来不已。小屋如渔舟，濛濛水云里。"
    for vert in ("eaVert", "vert", "vert270"):
        for name, words, box, kw in (
                ("one column", ZH, (3.0, 1.0, .6, 2.4), {}),
                ("standing on the foot of the box", ZH, (3.0, 1.0, .6, 2.4), dict(align=PP_ALIGN.RIGHT)),
                ("centred both ways", ZH, (3.0, 1.0, .9, 2.4), dict(align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)),
                ("against the far side", ZH, (3.0, 1.0, .9, 2.4), dict(anchor=MSO_ANCHOR.BOTTOM)),
                ("several columns", long_, (3.0, 1.0, 3.0, 2.4), {}),
                ("a column that does not wrap and runs out", long_, (3.0, 1.0, .6, 2.4), dict(wrap=False)),
                ("Latin words", "Red Cliff 1082", (3.0, 1.0, .6, 2.4), {})):
            _prs, s = _slide()
            got = _ink(_put(s, *box, words, 24, vert=vert, **kw))[0]
            want = _twin(s, *box, words, 24, vert, **kw)
            check("%s, %s: the ink is its horizontal twin's, turned" % (vert, name), near(got, want), (got, want))
    _prs, s = _slide()
    r = _ink(_put(s, 3.0, 1.0, .6, 2.4, long_, 24, vert="eaVert"))
    check("the inner size a caller compares the ink with is in page axes (width, height)",
          abs(r[1][0] - (.6 - .14)) < 1e-3 and abs(r[1][1] - (2.4 - .06)) < 1e-3, r[1])

    # letter spacing (rPr spc) is part of the length: a column tracked by 12% read 0.31in short, and ink's own column rule
    # "ran past its text" (the full suite, 2026-12-23); a tracked horizontal line had always been read short
    def tracked(vert, words, pts, box, **kw):
        _p, s = _slide()
        return _ink(dk._set_spc(_put(s, *box, words, 24, vert=vert, **kw), pts))
    for vert, box, ax in ((None, (1.0, 1.0, 6.0, .6), 2), ("eaVert", (3.0, 1.0, .6, 6.0), 3), ("vert270", (3.0, 1.0, .6, 6.0), 3)):
        for words in (ZH, "Red Cliff 1082"):
            plain = tracked(vert, words, 0, box)[0][ax]
            for pts in (3, -1):
                got, want = tracked(vert, words, pts, box)[0][ax], plain + (len(words) - 1) * pts / 72.0
                check("%s, %r tracked by %+dpt: the gaps between the letters count" % (vert or "horizontal", words, pts), abs(got - want) < 2e-3, (got, want))
        x, y, w, h = box
        fits = plain + .30
        small = (x, y, fits, 1.6) if vert is None else (x, y, 1.6, fits)
        check("%s: a line that fits untracked and not tracked is measured as two" % (vert or "horizontal"),
              (tracked(vert, words, 0, small)[2][1], tracked(vert, words, 3, small)[2][1]) == (1, 2), (tracked(vert, words, 0, small)[2], tracked(vert, words, 3, small)[2]))

    # ... and on a machine without the East-Asian face: Pillow then reads the words in a stand-in whose blank box is about
    # 0.6 em wide, and a tracked column that fits read as two (ink's cover, CI on Linux, 2026-12-23)
    real, held = dk._font_faces, dict(dk._PIL_FONT_CACHE)
    stand_in = real("DejaVu Sans", False)
    try:
        dk._font_faces = lambda name, bold=False: stand_in
        dk._PIL_FONT_CACHE.clear()
        long_enough = (len(ZH) * 24 + (len(ZH) - 1) * 3) / 72.0 + .02
        for vert, box in ((None, (1.0, 1.0, long_enough + .14, 1.6)), ("eaVert", (3.0, 1.0, 1.6, long_enough + .06))):
            ink = tracked(vert, ZH, 3, box)
            check("%s: a tracked line that fits is one line, whatever face the machine lacks" % (vert or "horizontal"), ink[2][1] == 1, ink[2])
            # ... and it is as long as it is drawn: at 0.6 em a character, ink's column rules read 0.9in past their words
            got = ink[0][3 if vert else 2]
            check("%s: and as long as the renderer's own face draws it" % (vert or "horizontal"), abs(got - (long_enough - .02)) < .03, (got, long_enough - .02))
    finally:
        dk._font_faces = real
        dk._PIL_FONT_CACHE.clear()
        dk._PIL_FONT_CACHE.update(held)

    for y0, y1, want in ((2.45, 3.4, False), (1.2, 2.2, True)):
        prs, s = _slide()
        _put(s, 3.0, 1.0, .6, 1.7, ZH, 24, vert="eaVert")
        ln = dk.box(s, 3.28, y0, .014, y1 - y0, fill=INK)
        assert ln is not None
        hit = ("CRITICAL", "RULE_THROUGH_TEXT") in _codes(prs)
        check("a rule %s a vertical label is %sRULE_THROUGH_TEXT" % ("through" if want else "below", "" if want else "not "), hit == want, _codes(prs))

    prs, s = _slide()
    _put(s, 3.0, 1.0, .6, 2.4, ZH, 24, vert="eaVert")
    _put(s, 3.0, 2.45, .6, 2.4, ZH, 24, vert="eaVert")
    check("two labels one under the other, clear of each other, do not collide", ("CRITICAL", "TEXT_OVERLAP") not in _codes(prs), _codes(prs))
    prs, s = _slide()
    _put(s, 3.0, 1.0, .6, 2.4, ZH, 24, vert="eaVert")
    _put(s, 3.0, 1.6, .6, 2.4, ZH, 24, vert="eaVert")
    check("two labels on top of each other still collide", ("CRITICAL", "TEXT_OVERLAP") in _codes(prs), _codes(prs))

    print("[test_vertical_text_ink] %s" % ("ok" if not FAIL else "%d of %d FAILED" % (len(FAIL), len(PASS) + len(FAIL))))
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
