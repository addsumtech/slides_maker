#!/usr/bin/env python3
"""Component audit — did this deck hand-roll a form the library already implements?

WHY THIS EXISTS, measured: across three delivered decks (45 slides) the build scripts reached for
**3 of deckkit's 59 form components**. Everything else was composed from raw `box` + `text`. That is
not a style complaint — a hand-rolled form re-introduces the exact geometry bugs the component was
written to fix (a baseline hardcoded short of the last bar; a value label floating off the bar's
centerline; a segmented band whose parts do not sum; a timeline whose end caption drifts off its dot).
SKILL.md has said "when a COMPONENT exists for the form, BUILD that component" since forever — as
PROSE, with no gate. It was violated dozens of times and detected zero times.

WHY IT IS ADVISORY, NOT A BLOCKER — and this is a deliberate design decision, not timidity:
geometry alone CANNOT distinguish a lazy hand-roll from a deliberate bespoke composition, and the
deliberate one is the *signature move* — the single thing that makes a deck not-a-template. A gate
that blocked on "you hand-rolled a bar row" would delete the best page of the deck that motivated
it. So this tool reports and directs attention; it never vetoes. What it CAN state as fact is the
usage ratio and the specific component whose geometry the cluster matches.

CLI:  python3 component_audit.py <build_script.py> [<deck.pptx>] [--json]
Exit: 0 = nothing to report · 2 = at least one cluster matches an unused component (advisory).
"""
import argparse
import ast
import json
import os
import re
import sys

# EMITTERS — components that actually DRAW rect geometry, so their own output could be mistaken
# for a hand-roll and must suppress a report. This list has been wrong twice in two consecutive
# edits (columns() returns rects and draws nothing; table() emits a GraphicFrame) and each time it
# silently killed real detections deck-wide, so it is now DERIVED from deckkit's source instead of
# hand-kept. A component that only returns geometry, or only adds a table/chart/picture frame, can
# never be the source of a loose-rect cluster and must never suppress one.
def _emitting_components():
    import re
    try:
        src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "deckkit.py"),
                   encoding="utf-8").read()
    except OSError:
        return set()
    out = set()
    for m in re.finditer(r"^def ([a-z][a-z0-9_]*)\(", src, re.M):
        name, start = m.group(1), m.start()
        nxt = re.search(r"^def ", src[start + 4:], re.M)
        body = src[start: start + 4 + (nxt.start() if nxt else len(src) - start)]
        if re.search(r"\b(box|_flat|add_shape|node|icon_tile|build_freeform|_iso_poly|iso_prism)\s*\(", body):
            out.add(name)
    return out


_DRAWS_RECTS = _emitting_components()

# EMITTERS must be the intersection of "draws rects" and "is a FORM component". The derivation
# alone returns 74 names because the PRIMITIVES (box, chip, arrow, bullet, icon_tile) draw rects
# too — and every deck calls dk.box(), so using the raw set suppressed 29 of 36 real decks, which
# is worse than the bug it replaced. Calling box() IS the hand-rolling; it can never excuse it.
# Populated after FORM_GUARANTEE is defined (see below).
EMITTERS = set()

# form components + the concrete guarantee each one gives that a hand-roll does not
FORM_GUARANTEE = {
    "photo_backdrop": "the content panel is placed where the image MEASURES calmest, and the ink is resolved against the panel rather than against the photograph",
    "sankey": "ribbon width strictly proportional to value on ONE deck-wide scale",
    "venn": "zone labels placed and SIZED from each region's own geometry",
    "native_chart": "a real editable chart; axis derived from the data, non-Latin labels render",
    "segmented_bar": "parts are normalised to sum, and each segment's label is fitted to its width",
    "unit_grid": "square cells sized to fit w x h, a countable row length, and a mandatory unit label",
    "meter_bar": "the value label is centered ON the bar's centerline by construction",
    "stat_row": "even column pitch and one baseline for every figure",
    "scorecard": "equal tiles with one hero, from the region — not a hand-picked pitch",
    "timeline": "end markers are inset so the first/last caption stays co-centred with its dot",
    "step_list": "numbered steps with a derived pitch; no stranded gap under the header",
    "tier_stack": "one taper (funnel/pyramid) sized from the values, not clamped by a min-size floor",
    "dot_strip": "even spacing with the end dots inset",
    "eval_matrix": "options x criteria with fitted glyph cells",
    "heat_matrix": "one colour scale bound to the value range",
    "leaderboard": "ranked rows keyed to a chart, with one highlight",
    "table": "header/rule/highlight styling and column widths that respect the content",
    "org_tree": "centroid parents and a horizontal bus; raises when it cannot fit legibly",
    "position_map": "labelled 2-D positions with anti-collision labels",
    "small_multiples": "every panel pinned to ONE shared value axis",
    "image_grid": ("every label placed from the image's REAL rect, and ONE aspect ratio for the "
                   "whole grid — so no cell is letterboxed or cropped"),
    "iso_bars": "a FAITHFUL 2.5D bar chart — height linear in the value, zero-based",
    "iso_stack": "an isometric layered stack with labels aligned to each slab",
    "iso_prism": "one extruded isometric block with fixed one-light-source face shading",
    # 🔴 This dict is deckkit SLIDE-DRAWING forms only — the `designed_charts` recipes (waterfall,
    # distribution, marimekko, radar, and the clinical forest/KM/Bland-Altman/ROC) are deliberately
    # NOT here. They write a PNG rather than drawing on a slide, so there is nothing for the
    # cluster detector to match them against, and every entry here owes a runnable scaffold in
    # `sigs.EXAMPLES` that executes against a slide (enforced by smoke_deckkit). Their backstop is
    # the ROUTING — form-selection.md, data-viz.md and clinical-evidence-figures.md — which is the
    # same backstop the older chart recipes have always had.
    "consort_flow": ("the participant arithmetic is ENFORCED: every stage's count minus its "
                     "documented exclusions must equal the next stage's, and it raises with the "
                     "sum spelled out when it does not"),
}


EMITTERS = _DRAWS_RECTS & set(FORM_GUARANTEE)

def _script_calls(path):
    r"""Every deckkit name this script calls, however it reached for it.

    A bare `\bdk\.` regex missed `from deckkit import scorecard` and any alias other than `dk`,
    so a deck that imported components directly had its OWN component output reported as a
    hand-roll — the tool punishing exactly the behaviour it exists to encourage.

    The regex that replaced it stopped at the first `(`, so the PEP-8 PARENTHESIZED form —
    `from deckkit import (a, b,\n                     c)`, which is what any import list longer
    than a line becomes — contributed NOTHING. Measured on a real 14-slide build that calls
    stat_row, step_list and unit_grid: reported as "calls 0 of the 23 form components", and its
    own component output was then flagged as two hand-rolled clusters. Flattening the import (no
    other change) turned the same deck into "3 of 23, cluster reporting suppressed" — so the one
    gate PRE-FLIGHT 12 names was reporting the opposite of the truth, and reporting it in the
    direction that makes a careful deck look careless.

    Both misses are the same mistake made twice: a regex cannot see Python's grammar. So parse it.
    The regex survives only as a fallback for a source that does not compile (a build script read
    mid-edit), where it still sees the flat form.
    """
    src = open(path, encoding="utf-8", errors="ignore").read()
    names = set()
    aliases = {"dk", "deckkit"}
    try:
        tree = ast.parse(src)
    except SyntaxError:
        tree = None
    if tree is not None:
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    if a.name == "deckkit" and a.asname:
                        aliases.add(a.asname)
            elif isinstance(node, ast.ImportFrom):
                if (node.module or "").split(".")[-1] != "deckkit":
                    continue
                for a in node.names:
                    if a.name == "*":
                        continue
                    names.add(a.name)
                    if a.asname:
                        names.add(a.asname)
    else:
        for m in re.finditer(r"^\s*import\s+deckkit\s+as\s+([A-Za-z_]\w*)", src, re.M):
            aliases.add(m.group(1))
        for m in re.finditer(r"^\s*from\s+deckkit\s+import\s+([^\n(]+)", src, re.M):
            for part in m.group(1).split(","):
                part = part.strip()
                if not part or part == "*":
                    continue
                names.add(part.split(" as ")[-1].strip())
                names.add(part.split(" as ")[0].strip())
    for a in aliases:
        names |= {m.group(1) for m in re.finditer(r"\b%s\.([a-z][a-z0-9_]*)\s*\(" % re.escape(a), src)}
    return names


def _shapes(pptx_path):
    from pptx import Presentation
    from pptx.util import Emu
    out = []
    prs = Presentation(pptx_path)
    for n, sl in enumerate(prs.slides, 1):
        for sh in sl.shapes:
            try:
                x, y = Emu(sh.left).inches, Emu(sh.top).inches
                w, h = Emu(sh.width).inches, Emu(sh.height).inches
            except Exception:
                continue
            # A TAGGED MOTIF is the deck's signature DEVICE, not a hand-rolled form to refactor
            # into a component. Measured on `motif_page("lattice")`: its five marker dots read as
            # "a tile row on an even pitch — use scorecard()", which on the Codex path costs a
            # waiver with a written reason for geometry that is the design. The motif has its own
            # checks (MOTIF_BUDGET · TEXT_OVER_MOTIF · MOTIF_UNEXPLAINED); this is not one of them.
            _full = str(getattr(sh, "name", "") or "")
            _nm = _full.split(":", 1)[0]
            if _nm.startswith("deckkit-motif") and "-legend" not in _nm:
                continue
            # The same for what a visual language's own page draws (its tag carries `vl.<name>`) and for the parts of a
            # drawn world (scene.World): three address labels or a row of houses are not a scorecard() left unused.
            if _nm.startswith("deckkit-") and "vl." in _nm or _nm.startswith("!!") and ":camera crop" in _full:
                continue
            txt = ""
            try:
                if sh.has_text_frame:
                    txt = sh.text_frame.text.strip()
            except Exception:
                pass
            filled = False
            try:
                filled = sh.fill.type is not None and "BACKGROUND" not in str(sh.fill.type)
            except Exception:
                pass
            if getattr(sh, "has_chart", False):
                kind = "chart"
            elif getattr(sh, "has_table", False):
                kind = "table"
            elif "PICTURE" in str(getattr(sh, "shape_type", "")):
                kind = "pic"
            elif filled:
                # a FILLED shape is rect geometry whether or not it also carries a label. The
                # earlier "text if txt else rect" test made the MOST COMMON hand-roll — box(...)
                # with its own text inside — invisible to all four detectors.
                kind = "rect"
            else:
                kind = "text" if txt else "rect"
            out.append({"slide": n, "x": x, "y": y, "w": w, "h": h, "kind": kind, "txt": txt,
                        "self_labelled": bool(txt and filled)})
    return out


# NOTE — deliberate LIMITATION, not a silent gap: there is no cluster detector for a hand-rolled
# ISOMETRIC chart (multiple overlapping freeform faces per solid). Two reasons: hand-rolling iso from
# raw freeforms is rare and laborious (nobody reaches for it by accident the way they reach for a
# box+text bar row), and any detector broad enough to catch it would misflag every legitimate freeform
# ILLUSTRATION as "should be iso_bars". iso_bars/iso_stack/iso_prism are still in FORM_GUARANTEE (so
# they count in the usage ratio) and in EMITTERS (so a deck that legitimately uses them is not flagged);
# only the reverse — catching a from-scratch iso hand-roll — is intentionally out of scope.
def _clusters(shapes):
    """Geometry signatures that a deckkit component already implements."""
    hits = []
    by_slide = {}
    for s in shapes:
        by_slide.setdefault(s["slide"], []).append(s)

    for n, shs in by_slide.items():
        rects = [s for s in shs if s["kind"] == "rect" and s["w"] > 0.12 and s["h"] > 0.06]
        texts = [s for s in shs if s["kind"] == "text"]

        def near_text(r, pad=0.55):
            own = [r] if r.get("self_labelled") else []
            return own + [t for t in texts
                          if abs(t["y"] - r["y"]) < pad and t["x"] > r["x"] - 2.6
                          and t["x"] < r["x"] + r["w"] + 2.6]

        # BAR ROW — same x0 and h, different w, stacked vertically, with digit-bearing labels
        rows = {}
        for r in rects:
            rows.setdefault((round(r["x"], 2), round(r["h"], 2)), []).append(r)
        for (x0, h), group in rows.items():
            if len(group) < 3:
                continue
            if len({round(g["w"], 2) for g in group}) < 2:
                continue                       # all identical width -> that is a card stack, below
            if any(re.search(r"\d", t["txt"]) for g in group for t in near_text(g)):
                hits.append({"slide": n, "pattern": "bar row",
                             "detail": f"{len(group)} rects sharing x={x0}in and h={h}in with varying "
                                       f"width and numeric labels",
                             "suggest": ["native_chart", "meter_bar", "segmented_bar"]})

        # 100% BAND — >=3 rects on one y, abutting (gap ~0), spanning a wide run
        bands = {}
        for r in rects:
            bands.setdefault((round(r["y"], 2), round(r["h"], 2)), []).append(r)
        for (y0, h), group in bands.items():
            if len(group) < 3:
                continue
            g = sorted(group, key=lambda r: r["x"])
            gaps = [g[i + 1]["x"] - (g[i]["x"] + g[i]["w"]) for i in range(len(g) - 1)]
            span = (g[-1]["x"] + g[-1]["w"]) - g[0]["x"]
            if span > 3.0 and all(abs(v) < 0.06 for v in gaps):
                hits.append({"slide": n, "pattern": "abutting 100% band",
                             "detail": f"{len(group)} rects abutting across {span:.1f}in at y={y0}in",
                             "suggest": ["segmented_bar"]})

        # CARD/TILE ROW — >=3 identical rects evenly spaced on one axis
        for (y0, h), group in bands.items():
            if len(group) < 3:
                continue
            g = sorted(group, key=lambda r: r["x"])
            if len({round(r["w"], 2) for r in g}) != 1:
                continue
            pitches = [g[i + 1]["x"] - g[i]["x"] for i in range(len(g) - 1)]
            if pitches and max(pitches) - min(pitches) < 0.05 and min(pitches) > g[0]["w"]:
                hits.append({"slide": n, "pattern": "tile row",
                             "detail": f"{len(group)} identical rects on an even pitch at y={y0}in",
                             "suggest": ["scorecard", "stat_row", "columns"]})

        # MARKER ROW — >=3 small same-size shapes evenly spaced with captions under them
        dots = [r for r in rects if r["w"] < 0.4 and r["h"] < 0.4]
        if len(dots) >= 3:
            g = sorted(dots, key=lambda r: r["x"])
            ys = {round(r["y"], 1) for r in g}
            pitches = [g[i + 1]["x"] - g[i]["x"] for i in range(len(g) - 1)]
            if len(ys) == 1 and pitches and max(pitches) - min(pitches) < 0.08:
                caps = [t for t in texts if any(abs(t["x"] + t["w"] / 2 - (r["x"] + r["w"] / 2)) < 1.2
                                                and t["y"] > r["y"] for r in g)]
                if len(caps) >= 3:
                    hits.append({"slide": n, "pattern": "marker row with captions",
                                 "detail": f"{len(g)} evenly spaced markers with captions below",
                                 "suggest": ["timeline", "spaced_centers", "step_list"]})
    # one visual row must not be reported twice (a body rect and its own accent rule are two
    # rows at nearly the same y)
    seen, dedup = set(), []
    for h in sorted(hits, key=lambda x: (x["slide"], x["pattern"])):
        k = (h["slide"], h["pattern"])
        if k in seen:
            continue
        seen.add(k); dedup.append(h)
    return dedup


KIT_BARS = ("meter_bar", "bullet_bar")                     # what deckkit names the bars of its own progress and target rows


def drawn_charts(prs):
    """Bar and column charts put together from rectangles: [{"slide", "kind", "names", "values"}].

    Three or more filled rectangles of one thickness on one baseline whose LENGTHS follow the numbers written beside them. That
    is a chart in every respect but one: whoever gets the deck cannot open its data and correct a figure. Three equal cards, a
    row of tiles and a timeline do not qualify, nor do lengths that follow no number on the slide."""
    out = []
    num = re.compile(r"(?<![\w.,])\d[\d.,\u00a0\u202f]*")
    import deck_versions as dv
    texts_all = []
    for sl in prs.slides:
        for sh in sl.shapes:
            if getattr(sh, "has_text_frame", False):
                texts_all.append(sh.text_frame.text)
    comma = dv.decimal_comma("\n".join(texts_all))

    def figures(t):
        got = []
        for m in num.finditer(dv.dot_notation(t, comma)):
            try:
                v = dv.cell_number(m.group(0).rstrip(".,"))
            except ValueError:
                continue
            if v:
                got.append(abs(v))
        return got

    for n, sl in enumerate(prs.slides, 1):
        rects, texts = [], []
        for sh in sl.shapes:
            try:
                x, y, w, h = (v / 914400.0 for v in (sh.left, sh.top, sh.width, sh.height))
            except TypeError:                                       # a placeholder without its own place
                continue
            words = sh.text_frame.text.strip() if getattr(sh, "has_text_frame", False) else ""
            nm = str(sh.name or "")
            try:
                bar = sh.shape_type is not None and "AUTO_SHAPE" in str(sh.shape_type) and sh.fill.type is not None \
                    and "BACKGROUND" not in str(sh.fill.type) and "RECTANGLE" in str(sh.auto_shape_type)
            except Exception:
                bar = False
            if bar and w > 0.02 and h > 0.02 and not nm.startswith(KIT_BARS):
                rects.append((x, y, w, h))
            if words:
                texts.append((x, y, w, h, words))
        for kind in ("bar", "column"):
            # as (baseline, thickness, position across, length): one test for both directions
            marks = [(x, h, y + h / 2, w) if kind == "bar" else (y + h, w, x + w / 2, h) for x, y, w, h in rects]
            groups = {}
            for b, thick, at, length in marks:
                key = next((k for k in groups if abs(k[0] - b) < 0.03 and abs(k[1] - thick) < 0.03), (b, thick))
                groups.setdefault(key, {}).setdefault(round(at, 1), []).append(length)
            for (base, thick), rows in groups.items():
                if len(rows) < 3 or thick > 1.6:
                    continue
                order = sorted(rows)
                near = min(b - a for a, b in zip(order, order[1:])) / 2
                beside = {}
                for at in order:
                    beside[at] = [t for t in texts if abs((t[1] + t[3] / 2 if kind == "bar" else t[0] + t[2] / 2) - at) <= max(near * 0.7, 0.06)]
                cand = {at: [v for t in beside[at] for v in figures(t[4])][:4] for at in order}
                best = []
                for at in order:
                    for length in rows[at]:
                        for v in cand[at]:
                            k = length / v
                            hit = [(q, u) for q in order for u in cand[q][:4]
                                   if any(abs(ln - k * u) <= max(0.025 * ln, 0.02) for ln in rows[q])]
                            hit = list({q: u for q, u in reversed(hit)}.items())
                            if len(hit) > len(best):
                                best = hit
                best.sort()
                if len(best) >= 3 and len(best) >= 0.6 * len(rows) and len({round(v, 6) for _q, v in best}) >= 3:
                    names = []
                    for q, _v in best:
                        w_ = [t for t in beside[q] if re.search(r"[^\W\d_]{2,}", t[4])]
                        names.append(" ".join(min(w_, key=lambda t: (t[0], t[1]))[4].split())[:40] if w_ else "")
                    out.append({"slide": n, "kind": kind, "names": names, "values": [v for _q, v in best]})
                    break
            if out and out[-1]["slide"] == n:
                break
    return out


def audit(script_path, pptx_path=None):
    if not os.path.isfile(script_path):
        return {"used_forms": [], "form_total": len(FORM_GUARANTEE), "clusters": [],
                "actionable": [], "inspected": False,
                "why": "build script not found: %s" % script_path}
    called = _script_calls(script_path)
    used_forms = sorted(f for f in FORM_GUARANTEE if f in called)
    hits, inspected, why = [], True, ""
    if not pptx_path:
        inspected, why = False, "no deck inspected — pass the .pptx explicitly"
    elif not os.path.isfile(pptx_path):
        inspected, why = False, "deck not found: %s" % pptx_path
    else:
        try:
            hits = _clusters(_shapes(pptx_path))
        except Exception as e:                                   # noqa: BLE001
            inspected, why = False, "could not read the deck: %s" % e
    # TWO LISTS, deliberately not one:
    #   suggest  — what the report tells you to reach for (may include LAYOUT helpers such as
    #              columns(), which is the right advice even though it draws nothing);
    #   emitters — what could have DRAWN this geometry, used ONLY to suppress.
    # Conflating them silently broke the tool once: columns() went into the suppression list, and
    # since 12 of 44 real decks call it, a quarter of all tile-row detections were being killed by
    # a helper that never drew a tile. Suppression is what stops a component's OWN output being
    # reported as a hand-roll (org_tree's node rects are indistinguishable from hand-placed boxes
    # in the finished file) — so `emitters` lists every component that DRAWS, and nothing that
    # merely returns geometry.
    # Suppress when the deck called ANY component that draws rects: in a finished pptx a
    # component's own output is indistinguishable from hand-placed boxes. EMITTERS is derived
    # from deckkit's source, so it cannot drift the way the hand-kept list did (twice).
    drew = EMITTERS & called
    actionable = [h for h in hits if h.get("suggest")] if not drew else []
    suppressed_by = sorted(drew)
    return {"used_forms": used_forms, "form_total": len(FORM_GUARANTEE),
            "clusters": hits, "actionable": actionable, "suppressed_by": suppressed_by,
            "inspected": inspected, "why": why}


def main():
    ap = argparse.ArgumentParser(description="did this deck hand-roll a form the library implements?")
    ap.add_argument("script")
    ap.add_argument("pptx", nargs="?")
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--out", help="write the JSON audit to this path (requires --json)")
    a = ap.parse_args()
    pptx = a.pptx
    if pptx is None:
        d = os.path.dirname(os.path.abspath(a.script))
        cand = [f for f in os.listdir(d) if f.endswith(".pptx") and not f.startswith("~$")]
        pptx = os.path.join(d, cand[0]) if len(cand) == 1 else None
    r = audit(a.script, pptx)
    if a.as_json:
        payload = json.dumps(r, indent=1)
        if a.out:
            with open(a.out, "w", encoding="utf-8") as fh:
                fh.write(payload + "\n")
            print("[json] wrote {}".format(a.out))
        else:
            print(payload)
        sys.exit(1 if not r.get("inspected") else (2 if r["actionable"] else 0))
    if a.out:
        ap.error("--out requires --json")
    # NEVER report clean for a deck that was not opened: a wrong path, an unreadable file, or an
    # ambiguous directory used to print the success line and exit 0 — a green PRE-FLIGHT tick for
    # a check that did no work, which is the worst failure a checklist tool can have.
    if not r.get("inspected"):
        print("[components] NOT CHECKED — {}".format(r.get("why") or "unknown"))
        print("[components] rerun with the deck path: component_audit.py <build_*.py> <deck.pptx>")
        sys.exit(1)
    print("[components] this deck calls {} of the {} form components this tool can name a "
          "guarantee for (deckkit's wider form catalogue is ~59): {}".format(
              len(r["used_forms"]), r["form_total"], ", ".join(r["used_forms"]) or "none"))
    if r.get("suppressed_by"):
        print("[components] cluster reporting suppressed — this deck draws with {}, whose own "
              "output is indistinguishable from hand-placed boxes in a finished file."
              .format(", ".join(r["suppressed_by"])))
        sys.exit(0)
    if not r["actionable"]:
        print("[components] no hand-rolled cluster matches an unused component.")
        sys.exit(0)
    print("[components] {} cluster(s) look like a form the library already implements. "
          "This is ADVISORY:".format(len(r["actionable"])))
    print("             a bespoke composition IS the signature move — but a hand-rolled COMMON form")
    print("             re-inherits the geometry bugs the component fixed. Confirm each is deliberate.")
    print("             NOTE: this is about HOW to draw a form you already chose, never about WHETHER")
    print("             that form is right — form-selection.md owns that, and 'use scorecard' is not")
    print("             a licence for a card grid.")
    CAP = 8
    for h in r["actionable"][:CAP]:
        print(f"  slide {h['slide']:>2}  {h['pattern']}: {h['detail']}")
        for c in h["suggest"]:
            g = FORM_GUARANTEE.get(c)
            print(f"            deckkit.{c}() — {g}" if g else f"            deckkit.{c}()")
    if len(r["actionable"]) > CAP:
        rest = len(r["actionable"]) - CAP
        pats = sorted({h["pattern"] for h in r["actionable"][CAP:]})
        print(f"  … and {rest} more ({', '.join(pats)}) — rerun with --json for the full list.")
    sys.exit(2)


try:                                            # console safety: a legacy code page must
    from _console import safe_stdio             # degrade a tick, never kill the report
    safe_stdio()
except Exception:
    pass


if __name__ == "__main__":
    main()
