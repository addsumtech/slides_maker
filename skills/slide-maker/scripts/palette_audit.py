#!/usr/bin/env python3
"""Resolve a deck's palette into FILL-only vs TEXT-safe tokens — once, before the build.

WHY THIS EXISTS. SKILL.md already states the rule: "a hue used as TEXT must itself clear >=4.5:1
on its background", so keep two tokens per accent — a bright fill and a darker text-safe twin.
The rule is correct and it is still easy to break, because the check is per-PAIR and a build
touches dozens of pairs. Measured on one real deck, the author declared the two-token rule in
the design plan and then violated it four separate times — a vivid ochre set as a tier label on
its own pale slab (2.34:1), coral emphasis text on a coral tint (4.19:1), a table's highlight
colour (4.19:1), and a muted grey used for real content on cream (4.26:1). None were reckless;
each was a pair the author simply was not thinking about while computing contrast ad-hoc for a
different pair. Every one surfaced at render time or in review, each costing a round.

A matrix is the fix. Computing all N x M pairs once costs nothing and turns "I remembered to
darken the coral" into a table you read. Print it at Step 2/3, paste the FILL/TEXT split into
the design plan, and build from the tokens it hands back.

    # explicit tokens
    python3 scripts/palette_audit.py --inks E2543A,D18A2E,1F5F63,20304A \\
                                     --grounds FAF3E4,FBE3DC,F7E7CE,FFFFFF

    # a soft-block scheme: the deck's lead colour, then one colour per kind of thing in the content
    python3 scripts/palette_audit.py --scheme E8862E,3B82C4,8B7FD0,5BAF6A

    # or pull every colour constant out of a deck's style module
    python3 scripts/palette_audit.py --from-style ~/Downloads/mydeck/style.py

Thresholds are WCAG: 4.5 body text · 3.0 large text (>=18pt, or >=14pt bold) · 3.0 non-text
marks (icon glyph on its tile, a symbol on a chip, an arrowhead on a band — WCAG 1.4.11).

Exit 0 when every pair the deck actually needs is resolvable, 1 when a token has no safe use.
"""
from __future__ import annotations

import argparse
import importlib.util
import re
import sys
from pathlib import Path

BODY, LARGE, MARK = 4.5, 3.0, 3.0


def _srgb(c: float) -> float:
    c /= 255.0
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def _lum(hexs: str) -> float:
    h = hexs.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * _srgb(r) + 0.7152 * _srgb(g) + 0.0722 * _srgb(b)


def ratio(a: str, b: str) -> float:
    la, lb = _lum(a), _lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def darken_to(ink: str, ground: str, target: float) -> str | None:
    """The nearest darker twin of `ink` that clears `target` on `ground`, hue preserved."""
    h = ink.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    for step in range(100, 14, -1):
        f = step / 100.0
        cand = "%02X%02X%02X" % (int(r * f), int(g * f), int(b * f))
        if ratio(cand, ground) >= target:
            return cand
    return None


def _norm(s: str) -> str | None:
    s = s.strip().lstrip("#").upper()
    return s if re.fullmatch(r"[0-9A-F]{6}", s) else None


def from_style(path: Path) -> tuple[list[str], list[str]]:
    """Every 6-hex colour constant in a style module, in declaration order.

    Grounds are guessed as the lightest third (a canvas/tint is what text sits ON) and inks as
    everything else — a guess the printed table makes obvious enough to correct by hand.
    """
    spec = importlib.util.spec_from_file_location("_style_probe", path)
    if not spec or not spec.loader:
        raise RuntimeError(f"cannot import {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["_style_probe"] = mod
    spec.loader.exec_module(mod)

    seen: dict[str, str] = {}
    for name in dir(mod):
        if name.startswith("_"):
            continue
        val = getattr(mod, name)
        for cand in ([val] if isinstance(val, str) else
                     list(val) if isinstance(val, (list, tuple)) else []):
            if isinstance(cand, str) and (hx := _norm(cand)):
                seen.setdefault(hx, name)
        if val.__class__.__name__ == "RGBColor":
            if hx := _norm(str(val)):
                seen.setdefault(hx, name)
    hexes = list(seen)
    if not hexes:
        raise RuntimeError(f"no colour constants found in {path}")
    light = sorted(hexes, key=_lum, reverse=True)
    n_ground = max(1, len(light) // 3)
    return [h for h in hexes if h not in light[:n_ground]], light[:n_ground]


def _oklch(L: float, C: float, h: float) -> str:
    """OKLCH -> hex; a chroma sRGB cannot show at this lightness is reduced until it can."""
    import math
    while True:
        a, b = C * math.cos(math.radians(h)), C * math.sin(math.radians(h))
        l, m, s = ((L + 0.3963377774 * a + 0.2158037573 * b) ** 3, (L - 0.1055613458 * a - 0.0638541728 * b) ** 3,
                   (L - 0.0894841775 * a - 1.2914855480 * b) ** 3)
        rgb = (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
               -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
               -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)
        if C <= 0 or all(-1e-4 <= v <= 1.0001 for v in rgb):
            break
        C = max(0.0, C - 0.004)
    enc = lambda v: 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055
    return "".join("%02X" % round(255 * enc(min(1.0, max(0.0, v)))) for v in rgb)


def _hue(hexs: str) -> tuple[float, float]:
    """(OKLCH hue in degrees, chroma) of a colour."""
    import math
    r, g, b = (_srgb(int(hexs[i:i + 2], 16)) for i in (0, 2, 4))
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    a = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    b2 = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    return math.degrees(math.atan2(b2, a)) % 360, math.hypot(a, b2)


def scheme(colours: list[str]) -> dict:
    """The first colour is the deck's LEAD, each further one a KIND of thing in the content; only their hues are used.

    Lightness and chroma are fixed per role, so any set of hues sits together at one strength: the lead's fill is the
    only strong one, the kinds are pale and equal. The ground stays neutral. A dark page is the ink itself used as a
    ground, so the dark pages belong to the light ones; a warm lead takes a slate ink (its own dark tone is brown)."""
    h0, c0 = _hue(colours[0])
    k0 = min(1.0, c0 / 0.05)                         # a grey lead gives a grey scheme
    hi = h0 if k0 == 1.0 and 140 <= h0 <= 330 else 260.0
    out = {"ground": "FFFFFF", "panel": _oklch(0.967, 0.006, hi), "context": _oklch(0.915, 0.012, hi),
           "line": _oklch(0.90, 0.012, hi), "ink": _oklch(0.285, 0.045, hi), "ink_soft": _oklch(0.52, 0.06, hi)}

    def darkest(target, on, chroma, h):              # the lightest tone of a hue that reaches `target` on `on`
        L = 0.80
        while L > 0.15 and ratio(_oklch(L, chroma, h), on) < target:
            L -= 0.005
        return _oklch(L, chroma, h)
    out["muted"] = darkest(4.6, out["panel"], 0.033, hi)
    wash = _oklch(0.965, 0.025 * k0, h0)
    # the strong pale tone sits lower for a cool hue (at 0.86 a blue is as faint as the kinds) and a green or teal needs
    # less chroma (at 0.105 it is neon)
    L, C = ((0.81, 0.11) if h0 < 45 or h0 > 340 else (0.862, 0.105) if h0 < 125 else (0.83, 0.085) if h0 < 215
            else (0.80, 0.095))
    out["lead"] = {"from": colours[0], "fill": _oklch(L, C * k0, h0), "wash": wash,
                   "field": _oklch(0.935, 0.045 * k0, h0), "mark": darkest(3.05, "FFFFFF", 0.15 * k0, h0),
                   "text": darkest(4.6, wash, 0.145 * k0, h0)}
    out["kinds"] = []
    for a in colours[1:]:
        h, c = _hue(a)
        k = min(1.0, c / 0.05)
        y = max(0.0, 1 - abs(h - 100) / 30)          # a yellow is only clean when it is lighter and fuller,
        v = max(0.0, 1 - abs(h - 300) / 35)          # a violet only separates from blue when it is a little deeper
        fill = _oklch(0.912 + 0.04 * y - 0.025 * v, (0.037 + 0.022 * y + 0.013 * v) * k, h)
        out["kinds"].append({"from": a, "fill": fill, "mark": darkest(3.05, "FFFFFF", 0.11 * k, h),
                             "disc": darkest(3.05, fill, 0.11 * k, h), "text": darkest(4.6, fill, 0.11 * k, h), "on_dark": _oklch(0.86 + 0.05 * y, (0.065 + 0.02 * y) * k, h)})
    return out


def print_scheme(colours: list[str]) -> None:
    s = scheme(colours)
    g, lead = s["ground"], s["lead"]
    print("SOFT-BLOCK SCHEME — neutral ground, one lead, a pale fill per kind of thing, dark ink")
    print("  ground  %s (or a barely warm paper) · panel %s · context bars %s · hairline %s" % (g, s["panel"], s["context"], s["line"]))
    print("  ink     %s (%.1f:1) — all titles and body, and the ground of EVERY dark page · muted text %s (%.1f:1) · quiet marks on dark %s"
          % (s["ink"], ratio(s["ink"], g), s["muted"], ratio(s["muted"], g), s["ink_soft"]))
    print("  LEAD    fill %s (also its tone on a dark page, %.1f:1) · row wash %s · page field %s · line/dot %s (%.1f:1) · words %s (%.1f:1)"
          % (lead["fill"], ratio(lead["fill"], s["ink"]), lead["wash"], lead["field"], lead["mark"], ratio(lead["mark"], g),
             lead["text"], ratio(lead["text"], g)))
    for n, u in enumerate(s["kinds"], 1):
        print("  kind %d  fill %s · icon disc on it %s · line/dot %s (%.1f:1) · words %s (%.1f:1) · on dark %s"
              % (n, u["fill"], u["disc"], u["mark"], ratio(u["mark"], g), u["text"], ratio(u["text"], g), u["on_dark"]))
    hues = [_hue(c)[0] for c in colours if _hue(c)[1] >= 0.03]
    if any(abs((a - b + 180) % 360 - 180) < 25 for i, a in enumerate(hues) for b in hues[:i]):
        print("  ⚠ two of these hues are under 25° apart and will read as one kind — move one")
    print("  The lead is what the deck is about and nothing else. A kind keeps its colour on every page; peers of one kind"
          "\n  share it. Blocks are flat fills with dark ink; a mark with no label in it takes the line/dot tone.")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--inks", help="comma-separated hex colours used as TEXT or as MARKS")
    ap.add_argument("--grounds", help="comma-separated hex colours text SITS ON")
    ap.add_argument("--from-style", dest="style", help="a deck style.py to read tokens from")
    ap.add_argument("--scheme", metavar="LEAD[,KIND...]",
                    help="print a soft-block scheme: the deck's lead colour, then one colour per kind of thing in it")
    a = ap.parse_args()

    if a.scheme:
        colours = [h for t in a.scheme.split(",") if (h := _norm(t))]
        if not colours:
            ap.error("--scheme needs one or more 6-digit hex colours")
        print_scheme(colours)
        return 0
    if a.style:
        try:
            inks, grounds = from_style(Path(a.style).expanduser())
        except Exception as e:
            print(f"NOT CHECKED — {e}", file=sys.stderr)
            return 2
        print(f"tokens read from {a.style}\n")
    elif a.inks and a.grounds:
        inks = [h for t in a.inks.split(",") if (h := _norm(t))]
        grounds = [h for t in a.grounds.split(",") if (h := _norm(t))]
    else:
        ap.error("give --inks and --grounds, --from-style, or --scheme")

    w = max(len(g) for g in grounds) + 2
    print("contrast matrix — ink (rows) on ground (columns)")
    print("  " + " " * 10 + "".join(f"{g:>{w}}" for g in grounds))
    for ink in inks:
        cells = []
        for g in grounds:
            r = ratio(ink, g)
            flag = " " if r >= BODY else ("*" if r >= LARGE else "!")
            cells.append(f"{r:>{w - 1}.2f}{flag}")
        print(f"  {ink:<10}" + "".join(cells))
    print("\n  blank = clears 4.5 (body text) · * = 3.0-4.5 (large/bold or a MARK only)"
          "\n  !     = under 3.0 — unusable as text or as a mark on that ground")

    print("\nresolved tokens — use the FILL value for shapes, the TEXT value for any run")
    unusable = 0
    for ink in inks:
        worst_g = min(grounds, key=lambda g: ratio(ink, g))
        r = ratio(ink, worst_g)
        if r >= BODY:
            print(f"  {ink}  FILL + TEXT anywhere        (worst pair {r:.2f} on {worst_g})")
            continue
        fixes = []
        for g in grounds:
            if ratio(ink, g) < BODY:
                tw = darken_to(ink, g, BODY)
                fixes.append(f"on {g} -> {tw} ({ratio(tw, g):.2f})" if tw else f"on {g} -> none")
        ok_as_mark = all(ratio(ink, g) >= MARK for g in grounds)
        role = "FILL only" + ("" if ok_as_mark else "; NOT even a mark on every ground")
        if not ok_as_mark:
            unusable += 1
        print(f"  {ink}  {role}")
        for f in fixes:
            print(f"      TEXT twin {f}")
    # The colour-vision report runs BEFORE any early return. A palette with a contrast problem is
    # exactly the palette about to be reworked, which is the moment its CVD behaviour is cheapest
    # to fix — reporting one and swallowing the other would send the author back twice.
    hits = cvd_collisions([c.upper() if c.startswith("#") else "#" + c.upper()
                           for c in dict.fromkeys(inks)])
    common = [h for h in hits if h[0] in CVD_COMMON]
    rare = [h for h in hits if h[0] not in CVD_COMMON]
    if common:
        print("\nCOLOUR VISION — {} pair(s) distinct to you that lose their distinction for a "
              "red-green colour vision deficiency (~8% of men, ~0.5% of women):".format(len(common)))
        for kind, a, b, _d, share in common[:8]:
            print("  {:<13} {} vs {}  ->  {} vs {}   ({:.0%} of the separation left)".format(
                kind, a, b, simulate(a, kind), simulate(b, kind), share))
        print("  This matters only where the two carry MEANING — a series, a status, a legend. "
              "Where they do, separate them by LIGHTNESS or by shape/label as well as hue, or "
              "take the categorical set from deckkit.OKABE_ITO, which is built for this.")
    else:
        print("\nCOLOUR VISION: every pair keeps its distinction under deuteranopia and "
              "protanopia (~8% of men).")
    if rare:
        print("  [--] {} pair(s) also collapse under TRITANOPIA, which is rarer than 1 in 10,000 "
              "and not sex-linked: {}. Worth knowing, not usually worth redesigning for — "
              "Okabe-Ito itself collides here.".format(
                  len(rare), ", ".join("{}/{}".format(a, b) for _k, a, b, _d, _s in rare[:4])))
    if unusable:
        print(f"\n{unusable} token(s) fall under 3.0 somewhere they are used — pick a different "
              f"ground for them, or a different hue.")
        return 1
    print("\nevery token has a stated role. Paste the FILL/TEXT split into the design plan.")
    return 0


# ── COLOUR VISION: the palette that separates for you and collapses for 1 reader in 12 ────────
# `deckkit.OKABE_ITO` has been offered as "the colour-blind-safe categorical fallback" since it was
# added, and `references/data-viz.md` recommends it — but nothing ever CHECKED a palette, so the
# recommendation only helped the author who already remembered it. Contrast and CVD are different
# questions and a palette can pass one while failing the other: two hues at very different
# lightness always clear a contrast ratio and can still be the same colour to a deuteranope.
#
# Roughly 8% of men and 0.5% of women have some colour vision deficiency, so on a room of forty
# this is not an edge case — it is most rooms. The simulation is Brettel/Viénot-style: convert to
# linear RGB, project onto the dichromat's plane, convert back.
# The simulation is Viénot–Brettel–Mollon (1999): sRGB -> linear -> LMS cone response -> project
# onto the plane the missing cone leaves -> back. Doing it in LMS is not pedantry. The first
# version of this used the widely-copied 3x3 "RGB-space" matrices instead, and it was WRONG in a
# way that passes a casual look: greys and white came back unchanged, so it seemed fine, while pure
# green under deuteranopia came out PINK-GREY (#A59595) when a deuteranope in fact sees it as
# yellow. A wrong simulation is worse than none — it would have cleared palettes that collapse and
# flagged palettes that do not.
_RGB2LMS = ((17.8824, 43.5161, 4.11935),
            (3.45565, 27.1554, 3.86714),
            (0.0299566, 0.184309, 1.46709))
_LMS2RGB = ((0.0809444479, -0.130504409, 0.116721066),
            (-0.0102485335, 0.0540193266, -0.113614708),
            (-0.000365296938, -0.00412161469, 0.693511405))
# Each dichromacy replaces the missing cone's response with a linear function of the other two.
_CVD = {
    "deuteranopia": ("M", (0.494207, 0.0, 1.24827)),     # ~6% of men — the common one
    "protanopia":   ("L", (0.0, 2.02344, -2.52581)),     # ~2% of men
    "tritanopia":   ("S", (-0.395913, 0.801109, 0.0)),   # rare, and not sex-linked
}


def _mul(m, v):
    return [sum(m[r][i] * v[i] for i in range(3)) for r in range(3)]


def _srgb_to_linear(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _linear_to_srgb(c):
    c = max(0.0, min(1.0, c))
    v = 12.92 * c if c <= 0.0031308 else 1.055 * (c ** (1 / 2.4)) - 0.055
    return int(round(max(0.0, min(1.0, v)) * 255))


def simulate(hexstr, kind):
    """`hexstr` as a viewer with `kind` sees it, returned as #RRGGBB.

    This is a public entry point — a build script or another runtime may call it directly — so a
    malformed colour fails with a sentence rather than `invalid literal for int() with base 16`.
    """
    h = str(hexstr).strip().lstrip("#")
    if len(h) == 3:                                # #abc is a legal CSS shorthand people do type
        h = "".join(c * 2 for c in h)
    if len(h) != 6 or any(c not in "0123456789abcdefABCDEF" for c in h):
        raise ValueError("simulate: {!r} is not a hex colour — expected #RRGGBB (or #RGB)"
                         .format(hexstr))
    if kind not in _CVD:
        raise ValueError("simulate: unknown deficiency {!r} — known: {}"
                         .format(kind, ", ".join(sorted(_CVD))))
    lin = [_srgb_to_linear(int(h[i:i + 2], 16)) for i in (0, 2, 4)]
    lms = _mul(_RGB2LMS, lin)
    missing, coef = _CVD[kind]
    idx = {"L": 0, "M": 1, "S": 2}[missing]
    lms[idx] = sum(coef[i] * lms[i] for i in range(3))
    return "#%02X%02X%02X" % tuple(_linear_to_srgb(v) for v in _mul(_LMS2RGB, lms))


def _dist(a, b):
    """Redmean distance — the same approximation check_register_pixels uses, for one answer."""
    ra = [int(a.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    rb = [int(b.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    rm = (ra[0] + rb[0]) / 2.0
    dr, dg, db = ra[0] - rb[0], ra[1] - rb[1], ra[2] - rb[2]
    return ((2 + rm / 256.0) * dr * dr + 4 * dg * dg + (2 + (255 - rm) / 256.0) * db * db) ** 0.5


# The bar is ABSOLUTE distance after simulation — "how different are these two to that viewer" —
# not how much the pair CHANGED. The first version used the change ratio and it could not do the
# job: Okabe-Ito's worst common-CVD pair keeps 22% of its separation and the classic red/green
# mistake keeps 16%, so any ratio cut sits in a 6-point gap and would flag the palette this skill
# recommends. Measured in absolute terms the two populations are properly apart, because a pair can
# change a great deal and still be perfectly distinct:
#
#     Okabe-Ito, worst pair under deuteranopia/protanopia   68   (#0072B2 vs #CC79A7)
#     matplotlib red/green                                  56
#     lightness-matched red/green                           34
#
# 60 sits in that gap. A palette BUILT for colour-universal design has to pass, or the check
# teaches people to ignore it.
CVD_MIN = 60.0         # below this, the pair has stopped being two colours for that viewer
CVD_SAME = 26.0        # a pair already this close to everyone is the author's decision, not a finding
# Prevalence, because a finding should be weighted by how many people it reaches. Red-green
# deficiency is ~8% of men and ~0.5% of women; tritanopia is rarer than 1 in 10,000 and not
# sex-linked. They are reported separately rather than summed: Okabe-Ito — built for
# colour-universal design — DOES collide under tritanopia (its vermillion and reddish-purple both
# land near #A8A800), and a check that called that palette unsafe would be training people to
# dismiss it.
CVD_COMMON = ("deuteranopia", "protanopia")


def cvd_collisions(colours, floor=CVD_MIN, same=CVD_SAME):
    """[(kind, a, b, distance, share_kept)] for pairs that stop being two colours under a CVD.

    Only pairs DISTINCT to a trichromat are considered — two colours already alike are the author's
    decision, not an accessibility finding.
    """
    out = []
    for kind in _CVD:
        for i, a in enumerate(colours):
            for b in colours[i + 1:]:
                base = _dist(a, b)
                if base <= same:
                    continue
                d = _dist(simulate(a, kind), simulate(b, kind))
                if d < floor:
                    out.append((kind, a, b, d, d / base if base else 1.0))
    return sorted(out, key=lambda r: r[3])


try:                                            # console safety: a legacy code page must
    from _console import safe_stdio             # degrade a tick, never kill the report
    safe_stdio()
except Exception:
    pass


if __name__ == "__main__":
    sys.exit(main())
