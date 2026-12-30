#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""scene.py — one world, a camera per slide — and the Design plan's `world:` line that names it.

What must hold, because each failure is silent on the page:
  * Morph pairs shapes by their WHOLE name, so a shape must carry the same name on every camera
    (cut by the frame or not) — otherwise the push becomes a fade and nothing reports it.
  * `lod=` detail appears only when the camera is close enough to read it.
  * text the frame would cut is dropped, never shipped half-visible.
  * a cut shape is a declared bleed, so `lint_layout(strict=True)` saves a camera crop.
  * the plan's `world:` line parses, refuses a non-decision, and is checked against the built file.

Run:  python3 tests/test_scene.py
"""
import _hermetic  # noqa: F401,E402 — never read the user's own taste.md / taste ledger
import contextlib
import io
import pathlib
import sys
import tempfile
import warnings

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))

import deckkit as dk                                                  # noqa: E402
import scene                                                          # noqa: E402
import lint_deck                                                      # noqa: E402
import design_plan_record as DPR                                      # noqa: E402

PASS, FAIL = [], []


def check(name, cond, detail=""):
    (PASS if cond else FAIL).append(name)
    print(("  ok   " if cond else "  FAIL ") + name
          + (("  — " + str(detail)) if detail and not cond else ""))


def raises(fn):
    try:
        fn()
    except (ValueError, AssertionError):
        return True
    return False


def world():
    w = scene.World()
    w.rect("ground", -10, 6.0, 60, 4, fill="DAD7CF", bleed=True)
    for i in range(12):
        w.rect("house_%d" % i, i * 1.5, 4.2, 1.2, 1.8, fill="8C939A")
        w.rect("win_%d" % i, i * 1.5 + 0.2, 4.5, 0.24, 0.26, fill="F1E2B8", lod=0.08, decor=True)
    w.text("sign", 7.6, 6.2, 2.0, 0.4, [[("Elm Street", 12, dk.DEEP, True, False)]])
    w.line("wire", [(0, 3.9), (9, 3.6), (18, 3.9)], "3B3F44", 1.0)
    return w


def _lint(prs, folder):
    out, buf = str(folder / "lint.pptx"), io.StringIO()
    prs.save(out)
    with contextlib.redirect_stdout(buf):
        lint_deck.lint(out, static_ok=True)
    return buf.getvalue().splitlines()


def names(slide):
    return {sh.name for sh in slide.shapes if str(sh.name).startswith("!!")}


def main():
    print("── World")
    w = scene.World()
    w.rect("a", 0, 0, 1, 1)
    check("a key used twice is refused (keys are the Morph identity)", raises(lambda: w.rect("a", 1, 1, 1, 1)))
    check("tag syntax in a key is refused", raises(lambda: w.rect("b:c", 1, 1, 1, 1)))
    check("a one-point line is refused", raises(lambda: w.line("l", [(0, 0)], "000000")))
    check("shoot() needs a vertical placement", raises(lambda: w.shoot(dk.add_slide(dk.blank_deck()), 0, 10)))

    print("── cameras")
    prs = dk.blank_deck()
    wide, close = dk.add_slide(prs), dk.add_slide(prs)
    world().shoot(wide, cx=9, view_w=40, ground=(6.0, 4.5))
    T = world().shoot(close, cx=7.6, view_w=4, ground=(6.0, 4.5))
    scene.morph_in(close)
    nw, nc = names(wide), names(close)
    check("every world shape is named !!<key> with the crop declaration",
          all(scene._CROP in n or scene._DECOR in n for n in nw | nc), sorted(nw | nc)[:3])
    check("a decor=True detail carries the decorative declaration lint_deck reads",
          all("+decor" in n.split(":")[0] for n in nc if "win_" in n) and any("win_" in n for n in nc))
    check("...and still the world tag the plan gate counts", all(DPR.WORLD_TAG in n for n in nc), sorted(nc)[:2])
    shared = {n for n in nw & nc if "house_5" in n}
    check("a shape on both cameras carries the SAME name (Morph pairs it)", len(shared) == 1, (nw & nc))
    check("lod detail is dropped on the wide camera", not any("win_" in n for n in nw))
    check("...and appears on the close one", any("win_5" in n for n in nc), sorted(nc))
    W = prs.slide_width
    inside = all(sh.left >= 0 and sh.left + sh.width <= W for sh in close.shapes
                 if str(sh.name).startswith("!!") and "ground" not in sh.name and "wire" not in sh.name)
    check("a house or word the frame would slice is left out of that camera", inside)
    check("...while a continuous form (bleed=True) reaches the page edge",
          any("ground" in sh.name and sh.left == 0 and sh.left + sh.width >= W - 9144 for sh in close.shapes))
    Hh = prs.slide_height
    out = [(i, sh.name[:24]) for i, sl in enumerate(prs.slides, 1) for sh in sl.shapes
           if sh.left < -9144 or sh.top < -9144 or sh.left + sh.width > W + 9144 or sh.top + sh.height > Hh + 9144]
    check("NOTHING hangs off the page — a cut shape is clipped to the canvas (PowerPoint opens one page, "
          "not a 50-inch drawing)", out == [], out)
    check("a line that leaves and re-enters the frame is clipped into two runs",
          dk._clip_polyline([(1, 1), (4, -3), (7, 1)], 10, 5) ==
          [[(1.0, 1.0), (1.75, 0.0)], [(6.25, 0.0), (7.0, 1.0)]])
    check("the camera mapping returns slide inches", abs(T(7.6, 6.0)[1] - 4.5) < 1e-6, T(7.6, 6.0))
    # a camera in a window (a visual language's paper, under its title): cut at the window's edges, same world, same names
    win, box = dk.add_slide(dk.blank_deck()), (0.8, 2.0, 7.0, 3.0)
    n0, T = len(win.shapes), world().shoot(win, cx=9, view_w=14, ground=(6, 4.6), window=box)
    at = [dk._bbox_in(sh) for sh in list(win.shapes)[n0:]]
    check("a windowed camera draws nothing outside its window", len(at) > 6 and all(
        x >= box[0] - 0.02 and y >= box[1] - 0.02 and x + ww <= box[0] + box[2] + 0.02 and y + hh <= box[1] + box[3] + 0.02
        for x, y, ww, hh in at), at)
    check("...and maps the world into it", abs(T(9, 6)[0] - 4.3) < 1e-6 and abs(T(9, 6)[1] - 4.6) < 1e-6, T(9, 6))
    # a wheel the frame cuts used to vanish without a word (a repair chain's options, 2026-12-30)
    bike, w3 = dk.add_slide(dk.blank_deck()), scene.World()
    w3.disc("near_wheel", 0, 0, 4, line="1E2A30", line_w=3, bleed=True)
    w3.disc("hub", 1.8, 1.8, .4, fill="1E2A30")
    w3.rect("tag", 4.9, 1, .6, .4, fill="D9602B")
    w3.rect("far_away", 40, 1, .6, .4, fill="D9602B")
    with warnings.catch_warnings(record=True) as said:
        warnings.simplefilter("always")
        T = w3.shoot(bike, cx=0.2, view_w=10, cy=2, window=(1, 1, 5, 3))
    kept = [str(sh.name) for sh in bike.shapes]
    check("a circle the frame cuts shows the part that is in the frame, its rim not drawn along the cut",
          sum("near_wheel" in n for n in kept) == 1 and all(dk._bbox_in(sh)[0] >= .99 for sh in bike.shapes if "near_wheel" in str(sh.name)), kept)
    check("...and a part left out is named, one far outside is not", T.left_out == ["tag"] and any("tag" in str(m.message) for m in said),
          (T.left_out, [str(m.message) for m in said]))
    # a roof set across two walls is one drawing, not a collision; a card laid half over the street is one
    pd, tmp = dk.blank_deck(13.333, 7.5), pathlib.Path(tempfile.mkdtemp(prefix="scene-"))
    one, w2 = dk.add_slide(pd), scene.World()
    w2.rect("wall_a", 2, 3, 2, 3, fill="8C939A"); w2.rect("wall_b", 5, 3, 2, 3, fill="8C939A")
    w2.rect("roof", 1.5, 2.6, 6, 0.8, fill="B3261E")
    w2.shoot(one, cx=5, view_w=10, cy=4)
    hits = lambda: [ln for ln in _lint(pd, tmp) if "OVERLAP" in ln]
    check("the parts of one drawn world are not collisions with each other", hits() == [], hits()[:1])
    roof = next(sh for sh in one.shapes if "roof" in sh.name)
    dk.overlap_intent(roof, "the roof is set across both walls of the row")
    check("declaring a world shape keeps its Morph key and its world tag", roof.name.startswith("!!roof+")
          and DPR.WORLD_TAG in roof.name and dk._declared_overlap(roof), roof.name)
    dk.box(one, 0.3, 4.0, 2.4, 1.5, fill="FFFFFF", line="333333")
    check("...while a card laid half over the drawing still is", len(hits()) >= 1, hits())
    check("the close camera carries a Morph transition", "morph" in close._element.xml.lower())
    try:
        dk.lint_layout(prs, verbose=False, strict=True)
        check("a camera crop passes the build-time gate (declared bleed)", True)
    except RuntimeError as exc:
        check("a camera crop passes the build-time gate (declared bleed)", False, str(exc)[:200])
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="scene-"))
    deck = tmp / "scene.pptx"
    prs.save(str(deck))

    print("── the plan's world: line")
    g = DPR.parse_world("world: Elm Street — slides 1-2 — the deck is one street")
    check("a world line parses with a slide range", g and g.get("slides") == [1, 2], g)
    check("Chinese parses", DPR.parse_world("世界：一条城市剖面 — 第 2-4、6 页 — 热岛是一条横截面")["slides"] == [2, 3, 4, 6])
    check("`none — <category>: why` parses",
          DPR.parse_world("world: none — evidence: a journal club reads figures") ==
          {"none": "evidence", "why": "a journal club reads figures"})
    v = DPR.validate("### Deck rhythm\nnothing")
    check("a plan without the line is refused, naming it", any("world:" in x for x in v), v)
    v = DPR.validate("### Deck rhythm\nworld: a street — slides 3 — once")
    check("one camera is refused — that is a figure, not a world", any("one slide" in x for x in v), v)
    v = DPR.validate("### Deck rhythm\nworld: none — vibes: no")
    check("an unknown none category is refused", any("category" in x for x in v), v)
    check("the built deck carries the planned cameras", DPR.world_faults(g, str(deck)) == [],
          DPR.world_faults(g, str(deck)))
    plain = dk.blank_deck()
    dk.add_slide(plain)
    dk.add_slide(plain)
    pp = tmp / "plain.pptx"
    plain.save(str(pp))
    f = DPR.world_faults(g, str(pp))
    check("a planned camera the deck does not draw is named", len(f) == 2 and "scene.World" in f[0], f)

    print("\n{} passed, {} failed".format(len(PASS), len(FAIL)))
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
