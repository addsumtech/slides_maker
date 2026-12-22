#!/usr/bin/env python3
"""sci_figs: scientific figures that are computed or constructed, never drawn to look right.

Each check pins a claim the module makes about its picture — the property an expert in the room would
check first — so a change that keeps the code running but makes the picture false fails here.
"""
from __future__ import annotations

import _hermetic  # noqa: F401,E402 — never read the user's own taste.md / taste ledger
import contextlib
import io
import math
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import numpy as np  # noqa: E402
import deckkit as dk  # noqa: E402
import designed_charts as dc  # noqa: E402
import sci_figs as sf  # noqa: E402
import sigs  # noqa: E402

passed, fails = [], []


def check(cond, msg):
    (passed if cond else fails).append(msg)


def raises(fn, needle, msg):
    try:
        fn()
    except (ValueError, AssertionError) as e:
        check(needle in str(e), "{} (raised, but said: {})".format(msg, e))
        return
    check(False, msg + " (did not raise)")


TMP = Path(tempfile.mkdtemp(prefix="scifigs_"))
SNAP = dk._state_snapshot()


def lint(prs):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        dk.lint_layout(prs)
    return f.getvalue()


# ── imaging & signal ───────────────────────────────────────────────────────────────────────────────
P = sf.shepp_logan(256)
row = lambda yv: int(round((1 - yv) / 2 * 255))          # y = +1 is row 0 (the top of the head)
col = lambda xv: int(round((xv + 1) / 2 * 255))
check(P.shape == (256, 256) and P.min() >= 0 and abs(P.max() - 1.0) < 1e-9, "phantom: 256², values 0..1")
check(abs(P[row(0.35), col(0)] - 0.3) < 1e-6 and abs(P[row(-0.35), col(0)] - 0.2) < 1e-6,
      "phantom: the y=+0.35 ellipse is in the UPPER half (row 0 = top), as in Toft's table")
K = np.abs(sf._fft2c(P))
check(np.unravel_index(np.argmax(K), K.shape) == (128, 128), "k-space: the DC term sits at the centre")

for pat in sf._PATTERNS:
    m = sf.sampling_mask(256, pat, 4)
    check(m.dtype == bool and m[128, 128], "mask {}: samples the k-space centre".format(pat))
m = sf.sampling_mask(256, "random", 4)
check(abs(m.size / m.sum() - 4.0) < 0.05, "mask random: achieved R equals the requested R")
m = sf.sampling_mask(256, "cartesian", 4)
check(all(m[r].all() for r in range(0, 256, 4)) and m.sum(axis=1).min() in (0, 256),
      "mask cartesian: every 4th phase-encode row, whole rows only")
check(m.size / m.sum() < 4.0, "mask cartesian: the ACS band makes the achieved R lower than nominal")
raises(lambda: sf.sampling_mask(64, "poisson", 4), "pattern must be one of", "mask: unknown pattern refused")
raises(lambda: sf.sampling_mask(64, "random", 0.5), "accel must be >= 1", "mask: R < 1 refused")

for f, fs in ((7, 8), (9, 4), (5, 6), (13, 10)):
    fa = sf.alias_of(f, fs)
    t = np.arange(0, 2, 1 / fs)
    check(np.allclose(np.sin(2 * np.pi * f * t), np.sin(2 * np.pi * fa * t), atol=1e-9) and abs(fa) <= fs / 2,
          "alias {} Hz @ {} Hz: passes through every sample and lies within ±fs/2".format(f, fs))
raises(lambda: sf.aliasing_1d(str(TMP / "a.png"), 3, 8), "Nyquist", "aliasing: sampling above Nyquist refused")

S = sf.coil_maps(64, 8)
check(S.shape == (8, 64, 64) and np.iscomplexobj(S), "coil maps: one complex map per coil")
check(int(np.argmax(np.abs(S[0])[32])) > 48, "coil 1 sits at angle 0 (the right): brightest on the right")

for kind in ("gre", "se"):
    out = TMP / "{}.png".format(kind)
    sf.pulse_sequence(str(out), kind)
    check(out.exists(), "pulse sequence {}: draws (its gradient-balance assertion held)".format(kind))
raises(lambda: sf.pulse_sequence(str(TMP / "x.png"), "gre", te=1.0), "too short", "pulse: a TE too short is refused")
raises(lambda: sf.pulse_sequence(str(TMP / "x.png"), "epi"), "'gre' or 'se'", "pulse: unknown kind refused")

# ── statistics & optimisation ──────────────────────────────────────────────────────────────────────
check(abs(sf._quantile(sf._norm_cdf, 0.975) - 1.959964) < 1e-5, "normal 97.5% quantile = 1.95996")
for df, q in ((1, 12.706205), (5, 2.570582), (12, 2.178813), (30, 2.042272)):
    got = sf._quantile(lambda x, d=df: sf._t_cdf(x, d), 0.975)
    check(abs(got - q) < 1e-4, "t({}) 97.5% quantile = {} (got {:.6f})".format(df, q, got))
check(abs(sf._t_cdf(-2.0, 7) + sf._t_cdf(2.0, 7) - 1) < 1e-12, "t CDF is symmetric")
raises(lambda: sf.test_statistic(str(TMP / "x.png"), 1.0, tails="both"), "tails is", "test: unknown tails refused")

rows = sf.ci_intervals(n_intervals=20, level=0.95)
misses = sum(not (lo <= 0 <= hi) for _, lo, hi in rows)
check(misses == 1, "CI coverage default: a TYPICAL draw (1 miss in 20 at 95%), got {}".format(misses))
check(all(lo < m < hi for m, lo, hi in rows), "CI coverage: every interval contains its own sample mean")
rows = sf.ci_intervals(n_intervals=40, level=0.9, seed=3)
check(len(rows) == 40, "CI coverage: a fixed seed draws exactly what was asked")

degs, b2, var, tot = sf.bias_variance_curve(n_sets=120)
best = int(degs[int(np.argmin(tot))])
check(b2[0] > 10 * b2[4] and var[-1] > var[0] and 2 <= best <= 6,
      "bias-variance: bias falls, variance rises, the error minimum is interior (degree {})".format(best))
check(np.allclose(tot, b2 + var + 0.09), "bias-variance: error = bias² + variance + σ²")

g = lambda x, y: (x, 25 * y)
path, div = sf.run_optimizer(g, (-4.5, 1.5), "gd", 0.07, 150)
check(not div and np.hypot(*path[-1]) < 0.05, "GD at lr 0.07 < 2/L converges on the κ=25 bowl")
path, div = sf.run_optimizer(g, (-4.5, 1.5), "gd", 0.1, 150)
check(div, "GD at lr 0.1 > 2/L = 0.08 is flagged as diverged, not dropped")
f_r, g_r = sf._SURFACES["rosenbrock"][0], sf._SURFACES["rosenbrock"][1]
path, div = sf.run_optimizer(g_r, (-1.2, 1.0), "adam", 0.02, 3000)
check(not div and np.hypot(path[-1][0] - 1, path[-1][1] - 1) < 0.01, "Adam reaches the Rosenbrock minimum (1, 1)")
for name, (f_, g_, box, st, minima) in sf._SURFACES.items():
    for mx, my in minima:
        gx, gy = g_(mx, my)
        check(math.hypot(gx, gy) < 1e-3, "{}: the marked minimum ({}, {}) has zero gradient".format(name, mx, my))

# every computed recipe writes a transparent PNG; a Chinese label set renders in a CJK face passed as font=
# (as for designed_charts: matplotlib does not fall back from the Latin face per glyph, and _save refuses tofu)
CJK = (dc._available_cjk() or [None])[0]
if CJK is None:
    print("  skip  no CJK font installed — the Chinese-label render is not exercised here")
raises(lambda: sf.kspace_pair(str(TMP / "t.png"), image=np.full((32, 32), np.nan)), "NaN",
       "an image with NaN is refused, not drawn as a blank figure")
raises(lambda: sf.test_statistic(str(TMP / "t.png"), float("nan")), "finite",
       "a NaN statistic is refused")
raises(lambda: sf.kspace_pair(str(TMP / "t.png"), labels={"image": "image \u0378"}), "tofu",
       "a label no font can draw (an unassigned codepoint) is refused, not shipped as tofu")
for fn in ((lambda o: sf.kspace_pair(o, labels={"image": "图像", "kspace": "k 空间"}, font=CJK)) if CJK else
           (lambda o: sf.kspace_pair(o)),
           lambda o: sf.undersampling(o, "radial", 4), lambda o: sf.aliasing_1d(o),
           lambda o: sf.coil_sensitivity(o, 4), lambda o: sf.test_statistic(o, -2.5, df=8, tails="less"),
           lambda o: sf.ci_coverage(o), lambda o: sf.bias_variance(o, n_sets=60),
           lambda o: sf.optimizer_paths(o, "himmelblau")):
    out = TMP / "c.png"
    if out.exists():
        out.unlink()
    fn(str(out))
    from PIL import Image
    with Image.open(out) as im:
        check(im.mode == "RGBA" and im.getextrema()[3][0] == 0, "computed figure: a transparent PNG ({})".format(
            fn.__code__.co_consts))
raises(lambda: sf.kspace_pair(str(TMP / "x.png"), labels={"title": "x"}), "unknown label key",
       "labels: an unknown key is refused, not ignored")


# ── constructed: native diagrams ───────────────────────────────────────────────────────────────────
def deck():
    dk._state_restore(SNAP)
    p = dk.blank_deck(13.333, 7.5)
    return p, dk.add_slide(p)


p, s = deck()
U = sf.encoder_decoder(s, 0.6, 1.2, 12.1, 5.6)
enc, dec = U["encoder"], U["decoder"]
check(all(abs((e[1] + e[3] / 2) - (d[1] + d[3] / 2)) < 1e-9 for e, d in zip(enc, dec)),
      "U-Net: each skip joins an encoder and decoder block on the SAME level")
check(all(a[3] > b[3] for a, b in zip(enc, enc[1:])) and all(a[2] < b[2] for a, b in zip(enc, enc[1:])),
      "U-Net: deeper = shorter (coarser) and wider (more channels)")
check("✓ no layout faults" in lint(p), "U-Net: lint clean\n" + lint(p)[-400:])

p, s = deck()
R = sf.cnn_pipeline(s, 0.6, 1.4, 12.1, 4.6, [("in", 224, 3), ("c1", 112, 64), ("c2", 7, 512)], head="fc")
check(R[0][3] > R[1][3] > R[2][3] and R[2][3] >= 0.15 * R[0][3] - 1e-9, "CNN: height tracks spatial size, floored")
check("✓ no layout faults" in lint(p), "CNN: lint clean")

for kind, norm in (("encoder", "post"), ("decoder", "post"), ("encoder", "pre"), ("decoder", "pre")):
    p, s = deck()
    T = sf.transformer_block(s, 3.0, 1.1, 7.0, 5.8, kind, norm=norm)
    roles = [r for r, _ in T][1:-1]
    expect = {("encoder", "post"): ["mha", "addnorm", "ffn", "addnorm"],
              ("decoder", "post"): ["masked", "addnorm", "cross", "addnorm", "ffn", "addnorm"],
              ("encoder", "pre"): ["norm", "mha", "add", "norm", "ffn", "add"],
              ("decoder", "pre"): ["norm", "masked", "add", "norm", "cross", "add", "norm", "ffn", "add"]}[(kind, norm)]
    check(roles == expect, "transformer {} {}-LN: sublayer order bottom→top {}".format(kind, norm, roles))
    ys = [r[1] for _, r in T]
    check(all(a > b for a, b in zip(ys, ys[1:])), "transformer {} {}: stacked bottom to top".format(kind, norm))
    out = lint(p)
    check("✓ no layout faults" in out, "transformer {} {}: lint clean (repeated labels are tagged)\n{}".format(
        kind, norm, out[-300:]))

p, s = deck()
N = sf.unrolled_network(s, 0.6, 1.4, 12.1, 4.5, iterations=10)
check(len(N["iterations"]) == 3, "unrolled K=10: iterations 1, 2 and 10 drawn, the rest elided")
texts = " ".join(sh.text_frame.text for sh in s.shapes if getattr(sh, "has_text_frame", False))
check("iteration 10" in texts and "iteration 3" not in texts and "x10" in texts, "unrolled: real indices kept")
check("✓ no layout faults" in lint(p), "unrolled: lint clean")
p, s = deck()
N = sf.unrolled_network(s, 0.6, 1.4, 12.1, 4.5, iterations=2, shared=False)
texts = " ".join(sh.text_frame.text for sh in s.shapes if getattr(sh, "has_text_frame", False))
check(len(N["iterations"]) == 2 and "θ1" in texts and "θ2" in texts, "unrolled shared=False: per-iteration θ")
raises(lambda: sf.unrolled_network(deck()[1], 0.5, 1, 3.0, 4, iterations=5), "too narrow",
       "unrolled: a region too narrow to read is refused")

p, s = deck()
G = sf.graph(s, 0.6, 1.3, 12.1, 5.5, list("PQRST"), [("P", "Q"), ("Q", "R"), ("R", "S"), ("S", "T"), ("P", "S", "skip")])
cy = {v: r[1] + r[3] / 2 for v, r in G.items()}
check(max(cy.values()) - min(cy.values()) < 1e-6, "layered graph: a chain with a skip edge stays one straight row")
xs = [G[v][0] for v in "PQRST"]
check(xs == sorted(xs), "layered graph: layers run left to right in edge order")
check("✓ no layout faults" in lint(p), "layered graph: lint clean")
p, s = deck()
chain = ["load", "clean", "features", "train", "evaluate", "deploy", "monitor"]
G = sf.graph(s, 0.6, 1.3, 12.1, 5.5, chain,
             [(a, b) for a, b in zip(chain, chain[1:])] + [("monitor", "train", "retrain"), ("clean", "evaluate"),
                                                         ("load", "features")])
cy = {v: G[v][1] + G[v][3] / 2 for v in chain}
check(max(cy.values()) - min(cy.values()) < 0.01,
      "layered graph: long edges and a cycle bend AROUND the chain, the chain stays straight {}".format(cy))
check("✓ no layout faults" in lint(p), "layered graph with long edges: lint clean")
p, s = deck()
G = sf.graph(s, 0.6, 1.3, 12.1, 5.5, ["a", "b", "c"], [("a", "b"), ("b", "c"), ("c", "a")])
check(len(G) == 3 and G["a"][0] < G["b"][0] < G["c"][0], "layered graph: a cycle still lays out")
p, s = deck()
G = sf.graph(s, 0.6, 1.3, 12.1, 5.5, ["data", "tok", "model", "opt", "trainer"],
             [("data", "tok"), ("tok", "model"), ("model", "trainer"), ("opt", "trainer")], direction="TB")
check(G["opt"][1] == G["model"][1], "layered graph: a late source sits one layer before its target")
ids_, lab_, E_ = sf._norm_graph(["data", "tok", "model", "opt", "trainer", "ckpt", "eval"],
                                 [("data", "tok"), ("tok", "model"), ("model", "trainer"), ("opt", "trainer"),
                                  ("trainer", "ckpt"), ("ckpt", "eval"), ("data", "eval")])
lay_, dag_, _ = sf._layers(ids_, E_)
rows_, paths_ = sf._order_layers(ids_, lay_, dag_)
pos_ = sf._assign_across(rows_, paths_)
lanes = [{round(pos_[d], 6) for d in ch[1:-1]} for ch in paths_.values() if len(ch) > 3]
check(lanes and all(len(l_) == 1 for l_ in lanes), "layered graph: a long edge runs in ONE lane, no per-layer wiggle")
for layout in ("force", "circular"):
    p, s = deck()
    G = sf.graph(s, 0.6, 1.3, 12.1, 5.5, list("ABCDEFGH"),
                 [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A"), ("E", "F"), ("F", "G"), ("G", "H"), ("A", "E")],
                 layout=layout, directed=False)
    rs_ = list(G.values())
    ok = all(not (abs(a[0] - b[0]) < a[2] and abs(a[1] - b[1]) < a[3]) for i, a in enumerate(rs_) for b in rs_[i + 1:])
    inside = all(r[0] >= 0.6 - 1e-6 and r[0] + r[2] <= 12.7 + 1e-6 and r[1] >= 1.3 - 1e-6 and r[1] + r[3] <= 6.8 + 1e-6
                 for r in rs_)
    check(ok and inside, "{} graph: no two nodes overlap, all inside the region".format(layout))
    check("✓ no layout faults" in lint(p), "{} graph: lint clean".format(layout))
raises(lambda: sf.graph(deck()[1], 0, 0, 5, 5, ["a", "a"], []), "duplicate", "graph: duplicate id refused")
raises(lambda: sf.graph(deck()[1], 0, 0, 5, 5, ["a", "b"], [("a", "a")]), "self-loop", "graph: self-loop refused")
raises(lambda: sf.graph(deck()[1], 0, 0, 5, 5, ["a", "b"], [("a", "z")]), "unknown node", "graph: unknown node refused")
raises(lambda: sf.graph(deck()[1], 0, 0, 1.5, 1.0, list("ABCDEF"), [("A", "B")], layout="circular"), "overlap",
       "graph: nodes that would overlap are refused")

# ── the lint changes this module needed ───────────────────────────────────────────────────────────
p, s = deck()
for i in range(2):
    dk.text(s, 1, 1 + i, 5, 0.5, [[("Multi-Head Attention", 14, dk.DEEP, True, False)]])
check("DUPLICATE_TEXT" in lint(p), "DUPLICATE_TEXT still fires on an untagged repeat")
p, s = deck()
for i in range(2):
    dk.text(s, 1, 1 + i, 5, 0.5, [[("Multi-Head Attention", 14, dk.DEEP, True, False)]]).name = dk.REPEAT_TAG
check("DUPLICATE_TEXT" not in lint(p), "DUPLICATE_TEXT skips a structural repeat (REPEAT_TAG)")
p, s = deck()
dk.box(s, 0.8, 0.6, 11.7, 6.3, fill=dk.WHITE, line=dk.MUTE)               # a panel under the whole diagram
dk.flow_chain(s, 1.5, 3.0, 10.0, 1.0, ["a", "b", "c"])
check("CONNECTOR_IN_BOX" not in lint(p), "CONNECTOR_IN_BOX: a line lying wholly on a panel is not 'in' it")
p, s = deck()
dk.box(s, 0.8, 0.6, 11.7, 6.3, fill=dk.WHITE, line=dk.MUTE)
hub = (2.0, 2.0, 2.4, 1.6)
dk.box(s, *hub, fill=dk.TINT, line=dk.BLUE)
dk.connector(s, (hub[0] + hub[2] / 2, hub[1] + hub[3] / 2), (8.0, 3.0))   # out of the hub's centre, on top
check("CONNECTOR_IN_BOX" in lint(p), "CONNECTOR_IN_BOX: a spoke from a hub's centre is still caught on a panel")

# ── language decks: theme read at call time, placed scaffolds lint-clean ──────────────────────────
import visual_languages as vl  # noqa: E402
for L, W, H in (("chalkboard", 13.333, 7.5), ("interface", 13.333, 7.5), ("airmail", 7.5, 10.0)):
    for name in ("encoder_decoder", "transformer_block", "unrolled_network", "graph", "cnn_pipeline", "undersampling"):
        dk._state_restore(SNAP)
        pp = dk.blank_deck(W, H)
        cwd = os.getcwd()
        try:
            os.chdir(TMP)
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                exec(compile(sigs.placed_example(name, L), name, "exec"), {"dk": dk, "dc": dc, "prs": pp})
        except Exception as e:
            check(False, "{} {}x{} {}: builds ({}: {})".format(L, W, H, name, type(e).__name__, e))
            continue
        finally:
            os.chdir(cwd)
        out = lint(pp)
        check("✗" not in out, "{} {}x{} {}: no critical lint finding\n{}".format(L, W, H, name, out[-400:]))
dk._state_restore(SNAP)
pp = dk.blank_deck(13.333, 7.5)
with contextlib.redirect_stdout(io.StringIO()):
    k = vl.use("chalkboard", pp, ground="slate")
s = k.new_slide()
GR = sf.graph(s, 0.8, 1.2, 11, 5, ["a", "b"], [("a", "b")])
card = dk._as_rgb(dk._th("card", dk.WHITE))
at = {(round(r[0], 3), round(r[1], 3)) for r in GR.values()}
fills = [sh.fill.fore_color.rgb for sh in s.shapes if sh.shape_type == 1 and not sh.text_frame.text
         and (round(sh.left / 914400, 3), round(sh.top / 914400, 3)) in at]
check(card != dk.WHITE and len(fills) == 2 and all(f_ == card for f_ in fills),
      "graph nodes take the language's card colour, not white (card {}, fills {})".format(card, fills))
dk._state_restore(SNAP)

# ── registration ──────────────────────────────────────────────────────────────────────────────────
check("sci_figs" in sigs.MODULES and sigs._PREFIX.get("sf") == "sci_figs", "sigs: sci_figs registered, prefix sf")
for name in ("kspace_pair", "undersampling", "aliasing_1d", "coil_sensitivity", "pulse_sequence", "test_statistic",
             "ci_coverage", "bias_variance", "optimizer_paths", "encoder_decoder", "cnn_pipeline",
             "transformer_block", "unrolled_network", "graph"):
    check(name in sigs.EXAMPLES and sigs._guarantee(name), "sigs: {} has a scaffold and a guarantee".format(name))

for m in passed:
    print("  ok   " + m.splitlines()[0])
for m in fails:
    print("  FAIL " + m)
print("\n{} passed, {} failed".format(len(passed), len(fails)))
sys.exit(1 if fails else 0)
