#!/usr/bin/env python3
"""Mechanical DIVERGENCE check for direction-gate candidates — the anti-theater gate.

The direction gate asks for "3 *differentiated* directions", and the same agent that wrote them
then judges whether they differ. That is one mind checking itself, and it fails in a specific,
repeatable way: three token sets that are three colourways of one layout, presented as a choice.
This script measures divergence DETERMINISTICALLY from the token sets, per pair, on four axes:

  mode         light/dark, from the background's relative luminance (a mode flip is strong divergence)
  palette      euclidean distance between backgrounds + between accents (the loudest single signal)
  type         the display/body font PAIRING as a class (serif/sans/mono/slab) + whether the deck
               sets a display face apart from its body face at all
  composition  the cover archetype and the content skeleton — WHERE the ink sits. Added because a
               measured real deck showed 8/12 pages sharing one composition signature while its
               FORMS varied correctly: composition was never being chosen, only defaulted.

A pair is TOO SIMILAR when it matches on >=3 of the 4 axes. The response is never an auto-kill:
REDIVERGE the pair, or keep it WITH A NAMED JUSTIFICATION recorded on the `direction gate:` line
(a brand-locked accent is a legitimate reason for a palette match — the shared hue is a mandate,
and divergence then has to move onto the other three axes).

It ALSO enforces the SET's STRUCTURE, not just its pairs: at least one is invented for the topic (which kinds the
others are, option_pages.py holds, from what the deck is for: mix_faults). And two directions may not both be a
*motif-less colourway* (no preset `dna`, no bespoke motif, no `form` of its own). A set of several bare
colourways passes every PAIRWISE test — each pair can differ on palette/type — while being exactly
the "the options were just different colours" failure the whole preset-driven gate exists to end.
The divergence axes measure whether directions differ FROM EACH OTHER; this measures whether they
carry real style DNA AT ALL. Same escape as the others: keep it and record why on the
`direction gate:` line.

CLI:  python3 directions_diversity.py directions.json [--json]
Exit: 0 = diverse, has a bespoke, and >=3 slots carry real style DNA
      2 = >=1 too-similar pair, OR no bespoke, OR >1 motif-less colourway (all printed)
      1 = unreadable input.
"""
import argparse
import itertools
import json
import re
import sys
from pathlib import Path

PALETTE_T = 90.0        # combined bg+accent distance under which two palettes read "one family"

_SERIF = ("georgia", "times", "garamond", "baskerville", "palatino", "cambria", "book antiqua",
          "constantia", "hoefler", "songti", "mincho", "serif")
_MONO = ("menlo", "consolas", "monaco", "courier", "sf mono", "monospace")
_SLAB = ("rockwell", "roboto slab", "zilla", "museo slab")


def _rgb(h):
    h = (h or "").strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", h or ""):
        raise ValueError("not a hex colour: {!r}".format(h))
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _lum(rgb):
    return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]


def _face_class(stack):
    """Classify a CSS font stack by its FIRST family — that is what actually renders."""
    first = (stack or "").split(",")[0].strip().strip("'\"").lower()
    # "sans-serif" CONTAINS "serif" — check the sans generics before any substring test, or a bare
    # generic stack scores as a serif deck and two directions look more different than they are.
    if first in ("sans-serif", "system-ui", "-apple-system", "ui-sans-serif") or "sans" in first:
        return "sans"
    for names, cls in ((_MONO, "mono"), (_SLAB, "slab"), (_SERIF, "serif")):
        if any(n in first for n in names):
            return cls
    return "sans"


# Kept in lockstep with archetypes_html.py's vocabulary ON PURPOSE: a typo used to pass HERE
# (counting as a divergent composition) and only fail later in the renderer, so a collapsed set
# could earn a divergence credit from a value that does not exist.
_COVERS = ("centred", "low-left", "split-vertical", "full-bleed-type")
_SKELETONS = ("statement", "split", "island", "band", "rail", "dashboard", "full-bleed", "gallery")


def _checked(d, key, allowed):
    v = d.get(key, allowed[0])
    if v not in allowed:
        raise ValueError("direction {!r}: {} must be one of {}, got {!r}".format(
            d.get("name", "?"), key, allowed, v))
    return v


def _features(d):
    bg, accent = _rgb(d.get("bg", "#FFFFFF")), _rgb(d.get("accent", "#B0451F"))
    disp, body = d.get("font_display", ""), d.get("font_body", "")
    return {
        "name": d.get("name", "?"),
        "mode": "dark" if _lum(bg) < 110 else "light",
        "bg": bg, "accent": accent,
        # the PAIRING, not just the display face: serif-display-over-sans-body and an all-sans deck
        # are different type attitudes even when the display class alone matches.
        "type": (_face_class(disp), _face_class(body), _face_class(disp) == _face_class(body)),
        "density": str(d.get("density", "minimal")).strip().lower(),
        "comp": (_checked(d, "cover", _COVERS), _checked(d, "skeleton", _SKELETONS)),
        "drawn": bool(d.get("draw")),
        # built from drawings of its own, on no ready-made look: option_pages.py compared the pages themselves (alike)
        "seen": bool(d.get("draw") and not d.get("vl") and isinstance(d.get("pages"), dict) and d["pages"].get("files")),
        "form": None if d.get("vl") or d.get("dna") or d.get("draw") else d.get("form"),
    }


def _pair(a, b):
    pal = (sum((a["bg"][i] - b["bg"][i]) ** 2 for i in range(3)) ** 0.5
           + sum((a["accent"][i] - b["accent"][i]) ** 2 for i in range(3)) ** 0.5)
    # ONE axis list, identical to the prose rule in SKILL.md/collaborative-mode.md:
    # {palette mood · type attitude · density/scale · composition}. Mode is folded INTO the
    # palette axis (a light/dark flip IS a palette-mood divergence; scoring it separately
    # double-counted one perceptual difference), and density is measured because it is in the
    # token — an unmeasured axis lets the prose rule and the script reach opposite verdicts
    # on the same pair.
    axes = {
        "palette": a["mode"] == b["mode"] and pal < PALETTE_T,
        "type": a["type"] == b["type"],
        "density": a["density"] == b["density"],
        "composition": a["comp"] == b["comp"],
    }
    matched = [k for k, v in axes.items() if v]
    # Pages drawn for the topic are not a recolouring of pages that are not: with a brand colour, the drawn option and the
    # structured one share it, and a plain sans, and stay two different decks (2026-12-24). Same composition too: one look.
    # Two structured decks in different forms put everything in other places, in one brand's colour too. Two whose pages are
    # drawn and built are judged by those pages: the tokens beside them are what --new wrote for both (2026-12-30).
    two_decks = (a["drawn"] != b["drawn"] and not axes["composition"] or bool(a["form"] and b["form"] and a["form"] != b["form"])
                 or a["seen"] and b["seen"])
    return {"a": a["name"], "b": b["name"], "palette_distance": round(pal, 1),
            "same_mode": a["mode"] == b["mode"],
            "matched_axes": matched, "too_similar": len(matched) >= 3 and not two_decks,
            "a_comp": "/".join(a["comp"]), "b_comp": "/".join(b["comp"])}


def _bespoke(d):
    """A direction is BESPOKE when it carries its own motif HTML rather than borrowing a
    preset's `dna`. That is the only machine-visible difference between "a register invented
    for this content" and "a preset with the serial number filed off". `draw` is the same thing as real
    slides: a module that draws this topic's own pages (option_pages.py), in a look of its own or on a ready-made
    one — the safer of the two where the topic has no object to carry four pages (the user, 2026-12-24)."""
    return bool(d.get("draw") or d.get("cover_motif") or d.get("ambient_motif"))


_DRAWS = re.compile(r"<\s*(svg|circle|rect|path|polygon|polyline|line|ellipse|canvas)\b", re.I)
_STYLED_BOX = re.compile(r"style\s*=\s*[\"'][^\"']*(background|border|width|height|transform|"
                         r"clip-path|gradient)", re.I)


def _prose_motif(d):
    """A motif field holding a DESCRIPTION instead of a drawing — reported, because it RENDERS.

    `cover_motif` / `ambient_motif` are raw HTML by design: a bespoke register draws its own
    signature there. Nothing checked that what was supplied actually draws anything, so a sentence
    describing the motif — "a framed opening cut into the page, and you look THROUGH it" — was
    faithfully rendered as literal text across all four sample tiles of a real direction gate. The
    author picked a direction whose preview was covered in the author's own notes.

    A field is prose when it has words but nothing that makes a shape: no svg or shape element, and
    no inline style that draws a box. A short label inside a drawing is fine; twelve words with no
    geometry anywhere is a paragraph in a canvas slot.
    """
    out = []
    for key in ("cover_motif", "ambient_motif"):
        html = str(d.get(key) or "")
        if not html.strip():
            continue
        if _DRAWS.search(html) or _STYLED_BOX.search(html):
            continue
        # CJK-aware on purpose. `.split()` counts a 40-character Chinese description as ONE word,
        # so a motif field written in Chinese slipped through entirely — the same blindness as
        # measuring Chinese glyph widths with Latin metrics, and it would have made this check fire
        # only for the authors already writing in English.
        text = re.sub(r"<[^>]+>", " ", html)
        cjk = len(re.findall(r"[\u2e80-\u9fff\uf900-\ufaff\u3040-\u30ff\uac00-\ud7af]", text))
        latin = len([w for w in re.sub(
            r"[\u2e80-\u9fff\uf900-\ufaff\u3040-\u30ff\uac00-\ud7af]", " ", text).split()
            if any(ch.isalpha() for ch in w)])
        if latin + cjk / 2.0 >= 12:
            out.append((key, " ".join(text.split())[:70]))
    return out


def _styled(d):
    """A direction carries REAL STYLE DNA when it is a preset (`dna`, stamped by
    `archetypes_html.preset_directions`) OR a bespoke register (its own motif). Everything else is a
    motif-less colourway — legitimate ONCE (the branch-(c) colour-scheme option D), a tell of an
    under-designed set beyond that."""
    return bool(d.get("dna") or d.get("vl") or _bespoke(d))     # vl: a curated visual language


def _own_looks(directions):
    """How many options are a look of their OWN, invented for the topic (pages drawn on a ready-made look are not)."""
    return sum(1 for d in (directions or []) if isinstance(d, dict) and _bespoke(d) and not d.get("vl") and not d.get("dna"))


def _none_fits(directions):
    """The set says none of them fits: no ready-made look in it, and a look invented for the topic, drawn as real pages (as
    sketches only: two of them)."""
    ds = [d for d in (directions or []) if isinstance(d, dict)]
    return not any(d.get("vl") for d in ds) and (any(d.get("draw") and not d.get("dna") for d in ds) or _own_looks(ds) >= 2)


# The other way out of both rules below (the user, 2026-12-28 and 12-30): a library cannot cover every subject, and the least
# bad one is no offer. Such a set says which look came nearest and why it does not fit (none_fits_fault), so a library nobody
# opened cannot pass for one that had nothing to give.
NONE_FITS = ("; if none was made for this occasion, invent the look yourself and record the nearest one and why not "
             "(option_pages.py --looks shows them all, --try <name>,<name> sets them in the user's words)")

IMAGES = ("photos", "illustrations", "none")


def planned_pictures(image_sources=None, imagery=None):
    """The pictures this deck's OWN records say it will GENERATE or FETCH: {"generated": n, "fetched": n}.

    Read from `design_plan.image_sources` with check_image_provenance's own token parser (one grammar, not a
    second reading of it) and from `design_plan.imagery == "series"` (the generated image-series pipeline).
    `provided` rows — the user's material — are not counted here: the user's photos are recorded on the gate by
    the author, and a research deck's provided FIGURES (plots, diagrams) are not a photo-led deck."""
    out = {"generated": 0, "fetched": 0}
    try:
        import check_image_provenance as _cip                     # noqa: PLC0415 — same directory
    except ImportError:                                           # pragma: no cover — shipped together
        _cip = None
    if _cip is not None and not _cip._is_na(image_sources):
        for row in _cip._rows(image_sources):
            kind, m = _cip.parse_token(row)
            if kind == "generated":
                out["generated"] += 1
            elif kind == "sourced":
                out["fetched"] += 1
            elif kind == "searched" and m is not None and "generated" in (m.group("fallback") or "").lower():
                out["generated"] += 1
    if str(imagery or "").strip().lower() == "series" and not out["generated"]:
        out["generated"] = 1
    return out


def images_fault(images, directions, *, image_sources=None, imagery=None):
    """The visual-language rule, held by BOTH runtimes' direction gates: a deck that carries pictures offers at
    least one visual language among its directions. The docs said one MAY be offered and nothing ever asked, so the
    four image-led looks rarely reached the people they were built for (2026-10-04).

    The pictures may be the user's OR ones the deck will generate or fetch (the user's rule, 2026-10-05): an
    end-to-end run with no material, a paid image tool and a ten-picture generated series could only record
    `none` — which waived the rule — or `photos`, as if the user had sent them. So `image_sources` / `imagery`
    (the deck's own image records) are read against `images`: `none` on a deck that generates or fetches its
    pictures is a contradiction, reported as one. `images` is what the direction-gate record states.
    Returns the fault, or None."""
    v = str(images or "").strip().lower()
    if v not in IMAGES:
        return ("record `images`: photos | illustrations | none — the pictures this deck will carry, whoever made "
                "them (the user's, generated, or fetched); a deck with pictures offers a visual language among its "
                "directions")
    if v == "none":
        made = planned_pictures(image_sources, imagery)
        if not any(made.values()):
            return None
        said = " and ".join("{} {}".format(n, k) for k, n in made.items() if n)
        return ("the direction gate records images: none, but this deck's own image records plan {} picture(s) "
                "(design_plan.image_sources / imagery) — pictures you generate or fetch count too: record photos "
                "or illustrations, and offer a visual language among the directions, e.g. editorial, soft or "
                "collage (photo-led) or storybook (illustrations) (references/visual-languages.md)".format(said))
    if any(isinstance(d, dict) and d.get("vl") for d in (directions or [])) or _none_fits(directions):
        return None
    hint = "storybook (a watercolour series)" if v == "illustrations" else "editorial, soft or collage (photo-led)"
    return ("the deck has {} but no direction is a visual language — offer one with "
            "visual_languages.direction('<name>'), e.g. {} (references/visual-languages.md)".format(v, hint) + NONE_FITS)



def _offer_paren():
    """`ink (culture, history, craft), … or wayfinding (…)` — the offer guidance from the manifests (vl_docs)."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import vl_docs
    return vl_docs.render("offer-paren").replace("`", "")


def _langs(kind=None):
    """The visual languages, or the drawn ones, from their manifests (scripts/vl_specs/ — plain data, no deckkit import)."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import vl_specs
    return tuple(n for n, s in vl_specs.load().items() if kind in (None, s["kind"]))


ALL_LANGS = _langs()
NATIVE_LANGS = _langs("drawn")      # = visual_languages.NATIVE: both come from the registry (a test pins it)


def native_offer_fault(images, directions):
    """The OFFER half of native_fault — checkable on the candidate set alone, before anyone has picked, so the
    CLI below runs it at Gate A (native_fit is recorded later, with the pick). Returns the fault, or None."""
    if str(images or "").strip().lower() != "none":
        return None
    if any(isinstance(d, dict) and d.get("vl") in NATIVE_LANGS for d in (directions or [])) or _none_fits(directions):
        return None
    return ("the deck has no pictures and no direction is a native visual language — offer the one that fits the "
            "topic with visual_languages.direction('<name>'): " + _offer_paren() + " — "
            "references/visual-languages.md" + NONE_FITS)


FIT_GOES = 'as "native_fit" in words.json, beside the options, and build them again (or as direction_gate.native_fit)'


def _recorded_fit(directions, fit):
    """Which ready-made look fits, or came nearest, and why: from the gate's own record, or from the options, where option_pages.py leaves
    what words.json says. The two gates keep records of different names, so an agent at the options step writes it once, there."""
    left = (d["pages"].get("native_fit") for d in (directions or []) if isinstance(d, dict) and isinstance(d.get("pages"), dict))
    return fit if isinstance(fit, dict) else next((f for f in left if isinstance(f, dict)), None)


def none_fits_fault(directions, fit=None):
    """A set that offers no ready-made look says which one came nearest and why it does not fit THIS user — whatever
    the pictures, so a library nobody opened cannot pass for one that had nothing to give. Returns the fault, or None."""
    fit = _recorded_fit(directions, fit)
    if not _none_fits(directions):
        return None
    if (isinstance(fit, dict) and str(fit.get("language") or "").strip().lower() == "none" and fit.get("nearest") in ALL_LANGS
            and len(str(fit.get("why") or "").strip()) >= 8):
        return None
    return ('no ready-made look is offered: say why, ' + FIT_GOES + ': {"language": "none", "nearest": "<the closest one>", "why": "<what '
            'about this user, this occasion or this content it does not fit>"}')


def native_fault(images, directions, fit=None):
    """The native-language rule, held by BOTH runtimes' direction gates: a deck with NO pictures offers at least one
    native visual language (drawn, no pictures needed) — the one that fits the topic — and records why in
    direction_gate.native_fit (the user's decision, 2026-10-05: an optional offer is never made). When none fits, a look
    invented for the topic stands in, with none_fits_fault's record. Returns the fault, or None."""
    fit = _recorded_fit(directions, fit)
    unsaid = none_fits_fault(directions, fit)
    if unsaid:
        return unsaid
    if str(images or "").strip().lower() != "none" or _none_fits(directions):
        return None
    missing = native_offer_fault(images, directions)
    if missing:
        return missing
    offered = [d.get("vl") for d in (directions or []) if isinstance(d, dict) and d.get("vl") in NATIVE_LANGS]
    if not isinstance(fit, dict) or fit.get("language") not in offered or len(str(fit.get("why") or "").strip()) < 8:
        return ('say why the ready-made look fits, ' + FIT_GOES + ': {"language": "<the native language offered>", "why": "<why it '
                'fits this topic>"} — offered: ' + ", ".join(offered))
    return None


def pages_fault(directions):
    """The user picks from REAL pages, and at least one option was DRAWN for this topic — held by both runtimes' gates.

    The invented option used to be shown as a motif on generic HTML boxes, so it always looked weaker than a
    ready-made template and than the deck it would become (the user, 2026-12-24). option_pages.py builds every option
    as slides and writes the `pages` record read here. Returns the fault, or None."""
    ds = [d for d in (directions or []) if isinstance(d, dict)]
    pages = {d.get("name", "?"): d.get("pages") if isinstance(d.get("pages"), dict) else {} for d in ds}
    how = " — build the set with scripts/option_pages.py <_directions folder> (references/collaborative-mode.md, Gate A)"
    if not any((p.get("made") == "drawn" or p.get("drawn")) and p.get("files") for p in pages.values()):
        return "no option was drawn for this topic as real pages; the user chose from sketches" + how
    left = [n for n, p in pages.items() if not p.get("files")]
    if left:
        return "shown as a sketch beside real pages: " + ", ".join(left) + how
    broken = ["{} ({})".format(n, "; ".join(map(str, p["faults"]))[:200]) for n, p in pages.items() if p.get("faults")]
    return "shown with faults option_pages.py had printed: " + " | ".join(broken) if broken else None


def set_faults(r, directions, images=None):
    """Everything check() and the picture rules found, one sentence each (option_pages.py prints them). They are rules for a
    CHOICE: a single direction is the look the user named, with nothing beside it to compare (both hand-off gates refuse
    one candidate as a competition, so it cannot pass for one)."""
    if len(directions) < 2:
        return []
    out = ["{} and {} read as one idea (same {}): change palette, type, density or composition in one of them".format(
        p["a"], p["b"], ", ".join(p["matched_axes"])) for p in r["flagged"]]
    if r["no_bespoke"]:
        out.append("no option was invented for this topic: start one with option_pages.py <folder> --new \"<Name>\"")
    if r["colourway_excess"]:
        out.append("more than one option is only a palette and type: " + ", ".join(r["plain"])
                   + " — give each another \"form\" (option_pages.py --forms), or draw one for the topic")
    if images:
        out += [f for f in (images_fault(images, directions), native_offer_fault(images, directions)) if f]
    return out


def check(directions):
    feats = [_features(d) for d in directions]
    pairs = [_pair(x, y) for x, y in itertools.combinations(feats, 2)]
    bespoke = [d.get("name", "?") for d in directions if _bespoke(d)]
    # STRUCTURE gate: at most one motif-less colourway (the colour-scheme option). The first plain
    # direction is the allowed one; any beyond it are the excess this flags, unless it is another FORM: that is another deck.
    plain, seen, colourway_excess = [], set(), []
    for d in directions:
        if not _styled(d):
            plain.append(d.get("name", "?"))
            if seen and (not d.get("form") or d["form"] in seen):
                colourway_excess.append(plain[-1])
            seen.add(d.get("form") or "cards")
    prose = [(d.get("name", "?"), k, t) for d in directions for k, t in _prose_motif(d)]
    return {"pairs": pairs, "flagged": [p for p in pairs if p["too_similar"]],
            "bespoke": bespoke, "no_bespoke": not bespoke,
            "plain": plain, "colourway_excess": colourway_excess,
            "prose_motifs": prose,
            "modes": {f["name"]: f["mode"] for f in feats},
            "compositions": {f["name"]: "/".join(f["comp"]) for f in feats}}


def main():
    ap = argparse.ArgumentParser(description="mechanical direction-candidate diversity check")
    ap.add_argument("directions", help="the same directions.json passed to archetypes_html.py")
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--images", type=str.lower, choices=IMAGES,
                    help="the pictures this deck will carry (direction_gate.images): photos | illustrations | none. "
                         "Checks the picture rules the hand-off gates hold — a deck with pictures offers a visual "
                         "language; a deck with none offers a NATIVE one — here, before the link is built.")
    a = ap.parse_args()
    try:
        with open(a.directions, encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list) or len(data) < 2:
            raise ValueError("expected a JSON list of 2+ direction objects")
        r = check(data)
    except Exception as e:                                        # noqa: BLE001
        print("[diversity] could not read directions: {}".format(e))
        sys.exit(1)
    # THE PICTURE RULES, held here as well as at hand-off (audit 2026-10-29): this CLI exited 0 on a picture-less
    # set with no native language — a set native_fault fails — so the miss surfaced after the user had picked.
    r["images"] = a.images
    r["native_missing"] = native_offer_fault(a.images, data) if a.images else None
    r["images_fault"] = (images_fault(a.images, data) if a.images in ("photos", "illustrations") else None)
    _picture_fault = bool(r["native_missing"] or r["images_fault"])
    _fail = bool(r["flagged"] or r["no_bespoke"] or r["colourway_excess"] or _picture_fault)
    if a.as_json:
        print(json.dumps(r, indent=1))
        sys.exit(2 if _fail else 0)
    for p in r["pairs"]:
        mark = "x TOO SIMILAR" if p["too_similar"] else "v"
        print("  {}  {} vs {}: palette {} · comp {} vs {} · matched: {}".format(
            mark, p["a"], p["b"], p["palette_distance"], p["a_comp"], p["b_comp"],
            ", ".join(p["matched_axes"]) or "none"))
    if r["flagged"]:
        involved = sorted({n for p in r["flagged"] for n in (p["a"], p["b"])})
        print("[diversity] {} pair(s) read as skins of one idea (involving: {}).".format(
            len(r["flagged"]), ", ".join(involved)))
        print("            REDIVERGE them, or keep the pair and record the reason on the")
        print("            `direction gate:` line (e.g. 'brand-locked accent — divergence moved")
        print("            to composition + type'). Never ship an unexplained collapse.")
    if r["no_bespoke"]:
        print("[bespoke]  x NO BESPOKE DIRECTION: every candidate is a preset (or a motif-less")
        print("             colourway). At least ONE direction must be a register invented for")
        print("             THIS topic — a dict carrying its own `cover_motif` + `ambient_motif`.")
        print("             Derive it from what the content already IS (its objects, signage,")
        print("             instruments, documents), not from a style vocabulary. Presets are the")
        print("             floor you beat; three of them plus a colour scheme is the catalogue,")
        print("             not a set of directions.")
        print("             You must OFFER one, not make it win — the user may still pick a preset,")
        print("             and that is a real choice made against a real alternative.")
        print("             ESCAPE (same as the divergence check's): if you genuinely cannot invent")
        print("             one, keep the set and record why on the `direction gate:` line. A brand")
        print("             lock is rarely a real escape — motif, composition envelope and interior")
        print("             register are yours even when palette and type are not.")
    else:
        print("[bespoke]  v bespoke direction(s): {}".format(", ".join(r["bespoke"])))
    if r.get("prose_motifs"):
        print("[motif]    x PROSE IN A DRAWING SLOT: {} field(s) describe the motif instead of "
              "drawing it".format(len(r["prose_motifs"])))
        for name, key, text in r["prose_motifs"]:
            print("             {} · {}: \"{}...\"".format(name, key, text))
        print("             `cover_motif` / `ambient_motif` are raw HTML and the preview RENDERS")
        print("             them, so a sentence lands as literal text on every sample tile — the")
        print("             author then picks a direction whose preview is covered in the author's")
        print("             own notes. Draw the mark instead: an <svg>, a shape element, or a div")
        print("             with an inline style that makes a box. Put the description in `note`,")
        print("             which is what the preview shows as the direction's rationale.")

    if r["colourway_excess"]:
        print("[styles]   x UNDER-DESIGNED SET: {} motif-less colourway(s) ({}) beyond the one".format(
            len(r["colourway_excess"]), ", ".join(r["colourway_excess"])))
        print("             allowed. Two structured options are two decks only in two different forms.")
        print("             FIX: give each its own \"form\" (option_pages.py --forms), name a visual language that")
        print("             fits ({\"vl\": \"<name>\"}) or draw another option for the topic (--new \"<Name>\").")
        print("             ESCAPE (same as the others): keep the set and record why on the")
        print("             `direction gate:` line (e.g. 'brand mandates a single palette+type; the")
        print("             other three slots carry motif/composition variance').")
    else:
        print("[styles]   v {} styled direction(s) (preset DNA or bespoke), <=1 colour scheme".format(
            sum(1 for d in data if _styled(d))))
    if not a.images:
        print("[pictures] -- NOT CHECKED: pass --images photos|illustrations|none (what direction_gate.images will")
        print("             record) to check the picture rules here — a deck with pictures offers a visual language,")
        print("             a deck with NONE offers a native one. The hand-off gates hold both either way.")
    elif _picture_fault:
        print("[pictures] x " + (r["native_missing"] or r["images_fault"]))
        print("             ESCAPE: a named `waived` on direction_gate, as the gates accept — never a silent set.")
    else:
        print("[pictures] v images: {} — the picture rule for the candidate set holds".format(a.images))
    if none_fits_fault(data):
        print("[template] -- " + none_fits_fault(data))
    sys.exit(2 if _fail else 0)


try:                                            # console safety: a legacy code page must
    from _console import safe_stdio             # degrade a tick, never kill the report
    safe_stdio()
except Exception:
    pass


if __name__ == "__main__":
    main()
