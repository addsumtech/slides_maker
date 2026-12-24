#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_design_tells — the template habits a designer would not repeat, read from the file.

Measured 2026-12-08: the 6.4.0 bench decks wore an eyebrow over every title, restated the hero number in
the headline above it, set a row of equal number tiles, and sat on a cream ground with a muted red accent —
and the existing copy-tells check passed both. Each habit is built here once, flagged, and its clean twin
must pass, so the advisory stays a signal rather than noise.

Run:  python3 tests/test_machine_look.py
"""
import _hermetic  # noqa: F401,E402 — never read the user's own taste.md / taste ledger
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
SCRIPTS = HERE.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

import deckkit as dk                                                  # noqa: E402
import preflight_check as pf                                          # noqa: E402
from deckkit import RGBColor                                          # noqa: E402

PASS, FAIL = [], []
INK = RGBColor(0x1E, 0x23, 0x29)


def check(name, cond, detail=""):
    (PASS if cond else FAIL).append(name)
    print(("  ok   " if cond else "  FAIL ") + name
          + (("  — " + str(detail)) if detail and not cond else ""))


def deck(n=6, eyebrow=False, label=False, tiles=False, restate=False, ground=None, accent=None, words=None):
    prs = dk.blank_deck()
    for i in range(n):
        s = dk.add_slide(prs)
        if ground:
            dk.slide_background(s, ground)
        if eyebrow:
            dk.text(s, 0.6, 0.45, 6, 0.3, [[("SECTION %d · CONTEXT" % i, 11, INK, True, False)]], space_after=0)
        title = "Stores lose one sale in nine to an empty shelf" if not words else words
        dk.text(s, 0.6, 0.8, 8.8, 0.7, [[(title + " %d" % i, 26, INK, True, False)]], space_after=0)
        if label:
            dk.text(s, 0.6, 5.2, 4, 0.25, [[("Acme Retail · Seed round", 9, INK, False, False)]], space_after=0)
        if tiles and i == 2:
            for k, v in enumerate(tiles if isinstance(tiles, tuple) else ("11%", "4%", "31")):
                dk.text(s, 0.6 + k * 3, 2.2, 2.6, 0.8, [[(v, 40, accent or INK, True, False)]], space_after=0)
        if restate and i in (2, 3):
            dk.text(s, 0.6, 0.8, 8.8, 0.7, [[("Empty shelf-hours fell to 4%", 26, INK, True, False)]], space_after=0)
            dk.text(s, 0.6, 2.0, 4, 1.6, [[("4%", 96, accent or INK, True, False)]], space_after=0)
        if accent:
            dk.box(s, 8.6, 2.0, 0.8, 0.8, fill=accent)
    return prs


def adv(prs):
    return pf.check_design_tells(prs)


def main():
    print("── each habit is named")
    r = adv(deck(eyebrow=True))
    check("an eyebrow on every content page", r[0] == "ADVISORY" and "eyebrow" in r[1], r)
    r = adv(deck(label=True))
    check("a running corner label", r[0] == "ADVISORY" and "same small label" in r[1], r)
    r = adv(deck(tiles=True))
    check("a row of equal number tiles", r[0] == "ADVISORY" and "tiles" in r[1], r)
    for steps in (("1", "2", "3"), ("01", "02", "03", "04")):
        r = adv(deck(tiles=steps))
        check("... but %s are the steps of a process" % " ".join(steps), "tiles" not in r[1], r)
    r = adv(deck(tiles=("1", "2", "4")))
    check("... and 1 2 4 are figures", "tiles" in r[1], r)
    r = adv(deck(restate=True))
    check("a headline restating the number under it", r[0] == "ADVISORY" and "repeats the big number" in r[1], r)
    r = adv(deck(ground="F4EEE2", accent="B5462F"))
    check("cream + muted red", r[0] == "ADVISORY" and "cream" in r[1], r)
    r = adv(deck(ground="0E1012", accent="39E07A"))
    check("near-black + bright green", r[0] == "ADVISORY" and "near-black" in r[1], r)
    r = adv(deck(ground="1B2A4A", accent="F28C28"))
    check("navy + orange", r[0] == "ADVISORY" and "navy" in r[1], r)
    r = adv(deck(words="We leverage AI to unlock a seamless checkout"))
    check("buzzwords", r[0] == "ADVISORY" and "buzzwords" in r[1], r)
    r = adv(deck(words="以数据赋能门店，打造全链路闭环"))
    check("Chinese buzzwords", r[0] == "ADVISORY" and "buzzwords" in r[1], r)

    print("── the clean twins pass")
    check("a plain deck", adv(deck())[0] == "PASS", adv(deck()))
    check("a ground and accent taken from a material (cool grey + thermal red)",
          adv(deck(ground="EBEFF0", accent="C8322B"))[0] == "PASS", adv(deck(ground="EBEFF0", accent="C8322B")))
    check("one number on its own page is not a tile row", adv(deck(restate=False, tiles=False))[0] == "PASS")
    check("a two-slide deck is not judged for habits", adv(deck(n=2, eyebrow=True))[0] == "PASS")

    print("── it prints after every render")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="mlook-"))
    p = tmp / "d.pptx"
    deck(eyebrow=True).save(str(p))
    out = subprocess.run([sys.executable, str(SCRIPTS / "lint_deck.py"), str(p)], capture_output=True, text=True).stdout
    check("lint_deck prints MACHINE LOOK", "MACHINE LOOK" in out, out[-400:])

    print("\n{} passed, {} failed".format(len(PASS), len(FAIL)))
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
