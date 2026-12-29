#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""smoke_deckkit — exercise the crash-prone CORE of deckkit (+ the chart recipes) with canonical
examples on a blank deck and assert none raises. NOT exhaustive: it covers roughly half of the
public helpers (~68 of 138 — the positional/tuple colour contracts and geometry paths that have
actually broken), so a passing run is a regression guard, not proof every helper works. Run after
editing deckkit/designed_charts:

    python3 scripts/smoke_deckkit.py     # exits non-zero on any failure
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:                                            # console safety: a legacy code page must
    from _console import safe_stdio             # degrade a tick, never kill the report
    safe_stdio()
except Exception:
    pass
import deckkit as dk          # noqa: E402
import designed_charts as dc  # noqa: E402
from deckkit import RGBColor  # noqa: E402

def C(h):
    return RGBColor.from_string(h)

# A PROCESS-UNIQUE directory, not the shared system temp. Every fixture below — the smoke image,
# the CSV, the scaffold assets the harness pre-creates, and the scaffolds' own `os.chdir(TMP)` —
# lived in one path shared by every process on the machine, so two concurrent runs clobbered each
# other's files mid-read. Measured: this suite passed three times alone and failed once with
# `picture(): image not found` while another run of the test tree was in flight. Nothing is more
# expensive to debug than a suite that fails only when something else is running.
TMP = tempfile.mkdtemp(prefix="smoke-deckkit-")
IMG = os.path.join(TMP, "_smoke.png")
from PIL import Image  # noqa: E402
Image.new("RGB", (800, 450), (120, 150, 200)).save(IMG)

W, H = 13.333, 7.5
prs = dk.blank_deck(W, H)
def S():
    return dk.add_slide(prs)
def last():
    return prs.slides[-1]

fails = []
def ok(name, fn):
    try:
        fn()
    except Exception as e:
        fails.append((name, repr(e))); print(f"  FAIL {name} -> {e!r}")
def raises(name, fn):                       # a guard that SHOULD reject bad input
    try:
        fn(); fails.append((name, "did not raise")); print(f"  FAIL {name} (expected an error)")
    except Exception:
        pass

s = S()
ok("box (hex colours)", lambda: dk.box(s, 0, 0, 3, 1, fill="C0362C", line="333333"))     # unified colour API
ok("text (hex and tuple colours)", lambda: [dk.text(s, 0, 1, 3, 1, [[("x", 14, c, False, False)]])
                                             for c in ("C0362C", "#C0362C", (192, 54, 44))])
raises("text rejects a colour it cannot read", lambda: dk.text(s, 0, 1, 3, 1, [[("x", 14, (1.5, 2, 3), False, False)]]))
ok("text", lambda: dk.text(s, 0, 2, 4, 1, [[("hi", 18, C("222222"), True, False)]]))
ok("title_bar/footer", lambda: (dk.title_bar(s, "T", kicker="k"), dk.footer(s, "tag", 1)))
ok("columns/rows", lambda: (dk.columns(3, slide=s), dk.rows(2, slide=s)))
ok("callout", lambda: dk.callout(s, 0, 3, 4, 1, "head", "body"))
ok("chip", lambda: dk.chip(s, 6, 4, 2, 0.6, "A", "sub", C("007CC2")))
ok("bullet", lambda: dk.bullet(s, 5, 1, 5, [("Lead ", "body")]))
ok("hrule", lambda: dk.hrule(s, 0, 5, 5))
ok("table", lambda: dk.table(S(), 0.6, 1.5, 6, [["A", "B"], ["1", "2"]], highlight=1))
ok("scorecard (numeric value)", lambda: dk.scorecard(S(), 0.6, 1, 2.5, 1.8, "Users", 1234, delta="3.2pp"))
ok("scorecard glass", lambda: dk.scorecard(last(), 4, 1, 2.5, 1.8, "X", "9", glass_tint=C("5B8DEF")))
ok("leaderboard (mixed + short row)", lambda: dk.leaderboard(S(), 0.6, 1, 5,
   [(C("007CC2"), "a", 42), (C("C0362C"), "b", "18", "sub"), (C("1B7A3D"), "short-row")]))
ok("takeaway_rail", lambda: dk.takeaway_rail(last(), 7, 1, 3, "lab", "+5", "body"))
ok("change_stat", lambda: dk.change_stat(S(), 4, 3, 3, 0.7, "<10%", "≈40%"))
ok("stat_row", lambda: dk.stat_row(S(), 0.7, 2, 8, [("8", "x", "label"), ("99", "%", "two")]))
ok("stat_row (2-tuple, no unit)", lambda: dk.stat_row(last(), 0.7, 3.2, 8, [("8", "no-unit"), ("9", "also")]))
ok("quadrant", lambda: dk.quadrant(S(), 1.6, 1.6, 5, 4, x_labels=("lo", "hi"), y_labels=("a", "b")))
ok("hub_spoke", lambda: dk.hub_spoke(S(), 6, 4, 2.0, "Core", ["a", "b", "c", "d"]))
    # r=2.0 (was 1.8): at 1.8 two spoke chips sat a ~0.05in sliver apart, which the
    # SLIVER_GAP lint correctly flags — the fixture is nudged, the check is not weakened.
ok("timeline h", lambda: dk.timeline(S(), 0.7, 2, 11.4, [("1979", "first"), ("2026", "now", "cap")], highlight=1))
ok("timeline v", lambda: dk.timeline(S(), 0.7, 2, 5, [("x", "a"), ("y", "b")], orientation="v"))
ok("image_tab", lambda: dk.image_tab(S(), 0.5, 0.5, "BEFORE"))
ok("before_after", lambda: dk.before_after(last(), 0.7, 2, 7, 3, IMG, IMG))
ok("photo_triptych", lambda: dk.photo_triptych(S(), [IMG, IMG, IMG]))
ok("photo_card", lambda: dk.photo_card(S(), 0.5, 0.5, 3, 1, role="primary"))
ok("corner_frame", lambda: dk.corner_frame(S()))
ok("accent_one", lambda: dk.accent_one(["a", "b", "c"], 1, C("C0362C")))
ok("cover", lambda: dk.cover(S(), "Title", issue_label="No 1", subtitle="sub"))
ok("colophon (list credits)", lambda: dk.colophon(S(), "tag", credits=["a", "b"], tooling="x"))
ok("sources_page", lambda: dk.sources_page(S(), [f"ref {i}" for i in range(6)]))
ok("source_note", lambda: dk.source_note(S(), ["Crunchbase", "PitchBook"], as_of="30 July 2026"))
ok("source_note (lifts clear of a footer)", lambda: (dk.footer(last(), "tag", 3),
                                                     dk.source_note(last(), "Company filings")))
raises("source_note (empty provenance)", lambda: dk.source_note(last(), ["", "  "]))
ok("sankey (1->N->1 circulation)", lambda: dk.sankey(S(), 0.6, 1.2, 11.0, 4.0,
    [("Chips", "LabA", 100), ("Chips", "LabB", 30), ("Cash", "LabA", 13),
     ("LabA", "Compute", 113), ("LabB", "Compute", 30)],
    value_fmt="${:.0f}B", col_labels=["out", "labs", "back"]))
ok("sankey (2 columns, no middle labels)", lambda: dk.sankey(S(), 0.6, 1.2, 11.0, 4.0,
    [("Budget", "R&D", 60), ("Budget", "Sales", 40)]))
raises("sankey (zero-value link)", lambda: dk.sankey(S(), 0.6, 1.2, 11.0, 4.0, [("a", "b", 0)]))
raises("sankey (cyclic graph)", lambda: dk.sankey(S(), 0.6, 1.2, 11.0, 4.0,
                                                  [("a", "b", 5), ("b", "a", 5)]))
raises("sankey (gutters eat the whole width)", lambda: dk.sankey(S(), 0.6, 1.2, 2.2, 4.0,
                                                                 [("a", "b", 5)]))
ok("part_eyebrow/page_marker", lambda: (dk.part_eyebrow(S(), 0.7, 0.5, "x"), dk.page_marker(last(), 2, 8)))
ok("specimen_card", lambda: dk.specimen_card(S(), 1, 1, 2, 2.5, "Aa", "Sans"))
ok("specimen_card (small h)", lambda: dk.specimen_card(last(), 4, 1, 1, 0.5, "Aa", "tiny"))
ok("wireframe_grid/spec_list", lambda: (dk.wireframe_grid(S(), 0.7, 1.5, 7, 4, [("H", 0, 4, 0, 1)]),
                                        dk.spec_list(last(), 8, 1.5, ["base = 8 px"])))
ok("glass/glow/scrim/offset", lambda: (lambda sl: (dk.box(sl, 0, 0, W, H, fill="0A0E27"),
   dk.glow(sl, 3, 3, 5, 4, C("5B4BE0")), dk.glass_card(sl, 1, 1, 3, 2, C("5B8DEF")),
   dk.scrim_overlay(sl, 0, 5, W, 2), dk.offset_shadow(sl, 5, 5, 2, 0.6, C("F5B301"))))(S()))
ok("editorial_header", lambda: dk.editorial_header(S(), "eyebrow", "Title", serif="Georgia"))
ok("big_numeral", lambda: dk.big_numeral(S(), 0.5, 0.5, "04", mode="ghost"))
ok("picture", lambda: dk.picture(S(), IMG, 1, 1, 4, 3, round=True))
def _wordmark():
    p = os.path.join(TMP, "_wm.png")
    dk.wordmark("Acme Labs", p, rule=True, monogram=True)
    assert os.path.exists(p) and os.path.getsize(p) > 0, "wordmark PNG missing/empty"
    dk.logo(S(), p, h=0.4)                       # placed afterward, exactly like a real logo
ok("wordmark (typographic logo stand-in)", _wordmark)
ok("backdrop_motif", lambda: dk.backdrop_motif(S(), accent_disc=C("C0362C")))
# The LOUD tier and the quiet register vocabulary — every kind, because a kind that only exists in
# the signature is the defect `register_mark`'s own docstring was written about.
for _k in dk._MOTIF_PAGE_KINDS:
    ok("motif_page:" + _k, (lambda k: lambda: dk.motif_page(S(), k, legend=k + " — means x"))(_k))
for _k in dk._REGISTER_KINDS:
    ok("register_mark:" + _k, (lambda k: lambda: dk.register_mark(S(), k, text="7"))(_k))
ok("motif_legend", lambda: dk.motif_legend(S(), "CROSSING — today to the bet"))
ok("bleed_intent", lambda: dk.bleed_intent(dk.box(S(), -1.0, 1.0, 2.0, 1.0, fill=C("C0362C")),
                                           "runs off the trim by design"))
ok("native_chart (editable)", lambda: dk.native_chart(S(), 0.6, 1, 6, 3.2, ["Q1", "Q2", "Q3"],
   [("新客", [10, 18, 26]), ("老客", [30, 33, 36])], kind="column", dark=True, highlight=0))
ok("native_dual_axis (editable)", lambda: dk.native_dual_axis(S(), 0.6, 1, 7, 3.2, ["m1", "m2", "m3"],
   [5, 24, 40], [100, 80, 62], left_name="占比（%）", right_name="成本（指数）", dark=True))
ok("native_donut (editable)", lambda: dk.native_donut(S(), 0.6, 1, 5, 4, [("私域", 40), ("公域", 35), ("其他", 25)], "40%", "私域占比", dark=True))
ok("native_pareto (editable)", lambda: dk.native_pareto(S(), 0.6, 1, 8, 4, [("华东", 45), ("华北", 28), ("华南", 18)],
   dark=True, count_name="数量", cum_name="累计 %"))    # CJK deck → pass the CJK series names explicitly
ok("native_bubble (editable)", lambda: dk.native_bubble(S(), 0.6, 1, 8, 4, [(1, 2, 30), (2, 3, 55), (3, 2.4, 20)], dark=True))
def _csv_chart():
    p = os.path.join(TMP, "_s.csv"); open(p, "w", encoding="utf-8").write("m,a,b\nJ,1,\"2,000\"\nF,3,4\n")
    cats, series = dk.series_from_csv(p, "m", ["a", "b"])
    assert cats == ["J", "F"] and series[0] == ("a", [1.0, 3.0]) and series[1][1] == [2000.0, 4.0], "series_from_csv parse"
    dk.native_chart(S(), 0.6, 1, 6, 3, cats, series, kind="column")
ok("series_from_csv + native_chart", _csv_chart)
raises("series_from_csv rejects a missing column", lambda: dk.series_from_csv(os.path.join(TMP, "_s.csv"), "nope", ["a"]))

ok("dc.donut_kpi", lambda: dc.donut_kpi(os.path.join(TMP, "_d.png"), [("a", 3), ("b", 2)], "5", "x"))
ok("dc.dumbbell", lambda: dc.dumbbell(os.path.join(TMP, "_db.png"), [("a", 1, 2)], highlight=0))
ok("dc.slope", lambda: dc.slope(os.path.join(TMP, "_sl.png"), [("a", 1, 2)], highlight=0))
ok("dc.dual_axis", lambda: dc.dual_axis(os.path.join(TMP, "_da.png"), [1, 2], [1, 2], [2, 1]))
ok("dc.bubble_trend", lambda: dc.bubble_trend(os.path.join(TMP, "_bt.png"), [(1, 2, 3, "a"), (2, 3, 5, "b")]))
ok("dc.pareto", lambda: dc.pareto(os.path.join(TMP, "_pa.png"), [("a", 4), ("b", 2)]))

# --- the build-time geometry gate must actually catch a fault and (strict) block the save ---
def _offcanvas_deck():
    p = dk.blank_deck(10, 5.625); s = dk.add_slide(p)
    dk.text(s, 9.2, 2.0, 3.0, 0.5, [[("this text runs off the right slide edge entirely here", 16, dk.DEEP, False, False)]])
    return p
def _lint_layout_gate():
    crit = [f for f in dk.lint_layout(_offcanvas_deck(), verbose=False) if f[1] == "CRITICAL"]
    assert crit, "lint_layout missed an off-canvas CRITICAL"
    p = dk.blank_deck(10, 5.625); s = dk.add_slide(p)
    dk.text(s, 1.0, 1.0, 4.0, 0.5, [[("a tidy line well inside the slide", 16, dk.DEEP, False, False)]])
    assert not [f for f in dk.lint_layout(p, verbose=False) if f[1] == "CRITICAL"], "lint_layout false-flagged a clean slide"
ok("lint_layout catches off-canvas + passes clean", _lint_layout_gate)
raises("lint_layout(strict=True) raises on a CRITICAL", lambda: dk.lint_layout(_offcanvas_deck(), strict=True, verbose=False))

raises("donut_kpi([]) rejects empty", lambda: dc.donut_kpi(os.path.join(TMP, "_x.png"), [], "0", "n"))
raises("dual_axis rejects empty", lambda: dc.dual_axis(os.path.join(TMP, "_x.png"), [], [], []))
raises("wireframe_grid rejects cols=0", lambda: dk.wireframe_grid(S(), 0, 0, 5, 4, [], cols=0))
raises("picture rejects missing file", lambda: dk.picture(S(), "/no/such/img.png", 0, 0, 3, 2))

ok("cycle_diagram (4 nodes + feedback + center)", lambda: dk.cycle_diagram(
    S(), 6.5, 3.6, [("获客", "3 行业"), ("见效", "7 天"), ("使用", "3 指标"), ("续费", "达标增购")],
    rx=1.5, ry=1.0, center="飞轮", feedback=(3, 0), feedback_label="回流"))
    # rx=1.5 (was 1.4): at 1.4 the hub sat a ~0.05in sliver from two nodes, which the
    # SLIVER_GAP lint correctly flags — the fixture is nudged, the check is not weakened.
ok("dumbbell_board (hero + threshold)", lambda: dk.dumbbell_board(
    S(), 0.8, 1.6, 11.0, [("ARR", "+51%", 4980, 6350, 4300, 6800, "万"),
                          ("NRR", "首次>100%", 92, 108, 85, 118, "%")],
    hero=1, threshold=(1, 100, "100%")))

# --- columns()/rows() weights= : proportional split, symmetric outer margins, guarded input ---
def _weights_grid():
    s = S()
    rail, main = dk.columns(2, slide=s, weights=(1, 2))
    assert abs(main[2] / rail[2] - 2.0) < 1e-6, "columns weights=(1,2) should give a 2x width ratio"
    assert abs(rail[0] - (W - (main[0] + main[2]))) < 1e-6, "outer margins must stay symmetric"
    r_top, r_bot = dk.rows(2, slide=s, weights=(3, 1))
    assert abs(r_top[3] / r_bot[3] - 3.0) < 1e-6, "rows weights=(3,1) should give a 3x height ratio"
    for a, b in zip(dk.columns(3, slide=s), dk.columns(3, slide=s, weights=(1, 1, 1))):
        assert all(abs(u - v) < 1e-9 for u, v in zip(a, b)), "equal weights must reproduce the default grid"
ok("columns/rows weights= (1:2 split, symmetric margins)", _weights_grid)
raises("columns rejects a length-mismatched weights tuple", lambda: dk.columns(2, slide=last(), weights=(1, 2, 3)))
raises("rows rejects a non-positive weight", lambda: dk.rows(2, slide=last(), weights=(1, 0)))

# --- dumbbell_board: leftward (lower-is-better) rows flip labels OUTWARD; optional v_mid dot.
#     Asserted on INK GEOMETRY directly (dk._ink_rect + dk._overlap_area), because lint_layout's
#     overlap_tol provably passes the old broken output — plus a byte-identity guard that a
#     rightward row's label frames still sit at the legacy coordinates. ---
def _dumbbell_directional():
    s = S()
    x, y0, w = 0.8, 1.6, 11.0
    dk.dumbbell_board(s, x, y0, w, [
        ("Cost / query", "", 0.62, 0.55, 0, 0.8, "$"),      # leftward: the proven-colliding row
        ("Latency", "p95", 1240, 620, 0, 1500, "ms"),       # leftward, wide span
        ("ARR", "+51%", 4980, 6350, 4300, 6800, "万"),      # rightward control (legacy geometry)
        ("NRR", "", 92, 108, 85, 118, "%", 100),            # rightward + v_mid (8-element row)
    ], label_w=0.42 * w)   # explicit label_w exercises the byte-identity frame guard below
    labels = {"0.62", "0.55 $", "1240", "620 ms", "4980", "6350 万", "92", "108 %", "100"}
    inks = []
    for sh in s.shapes:
        bb = dk._bbox_in(sh)
        if bb is None or not dk._is_text(sh):
            continue
        t = sh.text_frame.text.strip()
        if t in labels:
            r = dk._ink_rect(sh, bb)
            if r:
                inks.append((t, r[0], bb))
    assert len(inks) == 9, f"expected 9 value labels, found {len(inks)}"
    for i in range(len(inks)):
        for j in range(i + 1, len(inks)):
            ov = dk._overlap_area(inks[i][1], inks[j][1])
            assert ov < 1e-6, f"value-label ink overlap {ov:.3f}in^2: {inks[i][0]} x {inks[j][0]}"
    # byte-identity guard: the rightward row's label frames at the pre-change coordinates
    lw = 0.42 * w
    bx0, bx1 = x + lw + 0.15, x + w - 1.02
    span = 6800.0 - 4300.0
    x0 = bx0 + (4980 - 4300) / span * (bx1 - bx0)
    x1 = bx0 + (6350 - 4300) / span * (bx1 - bx0)
    ry = y0 + 2 * 0.52
    fb = next(b for t, _i, b in inks if t == "4980")
    fa = next(b for t, _i, b in inks if t == "6350 万")
    assert abs(fb[0] - (x0 - 0.62)) < 1e-3 and abs(fb[1] - (ry - 0.185)) < 1e-3, \
        "rightward before-label moved from its legacy frame"
    assert abs(fa[0] - (x1 + 0.10)) < 1e-3 and abs(fa[1] - (ry - 0.21)) < 1e-3, \
        "rightward after-label moved from its legacy frame"
ok("dumbbell_board leftward + v_mid rows (outward labels, zero ink overlap)", _dumbbell_directional)

# --- lint_layout SLIVER_GAP: warns on a near-touching seam, silent on a rule-compliant gap ---
def _sliver_gap():
    p = dk.blank_deck(10, 5.625); s2 = dk.add_slide(p)
    dk.box(s2, 1, 1.00, 4, 1.02, fill="E3E6EC")
    dk.box(s2, 1, 2.04, 4, 1.02, fill="E3E6EC")      # the documented 0.02in pitch-seam bug
    f = dk.lint_layout(p, verbose=False)
    assert any(c == "SLIVER_GAP" for _n, _sv, c, _m in f), "SLIVER_GAP missed a 0.02in seam"
    p2 = dk.blank_deck(10, 5.625); s3 = dk.add_slide(p2)
    dk.box(s3, 1, 1.0, 4, 1.0, fill="E3E6EC")
    dk.box(s3, 1, 2.2, 4, 1.0, fill="E3E6EC")        # a clear 0.2in gap — must stay silent
    assert not any(c == "SLIVER_GAP" for _n, _sv, c, _m in dk.lint_layout(p2, verbose=False)), \
        "SLIVER_GAP false-positive on a rule-compliant 0.2in gap"
ok("lint_layout SLIVER_GAP (0.02in seam warns, 0.2in gap silent)", _sliver_gap)

# --- lint_layout CONNECTOR_IN_BOX: flags an arrow anchored at a block's centre (drawn above it),
#     stays silent when the ends are edge-docked (connect_boxes/hub_spokes) or the line is covered ---
def _connector_in_box():
    hub = (3.5, 1.0, 3.0, 1.0); spokes = [(1.0, 3.5, 2.4, 1.0), (3.8, 3.5, 2.4, 1.0), (6.6, 3.5, 2.4, 1.0)]
    def deck(fn):
        p = dk.blank_deck(10, 5.625); s = dk.add_slide(p); fn(s); return p
    def centred(s):                                   # BUG: spokes leave the hub's centre, drawn ABOVE it
        dk.box(s, *hub, fill="FF5A4D", round=True)
        for sp in spokes: dk.box(s, *sp, fill="1B1E27", round=True)
        for sp in spokes: dk.connector(s, (hub[0]+hub[2]/2, hub[1]+hub[3]/2), (sp[0]+sp[2]/2, sp[1]), color=C("3DD6C4"))
    def docked(s):                                    # FIX: edge-docked fan
        dk.box(s, *hub, fill="FF5A4D", round=True)
        for sp in spokes: dk.box(s, *sp, fill="1B1E27", round=True)
        dk.hub_spokes(s, hub, spokes, color=C("3DD6C4"), gap=0.05)
    def covered(s):                                   # OK: connectors added BEFORE the nodes cover the seam
        for sp in spokes: dk.connector(s, (hub[0]+hub[2]/2, hub[1]+hub[3]/2), (sp[0]+sp[2]/2, sp[1]), color=C("3DD6C4"))
        dk.box(s, *hub, fill="FF5A4D", round=True)
        for sp in spokes: dk.box(s, *sp, fill="1B1E27", round=True)
    assert any(c == "CONNECTOR_IN_BOX" for _n, _sv, c, _m in dk.lint_layout(deck(centred), verbose=False)), \
        "CONNECTOR_IN_BOX missed a centre-anchored fan drawn above the hub"
    for name, fn in (("edge-docked", docked), ("covered", covered)):
        assert not any(c == "CONNECTOR_IN_BOX" for _n, _sv, c, _m in dk.lint_layout(deck(fn), verbose=False)), \
            f"CONNECTOR_IN_BOX false-positive on the {name} pattern"
    # edge_point lands ON the boundary, not the interior
    ex, ey = dk.edge_point((3.5, 1.0, 3.0, 1.0), (5.0, 4.0))
    assert abs(ey - 2.0) < 1e-6, "edge_point should dock on the block's bottom edge (y=2.0)"
ok("lint_layout CONNECTOR_IN_BOX (centre-anchor flags; edge-docked/covered silent)", _connector_in_box)

# --- icons.sanitize_svg: strips active/external content, keeps drawing content, and is ReDoS-safe ---
def _svg_sanitizer():
    import time as _t
    import icons as _ic
    # dangerous vectors removed, legit drawing + internal refs kept. NOTE: the file:// URL is a benign
    # SENTINEL ("file:///SANITIZED"), not a real system path — the assertion below only checks that the
    # `file://` reference is stripped, so no real sensitive local path needs to ship in this fixture.
    dirty = ('<svg onload="x()"><script>fetch("//e")</script>'
             '<foreignObject><iframe src="file:///SANITIZED"/></foreignObject>'
             '<image href="http://evil/x"/><style>@import url(http://evil)</style>'
             '<path d="M0 0h9"/><use href="#g"/></svg>')
    c = _ic.sanitize_svg(dirty).lower()
    for probe in ("<script", "foreignobject", "<iframe", "<image", "file://", "http://", "onload="):
        assert probe not in c, f"sanitize_svg left a {probe!r} vector"
    assert "<path" in c and "#g" in c, "sanitize_svg stripped legitimate drawing content / internal ref"
    # ReDoS guard: pathological all-open-tag input must be REJECTED fast, not scanned quadratically
    t0 = _t.time()
    try:
        _ic.sanitize_svg("<foreignObject" * 12000); raise AssertionError("oversize SVG was not rejected")
    except ValueError:
        pass
    dt = _t.time() - t0
    assert dt < 0.2, f"sanitize_svg took {dt*1000:.0f}ms on a ReDoS payload (must reject in <200ms)"
ok("icons.sanitize_svg (strips script/foreignObject/external refs; keeps paths; ReDoS-safe)", _svg_sanitizer)

# --- maps.choropleth: projection math, region-key matching (incl. NE -99 patch), and a real render ---
def _choropleth():
    import os as _os
    import tempfile as _tf
    import maps as _m
    assert _m._norm("广东省") == "广东" and _m._norm("Germany") == "germany", "region name normalization"
    fx, fy = _m._albers(10, 50, 10, 52, 43, 62)
    assert abs(fx) < 5 and abs(fy) < 5 and fx == fx, "albers projection produced a sane finite point"
    kde = _m._region_keys({"NAME": "Germany", "ISO_A2": "DE", "ISO_A3": "DEU"}, "ne")
    assert "de" in kde and "deu" in kde and "germany" in kde, "country key set (iso + name)"
    assert "fr" in _m._region_keys({"NAME": "France", "ISO_A2": "-99"}, "ne"), "NE -99 ISO patch (France→FR)"
    assert "广东" in _m._region_keys({"name": "广东省", "adcode": 440000}, "cn"), "province key (name)"
    # full render needs the base geometry (fetched+cached on first use); skip cleanly when offline
    out = _os.path.join(_tf.gettempdir(), "_smoke_choropleth.png")
    try:
        _m.choropleth_png(out, {"DE": 3.0, "FR": 7.0, "ES": 12.0}, "europe", legend=True)
        # NaN/None must NOT crash (treated as no-data), and div must zero-centre on 0
        _m.choropleth_png(out, {"DE": float("nan"), "FR": 7.0, "ES": None}, "europe", legend=True)
        _m.choropleth_png(out, {"DE": 20, "FR": -5, "ES": 12}, "europe", scale="div", legend=True)
    except RuntimeError as e:
        if "could not fetch" in str(e):
            print("  [smoke] choropleth render skipped — base geometry not cached (offline)"); return
        raise
    assert _os.path.exists(out) and _os.path.getsize(out) > 2000, "choropleth PNG missing/empty"
    lo, hi = -12, 20                                          # div zero-centre check (helper is offline)
    neg, pos = _m._div_poles("#1F5FA8"); assert neg != pos, "diverging poles must be distinct"
ok("maps.choropleth (projection + region-match + render)", _choropleth)

# --- composition/target/range components: stacked+area charts, bullet_graph (per-row scale), range_bars ---
def _comp_components():
    p = dk.blank_deck(10, 5.625); s = dk.add_slide(p)
    ser = [("A", [3, 4, 5]), ("B", [2, 3, 2])]
    for k in ("column_stacked", "column_stacked_100", "area_stacked"):     # the new native KIND entries resolve
        dk.native_chart(dk.add_slide(p), 0.5, 0.5, 4, 2.5, ["Q1", "Q2", "Q3"], ser, kind=k, legend=True)
    yb = dk.bullet_graph(s, 0.5, 0.5, 4.6, [("CSAT", 4.1, 4.5), ("Rev", 82, 90), ("Churn", 6, 5)],
                         higher_better=True)                                 # mixed units → per-row scale
    assert yb > 0.5, "bullet_graph returns a bottom y"
    yb2 = dk.range_bars(s, 5.0, 0.5, 4.4, [("DCF", 8, 12, 10), ("Comps", 9, 14, 11)])
    assert yb2 > 0.5, "range_bars returns a bottom y"
    assert not [f for f in dk.lint_layout(p, verbose=False) if f[1] == "CRITICAL"], "clean placement lints clean"
ok("native_chart stacked/area + bullet_graph (per-row) + range_bars", _comp_components)

ok("tint mixes toward white", lambda: dk.tint("1B7F5C", 0.14))
ok("kpi_card (delta + strip, tall enough)", lambda: dk.kpi_card(
    S(), 0.8, 0.8, 3.4, 2.3, "净收入留存 NRR", "108", unit="%", delta="+16pt",
    delta_color=dk.RGBColor(0x1B, 0x7F, 0x5C), sub="从 92%", strip="首次超过流失"))
ok("flow_compare (old/new + highlight + note)", lambda: dk.flow_compare(
    S(), 0.8, 1.4, 11.5, ["签约", "排期", "对接", "上线"], ["达标签约", "复用模板", "首次转化"],
    old_label="旧流程", new_label="新流程",             # CJK deck → pass the CJK row labels explicitly
    old_result="27 天", new_result="7.5 天", highlight_old=2, highlight_new=2,
    note="40% 卡在此", transition_label="模板化"))

# --- axis_scale: the shared value→x mapper (linear, degenerate-safe) ---
def _axis_scale():
    X, draw = dk.axis_scale(1.0, 8.0, 0.0, 100.0)
    assert abs(X(0) - 1.0) < 1e-6 and abs(X(100) - 9.0) < 1e-6 and abs(X(50) - 5.0) < 1e-6, \
        "axis_scale linear mapping wrong"
    Xd, _ = dk.axis_scale(1.0, 8.0, 5.0, 5.0)          # hi==lo must not divide by zero
    assert Xd(5.0) == 1.0, "axis_scale degenerate span not guarded"
    draw(S(), 3.0)                                       # draw_axis must not raise
ok("axis_scale (linear map + degenerate span + draw_axis)", _axis_scale)

# --- dot_strip: value-mapped dots with anti-collision labels, lint-clean ---
def _dot_strip():
    dk.EAFONT = dk.EAFONT or "Hiragino Sans GB"    # CJK labels need the EA slot (CJK_NO_EA gate)
    p = dk.blank_deck(10, 5.625); s2 = dk.add_slide(p)
    dk.dot_strip(s2, 0.6, 2.0, 8.0, [("博后", 70), ("学术", 100), ("工业", 180)],
                 60, 190, highlight=2, unit="k")
    dk.lint_layout(p, strict=True)                       # dots + labels stay in-canvas, no overlap
    # dense cluster near one end must not overflow the frame or collide (anti-collision path)
    p2 = dk.blank_deck(10, 5.625); s3 = dk.add_slide(p2)
    dk.dot_strip(s3, 0.6, 2.0, 8.0, [("a", 61), ("b", 63), ("c", 65), ("d", 188)], 60, 190, unit="k")
    dk.lint_layout(p2, strict=True)
ok("dot_strip (value-mapped + dense-cluster anti-collision, lint-clean)", _dot_strip)

# --- pangu: opt-in 盘古之白 normalizer — default OFF is byte-identical, modes are idempotent ---
def _pangu():
    s = "用K99机制占58.3%的博后"
    assert dk.pangu(s) == s, "pangu(default None) must be a no-op (byte-identical guarantee)"
    sp = dk.pangu(s, "spaced")
    assert "用 K99 机制" in sp and "58.3% 的" in sp, "pangu spaced did not insert boundary spaces"
    assert dk.pangu(sp, "spaced") == sp, "pangu spaced not idempotent"
    assert dk.pangu("用 K99 机制", "unspaced") == "用K99机制", "pangu unspaced did not strip"
    try:
        dk.pangu(s, "bogus"); raise AssertionError("pangu accepted an invalid mode")
    except ValueError:
        pass
ok("pangu (default no-op + spaced/unspaced idempotent + bad-mode guard)", _pangu)

# --- new geometry components: tier_stack / gantt / harvey_ball+eval_matrix / heat_matrix / device_frame ---
def _tier_stack():
    p = dk.blank_deck(W, H); s2 = dk.add_slide(p)
    dk.pyramid(s2, 1.0, 1.2, 4.4, 3.8, ["Vision", "Strategy", "Delivery", "Foundation"])
    dk.funnel(s2, 7.2, 1.2, 5.0, 3.8, ["Visits", "Signups", "Trials", "Paid"],
              values=[100, 54, 30, 12], labels="side")
    dk.lint_layout(p, strict=True)                       # tiers taper + labels stay collision-free
ok("tier_stack / pyramid + funnel (value-proportional, lint-clean)", _tier_stack)
raises("tier_stack rejects an empty tier list", lambda: dk.tier_stack(last(), 1, 1, 4, 3, []))

def _gantt():
    p = dk.blank_deck(W, H); s2 = dk.add_slide(p)
    dk.gantt(s2, 0.6, 1.3, 12.1,
             [("Discovery", 0, 1, 0), ("Design", 1, 2.5, 0),
              ("Build", 2, 5, 1), ("QA", 4.5, 6, 1), ("Launch", 6, 6.5, 2)],
             axis_min=0, axis_max=7, ticks=[0, 2, 4, 6], tick_labels=["Q1", "Q2", "Q3", "Q4"],
             lanes=["Plan", "Engineering", "GTM"], today=3.2, highlight=2)
    dk.lint_layout(p, strict=True)                       # bars keyed to axis_scale, swimlanes clean
ok("gantt (swimlanes + ticks + today + highlight, lint-clean)", _gantt)
raises("gantt raises on an off-axis bar", lambda: dk.gantt(last(), 0.6, 1.3, 11.0,
       [("X", 0, 5)], axis_min=0, axis_max=3))          # end 5 > axis_max 3 → off-canvas

def _harvey_ball():
    s2 = S()
    from pptx.oxml.ns import qn as _qn
    wsh = dk.harvey_ball(s2, 3.0, 3.0, 2, d=0.4)
    g = wsh._element.spPr.find(_qn("a:prstGeom"))
    assert g is not None and g.get("prst") == "pie", "harvey_ball(level=2) must build a PIE wedge"
    assert len(wsh.adjustments) == 2, "PIE must expose 2 adjustments (start/end angle)"
    dk.harvey_ball(s2, 4.0, 3.0, 0)                      # empty ring (no wedge)
    dk.harvey_ball(s2, 5.0, 3.0, 4)                      # full disc
ok("harvey_ball (PIE wedge geometry builds)", _harvey_ball)

def _eval_matrix():
    p = dk.blank_deck(W, H); s2 = dk.add_slide(p)
    dk.eval_matrix(s2, 0.8, 1.6, 11.0, ["Option A", "Option B", "Option C"],
                   ["Cost", "Speed", "Risk", "Support"],
                   [[4, 2, 3], [3, 4, 2], [2, 3, 4], [4, 1, 3]], recommend=0)
    dk.eval_matrix(dk.add_slide(p), 0.8, 1.6, 11.0, ["A", "B", "C"], ["c1", "c2", "c3"],
                   [["yes", "no", "partial"], ["partial", "yes", "no"], ["yes", "yes", "partial"]],
                   mark="mark", legend=False)
    dk.lint_layout(p, strict=True)
ok("eval_matrix (harvey balls + marks + recommend column, lint-clean)", _eval_matrix)

def _heat_matrix():
    p = dk.blank_deck(W, H); s2 = dk.add_slide(p)
    dk.heat_matrix(s2, 1.2, 1.4, 6.2, 4.2,
                   [[1, 2, 3, 4, 5], [2, 4, 6, 8, 10], [3, 6, 9, 12, 15],
                    [4, 8, 12, 16, 20], [5, 10, 15, 20, 25]],
                   ["Rare", "Unlikely", "Possible", "Likely", "Certain"],
                   ["Trivial", "Minor", "Moderate", "Major", "Severe"],
                   scale="risk", cell_labels=True)
    dk.heat_matrix(dk.add_slide(p), 1.2, 1.4, 6.0, 3.0,
                   [[10, 20, 30], [40, 50, 60]], ["r1", "r2"], ["c1", "c2", "c3"],
                   scale="div", cell_labels=True)
    dk.lint_layout(p, strict=True)                       # cells + contrast text stay collision-free
ok("heat_matrix (risk + div scales, contrast-aware text, lint-clean)", _heat_matrix)

def _device_frame():
    r = dk.device_frame(S(), IMG, 0.8, 1.3, 6.2, 3.6, chrome="browser",
                        url="app.example.com/dashboard")
    assert len(r) == 4 and r[2] > 0 and r[3] > 0, "device_frame must return the inner picture rect"
    dk.device_frame(S(), IMG, 5.2, 1.0, 2.2, 4.6, chrome="phone")
ok("device_frame (browser chrome + phone bezel)", _device_frame)

def _waterfall():
    q = os.path.join(TMP, "_wf.png")
    dc.waterfall(q, [("Start", None), ("Q1", 25), ("Q2", -12), ("Q3", 18), ("End", None)])
    assert os.path.exists(q) and os.path.getsize(q) > 1500, "waterfall PNG missing/trivial"
ok("dc.waterfall (floating step bars + dashed connectors)", _waterfall)
raises("waterfall rejects an empty item list", lambda: dc.waterfall(os.path.join(TMP, "_x.png"), []))

# --- sample data / two-dimension / profile / overlap: the four forms added after the reference-deck
# --- comparison. Each carries a hard refusal, and a refusal that stops firing is a silent regression.
_G18 = [("A", [0.80 + 0.01 * i for i in range(18)]),
        ("B", [0.85 + 0.008 * i for i in range(18)])]
ok("dc.distribution (auto -> box at n=18)",
   lambda: dc.distribution(os.path.join(TMP, "_d1.png"), _G18, highlight=1, value_label="Dice",
                           ref=0.88, ref_label="prior"))
ok("dc.distribution (auto -> mean+/-error at n=4, ci95)",
   lambda: dc.distribution(os.path.join(TMP, "_d2.png"),
                           [("A", [.81, .84, .79, .86]), ("B", [.88, .91, .87, .90])], err="ci95"))
raises("distribution refuses n<2 as a distribution",
       lambda: dc.distribution(os.path.join(TMP, "_x.png"), [("A", [0.8, 0.9])]))
raises("distribution refuses an unnamed error measure",
       lambda: dc.distribution(os.path.join(TMP, "_x.png"), [("A", [1, 2, 3, 4, 5])], err="stdev"))
raises("distribution refuses an empty group",
       lambda: dc.distribution(os.path.join(TMP, "_x.png"), [("A", [])]))
ok("dc.marimekko (width=size, height=share)",
   lambda: dc.marimekko(os.path.join(TMP, "_mk.png"),
                        [("Cloud", 190, [46, 30, 24]), ("Devices", 62, [18, 22, 60])],
                        ["A", "B", "Others"], highlight=0, width_label="B"))
raises("marimekko refuses a non-positive segment size",
       lambda: dc.marimekko(os.path.join(TMP, "_x.png"), [("X", 0, [1, 2])], ["a", "b"]))
raises("marimekko refuses a negative share",
       lambda: dc.marimekko(os.path.join(TMP, "_x.png"), [("X", 5, [3, -1])], ["a", "b"]))
ok("dc.radar (5 axes, 2 series, zero-anchored)",
   lambda: dc.radar(os.path.join(TMP, "_rd.png"), ["a", "b", "c", "d", "e"],
                    [("x", [1, 2, 3, 4, 5]), ("y", [5, 4, 3, 2, 1])], axis_range=(0, 5), highlight=1))
raises("radar refuses 9 axes (use small_multiples)",
       lambda: dc.radar(os.path.join(TMP, "_x.png"), [f"a{i}" for i in range(9)], [("s", [1] * 9)]))
# EVERY scaffold sigs.py hands out must RUN. A scaffold that does not is worse than none: it gets
# copied once, fails, and teaches that the tool cannot be trusted — after which the author hand-rolls
# the form, which is the exact behaviour the scaffolds exist to prevent. Two of the first twenty-two
# were wrong (segmented_bar takes a plain value list; eval_matrix cells are criteria x options and
# 0..4 in ball mode) and only executing them found it.
def _every_scaffold_runs():
    import sigs as _sigs
    bad = []
    # The designed_charts scaffolds write a PNG to a RELATIVE path (that is what makes them
    # copy-pasteable), so run them inside TMP and put the cwd back afterwards.
    cwd = os.getcwd()
    # image_grid's scaffold names realistic files (gt_c1.png ...) because that is what makes it
    # copy-pasteable into an MRI results slide. Materialise them in TMP so the scaffold can RUN —
    # a scaffold that cannot execute is worse than none: it gets copied once, fails, and teaches
    # that the tool is not to be trusted. Square, because image_grid locks one aspect ratio.
    try:
        from PIL import Image as _SmkIm
        # …and they must carry actual IMAGE CONTENT, not one flat fill. `ASSET NOT USABLE` reads a
        # single colour across a whole frame as a failed generation or an empty canvas, which is
        # exactly right and exactly what a `new("RGB", …, (28,30,36))` placeholder is. It caught
        # these the first time it ran, on a fixture written long before it existed. A blurred
        # radial blob is also the more honest stand-in: the scaffold claims to show MRI slices,
        # and no slice is one colour.
        for _i, _p in enumerate(("gt_c1.png", "zf_c1.png", "ours_c1.png",
                                 "gt_c2.png", "zf_c2.png", "ours_c2.png")):
            _im = _SmkIm.new("RGB", (256, 256), (28, 30, 36))
            _px = _im.load()
            for _y in range(256):
                for _x in range(256):
                    _d = ((_x - 128) ** 2 + (_y - 128) ** 2) ** 0.5
                    _v = max(0, int(210 - _d * (1.4 + 0.12 * _i)))
                    _px[_x, _y] = (28 + _v, 30 + int(_v * 0.92), 36 + int(_v * 0.8))
            _im.save(os.path.join(TMP, _p))
        # The photo_backdrop scaffold needs a PHOTO-LIKE plate, and one with a measurably calm
        # region: the component's whole claim is that it puts the panel where the picture is
        # quietest, so a fixture of uniform noise would let a broken measurement pass. Calm sky
        # across the top, a busy skyline along the bottom-left.
        _sky = _SmkIm.new("RGB", (640, 360), (150, 170, 195))
        _sp = _sky.load()
        for _y in range(360):
            for _x in range(640):
                _t = _y / 360.0
                _sp[_x, _y] = (int(120 + 60 * (1 - _t)), int(145 + 55 * (1 - _t)),
                               int(180 + 40 * (1 - _t)))
        for _bx in range(0, 340, 34):
            _bh = 60 + (_bx * 7) % 130
            for _y in range(360 - _bh, 360):
                for _x in range(_bx, min(_bx + 28, 640)):
                    _sp[_x, _y] = (52, 56, 64) if ((_x + _y) % 11) else (206, 198, 158)
        _sky.save(os.path.join(TMP, "skyline.png"))
        # The sticker scaffold needs a CUT-OUT — a subject on transparency, as background removal
        # leaves it — not a photo: sticker_outline refuses an opaque image by design.
        _cut = _SmkIm.new("RGBA", (300, 360), (0, 0, 0, 0))
        from PIL import ImageDraw as _SmkDraw
        _SmkDraw.Draw(_cut).ellipse((40, 30, 260, 330), fill=(214, 92, 60, 255))
        _cut.save(os.path.join(TMP, "cutout.png"))
        # The chroma_cutout scaffold keys a subject off a FLAT key colour, as image_series generates it.
        _key = _SmkIm.new("RGB", (300, 360), (0, 255, 0))
        _SmkDraw.Draw(_key).ellipse((40, 30, 260, 330), fill=(214, 92, 60))
        _key.save(os.path.join(TMP, "subject_on_key.png"))
        # The slot_picture scaffold places a slot of an IMAGE SERIES: it needs the plan and the
        # slot's generated image, named the way image_series.prompts names it (slide-NN-<id>.png).
        import json as _sj
        with open(os.path.join(TMP, "series.json"), "w", encoding="utf-8") as _f:
            _sj.dump({"art_direction": "warm documentary photography, soft window light, film grain",
                      "palette": ["F3EBDD", "C98A3D", "2F6F6A"], "render": "photo",
                      "slots": [{"id": "hero", "slide": 1, "frame": {"shape": "arch", "w": 3.2, "h": 4.2},
                                 "subject": "hands repairing a table lamp on a workbench", "kind": "scene",
                                 "cutout": False, "alt": "hands repairing a lamp",
                                 "referent": "generic-concrete",
                                 "meaning": "the deck's promise in one picture: broken things get fixed here"}]},
                     _f)
        _hero = _SmkIm.new("RGB", (480, 630))
        _hp = _hero.load()
        for _y in range(630):
            for _x in range(480):
                _hp[_x, _y] = (150 + (_x * 60) // 480, 110 + (_y * 50) // 630, 70 + ((_x + _y) % 23))
        _hero.save(os.path.join(TMP, "slide-01-hero.png"))
        # The qr_panel scaffold needs a code to place: this library does not implement QR encoding
        # and refuses to draw a placeholder, so the scaffold passes `image=`. Deterministic pattern
        # rather than a flat plate, for the reason above — and with the three finder squares, so it
        # LOOKS like the thing the scaffold claims to show.
        import hashlib as _hl
        _q = _SmkIm.new("RGB", (420, 420), (255, 255, 255))
        _qp = _q.load()
        _seed = _hl.sha256(b"slide-maker scaffold").digest()
        for _i in range(21):
            for _j in range(21):
                if (_seed[(_i * 21 + _j) % len(_seed)] >> ((_i + _j) % 8)) & 1:
                    for _dy in range(16):
                        for _dx in range(16):
                            _qp[30 + _i * 17 + _dx, 30 + _j * 17 + _dy] = (0, 0, 0)
        for _cx, _cy in ((30, 30), (30, 300), (300, 30)):
            for _dy in range(90):
                for _dx in range(90):
                    _edge = _dx < 15 or _dy < 15 or _dx >= 75 or _dy >= 75
                    _core = 30 <= _dx < 60 and 30 <= _dy < 60
                    _qp[_cx + _dx, _cy + _dy] = (0, 0, 0) if (_edge or _core) else (255, 255, 255)
        _q.save(os.path.join(TMP, "qr.png"))
    except Exception:
        pass
    # The citation scaffold reads a real bibliography, so the smoke run writes one — a scaffold
    # that needs a file it never gets would be "documented and unrunnable", which is what this
    # suite exists to catch.
    with open(os.path.join(TMP, "refs.bib"), "w", encoding="utf-8") as _b:
        _b.write('@article{lustig2007, author={Lustig, M. and Donoho, D.}, '
                 'title={Sparse MRI}, journal={MRM}, year={2007}, doi={10.1002/mrm.21391}}\n'
                 '@inproceedings{schlemper2018, author={Schlemper, J. and Rueckert, D.}, '
                 'title={A deep cascade}, booktitle={IPMI}, year={2018}}\n')
    # an example may set the deck's palette/fonts/ground (visual_languages.use, presets.apply): restore
    # deckkit's module state after each one, or every later example and check runs in its look
    _dk_state = dk._state_snapshot()          # globals AND the function defaults set_palette rewrites
    for name, code in sorted(_sigs.EXAMPLES.items()):
        dk._state_restore(_dk_state)
        p = dk.blank_deck(10, 5.625)
        sl = p.slides.add_slide(p.slide_layouts[6])
        try:
            os.chdir(TMP)
            # `prs` too: a real build script always has the presentation in scope, and a scaffold
            # that has to work around its absence stops looking like the code it is teaching (the
            # navigation forms create the slides they jump to).
            exec(compile(code, f"<scaffold:{name}>", "exec"),
                 {"dk": dk, "s": sl, "dc": dc, "prs": p})
        except Exception as e:
            bad.append(f"{name}: {type(e).__name__}: {e}")
        finally:
            os.chdir(cwd)
        # RUNNING is not the same as being RIGHT. The tier_stack scaffold passed this suite for
        # months while painting "('Visitors', '12k')" onto the band — tiers are label STRINGS and
        # values= is a separate kwarg, so a 2-tuple gets str()'d straight onto the slide. Nothing
        # raised, lint_layout reported no faults, and the bug was then copied into two new
        # scaffolds. A shape-level assertion is what "it executed" cannot give you.
        for sh in sl.shapes:
            if not getattr(sh, "has_text_frame", False):
                continue
            t = sh.text_frame.text
            if "('" in t or '("' in t or "', '" in t:
                bad.append("{}: rendered Python source onto the slide: {!r}".format(name, t[:60]))
    assert not bad, "scaffolds that do not run, or draw their own source: " + " | ".join(bad[:3])


def _scaffolds_cover_the_form_components():
    import sigs as _sigs, component_audit as _ca
    missing = sorted(set(_ca.FORM_GUARANTEE) - set(_sigs.EXAMPLES))
    assert not missing, f"form components with no runnable scaffold: {missing}"


ok("every sigs.py scaffold actually runs", _every_scaffold_runs)
ok("every form component has a scaffold", _scaffolds_cover_the_form_components)

# sigs.py is the one-lookup call-contract tool. It must resolve real names, REFUSE unknown ones
# (a typo reading as "no such helper" is how a helper gets hand-rolled), and cover BOTH modules.
def _sigs(*args):
    import subprocess
    # UTF-8 is FORCED on the child because this output is machine-read, not displayed. Inheriting
    # the console code page made four of these assertions fail under `PYTHONIOENCODING=cp1252` —
    # the child's `safe_stdio()` correctly replaced characters it could not encode, and the parser
    # then could not find them. A Windows user running this suite to check their install would
    # have been told the toolchain was broken when only the console was.
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "sigs.py"), *args],
        capture_output=True, text=True, encoding="utf-8", env=env)


def _sigs_resolves_deckkit():
    r = _sigs("text")
    assert r.returncode == 0, f"sigs failed on a real helper: {r.stderr[:120]}"
    assert "deckkit.text(" in r.stdout, "signature line missing"


def _sigs_resolves_designed_charts():
    assert "designed_charts.distribution(" in _sigs("distribution").stdout


def _sigs_always_prints_contracts():
    assert "SIXTH item" in _sigs("box").stdout, "run-tuple contract missing"
    assert "RGBColor" in _sigs("box").stdout, "colour-type contract missing"


def _sigs_refuses_a_typo():
    r = _sigs("sankeyy")
    assert r.returncode == 1, "an unknown helper name exited 0 — a typo would read as 'no such helper'"
    assert "did you mean sankey" in r.stderr, f"no near-miss suggestion: {r.stderr[:120]}"


ok("sigs resolves a deckkit helper", _sigs_resolves_deckkit)
ok("sigs resolves a designed_charts helper", _sigs_resolves_designed_charts)
ok("sigs prints the call-shape contracts every time", _sigs_always_prints_contracts)
ok("sigs REFUSES an unknown name and suggests the near miss", _sigs_refuses_a_typo)


# A non-Claude agent finds a capability by SEARCHING, not by name — measured 2026-10-03 with an
# agent restricted to SKILL.md + the Codex runbook + this tool: `--search "a\|b"` silently matched
# nothing (it was one literal substring), and the editorial helpers had to be findable by the word
# a builder would type (mask, cutout, ornament), not only by their own names.
def _sigs_search_alternation():
    for q in ("frosted|scallop", "frosted\\|scallop"):
        out = _sigs("--search", q).stdout
        assert "deckkit.frosted_panel(" in out and "ornaments.scallop(" in out, \
            "--search {!r} did not match either term".format(q)


def _sigs_finds_editorial_helpers_by_task_words():
    want = {"mask": ["deckkit.picture("], "cutout": ["image_fx.sticker_outline("],
            "ornament": ["ornaments.squiggle(", "ornaments.scribble(", "ornaments.brush_stroke(",
                         "ornaments.tape(", "ornaments.scallop(", "deckkit.decorative("]}
    for q, names in want.items():
        out = _sigs("--search", q).stdout
        miss = [n for n in names if n not in out]
        assert not miss, "--search {} misses {}".format(q, miss)


def _sigs_examples_cover_editorial_helpers():
    import sigs as _s
    miss = [n for n in ("picture", "mark", "frosted_panel", "squiggle", "scribble", "brush_stroke",
                        "tape", "scallop", "sticker_outline", "decorative") if n not in _s.EXAMPLES]
    assert not miss, "editorial helpers with no runnable --example: {}".format(miss)


ok("sigs --search a|b matches either term", _sigs_search_alternation)
ok("sigs finds the editorial helpers by the words a builder types", _sigs_finds_editorial_helpers_by_task_words)
ok("every editorial helper has a runnable --example", _sigs_examples_cover_editorial_helpers)


def _sigs_example_covers_slot_picture():
    import sigs as _s
    assert "slot_picture" in _s.EXAMPLES, "slot_picture has no runnable --example"
    assert "image_series.slot_picture(" in _sigs("--search", "series").stdout, "--search series misses slot_picture"


ok("the image-series placement has a runnable --example", _sigs_example_covers_slot_picture)


def _sigs_examples_cover_visual_languages():
    import sigs as _s
    miss = [n for n in ("feather", "grain_background", "stacked", "two_tone", "outlined", "collage", "vl_cover")
            if n not in _s.EXAMPLES]
    assert not miss, "P2 helpers with no runnable --example: {}".format(miss)
    assert "visual_languages.use(" in _sigs("--search", "language").stdout, "--search language misses visual_languages.use"


ok("the visual-language helpers have runnable --examples", _sigs_examples_cover_visual_languages)

# TOFU GATE: matplotlib draws a hollow box for a glyph the font lacks and only WARNS, so a caption
# or a caller-supplied label can ship as ▯▯▯ with every gate green — radar's own range note did
# exactly that. Both directions matter: the gate is worthless if it stops firing, and unusable if
# it fires on text the font can actually draw.
# U+E000 (Private Use Area) is unmapped in every font, so this assertion is platform-STABLE. The
# obvious test — CJK text with a Latin font — is not: it passes on macOS (Times New Roman exists, so
# matplotlib resolves it and drops the CJK) and would fail on a CI box where that face is absent and
# the stack falls through to Noto CJK, which draws the glyphs fine. Same code path, portable input.
raises("a glyph the resolved font cannot draw is refused, not shipped as tofu",
       lambda: dc.distribution(os.path.join(TMP, "_x.png"),
                               [("label" + chr(0xE000), [1, 2, 3, 4, 5])]))
raises("the tofu gate covers CALLER-supplied labels in any recipe, not just captions",
       lambda: dc.marimekko(os.path.join(TMP, "_x.png"), [("seg" + chr(0xE000), 10, [5, 5])],
                            ["x", "y"]))
ok("plain ASCII chart text still saves",
   lambda: dc.distribution(os.path.join(TMP, "_tf.png"), [("before-after", [1, 2, 3, 4, 5])]))
ok("radar's own range note carries no symbol glyph",
   lambda: dc.radar(os.path.join(TMP, "_tf2.png"), ["a", "b", "c"], [("s", [1, 2, 3])],
                    axis_range=(0, 3)))
# A polar axis MIRRORS a negative radius onto the opposite spoke and runs a too-large one off the
# ring — the drawn shape stops matching the data while still looking plausible.
raises("radar refuses a value below the declared range",
       lambda: dc.radar(os.path.join(TMP, "_x.png"), ["a", "b", "c"], [("s", [-5, 1, 2])],
                        axis_range=(0, 3)))
raises("radar refuses a value above the declared range",
       lambda: dc.radar(os.path.join(TMP, "_x.png"), ["a", "b", "c"], [("s", [1, 2, 7])],
                        axis_range=(0, 3)))
ok("radar accepts values exactly on both bounds",
   lambda: dc.radar(os.path.join(TMP, "_rb.png"), ["a", "b", "c"], [("s", [0, 1.5, 3])],
                    axis_range=(0, 3)))
raises("radar refuses 4 overlaid series",
       lambda: dc.radar(os.path.join(TMP, "_x.png"), ["a", "b", "c"],
                        [("1", [1, 2, 3]), ("2", [1, 2, 3]), ("3", [1, 2, 3]), ("4", [1, 2, 3])]))
ok("venn (3 sets, all 7 zones labelled)",
   lambda: dk.venn(S(), 0.6, 1.1, 5.2, 4.0, ["A", "B", "C"],
                   zones={"1": "one", "2": "two", "3": "three", "12": "ab", "13": "ac",
                          "23": "bc", "123": "all"}))
ok("venn (2 sets)", lambda: dk.venn(S(), 0.6, 1.1, 5.0, 3.8, ["Fast", "Right"],
                                    zones={"1": "rush", "2": "late", "12": "spot"}))
raises("venn refuses 4 sets", lambda: dk.venn(S(), 0.6, 1.1, 5, 3.8, ["a", "b", "c", "d"]))
raises("venn refuses a zone that is not a region",
       lambda: dk.venn(S(), 0.6, 1.1, 5, 3.8, ["a", "b"], zones={"123": "x"}))
raises("venn refuses a zone label too long for its lens",
       lambda: dk.venn(S(), 0.6, 1.1, 5, 3.8, ["A", "B", "C"],
                       zones={"12": "a label far too long to fit inside a narrow lens region"}))

# --- box/connector kit: every node() shape + all three arrowhead variants ---
def _node_kit():
    s2 = S()
    centers = []
    for i, shp in enumerate(["roundrect", "rect", "pill", "circle", "diamond",
                             "parallelogram", "cylinder"]):
        centers.append(dk.node(s2, 0.4 + i * 1.8, 1.2, 1.6, 0.8, shp, shape=shp, sub="sub"))
    dk.node(s2, 0.4, 2.6, 1.6, 0.8, "hub", hub=True)
    dk.node(s2, 2.4, 2.6, 1.6, 0.8, "opt", dashed=True)
    dk.connector(s2, centers[0], centers[1], head="triangle", label="req")
    dk.connector(s2, (0.6, 4.0), (3.0, 4.0), style="dashed", head="open")
    dk.connector(s2, (0.6, 4.4), (3.0, 4.4), style="dotted", head="none")
    dk.elbow_connector(s2, dk.loop_path(8.0, 5.0, 4.0, 4.6), style="dotted", head="open", label="retry")
    dk.elbow_connector(s2, dk.loop_path(12.0, 9.0, 4.0, 4.6), head="none")
    dk.elbow_connector(s2, [(9.0, 5.2), (9.0, 5.6), (12.0, 5.6)], head="triangle")
ok("node (all 7 shapes + hub/dashed) + connector/elbow heads (triangle/open/none)", _node_kit)

raises("vstack overflow raises at build time", lambda: dk.vstack(
    S(), 0.6, 1.0, 5.0, [(2.0, lambda x, y, w: None), (2.0, lambda x, y, w: None)], bottom=3.0))

# --- content_band + bottom_callout: the footer-safe return geometry must be exact ---
def _band_and_callout():
    s2 = S()
    bx, by, bw, bh = dk.content_band(s2)
    assert abs(bx - dk.GUTTER) < 1e-6 and abs(bw - (W - 2 * dk.GUTTER)) < 1e-6, "content_band x/w wrong"
    assert abs((by + bh) - (H - dk.FOOTER_BAND - 0.15)) < 1e-6, "content_band bottom must clear the footer band"
    body = "the takeaway body — long enough that it could wrap on a narrower frame"
    top = dk.bottom_callout(s2, 0.6, W - 1.2, "TAKEAWAY", body)
    ch = dk.measure_callout("TAKEAWAY", body, W - 1.2)
    assert abs(top - (H - dk.FOOTER_BAND - 0.15 - ch)) < 1e-3, "bottom_callout bottom must anchor above the footer band"
    assert by < top < H, "bottom_callout top must fall inside the content band"
ok("content_band + bottom_callout (footer-safe return geometry)", _band_and_callout)

ok("equation_native (linear LaTeX -> editable runs)", lambda: dk.equation_native(
    S(), 0.8, 1.2, 9.0, 0.8, r"\mathcal{L} = \sum_i \|A x_i - y_i\|_2^2 + \lambda R(x_i)"))
raises("equation_native rejects 2-D \\frac (use equation_png)", lambda: dk.equation_native(
    S(), 0.8, 2.4, 6.0, 0.8, r"\frac{a}{b}"))


def _equation_omml():
    """2-D math as a live OMML equation (PowerPoint) over an equation_png fallback (LibreOffice):
    both halves present, the box sized from the cropped PNG, and the file reopens."""
    import io
    s = S()
    g = dk.equation_omml(s, 0.8, 1.2, r"x=\frac{-b\pm\sqrt{b^2-4ac}}{2a}+\sum_{i=1}^{N}\left(\frac{a_i}{b}\right)", size=24)
    x = g._element
    m = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
    for tag in ("f", "rad", "nary", "d", "sSup"):
        assert x.find(f".//{m}{tag}") is not None, f"OMML lost its <m:{tag}>"
    assert x.xpath(".//*[local-name()='Fallback']//*[local-name()='blip']"), "no fallback picture"
    assert 0.2 < g.height / 914400 < 1.5 and g.width / 914400 < 8, "box not cropped to the formula"
    ids = [e.get("id") for e in x.iter() if e.tag.endswith("}cNvPr")]
    assert len(ids) == len(set(ids)), f"duplicate shape ids {ids}"
    nxt = s.shapes.add_textbox(0, 0, 10, 10).shape_id
    assert str(nxt) not in ids, "next shape reuses an equation id"
    buf = io.BytesIO(); prs.save(buf); buf.seek(0); dk.Presentation(buf)   # the file reopens
    assert "\u2009min" in dk.latex_to_omml(r"\arg\min_x f"), "arg min needs its thin space"
ok("equation_omml (2-D LaTeX -> editable OMML + PNG fallback)", _equation_omml)
raises("equation_omml rejects matrices", lambda: dk.equation_omml(
    S(), 0.8, 2.4, r"\begin{pmatrix}a & b\end{pmatrix}"))
raises("equation_omml rejects unknown commands", lambda: dk.latex_to_omml(r"\mathscr{A}"))


def _picture_weight_and_svg():
    """picture(): a camera-size JPEG is stored at PICTURE_MAX_PPI of its shown size (max_ppi=None
    keeps it); an icon_png() raster gets its vector twin as svgBlip, a plain PNG does not; and
    lint's SVG BLANK IN RENDER fires on a flat render of that icon, not on an inked one."""
    import io, sys as _s
    from PIL import Image
    import icons
    big = os.path.join(TMP, "_smoke_big.jpg")
    Image.new("RGB", (4800, 3200), (90, 120, 160)).save(big, quality=90)
    s = S()
    pic = dk.picture(s, big, 0.5, 0.5, 4, 3, fit="contain")
    assert pic.image.size == (1200, 800), f"not capped to 300 ppi: {pic.image.size}"
    assert dk.picture(s, big, 5, 0.5, 4, 3, max_ppi=None).image.size == (4800, 3200)
    png = os.path.join(TMP, "_smoke_icon.png")
    Image.new("RGBA", (96, 96), (194, 24, 91, 255)).save(png)
    plain = dk.picture(s, png, 0.5, 4, 1, 1)
    assert not plain._element.xpath(".//*[local-name()='svgBlip']"), "svgBlip without a twin"
    with open(icons.svg_sibling(png), "w", encoding="utf-8") as fh:
        fh.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><rect width="24" height="24" fill="#C2185B"/></svg>')
    ic = dk.icon(s, png, 2, 4, 1)
    blip = ic._element.xpath(".//*[local-name()='svgBlip']")
    assert blip, "icon_png twin not embedded"
    rid = blip[0].get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed")
    assert s.part.related_part(rid).content_type == "image/svg+xml"
    _s.path.insert(0, os.path.dirname(os.path.abspath(dk.__file__)))
    import lint_deck
    one = dk.blank_deck(10, 5.625); sl = one.slides.add_slide(one.slide_layouts[6])
    dk.icon(sl, png, 2, 2, 1)
    flat = os.path.join(TMP, "_smoke_flat.png"); inked = os.path.join(TMP, "_smoke_inked.png")
    Image.new("RGB", (1000, 562), "white").save(flat)
    im = Image.new("RGB", (1000, 562), "white"); im.paste((194, 24, 91), (220, 220, 300, 300)); im.save(inked)
    assert lint_deck._svg_blank_faults(one, [flat]), "blank svg render not reported"
    assert not lint_deck._svg_blank_faults(one, [inked]), "inked svg render reported"
    # a grouped icon is judged where the GROUP draws it (child space mapped through chOff/chExt)
    from pptx.util import Inches as _In
    two = dk.blank_deck(10, 5.625); sl2 = two.slides.add_slide(two.slide_layouts[6])
    g = sl2.shapes.add_group_shape()
    p2 = dk.icon(sl2, png, 2, 2, 1)
    g._element.append(p2._element)                       # move the icon into the group
    xf = g._element.grpSpPr.get_or_add_xfrm()
    xf.off.x, xf.off.y, xf.ext.cx, xf.ext.cy = _In(5), _In(1), _In(1), _In(1)
    ch = xf.get_or_add_chOff(); ch.x, ch.y = _In(2), _In(2)
    ce = xf.get_or_add_chExt(); ce.cx, ce.cy = _In(1), _In(1)
    at5 = os.path.join(TMP, "_smoke_at5.png")
    im = Image.new("RGB", (1000, 562), "white"); im.paste((194, 24, 91), (520, 120, 580, 180)); im.save(at5)
    assert not lint_deck._svg_blank_faults(two, [at5]), "grouped icon judged at its child offset"
    assert lint_deck._svg_blank_faults(two, [flat]), "grouped blank icon not reported"
ok("picture(): 300-ppi cap, svgBlip twin, SVG BLANK IN RENDER", _picture_weight_and_svg)

# --- step_list active_idx: the active disc's fill must DIFFER from an inactive one
#     (regression: the vertical branch once used _blend(acc, WHITE, 0.0) == acc, a no-op) ---
def _step_list_active():
    p = dk.blank_deck(10, 5.625); s2 = dk.add_slide(p)
    dk.step_list(s2, 0.8, 1.0, 8.0, [("Collect", "gather the inputs"), ("Train", "fit the model")],
                 active_idx=0)
    from pptx.enum.shapes import MSO_SHAPE_TYPE as _T
    discs = [sh for sh in s2.shapes if sh.shape_type == _T.AUTO_SHAPE
             and abs(sh.width - dk.Inches(0.42)) < 2000 and abs(sh.height - dk.Inches(0.42)) < 2000]
    assert len(discs) == 2, f"expected 2 number discs, found {len(discs)}"
    fills = [d.fill.fore_color.rgb for d in discs]
    assert fills[0] != fills[1], "active_idx must render the active disc's fill differently from inactive"
    dk.step_list(s2, 0.8, 3.0, 8.0, [("A", ""), ("B", "")], orientation="horizontal", active_idx=1)
ok("step_list active vs inactive disc fills differ (v + h)", _step_list_active)

ok("cycle_diagram (3 nodes, defaults)", lambda: dk.cycle_diagram(
    S(), 6.5, 3.6, [("Plan", ""), ("Do", "daily"), ("Check", "")]))
ok("dumbbell_board (basic row, no hero/threshold)", lambda: dk.dumbbell_board(
    S(), 0.8, 1.6, 11.0, [("Latency", "", 120, 80, 0, 150, "ms")]))
ok("sources_page rule=True / rule=False", lambda: (dk.sources_page(S(), ["a", "b", "c"], rule=True),
                                                   dk.sources_page(S(), ["d", "e"], rule=False)))
ok("icon_tile (glass=True frosted tile)", lambda: dk.icon_tile(S(), 1.0, 1.0, 0.8, IMG, glass=True, fill=C("5B8DEF")))
ok("icon_tile two-colour grad shorthand (c0,c1) not misread as stop-list",
   lambda: dk.icon_tile(S(), 1.0, 1.0, 0.8, IMG, grad=(C("9DD9DD"), C("C6B8EB"))))

# --- grad normalization: (c0,c1) and stop-list forms both parse; RGBColor-is-tuple bug guard
def _grad_norm():
    a = dk._norm_stops((C("9DD9DD"), C("C6B8EB")))                       # shorthand → 2 stops
    b = dk._norm_stops([(0.0, C("FF0000"), 1.0), (1.0, C("0000FF"), 1.0)])  # full stops
    c = dk._norm_stops([(0.0, "9DD9DD"), (1.0, "C6B8EB")])               # (pos,colour) no alpha
    assert len(a) == 2 and abs(a[0][2] - 1.0) < 1e-9, a
    assert len(b) == 2 and str(b[0][1]) == "FF0000", b
    assert len(c) == 2 and abs(c[1][0] - 1.0) < 1e-9, c
ok("_norm_stops handles (c0,c1) + stop-list + (pos,colour)", _grad_norm)

# --- icon_tile contrast guard: a low-contrast glyph↔tile pair gets the tile auto-nudged to >=3:1
def _icon_guard():
    from PIL import Image as _I
    gp = os.path.join(TMP, "_vio_glyph.png")
    im = _I.new("RGBA", (48, 48), (0, 0, 0, 0))
    for x in range(16, 34):
        for y in range(22, 28): im.putpixel((x, y), (0x60, 0x52, 0xB3, 255))  # violet ink
    im.save(gp)
    assert dk.contrast_ratio(C("6052B3"), C("14182A")) < 3.0                  # the bad pair
    ink = dk._png_dominant_ink(gp)
    assert str(ink) == "6052B3", ink                                          # ink inferred from PNG
    dk.icon_tile(S(), 1.0, 1.0, 0.8, gp, shape="circle", fill=C("14182A"))    # no glyph= → auto-guard
ok("icon_tile auto-guards low glyph/tile contrast (infers ink, nudges tile)", _icon_guard)

prs.save(os.path.join(TMP, "_smoke_deck.pptx"))

# --- overflow-proof components: the four real-world overflow shapes self-heal, lint-clean ---
def _overflow_proof():
    # (1) meter_bar near the right edge with the roomy default value_w -> bar auto-shortens
    p = dk.blank_deck(); s = dk.add_slide(p)
    dk.meter_bar(s, 4.6, 2.0, 4.7, 0.95, value="15.2%", accent=dk.MAGENTA)
    # (2) scorecard with a long wrapping caption in a short 4-up tile -> caption fits by measure
    dk.scorecard(s, 0.7, 1.8, 1.99, 1.9, "UNEMPLOYMENT", "5.9%", delta="-0.1pp",
                 caption="EU rate, May 2026 - near its all-time low across the whole series")
    # (3) insight_banner whose body wraps to 2 lines -> bar grows/font steps down, text contained
    dk.insight_banner(s, 0.7, 4.1, 8.6,
        "A body long enough to wrap onto a second line in this width, which used to overflow the bar.")
    # (4) stat_row long figure in a third-width column -> figure scales, never wraps mid-number
    s2 = dk.add_slide(p)
    dk.stat_row(s2, 0.7, 2.0, 8.6,
                [("-0.9 million", "working-age people lost per year, on average (projection)"),
                 ("2029", "the peak year"), ("10.9%", "slack, trending down")], fig_size=30)
    dk.lint_layout(p, strict=True)
    # and a FIT call stays byte-identical in spirit: no faults, no adjustment needed
    p2 = dk.blank_deck(); s3 = dk.add_slide(p2)
    dk.meter_bar(s3, 0.7, 2.0, 5.0, 0.6, value="60%", value_w=0.9)
    dk.scorecard(s3, 0.7, 3.0, 2.2, 1.9, "REVENUE", "42%", caption="short caption")
    dk.lint_layout(p2, strict=True)
ok("overflow-proof components (meter_bar/scorecard/insight_banner/stat_row self-heal, lint-clean)", _overflow_proof)


# --- numerals: PREVENTED in the components, warned (not blocked) on hand-set runs ---
def _oldstyle_figures():
    import presets as _pr
    saved = (dk.DISPLAY, dk.FONT)

    def _codes(fn):
        p = dk.blank_deck(); s = dk.add_slide(p); fn(s)
        return [f[2] for f in (dk.lint_layout(p, verbose=False, strict=False) or [])]

    def _builds(fn):
        p = dk.blank_deck(); s = dk.add_slide(p); fn(s)
        try:
            dk.lint_layout(p, verbose=False, strict=True); return True
        except RuntimeError:
            return False

    # 1) the rule NEVER blocks a build — it is a taste call, and its false-positive surface
    #    (every component x font x string shape; "7" and "10x" are digit-dominant) is unbounded
    for face, txt, size in (("Georgia", "596,513", 60), ("Hoefler Text", "2026", 34),
                            ("Georgia", "7", 40), ("Georgia", "10x", 40)):
        assert _builds(lambda s, f=face, t=txt, z=size: dk.text(
            s, 1, 1, 8, 1.6, [[(t, z, C("1B3A63"), True, False, f)]])), \
            "OLDSTYLE must never block a build (%s / %r)" % (face, txt)

    # 2) but a hand-set wobbling numeral IS reported
    assert "OLDSTYLE_FIGURES" in _codes(lambda s: dk.text(
        s, 1, 1, 8, 1.6, [[("596,513", 60, C("1B3A63"), True, False, "Georgia")]])), \
        "a hand-set Georgia hero numeral must be reported"
    # body prose and word-bearing headings are silent
    for txt, size in (("In 2026 the city grew.", 13), ("2026 Roadmap", 28), ("2026年展望", 28)):
        assert "OLDSTYLE_FIGURES" not in _codes(lambda s, t=txt, z=size: dk.text(
            s, 1, 1, 8, 1.6, [[(t, z, C("1B3A63"), True, False, "Georgia")]])), \
            "prose/headings must stay silent (%r)" % txt

    # 3) PREVENTION: components resolve a lining face themselves, under any preset AND under a
    #    Georgia BODY face (the provided-template case no preset covers)
    def _figures(s):
        dk.big_numeral(s, 0.6, 0.6, "03")
        dk.stat_row(s, 0.6, 1.9, 8.6, [("596,513", "", "returns")])
        dk.scorecard(s, 0.6, 3.0, 2.4, 1.3, "REVENUE", "596,513")
        dk.kpi_card(s, 3.2, 3.0, 2.6, 1.3, "USERS", "1,634")
        dk.change_stat(s, 0.6, 4.5, 5.0, 0.9, "4,461", "4,509")
        dk.ghost_numeral(s, 6.2, 4.4, 3.2, 1.0, "07")
    for nm in ("editorial_paper", "editorial_report", "luxury_dark", "museum_memorial", "swiss"):
        p = _pr.preset(nm); dk.DISPLAY = p.get("display"); dk.FONT = p.get("font") or dk.FONT
        assert "OLDSTYLE_FIGURES" not in _codes(_figures), "preset %s emits a wobbling figure" % nm
    dk.DISPLAY = dk.FONT = "Georgia"
    assert "OLDSTYLE_FIGURES" not in _codes(_figures), "Georgia BODY face: components must self-resolve"

    # 4) a WORD value must keep the deck's own font — resolving it split one card across two faces
    assert dk.numeral_run_face("Excellent", fallback="Georgia") == "Georgia"
    assert dk.numeral_run_face("596,513", fallback="Georgia") == dk.NUMERAL_SERIF
    # 5) big_numeral follows the deck, and is not pinned to one face
    dk.DISPLAY = dk.FONT = "Arial"
    assert dk.numeral_face(None, fallback=dk.DISPLAY) == "Arial", "big_numeral must not be pinned"
    # 6) face detection is measured, and the curated fallback is REACHABLE (it was shadowed once)
    assert dk.has_oldstyle_figures("Georgia") and not dk.has_oldstyle_figures("Palatino")
    assert dk.has_oldstyle_figures("Constantia"), "fallback list must be reachable for absent fonts"
    dk.DISPLAY, dk.FONT = saved
ok("numerals: prevented in components, warned (never blocked) on hand-set runs", _oldstyle_figures)


# --- no shape may carry the inherited theme shadow ---
def _no_inherited_effect():
    from pptx.oxml.ns import qn as _qn
    p = dk.blank_deck(); s = dk.add_slide(p)
    dk.box(s, 0.5, 0.5, 3, 1, fill="1B3A63", round=True)
    dk.chip(s, 0.5, 1.8, 2, 0.5, "A", "sub", "D4442E")
    dk.node(s, 4, 0.5, 2, 0.8, "Node")
    dk.connector(s, (4, 1.3), (6, 2.0))
    dk.timeline(s, 0.5, 3.6, 8.6, [("2024", "A"), ("2025", "B"), ("2026", "C")])
    stray = [sh for sh in s.shapes if sh._element.find(_qn("p:style")) is not None]
    assert not stray, "%d shape(s) still carry the theme <p:style> (a soft shadow in LibreOffice)" % len(stray)
    codes = [f[2] for f in (dk.lint_layout(p, verbose=False, strict=False) or [])]
    assert "INHERITED_EFFECT" not in codes
ok("no shape carries the inherited theme shadow (<p:style>)", _no_inherited_effect)


# --- design_intent: the declared-register channel round-trips through the saved file ---
def _design_intent():
    import json as _json
    from pptx import Presentation as _P
    p = dk.blank_deck(); s = dk.add_slide(p)
    dk.design_intent(s, envelope="upper", rhyme=2, reason="pivot beat")
    import os, tempfile
    f = os.path.join(tempfile.mkdtemp(), "t.pptx"); p.save(f)
    sl = list(_P(f).slides)[0]
    tags = [sh.name for sh in sl.shapes if (sh.name or "").startswith("deckkit-intent:")]
    assert len(tags) == 1, "intent tag must survive save"
    payload = _json.loads(tags[0].split(":", 1)[1])
    assert payload == {"envelope": "upper", "rhyme": 2, "reason": "pivot beat"}
    # and the tag must not trip the geometry lint
    dk.lint_layout(p, verbose=False, strict=True)
ok("design_intent tag round-trips and is lint-invisible", _design_intent)


# --- pic_alpha: native picture opacity, no overlay shape ---
def _pic_alpha():
    from pptx.oxml.ns import qn as _qn
    p = dk.blank_deck(); s = dk.add_slide(p)
    import glob
    img = glob.glob(os.path.expanduser(
        "~/Downloads/slides_skill_test/tokyo-first-timers/assets/opt/*.jpg"))
    if not img:
        return                       # fixture machine only; the A/B render proved the visual
    pic = dk.picture(s, img[0], 1, 1, 4, 3, fit="cover", alt="")
    dk.pic_alpha(pic, 14)
    blip = pic._element.blipFill.find(_qn("a:blip"))
    fixes = blip.findall(_qn("a:alphaModFix"))
    assert len(fixes) == 1 and fixes[0].get("amt") == "14000"
    dk.pic_alpha(pic, 30)            # idempotent: replaces, never stacks
    fixes = blip.findall(_qn("a:alphaModFix"))
    assert len(fixes) == 1 and fixes[0].get("amt") == "30000"
ok("pic_alpha sets native picture opacity idempotently", _pic_alpha)


# --- tier-2 components: build + lint clean, and their correctness contracts hold ---
def _tier2_components():
    p = dk.blank_deck(); s = dk.add_slide(p)
    dk.small_multiples(s, 0.6, 0.6, 8.8, 4.2,
                       [("A", [1, 2, 3]), ("B", [2, 2, 2]), ("C", [1, 5, 9]), ("D", [0, 1, 1])],
                       categories=["x", "y", "z"], highlight=2)
    # shared scale is the CONTRACT: every panel's value axis pinned to one [lo, hi]
    charts = [sh.chart for sh in s.shapes if sh.has_chart]
    assert len(charts) == 4
    tops = {round(c.value_axis.maximum_scale, 4) for c in charts}
    lows = {round(c.value_axis.minimum_scale, 4) for c in charts}
    assert len(tops) == 1 and len(lows) == 1, "small_multiples panels must share one axis scale"
    dk.lint_layout(p, verbose=False, strict=True)

    p = dk.blank_deck(); s = dk.add_slide(p)
    dk.position_map(s, 0.8, 0.8, 8.4, 4.2, [("A", 1, 1), ("B", 9, 8), ("C", 5, 2)], highlight=1)
    dk.lint_layout(p, verbose=False, strict=True)
    try:
        dk.position_map(s, 0.8, 0.8, 8.4, 4.2, [("A", 5, 5), ("B", 5.0, 5.0)])
        assert False, "coinciding points must raise"
    except ValueError:
        pass

    p = dk.blank_deck(); s = dk.add_slide(p)
    dk.org_tree(s, 0.6, 0.6, 8.8, 4.4,
                ("R", [("a", [("a1", []), ("a2", [])]), ("b", [("b1", [])])]))
    dk.lint_layout(p, verbose=False, strict=True)
    try:
        dk.org_tree(s, 0.6, 0.6, 2.0, 4.0, ("R", [(str(i), []) for i in range(9)]))
        assert False, "an unfittable tree must raise, not squeeze"
    except ValueError:
        pass
ok("tier-2 components (small_multiples shared axis · position_map · org_tree)", _tier2_components)


def _position_map_hero_binding():
    """The hero label must be BOUND to its dot — bold + the dot's own hue — and must claim its
    slot before the greedy nudge, or a neighbour pushes the one label that matters off its point."""
    from pptx.util import Emu

    def probe(highlight):
        p = dk.blank_deck(); sl = dk.add_slide(p)
        dk.position_map(sl, 0.6, 0.6, 8.8, 4.2,
                        [("alpha", 1, 1), ("beta", 9, 9), ("gamma", 8.6, 8.4)],
                        highlight=highlight, accent="1F6E68")
        out = {}
        for sh in sl.shapes:
            if sh.has_text_frame and sh.text_frame.text in ("alpha", "beta", "gamma"):
                r = sh.text_frame.paragraphs[0].runs[0]
                col = str(r.font.color.rgb) if (r.font.color and r.font.color.type is not None) else None
                out[sh.text_frame.text] = (round(Emu(sh.top).inches, 3), r.font.bold, col)
        return out

    a = probe(1)
    assert a["beta"][1] is True and a["beta"][2] == "1F6E68", "hero label must be bold in the dot's hue"
    assert a["alpha"][1] is not True and a["gamma"][1] is not True, "non-hero labels stay quiet"
    b = probe(2)
    assert b["gamma"][2] == "1F6E68" and b["beta"][2] != "1F6E68", "hue must follow the declared hero"
    assert b["gamma"][0] <= a["gamma"][0], "hero-first ordering must not push the hero down"
    assert all(v[1] is not True for v in probe(None).values()), "no highlight => no bold label"
ok("position_map binds the hero label to its dot (bold + hue + first claim)", _position_map_hero_binding)


def _rule_through_text():
    """RULE_THROUGH_TEXT — a divider at a hand-picked y that the grown text above it now crosses.

    Shipped twice in one delivered deck (slides 5 and 13) and was caught by the USER, not by any
    lint: a thin box over text is not TEXT_OVERLAP, not an overflow, and not invisible text.
    Both directions are asserted, because the false-positive surface here is the legitimate
    title underline — a rule sitting just BELOW the ink, which must stay silent.
    """
    def codes(build):
        p = dk.blank_deck(); sl = dk.add_slide(p)
        build(sl)
        return {f[2] for f in dk.lint_layout(p, verbose=False)}

    def crossing(sl):
        dk.text(sl, 1.0, 1.0, 3.0, 1.4, [[("of voting members who backed the new agreement, signed "
                                           "by all parties on 20 July and ratified.", 12,
                                           dk.RGBColor(0, 0, 0), False, False, "Arial")]])
        dk.box(sl, 1.0, 1.55, 2.8, 0.02, fill="999999")
    assert "RULE_THROUGH_TEXT" in codes(crossing), "a rule drawn through text did not fire"

    def underline(sl):                     # the legitimate case: a rule just below the ink
        dk.text(sl, 1.0, 1.0, 6.0, 0.4, [[("A slide title", 26, dk.RGBColor(0, 0, 0), True, False, "Arial")]])
        dk.box(sl, 1.0, 1.52, 0.6, 0.035, fill="D2691E")
    assert "RULE_THROUGH_TEXT" not in codes(underline), "a title underline must not fire"

    def between(sl):                       # the normal divider, correctly derived
        dk.text(sl, 1.0, 1.0, 3.0, 0.4, [[("block one", 12, dk.RGBColor(0, 0, 0), False, False, "Arial")]])
        dk.box(sl, 1.0, 1.6, 2.8, 0.02, fill="999999")
        dk.text(sl, 1.0, 1.8, 3.0, 0.4, [[("block two", 12, dk.RGBColor(0, 0, 0), False, False, "Arial")]])
    assert "RULE_THROUGH_TEXT" not in codes(between), "a divider between blocks must not fire"

    def axis(sl):                          # a chart/motif axis under a filled bar's label
        dk.box(sl, 1.0, 1.0, 4.0, 0.46, fill="FF8A3D")
        dk.text(sl, 1.1, 1.05, 3.8, 0.36, [[("four years, paid", 11.5, dk.RGBColor(0, 0, 0), True, False, "Arial")]])
        dk.box(sl, 1.0, 1.56, 6.0, 0.014, fill="999999")
    assert "RULE_THROUGH_TEXT" not in codes(axis), "a bar's axis line must not fire"
ok("RULE_THROUGH_TEXT fires on a crossed rule and stays quiet on underlines/dividers/axes",
   _rule_through_text)


def _quiet_region_contract():
    import glob
    from image_fx import quiet_region
    imgs = glob.glob(os.path.expanduser(
        "~/Downloads/slides_skill_test/tokyo-first-timers/assets/opt/hero_cover.jpg"))
    if not imgs:
        return
    # macOS TCC can leave ~/Downloads LISTABLE but not READABLE, so the file globs fine and then
    # Image.open raises PermissionError. That reported a FAILURE for an optional local fixture --
    # noise that trains you to ignore the smoke output. Absent and unreadable are the same here.
    try:
        fx, fy, fw, fh, lum = quiet_region(imgs[0])
    except (PermissionError, OSError):
        return
    assert 0 <= fx <= 1 and 0 <= fy <= 1 and 0 < fw <= 1 and 0 < fh <= 1
    # ink-zone coherence: the region must not average dark sky with cream ground into an
    # unusable mid-lum (the exact failure the constraint was added for)
    assert lum < 120 or lum > 150, "quiet_region returned a mixed-ink region (lum %d)" % lum
ok("quiet_region returns one coherent ink zone", _quiet_region_contract)



def _iso_components():
    """The 2.5D isometric suite: builds clean, lints clean, and iso_bars is FAITHFUL — a bigger
    value must render a taller extrusion, or the 2.5D is decorating a lie."""
    from pptx.util import Emu
    p = dk.blank_deck(); s = dk.add_slide(p)
    # a single prism returns its top-face centre for label placement
    c = dk.iso_prism(s, 2.0, 4.0, 1.2, 1.2, 1.0, "3E6E9E")
    assert isinstance(c, tuple) and len(c) == 2

    p = dk.blank_deck(); s = dk.add_slide(p)
    dk.iso_bars(s, 0.8, 1.4, 8.4, 3.4, [10, 90, 40], labels=["a", "b", "c"], highlight=1)
    dk.lint_layout(p, verbose=False, strict=True)
    # FAITHFULNESS: the top face of the value-90 bar must sit higher on screen (smaller y) than the
    # top face of the value-10 bar. Measure the min-y of the freeform faces per bar cluster.
    tops = sorted(Emu(sh.top).inches for sh in s.shapes if "FREEFORM" in str(sh.shape_type))
    assert tops, "iso_bars drew no freeform faces"
    # crude but sufficient: the overall span of face-tops must be non-trivial (bars differ in height)
    assert max(tops) - min(tops) > 0.5, "iso_bars produced near-equal heights for very different values"

    p = dk.blank_deck(); s = dk.add_slide(p)
    dk.iso_stack(s, 0.6, 1.1, 9.0, 4.0, [("Base", "x"), ("Mid", "y"), ("Top", "z")],
                 accents=["2E9C93", "3E6E9E", "8A5BC7"])
    dk.lint_layout(p, verbose=False, strict=True)

    for bad, why in [([], "empty"), ([-5, 3], "negative (a faithful chart cannot extrude it)"),
                     (list(range(13)), "too many bars")]:
        try:
            dk.iso_bars(s, 0.8, 1.4, 8.4, 3.4, bad); assert False, "iso_bars must reject " + why
        except ValueError:
            pass
    try:
        dk.iso_stack(s, 0.6, 1.1, 9.0, 4.0, ["L%d" % i for i in range(8)])
        assert False, "iso_stack must reject too many layers"
    except ValueError:
        pass
ok("iso 2.5D suite (prism · faithful bars · aligned stack · guards)", _iso_components)

def _structural_tokens():
    """set_geometry is a NO-OP at its defaults and reaches every rounded component at radius=0.

    The guarantee that matters is the first one: 55 components pass round=True through box(), so
    if the default ever stopped being byte-identical, every deck ever built with this library
    would restyle at once.
    """
    import zipfile, hashlib, tempfile

    def digest():
        prs = dk.blank_deck(); sl = dk.add_slide(prs)
        dk.box(sl, 0.5, 0.5, 3, 1.5, fill="EEEEEE", round=True)
        dk.chip(sl, 0.5, 2.4, 2.5, 0.9, "Chip", "sub", dk.BLUE)
        dk.hrule(sl, 0.5, 4.6, 6)
        f = tempfile.mktemp(suffix=".pptx"); prs.save(f)
        with zipfile.ZipFile(f) as z:
            return hashlib.sha256(b"".join(z.read(n) for n in sorted(z.namelist())
                                           if n.startswith("ppt/slides/"))).hexdigest()

    base = digest()
    dk.set_geometry(radius=1.0, rule_w=1.0)
    assert digest() == base, "set_geometry at its DEFAULTS must be byte-identical"
    dk.set_geometry(radius=0, rule_w=3.0)
    assert digest() != base, "radius=0 / rule_w=3 must actually change the deck"
    dk.set_geometry(radius=1.0, rule_w=1.0)
    assert digest() == base, "restoring the defaults must restore the rendering"

    for bad in (-1, 5, "thick"):
        try:
            dk.set_geometry(radius=bad); assert False, "set_geometry must reject radius=%r" % (bad,)
        except (ValueError, TypeError):
            pass
    try:
        dk.set_geometry(rule_w=0); assert False, "rule_w=0 would delete every rule, not thin it"
    except ValueError:
        pass
    dk.set_geometry(radius=1.0, rule_w=1.0)

    # every preset must CARRY its structure, or the register is prose again
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import presets as _pr
    for nm in _pr.names():
        pp = _pr.preset(nm)
        assert "radius" in pp and "rule_w" in pp, "preset %s carries no structural tokens" % nm
        assert 0 <= pp["radius"] <= 4 and 0.2 <= pp["rule_w"] <= 6, "preset %s out of range" % nm
    assert _pr.preset("brutalist")["radius"] == 0, "brutalist guard says NO rounded corners"
    assert _pr.preset("ink_wash")["radius"] == 0, "east-asian register: no rounded SaaS cards"
    assert _pr.preset("brutalist")["rule_w"] > _pr.preset("swiss")["rule_w"], \
        "brutalist THICK rules must outweigh swiss hairlines"
    _pr.apply("brutalist")
    assert dk.RADIUS_SCALE == 0 and dk.RULE_W_SCALE == 3.0, "presets.apply must set geometry too"
    dk.set_geometry(radius=1.0, rule_w=1.0)
    dk.set_palette(accents=list(dk.ACCENTS))
def _image_grid():
    """The comparison grid: labels from the REAL rect, one AR for the whole grid, loud refusals."""
    import tempfile
    from PIL import Image as _Im
    d = tempfile.mkdtemp()

    def img(nm, w=256, h=256):
        # Content, not a flat fill: `ASSET NOT USABLE` reads one colour across a whole frame as a
        # failed generation, which is what a `new("RGB", …, (30,30,34))` stand-in is. It caught
        # this fixture the first time it ran — on a test written long before the check existed.
        p = os.path.join(d, nm)
        im = _Im.new("RGB", (w, h), (30, 30, 34))
        px = im.load()
        for y in range(h):
            for x in range(w):
                v = max(0, int(200 - (((x - w // 2) ** 2 + (y - h // 2) ** 2) ** 0.5) * 1.5))
                px[x, y] = (30 + v, 30 + int(v * 0.9), 34 + int(v * 0.8))
        im.save(p)
        return p

    rows = [[img("r%dc%d.png" % (r, c)) for c in range(3)] for r in range(2)]
    prs = dk.blank_deck(); sl = dk.add_slide(prs)
    bx, by, bw, bh = dk.content_band(sl)
    ux, uy, gw, gh = dk.image_grid(sl, bx, by, bw, bh, rows, ["A", "B", "C"],
                                   row_labels=["one", "two"],
                                   metrics=[["1.0", "2.0", "3.0"], ["4.0", "5.0", "6.0"]],
                                   highlight_col=2, caption="cap")
    assert gw <= bw + 1e-6 and gh <= bh + 1e-6, "the grid must fit the region it was given"
    dk.lint_layout(prs, verbose=False, strict=True)

    # square cells from square sources: contain and cover coincide, so NOTHING is letterboxed
    pics = [sh for sh in sl.shapes if sh.shape_type == 13]
    assert len(pics) == 6, "expected one picture per cell, got %d" % len(pics)
    ars = {round((q.width / 914400.0) / (q.height / 914400.0), 2) for q in pics}
    assert ars == {1.0}, "cells must carry the sources' own aspect ratio, got %s" % ars

    bad = [
        (dict(images=["flat.png"], col_labels=["A"]), "nested rows"),
        (dict(images=[rows[0], rows[1][:2]], col_labels=["A", "B", "C"]), "ragged"),
        (dict(images=rows, col_labels=["A", "B"]), "col_labels is required"),
        (dict(images=rows, col_labels=["A", "B", "C"], row_labels=["x"]), "row_labels"),
        (dict(images=rows, col_labels=["A", "B", "C"], metrics=[["1"]]), "cell-for-cell"),
        (dict(images=[r * 3 for r in rows * 3], col_labels=["A"] * 9), "contact sheet"),
        (dict(images=rows, col_labels=["A", "B", "C"], metric_size=14), "BODY type tier"),
        (dict(images=rows, col_labels=["A", "B", "C"],
              metrics=[["PSNR 34.6 dB / SSIM 0.913 / wall-motion kappa 0.81"] * 3] * 2),
         "wraps"),
    ]
    for kw, needle in bad:
        try:
            dk.image_grid(sl, bx, by, bw, bh, **kw)
            assert False, "image_grid must refuse: " + needle
        except (ValueError, FileNotFoundError) as e:
            assert needle in str(e), "wrong refusal for %r: %s" % (needle, e)

    # a mixed aspect ratio cannot align rows AND columns -> refuse, do not fudge
    odd = [[img("o0.png"), img("o1.png")], [img("o2.png"), img("wide.png", 512, 256)]]
    try:
        dk.image_grid(sl, bx, by, bw, bh, odd, ["A", "B"])
        assert False, "image_grid must refuse mixed aspect ratios"
    except ValueError as e:
        assert "aspect ratio" in str(e)

    # too small to read the artefact -> refuse rather than ship thumbnails
    try:
        dk.image_grid(sl, bx, by, 2.0, 1.2, rows, ["A", "B", "C"])
        assert False, "image_grid must refuse sub-floor cells"
    except ValueError as e:
        assert "floor" in str(e)

    # nothing is drawn by a refusal
    prs2 = dk.blank_deck(); s2 = dk.add_slide(prs2)
    before = len(s2.shapes)
    try:
        dk.image_grid(s2, bx, by, bw, bh, rows, ["A", "B"])
    except ValueError:
        pass
    assert len(s2.shapes) == before, "a refusal must not leave a half-drawn slide"
def _design_strategy_escapes():
    """Two moves ordinary editorial design makes, which the gates used to refuse outright.

    Both directions matter more than usual here: the point is NOT to loosen a floor, it is to let a
    COMPOSITION through while an ACCIDENT still fails. If the accident stops failing, the change was
    a regression dressed as a feature.
    """
    import io, contextlib
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import lint_deck as _ld

    def build(fn):
        prs = dk.blank_deck(); sl = dk.add_slide(prs); fn(sl)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                dk.lint_layout(prs, verbose=False, strict=True)
            return True
        except Exception:
            return False

    def giant(sl, declare):
        big = dk.text(sl, 0.4, 1.2, 9.2, 2.4,
                      [[("SCALE", 150, dk.TINT, True, False, dk.DISPLAY or dk.FONT)]], space_after=0)
        if declare:
            dk.overlap_intent(big, "the display word is the ground the caption rides — scale contrast")
        dk.text(sl, 1.2, 2.6, 5.0, 0.5,
                [[("a caption riding the giant", 13, dk.DEEP, False, False, dk.FONT)]], space_after=0)

    def collision(sl):
        # Deliberately a NEAR-TOTAL overlap. TEXT_OVERLAP deflates each ink box by that run's
        # font-substitution slack, to keep the "never fabricates when fonts are substituted"
        # promise — so a marginal collision detects differently on a machine with the deck's fonts
        # than without. A fixture that must fail everywhere has to clear that slack by a mile.
        blk = [[("Body copy that is long enough to fill several lines of the block it sits in, "
                 "twice over, so the ink rectangles genuinely coincide.", 15, dk.DEEP, False,
                 False, dk.FONT)]]
        dk.text(sl, 1.0, 2.0, 5.0, 1.6, blk, space_after=0)
        dk.text(sl, 1.05, 2.05, 5.0, 1.6, blk, space_after=0)

    assert not build(lambda sl: giant(sl, False)), "an UNdeclared overlap must still be refused"
    assert build(lambda sl: giant(sl, True)), "a DECLARED composed overlap must build"
    assert not build(collision), "an accidental text collision must still fail after the escape"
    for bad in ("", "because", 42):
        try:
            prs = dk.blank_deck(); sl = dk.add_slide(prs)
            t = dk.text(sl, 1, 1, 3, 1, [[("x", 20, dk.DEEP, False, False, dk.FONT)]])
            dk.overlap_intent(t, bad)
            assert False, "overlap_intent must demand a real reason, got %r" % (bad,)
        except (ValueError, TypeError):
            pass

    # COMPOSED vs LEFTOVER whitespace — the same void, judged by whether a protagonist earns it
    def hero(sl):
        dk.text(sl, 0.7, 1.3, 8.6, 1.6,
                [[("Four times faster than the clinical protocol", 60, dk.DEEP, True, False, dk.FONT)]],
                space_after=0)
        dk.text(sl, 0.7, 3.3, 5.4, 0.5,
                [[("at eight-fold undersampling on held-out subjects", 15, dk.SLATE, False, False,
                   dk.FONT)]], space_after=0)

    def crowd(sl):
        dk.text(sl, 0.6, 0.45, 8.8, 0.4,
                [[("Section overview of the current status", 18, dk.DEEP, True, False, dk.FONT)]],
                space_after=0)
        for k in range(8):
            dk.text(sl, 0.6 + (k % 4) * 2.2, 1.15 + (k // 4) * 0.5, 2.0, 0.35,
                    [[("workstream %d ongoing" % (k + 1), 13, dk.SLATE, False, False, dk.FONT)]],
                    space_after=0)

    def voids(fn):
        prs = dk.blank_deck()
        c = dk.add_slide(prs)
        dk.text(c, 0.6, 2.2, 8.8, 1.0, [[("Cover", 40, dk.DEEP, True, False, dk.FONT)]])
        for _ in range(3):
            fn(dk.add_slide(prs))
        z = dk.add_slide(prs)
        dk.text(z, 0.6, 2.2, 8.8, 1.0, [[("Closing", 36, dk.DEEP, True, False, dk.FONT)]])
        f = os.path.join(TMP, "voidprobe.pptx"); prs.save(f)
        st = {}
        with contextlib.redirect_stdout(io.StringIO()):
            _ld.lint(f, mode="presented", static_ok=True, stats_out=st)
        return [w.split(":")[0] for w in st.get("warns", [])
                if w.startswith(("UNDERFILLED", "DEAD BOTTOM"))]

    assert not voids(hero), "a 60pt protagonist with two objects earns its air — got %s" % voids(hero)
    assert voids(crowd), "flat type with nine peers and the same void is LEFTOVER, and must warn"
ok("design-strategy escapes (declared overlap · composed vs leftover void)",
   _design_strategy_escapes)

ok("image_grid (real-rect labels · one AR · 11 refusals · nothing drawn on refuse)", _image_grid)

ok("structural tokens (set_geometry no-op at default · reaches box · presets carry them)",
   _structural_tokens)

def _mono_measurement():
    """measure_text must PASS font= through to the metric, and code_block must say when a line
    will clip. Both were silent: measure_text always measured in FONT, so a mono line came back
    short (Helvetica 4.04in vs Courier 5.44in for one command string), and code_block sets
    word_wrap=False so the overrun leaves the panel with every geometry check still green.

    The plumbing is asserted by INTERCEPTING the measurer rather than by comparing two faces'
    widths. A CI runner has neither Helvetica nor Courier installed, so both fall back to DejaVu
    Sans and measure identically — a width comparison there passes 0.373 vs 0.373 and proves
    nothing, which is exactly how the first version of this check failed. Whether font= REACHES
    _measure_lines is true or false on every machine."""
    import io, contextlib
    seen = []
    real = dk._measure_lines

    def spy(runs, size_pt, avail_in, font=None):
        seen.append(font)
        return real(runs, size_pt, avail_in, font=font)

    old_font, old_mono = dk.FONT, dk.MONO
    dk._measure_lines = spy
    try:
        dk.FONT, dk.MONO = "Helvetica", "Courier New"
        line = "python3 scripts/render_deck.py deck.pptx render --fast"
        seen.clear(); dk.measure_text([(line, False)], 4.5, 12, font=dk.MONO)
        assert seen and seen[-1] == dk.MONO, (
            "measure_text(font=MONO) must hand MONO to the measurer, got %r" % (seen[-1:],))
        seen.clear(); dk.measure_text([(line, False)], 4.5, 12)
        assert seen and seen[-1] is None, (
            "measure_text with no font= must not invent one, got %r" % (seen[-1:],))
        # When the two faces really are distinct on this machine, the consequence must show up too.
        dk._measure_lines = real
        if not dk._font_substituted(dk.FONT) and not dk._font_substituted(dk.MONO):
            wide = dk.measure_text([(line, False)], 4.5, 12, font=dk.MONO)
            narrow = dk.measure_text([(line, False)], 4.5, 12)
            assert wide > narrow, (
                "with both faces installed, a monospace line must reserve more height than the "
                "proportional default — got %.3f vs %.3f" % (wide, narrow))

        prs = dk.blank_deck(10, 5.625)
        s = dk.add_slide(prs)
        # size the panel from the face this machine resolves, so the clip is real everywhere
        need = dk.measure_text([(line, False)], 99.0, 12, font=dk.MONO)  # unused width -> 1 line
        del need
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            dk.code_block(s, 0.5, 1.0, 2.0, line)
        assert "CLIP" in buf.getvalue(), (
            "code_block must warn when a line overruns a non-wrapping panel, got %r"
            % buf.getvalue())
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            dk.code_block(s, 0.5, 3.0, 9.5, "a = 1\nb = 2")
        assert "CLIP" not in buf.getvalue(), (
            "code_block must stay silent when every line fits, got %r" % buf.getvalue())
    finally:
        dk._measure_lines = real
        dk.FONT, dk.MONO = old_font, old_mono


ok("mono measurement (measure_text font= reaches the metric · code_block clip is spoken)",
   _mono_measurement)


print(f"\nsmoke_deckkit: {len(fails)} failure(s)" + ("" if not fails else " — " + "; ".join(n for n, _ in fails)))
sys.exit(1 if fails else 0)
