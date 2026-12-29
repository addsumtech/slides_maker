#!/usr/bin/env python3
"""Regression fixtures for the strict Codex-only presentation delivery gate.

Run with: python3 tests/test_codex_delivery_gate.py
"""

from __future__ import annotations

import _hermetic  # noqa: F401,E402 — never read the user's own taste.md / taste ledger
import pathlib

import hashlib
import importlib.util
import json
import os
import struct
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path


def _composition_ok():
    """A real competition: two MEASURED skeletons and a reason naming both. Never hand-written."""
    import sys as _s, tempfile as _t
    from pathlib import Path as _P
    _s.path.insert(0, str(_P(__file__).resolve().parent.parent / "scripts"))
    import composition_probe as _cp, deckkit as _dk
    W = "a real line of words that carries this page"
    chrome = [(0.6, 0.5, 10.0, 0.3), (0.6, 0.9, 11.0, 1.1)]
    A = [(0.6 + i * 3.9, 2.6, 3.5, 2.4) for i in range(3)]
    B = [(0.6, 2.4, 7.0, 3.6), (8.2, 2.6, 3.6, 1.4)]
    with _t.TemporaryDirectory() as td:
        prs = _dk.blank_deck()
        for boxes in (chrome + A, chrome + B):
            sl = _dk.add_slide(prs)
            for (x, y, w, h) in boxes:
                _dk.text(sl, x, y, w, h, [[(W, 14, _dk.DEEP, False, False, _dk.FONT)]])
            _dk.speaker_notes(sl, "n")
        out = _P(td) / "comp.pptx"
        prs.save(str(out))
        sigs = _cp.variant_signatures(out, [0, 1])
    return {"variants": [{"label": "A", "signature": sigs[0]},
                         {"label": "B", "signature": sigs[1]}],
            "picked": "B",
            "why": "B carries its claim in one beat; A buried it under three equal columns"}


def _blindread_ok(n, record=None):
    """A self-consistent blind_read block for the CODEX evidence schema."""
    import sys as _s
    from pathlib import Path as _P
    _s.path.insert(0, str(_P(__file__).resolve().parent.parent / "scripts"))
    import blind_read as _br
    q = {k: ([] if k in ("legible_text", "unreadable", "problems") else "a real observation")
         for k, _ in _br.QUESTIONS}
    answers = [dict(q, n=i + 1,
                    elements=dict({k: 0 for k in _br.ELEMENT_KEYS}, text_blocks=2, photos=1),
                    legible_text=["a real line of words that carries this page"])
               for i in range(n)]
    return {"answers": answers,
            "findings": [dict(f, resolution="re-read the page at full size and acted on it",
                              **({"fixed": "rebuilt that page with measured layout"}
                                 if f["severity"] == "hard" else {}))
                         for f in _br.compare(answers, total=n, record=record)]}


# 🔴 HERMETIC: point the taste ledger at a path that does not exist. It is USER-LEVEL data,
# so a test that reads the real one passes or fails by whatever the developer happens to
# have taught the skill — the same "passes by luck" class as a hash-salted fixture.
os.environ["SLIDE_MAKER_TASTE_LEDGER"] = "/nonexistent/taste-ledger-for-tests.json"


HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent / "scripts"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_png(path: Path, width: int = 640, height: int = 360, *, alpha: bool = False) -> None:
    def chunk(kind: bytes, payload: bytes) -> bytes:
        return (
            struct.pack(">I", len(payload))
            + kind
            + payload
            + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)
        )

    pixel = b"\xff\xff\xff\xff" if alpha else b"\xff\xff\xff"
    pixels = b"\x00" + pixel * width
    raw = pixels * height
    color_type = 6 if alpha else 2
    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, color_type, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )


def load_gate():
    spec = importlib.util.spec_from_file_location(
        "codex_delivery_gate_test", SCRIPTS / "codex_delivery_gate.py"
    )
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def fresh_component_audit(build: Path, deck: Path) -> dict:
    spec = importlib.util.spec_from_file_location("component_audit_test", SCRIPTS / "component_audit.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.audit(str(build), str(deck))


def critic(lens: str) -> dict:
    probes = {"memory_sentence": "The remembered takeaway remains precise and defensible."}
    if lens == "design":
        probes["per_slide"] = [
            {
                "slide": 1,
                "first_read": "A clear title and visual focal point.",
                "takeaway_guess": "The workflow makes evidence review mandatory.",
            }
        ]
    return {
        "purpose": "Validate a one-slide presentation fixture for the final delivery gate.",
        # Which of review-rubrics.md's nine per-purpose overlays this review applied. Required
        # since the scoping rule got a gate — see validate_review._rubric_overlay.
        "rubric_overlay": "work status update",
        "reviewer": {
            "origin": "isolated",
            "identity": f"fixture-{lens}-reviewer",
            "fresh_context": True,
        },
        "coverage": {
            "slides_opened": [1],
            "passes": [f"{lens} lens (full deck)"],
            "stats_block_seen": True,
            "contract_card_seen": True,
        },
        # A real contract-card audit, not a placeholder. This used to read
        # {"lens_a": {"status": "pass"}, "lens_b": {"status": "pass"}} — `status` is not a field
        # in agents/critic.md's output block at all, and it validated clean because nothing
        # checked the subfields. validate_review.py now requires the audit each declared lens
        # owes, so the fixture has to be the shape a critic actually returns.
        "plan_audit": {
            "lens_a": {
                "memory_sentence": "One fixture slide, one claim, bound to its evidence.",
                "matches_deck_message": True,
                "curve_visible": "single slide — no curve to pace",
                "takeaway_titles": "title matches the takeaway table",
                "motion_manifest": "kept",
            },
            "lens_b": {
                "concept_landed": "carried: the evidence-binding idea is the slide's own geometry",
                "skeleton_rhythm": "kept — single slide",
                "signature_move": {"verdict": "landed", "why": "the binding is the visual",
                                   "carried": [], "proof": "matches"},
                "memorable_one_thing": "evidence travels with the deck",
                "composition": {"cover_archetype": "kept", "home_skeleton_plurality": "kept"},
                "register_interiors": "kept",
                "money_slide": "landed on slide 1",
                "semantic_colour": "ledger kept",
                "type_tokens": "sizes drawn from the declared tokens",
            },
        },
        "probes": probes,
        "verdict": "consent",
        "summary": "The final fixture meets the named review lens.",
        "strengths": ["Evidence and delivery artifacts are bound to the final deck."],
        "findings": [],
    }


def write_json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def fixture(root: Path) -> tuple[dict, dict, dict, Path]:
    try:
        from pptx import Presentation
    except ImportError:
        print("SKIPPED: this suite needs python-pptx")
        sys.exit(0)

    deck = root / "deck.pptx"
    presentation = Presentation()
    presentation.slides.add_slide(presentation.slide_layouts[6])
    presentation.save(deck)
    source = root / "README.md"
    source.write_text("# Source\n\nThe gate verifies workflow evidence.\n", encoding="utf-8")
    direction = root / "directions.html"
    direction.write_text(
        "<html><body>" + "direction preview " * 40 + "A B C D</body></html>",
        encoding="utf-8",
    )
    proof = root / "slide-1.png"
    probe_png = root / "probe-slide-1.png"
    icon = root / "feature.png"
    write_png(proof)
    write_png(probe_png)
    write_png(icon, 512, 512, alpha=True)
    build = root / "build_deck.py"
    # APPLIES the register the evidence declares (`design.style_pick` = editorial_report). The
    # fixture used to declare a register and hand-build without it — which is exactly the defect
    # check_style_applied.py was written for, and the scaffolding teaching the defect is how it
    # spreads: whatever the example demonstrates is what gets written.
    build.write_text(
        "import deckkit as dk\n"
        "import presets\n\n"
        "p = presets.apply('editorial_report')\n\n"
        "def slide_01(slide):\n"
        "    dk.icon_card(slide, 0, 0, 1, 1, 'Feature')\n\n"
        "dk.lint_layout(prs, strict=True)\n",
        encoding="utf-8",
    )
    visual_manifest = root / "visual-contract.json"
    write_json(
        visual_manifest,
        {
            "schema": "slide-maker-codex-visual-contract/v1",
            "zones": [],
            "icons": [],
        },
    )
    visual_result = root / "visual-contract-final.json"
    write_json(
        visual_result,
        {
            "schema": "slide-maker-codex-visual-contract-result/v1",
            "pptx_sha256": sha256(deck),
            "manifest_sha256": sha256(visual_manifest),
            "passed": True,
            "zones": [],
            "icons": [],
            "errors": [],
        },
    )
    content_review = root / "critic-content.json"
    design_review = root / "critic-design.json"
    write_json(content_review, critic("content"))
    write_json(design_review, critic("design"))
    evidence = {
        "schema": "slide-maker-codex-evidence/v2",
        "runtime": "codex",
        "delivery": "presented",
        "review_effort": "standard",
        "deck": {"pptx": deck.name, "sha256": sha256(deck), "slide_count": 1},
        "interview": {
            "mode": "answered",
            "record": "The user requested a concise evidence-focused deck.",
            # The length axis, recorded. It is the question that disappears on a runtime with no
            # choice UI, and a deck silently built at one page is its symptom.
            "length": "user asked for a single-slide record fixture",
            # ...and the three axes that went the same way one lesson later: LANGUAGE was never
            # asked on a real build and nothing noticed, because nothing downstream demanded it.
            "language": "English",
            "density": "balanced",
            "goal": "inform",
        },
        "content": {
            "source_mode": "provided",
            "sources": [{"kind": "provided", "path": source.name, "sha256": sha256(source)}],
            # `[]` records that the source was swept and marks nothing as unresolved — the gate
            # blocks the missing KEY, never the count.
            # who the fixture deck is for and what they have to decide — the frame that aims the
        # research, required since a deck built for travellers shipped a land-survey thesis
        "audience_brief": {
            "who": "the two reviewers deciding whether this workflow evidence is sufficient",
            "decisions": [{"decision": "accept the evidence record or send it back",
                           "needs": "which gates ran and what each one measured"},
                          {"decision": "whether the design decisions were made or defaulted",
                           "needs": "the boldness dial and the signature move, with their sources"},
                          {"decision": "whether to run the deck again",
                           "needs": "the lint's remaining warnings and why each was accepted"}],
        },
        "open_ledger": [],
            "slides": [
                {
                    "slide": 1,
                    "role": "cover",
                    "takeaway": "The gate makes workflow evidence verifiable.",
                    "evidence": ["README.md:1-3"],
                }
            ],
            "claim_ledger": [
                {
                    "claim": "The gate validates final workflow evidence.",
                    "source": "README.md:3",
                    "verified": True,
                }
            ],
            # The CANDIDATES, not a verdict about them: this gate now runs
            # arc_divergence.check() over them, because `"divergence": "ok"` is a string the run
            # writes about itself and a delivered deck passed that way with the script never run.
            "arc": {
                "chosen": "evidence-first",
                "shape": "evidence-build",
                "candidates": [
                    {"name": "evidence-first",
                     "shape": "evidence-build",
                     "roles": ["problem", "evidence", "conclusion"],
                     "audience_question": "does the measurement actually hold up",
                        "serves_goal": "it reaches the decision through the measurement that rules the rival out",
                     "objection": "one record is not a result",
                     "closing_ask": "accept the single-record fixture as evidence",
                     "evidence": ["c1", "c2"]},
                    {"name": "recommendation-first",
                     "shape": "recommendation-first",
                     "roles": ["conclusion", "evidence", "roadmap"],
                     "audience_question": "should the fixture ship as the CI default",
                        "serves_goal": "it puts the recommendation first so the room can stop reading early",
                     "objection": "nobody has run it on the other host",
                     "closing_ask": "make it the default gate fixture",
                     "evidence": ["c1", "c3"]},
                ],
                "rejected": [
                    {"name": "recommendation-first",
                     "why_lost": "there is no decision to lead with on a one-slide record"},
                ],
            },
            "checkpoint": {
                "mode": "approved",
                "record": "The one-slide narrative and claim were approved.",
            },
        },
        "design": {
            "direction": {
                "branch": "clean",
                "artifact": direction.name,
                "sha256": sha256(direction),
                "directions": [
                    {
                        # A — the selected BESPOKE register (carries its own motif → real DNA)
                        "id": "A",
                        "name": "A",
                        "bg": "#071820",
                        "accent": "#54D9D0",
                        "font_display": "Inter",
                        "font_body": "Inter",
                        "density": "minimal",
                        "cover": "low-left",
                        "skeleton": "rail",
                        "cover_motif": "<div class='sonar'/>",
                        "ambient_motif": "<i class='sonar-echo'/>",
                    },
                    {
                        # B — a best-fit DNA preset
                        "id": "B",
                        "name": "B",
                        "bg": "#FFFFFF",
                        "accent": "#E4572E",
                        "font_display": "Georgia",
                        "font_body": "Arial",
                        "density": "normal",
                        "cover": "centred",
                        "skeleton": "split",
                        "dna": "editorial_paper",
                    },
                    {
                        # C — a best-fit DNA preset
                        "id": "C",
                        "name": "C",
                        "bg": "#182033",
                        "accent": "#F2C14E",
                        "font_display": "Menlo",
                        "font_body": "Inter",
                        "density": "dense",
                        "cover": "full-bleed-type",
                        "skeleton": "dashboard",
                        "dna": "terminal",
                    },
                    {
                        # D — the ONE allowed motif-less colour-scheme option
                        "id": "D",
                        "name": "D",
                        "bg": "#F4E9D8",
                        "accent": "#355C7D",
                        "font_display": "Rockwell",
                        "font_body": "Arial",
                        "density": "spacious",
                        "cover": "split-vertical",
                        "skeleton": "gallery",
                    },
                ],
                "decision": "user-approved",
                "record": "Direction A was selected after reviewing four distinct previews.",
            },
            "type_scale": {"display": 34, "title": 24, "body": 14},
            "concept": {
                "chosen": "a chain of custody — every claim carries its receipt",
                "via": "provenance, verification -> a rail that threads every page",
                "rejected": [
                    {"concept": "a laboratory bench",
                     "why_lost": "it pictures the work, not the guarantee the deck is selling"},
                    {"concept": "a set of scales",
                     "why_lost": "it implies a tradeoff, and nothing here is being traded off"},
                ],
            },
            "boldness": "balanced+",
            "style_pick": "editorial_report for AI/ML research · beat blueprint because the deck is a "
                          "data readout, not a schematic · anti-pick avoided: dark_tech neon cliché",
            "palette": "ink #101820 on paper #F6F4EF (14.9:1); accent #1F5FA9 FILL-only, "
                       "text-safe variant #17457C (5.4:1) — per palette_audit.py",
            "motif_generates": {
                "background": "a faint rule field the evidence rail sits on",
                "markers": "numbered evidence stamps, one per claim",
                "page": "slide 1 — the rail IS the slide's geometry",
            },
            # The image evidence tokens. A text-only fixture still has to SAY so — the field is
            # required on both runtimes, and "no images" is a decision like any other.
            "image_sources": "n/a - text-only evidence deck, no content images",
            # The look was not competed on a CI fixture — the named carve, same shape as a locked
            # template or a tiny ask.
            "direction_gate": "n/a - CI fixture, no direction gate was run",
            "signature_move": "A visible evidence rail connects source, build, and review.",
            "carried_by": [1],
            # The Step-2 probe: a page BUILT and looked at before the plan's declarations. Spelled
            # `path` here, which is this runtime's file key — the shared gate's skeleton says `png`,
            # and material_probe.py reads either so a bridged run cannot be rejected for spelling.
            "material_probe": {
                "path": probe_png.name,
                "sha256": sha256(probe_png),
                "pptx_sha256": sha256(deck),
                "safe_version": "A plain bulleted agenda with the same three words as headings.",
            },
            "signature_proof": {
                "slide": 1,
                "path": proof.name,
                "sha256": sha256(proof),
                "pptx_sha256": sha256(deck),
            },
            "slides": [
                {
                    "slide": 1,
                    "function": "slide_01",
                    "form": "cover",
                    "runner_up": "editorial opener",
                    "reason": "The cover provides a single memorable entry point for the workflow.",
                    "categorical": True,
                    "components": [],
                }
            ],
            "checkpoint": {
                "mode": "approved",
                "record": "The design direction and form ledger were approved.",
            },
        },
        "build": {"script": build.name, "sha256": sha256(build), "strict_layout": True},
        "icons": [
            {
                "slide": 1,
                "family": "lucide",
                "asset": icon.name,
                "sha256": sha256(icon),
                "rasterizer": "scripts/icons.py",
            }
        ],
        "visual_contract": {
            "manifest": visual_manifest.name,
            "sha256": sha256(visual_manifest),
            "result": visual_result.name,
            "result_sha256": sha256(visual_result),
            "pptx_sha256": sha256(deck),
        },
        "critics": [
            {
                "lens": "content",
                "review": content_review.name,
                "sha256": sha256(content_review),
                "pptx_sha256": sha256(deck),
            },
            {
                "lens": "design",
                "review": design_review.name,
                "sha256": sha256(design_review),
                "pptx_sha256": sha256(deck),
            },
        ],
        # The actor's render look — one verdict per slide (this fixture deck is a single page).
        "render_selfcheck": {"slides": [{"n": 1, "verdict": "ok — cover reads clean"}]},
        # The blind read. Findings are COMPUTED from these answers (the gate re-derives them), and
        # the record is the CODEX schema — `design` + `icons`, not `design_plan` — which is exactly
        # the divergence this fixture has to exercise.
        "waivers": [],
    }
    lint = {
        "findings": [],
        "pixel_checks": [{"pass": True}],
        "text_runs": [{"role": "body", "size_pt": 14}],
        "stats": {"warnings": []},
    }
    components = fresh_component_audit(build, deck)
    # Built from `evidence` ITSELF, and after it exists: the gate re-derives the findings from the
    # answers using this whole record, which on the Codex schema means `icons[]` — so a fixture that
    # computed them against `None` would miss READ_PLAN_UNSEEN and fail for a reason no test here
    # is about. (That miss is also the proof the Codex icon lookup now works at all.)
    evidence["blind_read"] = _blindread_ok(1, evidence)
    # The Codex schema calls the design block `design`, not `design_plan` — the contract digs for
    # both, and this fixture is the one that would catch it if that ever stopped being true.
    evidence.setdefault("design", {})["composition"] = _composition_ok()
    # the art director's plan, recorded the way design_plan_record.py records it (the shared record)
    from _ad_plan import with_ad_plan
    write_json(root / ".deck-gates.json", with_ad_plan({"design_plan": {}}, root))
    return evidence, lint, components, build


def _design_plan_parity(gate, base: Path) -> list[str]:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
    import deckkit as dk
    import design_plan_record as dpr
    import scene
    from _ad_plan import AD_PLAN
    out = []

    def deck(name, n, world_on=(), eyebrow=False):
        d = base / name
        d.mkdir()
        prs = dk.blank_deck()
        for i in range(1, n + 1):
            s = dk.add_slide(prs)
            if eyebrow:
                dk.text(s, 0.6, 0.45, 6, 0.3, [[("SECTION %d · CONTEXT" % i, 11, dk.DEEP, True, False)]])
            dk.text(s, 0.6, 0.8, 8.8, 0.7, [[("A page about the street, part %d" % i, 26, dk.DEEP, True, False)]])
            if i in world_on:
                w = scene.World()
                w.rect("road", -5, 6.0, 30, 2, fill="DAD7CF", bleed=True)
                for k in range(6):
                    w.rect("house_%d" % k, k * 1.5, 4.4, 1.2, 1.6, fill="8C939A")
                w.shoot(s, cx=4.5, view_w=12, ground=(6.0, 4.0))
        prs.save(str(d / "deck.pptx"))
        return d, d / "deck.pptx"

    def plan(d, world_line):
        f = base / (d.name + "-plan.md")
        f.write_text(AD_PLAN.replace("world: none — template-locked: CI fixture", world_line), encoding="utf-8")
        dpr.record(str(f), str(d), False, waived="Codex host without a subagent tool", category="no-dispatch-on-host")

    def errs(d, pptx, evidence=None):
        e = []
        gate.check_design_plan(evidence or {}, d, pptx, e)
        return e

    d, x = deck("noplan", 2)
    e = errs(d, x)
    if not any("no art-director plan" in m and "no-dispatch-on-host" in m for m in e):
        out.append("Codex: a deck with no recorded design plan was not refused with both routes named: %s" % e)
    d, x = deck("worldmissing", 3)
    plan(d, "world: the street — slides 2-3 — one place, camera per slide")
    if not any("camera on the world" in m for m in errs(d, x)):
        out.append("Codex: a planned world the deck never draws passed: %s" % errs(d, x))
    d, x = deck("worldbuilt", 3, world_on=(2, 3))
    plan(d, "world: the street — slides 2-3 — one place, camera per slide")
    if errs(d, x):
        out.append("Codex: a world drawn on its planned slides, recorded self-authored, was refused: %s" % errs(d, x))
    d, x = deck("eyebrows", 6, eyebrow=True)
    plan(d, "world: none — template-locked: CI fixture")
    if not any("MACHINE LOOK" in m for m in errs(d, x)):
        out.append("Codex: an eyebrow over every title passed the hand-off")
    kept = {"design": {"machine_look": {"kept": "the client's house style sets a section label over each title"}}}
    if any("MACHINE LOOK" in m for m in errs(d, x, kept)):
        out.append("Codex: a machine look KEPT with a written reason was still refused")

    # the plan says the host cannot dispatch, but an ISOLATED critic reviewed the deck
    d, x = deck("dispatched", 3)
    plan(d, "world: none — template-locked: CI fixture")
    (d / "crit.json").write_text(json.dumps({"reviewer": {"origin": "isolated", "identity": "critic-a"}}))
    ev = {"critics": [{"lens": "design", "review": "crit.json"}]}
    if not any("CAN" in m and "dispatch" in m for m in errs(d, x, ev)):
        out.append("Codex: a no-dispatch-on-host plan beside an isolated critic passed: %s" % errs(d, x, ev))
    (d / "crit.json").write_text(json.dumps({"reviewer": {"origin": "self-review", "identity": "builder"}}))
    if any("dispatch" in m for m in errs(d, x, ev)):
        out.append("Codex: a no-dispatch-on-host plan beside an honest self-review was refused")

    # DRAWN CHART: a low component count is no fault; bars put together from rectangles are, unless a reason is recorded
    (d / "build_deck.py").write_text("import deckkit as dk\ndk.box(s, 1, 1, 2, 2)\ndk.text(s, 1, 1, 2, 1, [])\n")
    if any("DRAWN CHART" in m or "form reach" in m for m in errs(d, x)):
        out.append("Codex: an all-box/text build was refused for its component count")
    import deckkit as _dk
    from pptx import Presentation as _P
    _p = _P(str(x))
    for _i, _v in enumerate((94, 81, 57)):
        _dk.box(_p.slides[1], 3, 1.2 + 0.7 * _i, _v / 94 * 4, 0.4, fill=_dk.BLUE)
        _dk.text(_p.slides[1], 7.2, 1.2 + 0.7 * _i, 1.2, 0.4, [[(str(_v) + "%", 14, _dk.DEEP, True, False)]])
    _p.save(str(x))
    if not any("DRAWN CHART" in m for m in errs(d, x)):
        out.append("Codex: a chart drawn from rectangles passed with no recorded reason")
    fr = {"design": {"form_reach": {"waived": "a hand-ruled ledger page that no component draws"}}}
    if any("DRAWN CHART" in m for m in errs(d, x, fr)):
        out.append("Codex: a drawn chart kept with a written reason was still refused")

    # DENSITY: a wall of words on every slide; only the USER's text-heavy choice waives it
    d2 = base / "dense"
    d2.mkdir()
    prs = dk.blank_deck()
    for i in range(3):
        sl = dk.add_slide(prs)
        dk.text(sl, 0.6, 0.6, 8.8, 4.5, [[(" ".join(["word"] * 110), 14, dk.DEEP, False, False)]])
    prs.save(str(d2 / "deck.pptx"))

    def dens(ev):
        e = []
        gate.check_density(dict(ev, delivery="presented"), d2 / "deck.pptx", e)
        return e
    if not any("text budget" in m for m in dens({})):
        out.append("Codex: three 110-word slides passed the presented text budget")
    w = {"kind": "density", "reason": "the reader takes this deck home to read"}
    if not any("does not apply" in m for m in dens({"waivers": [w], "interview": {"density": "balanced"}})):
        out.append("Codex: a density waiver on a BALANCED interview was honoured")
    user = {"waivers": [w], "interview": {"density": "text-heavy",
                                          "picks": [{"axis": "density", "source": "user"}]}}
    if dens(user):
        out.append("Codex: the user's own text-heavy choice did not waive density: %s" % dens(user))
    return out


def main() -> int:
    gate = load_gate()
    with tempfile.TemporaryDirectory(prefix="codex-gate-") as name:
        root = Path(name)
        evidence, lint, components, build = fixture(root)
        icon = root / evidence["icons"][0]["asset"]
        errors = gate.evaluate(lint, components, build, evidence, root)
        failures = []
        if errors:
            failures.append("valid evidence unexpectedly blocked:\n" + "\n".join(errors))

        evidence_path = root / ".codex-deck-evidence.json"
        lint_path = root / "lint-final.json"
        components_path = root / "components-final.json"
        receipt_path = root / ".codex-delivery-receipt.json"
        write_json(evidence_path, evidence)
        write_json(lint_path, lint)
        write_json(components_path, components)
        run = subprocess.run(
            [
                sys.executable, str(SCRIPTS / "codex_delivery_gate.py"),
                "--lint", str(lint_path),
                "--components", str(components_path),
                "--build-script", str(build),
                "--evidence", str(evidence_path),
                "--receipt", str(receipt_path),
            ],
            text=True, capture_output=True,
        )
        if run.returncode or not receipt_path.exists():
            failures.append("a valid gate run did not emit a PASS receipt:\n" + run.stdout + run.stderr)
        deck_path = root / evidence["deck"]["pptx"]
        guard = subprocess.run(
            [sys.executable, str(SCRIPTS / "codex_handoff_guard.py"), "--receipt", str(receipt_path), "--deck", str(deck_path)],
            text=True, capture_output=True,
        )
        if guard.returncode:
            failures.append("a matching PASS receipt was rejected by the hand-off guard:\n" + guard.stdout + guard.stderr)
        tampered = root / "tampered-deck.pptx"
        tampered.write_bytes(deck_path.read_bytes() + b"tampered")
        guard = subprocess.run(
            [sys.executable, str(SCRIPTS / "codex_handoff_guard.py"), "--receipt", str(receipt_path), "--deck", str(tampered)],
            text=True, capture_output=True,
        )
        if guard.returncode == 0:
            failures.append("a receipt for a different PPTX passed the hand-off guard")

        evidence["runtime"] = "openai-gpt-bridged"
        errors = gate.evaluate(lint, components, build, evidence, root)
        if errors:
            failures.append("a bridged GPT Store runtime was incorrectly blocked:\n" + "\n".join(errors))
        evidence["runtime"] = "codex"

        lint["stats"]["warnings"] = ["card_dominance"]
        evidence["waivers"] = [
            {
                "kind": "stats",
                "warning": "card_dominance",
                "reason": "The deliberate scorecard composition is the approved signature move.",
            }
        ]
        errors = gate.evaluate(lint, components, build, evidence, root)
        if errors:
            failures.append("a documented, deliberate statistics waiver was blocked:\n" + "\n".join(errors))
        lint["stats"]["warnings"] = []
        evidence["waivers"] = []

        # THE LENGTH AXIS. It is the interview question that disappears on a runtime with no
        # choice UI — nothing downstream demands it, so nothing notices — and the observed symptom
        # is a deck silently built at ONE page. `interview.record` cannot stand in for it: a
        # 12-char free-text floor passes a stub.
        _len = evidence["interview"].pop("length")
        errors = gate.evaluate(lint, components, build, evidence, root)
        if not any("interview.length" in error for error in errors):
            failures.append("an interview with no recorded deck length passed the gate")
        evidence["interview"]["length"] = _len
        errors = gate.evaluate(lint, components, build, evidence, root)
        if errors:
            failures.append("restoring interview.length did not clear the gate:\n" + "\n".join(errors))

        evidence["critics"][0]["pptx_sha256"] = "0" * 64
        errors = gate.evaluate(lint, components, build, evidence, root)
        if not any("not bound to the final PPTX" in error for error in errors):
            failures.append("a critic review for a stale deck passed the gate")
        evidence["critics"][0]["pptx_sha256"] = evidence["deck"]["sha256"]

        bad_review = root / "critic-content.json"
        write_json(
            bad_review,
            {"purpose": "This artifact is intentionally incomplete but not empty.", "verdict": "consent"},
        )
        evidence["critics"][0]["sha256"] = sha256(bad_review)
        errors = gate.evaluate(lint, components, build, evidence, root)
        if not any("invalid critic schema" in error for error in errors):
            failures.append("an incomplete critic review passed the gate")

        write_json(bad_review, critic("content"))
        evidence["critics"][0]["sha256"] = sha256(bad_review)
        components = {
            "clusters": [{"slide": 1, "pattern": "equal tiles", "suggest": ["scorecard"]}],
            "actionable": [],
            "suppressed_by": ["scorecard"],
        }
        errors = gate.evaluate(lint, components, build, evidence, root)
        if not any("does not match a fresh audit" in error for error in errors):
            failures.append("a stale or fabricated component audit passed the gate")

        component_errors = []
        gate.check_components(
            evidence,
            {
                "clusters": [{"slide": 1, "pattern": "tile row", "suggest": ["scorecard"]}],
                "suppressed_by": ["org_tree"],
            },
            {1: {"function": "slide_01", "components": ["org_tree"]}},
            {"slide_01": {"org_tree"}},
            component_errors,
        )
        if component_errors:
            failures.append("a same-slide, registered component emitter was incorrectly blocked")

        # 🔴 THE STEP-2 MATERIAL PROBE, which this gate did not require at all until now — it was
        # a floor on the shared path only, so a Codex-verified deck skipped it. Four ways to fail:
        components = fresh_component_audit(build, root / evidence["deck"]["pptx"])
        keep_probe = json.loads(json.dumps(evidence["design"]["material_probe"]))

        del evidence["design"]["material_probe"]
        errors = gate.evaluate(lint, components, build, evidence, root)
        if not any("material_probe" in e for e in errors):
            failures.append("a design plan with NO material probe passed the Codex gate — the "
                            "Step-2 artifact the shared gate has always demanded")

        # `conservative` carves the ANCHOR proof and deliberately does NOT carve this one.
        evidence["design"]["material_probe"] = {
            "waived": "the deck is deliberately restrained, no signature risk was taken",
            "waived_category": "conservative"}
        errors = gate.evaluate(lint, components, build, evidence, root)
        if not any("material_probe" in e and "conservative" in e for e in errors):
            failures.append("`conservative` waived the material probe — it carves the anchor proof "
                            "(no risk taken, nothing to prove) but not the question of what the "
                            "device is MADE of, and the error must say so")

        evidence["design"]["material_probe"] = {"waived": "locked corporate template",
                                                "waived_category": "registered-template"}
        errors = gate.evaluate(lint, components, build, evidence, root)
        if any("material_probe" in e for e in errors):
            failures.append("a properly-claimed carve was blocked: "
                            + "; ".join(e for e in errors if "material_probe" in e))

        # (deep-copy on every restore: binding the name to `keep_probe` and then mutating it would
        # corrupt the pristine copy, and every later "restore" would restore the corruption)
        evidence["design"]["material_probe"] = json.loads(json.dumps(keep_probe))
        evidence["design"]["material_probe"]["pptx_sha256"] = "0" * 64
        errors = gate.evaluate(lint, components, build, evidence, root)
        if not any("material_probe" in e and "final PPTX" in e for e in errors):
            failures.append("a probe PNG unbound to the delivered PPTX passed — a render of an "
                            "earlier build is not evidence about the deck being handed over")
        evidence["design"]["material_probe"] = json.loads(json.dumps(keep_probe))

        evidence["design"]["material_probe"]["safe_version"] = "nicer"
        errors = gate.evaluate(lint, components, build, evidence, root)
        if not any("safe_version" in e for e in errors):
            failures.append("a one-word `safe_version` passed — the comparison IS the test")
        evidence["design"]["material_probe"] = json.loads(json.dumps(keep_probe))

        # ...and the SHARED gate's spelling (`png`) must not be rejected here either — the
        # `path`-vs-`png` split is exactly what anchor_proof.py was created after.
        evidence["design"]["material_probe"] = json.loads(json.dumps(keep_probe))
        evidence["design"]["material_probe"]["png"] = \
            evidence["design"]["material_probe"].pop("path")
        errors = gate.evaluate(lint, components, build, evidence, root)
        if any("material_probe" in e for e in errors):
            failures.append("a probe spelled the SHARED gate's way (`png`) was rejected by the "
                            "Codex gate: " + "; ".join(e for e in errors if "material_probe" in e))
        evidence["design"]["material_probe"] = json.loads(json.dumps(keep_probe))

        # ...and the fixture's own probe, correctly filled, must not be blocked.
        errors = gate.evaluate(lint, components, build, evidence, root)
        if any("material_probe" in e for e in errors):
            failures.append("the fixture's valid material probe was blocked: "
                            + "; ".join(e for e in errors if "material_probe" in e))

        proof = root / evidence["design"]["signature_proof"]["path"]
        proof.write_bytes(b"")
        evidence["design"]["signature_proof"]["sha256"] = sha256(proof)
        errors = gate.evaluate(lint, components, build, evidence, root)
        if not any("signature_proof" in error for error in errors):
            failures.append("an empty signature proof passed the gate")

        write_png(icon, 240, 240, alpha=True)
        evidence["icons"][0]["sha256"] = sha256(icon)
        errors = gate.evaluate(lint, components, build, evidence, root)
        if not any("thumbnail blur" in error for error in errors):
            failures.append("a low-resolution icon thumbnail passed the gate")

        write_png(icon, 512, 512, alpha=False)
        evidence["icons"][0]["sha256"] = sha256(icon)
        errors = gate.evaluate(lint, components, build, evidence, root)
        if not any("transparent alpha" in error for error in errors):
            failures.append("a matted icon asset without alpha passed the gate")

        write_png(icon, 512, 512, alpha=True)
        evidence["icons"][0]["sha256"] = sha256(icon)
        build.write_text(
            build.read_text(encoding="utf-8") + "\nimport subprocess\nsubprocess.run(['qlmanage', '-t'], check=False)\n",
            encoding="utf-8",
        )
        evidence["build"]["sha256"] = sha256(build)
        errors = gate.evaluate(lint, components, build, evidence, root)
        if not any("Quick Look thumbnail generation" in error for error in errors):
            failures.append("a Quick Look icon rasterization workaround passed the gate")

        # Every STRICT_STATS name must be a code lint_deck.py can actually EMIT. The test above
        # feeds the gate `["card_dominance"]` -- the gate's own expected shape -- so it proves the
        # logic and nothing about the vocabulary. Measured before this check existed: `cjk_risk`
        # and `color_envelope` matched no linter output at all, so two of the seven entries were
        # a gate believing it enforced something it could never see. The real codes are
        # `cjk_tight_leading` and `envelope_monoculture`. This is a cross-file agreement, which is
        # decidable by a program and therefore should never again be left to someone remembering.
        import re as _re

        _src = (pathlib.Path(__file__).resolve().parent.parent
                / "scripts" / "lint_deck.py").read_text(encoding="utf-8")
        emitted = {"_".join(m.group(1).strip().lower().split())
                   for m in _re.finditer(r"[\"\']([A-Z][A-Z0-9 \-/&]{2,40}):", _src)}
        # the accessibility tier: an objective floor on the per-slide `warnings` stream, which
        # previously had NO strict path at all (errors blocked, stats could be waived, per-slide
        # warnings were unreachable from here). Both directions, plus the rubber-stamp guard.
        _a11y = {"stats_warnings": [], "warnings": [
            {"slide": 8, "text": "ICON CONTRAST: icon ink #C08A2E on #F5F1E6 — 2.69:1 "
                                 "(<3:1, WCAG 1.4.11)."}]}

        def _a11y_errs(ev):
            errs: list[str] = []
            gate.check_lint(_a11y, "presented", ev, errs)
            return [e for e in errs if "1.4.11" in e]

        if not _a11y_errs({}):
            failures.append("an icon below the WCAG 1.4.11 3:1 floor passed the codex gate")
        if _a11y_errs({"waivers": [{"kind": "a11y", "warning": "ICON CONTRAST",
                                    "reason": "decorative flourish; meaning is carried by the "
                                              "label beside it"}]}):
            failures.append("a properly reasoned a11y waiver was still blocked")
        if not _a11y_errs({"waivers": [{"kind": "a11y", "warning": "ICON CONTRAST",
                                        "reason": "ok"}]}):
            failures.append("a rubber-stamp waiver (<12 chars of reason) was accepted")
        _unrelated = {"stats_warnings": [], "warnings": [
            {"slide": 3, "text": "TEXT WALL: slide 3 carries a reading load of ~95 words"}]}
        _e: list[str] = []
        gate.check_lint(_unrelated, "presented", _e, [])
        if [x for x in _e if "1.4.11" in x]:
            failures.append("an unrelated per-slide warning was treated as an a11y floor")

        unreachable = sorted(name for name in gate.STRICT_STATS if name not in emitted)
        if unreachable:
            failures.append(
                "STRICT_STATS names that lint_deck.py never emits, so the gate can never fire "
                "on them: " + ", ".join(unreachable))

        # ADVERSARY-FOUND, two ways the arc/slides/checkpoint changes broke on their own skeleton:
        #
        # (1) `--init` wrote `"candidates": ["<one descriptive string>"]` and check_content then did
        #     `str(c.get("name") …)` over it — an uncaught AttributeError on the exact evidence file
        #     the gate itself emits. A gate that crashes on `--init` output cannot be run at all.
        # (2) The unedited skeleton, with its `<placeholder>` fields, cleared every width floor and
        #     PASSED — the same blindness the shared gate had.
        init_path = root / "init-evidence.json"
        init_run = subprocess.run(
            [sys.executable, str(SCRIPTS / "codex_delivery_gate.py"), "--init", str(init_path)],
            text=True, capture_output=True)
        if init_run.returncode or not init_path.exists():
            failures.append("codex_delivery_gate.py --init did not write a skeleton:\n"
                            + init_run.stdout + init_run.stderr)
        else:
            skeleton = json.loads(init_path.read_text(encoding="utf-8"))
            crash = subprocess.run(
                [sys.executable, str(SCRIPTS / "codex_delivery_gate.py"),
                 "--lint", str(lint_path), "--components", str(components_path),
                 "--build-script", str(build), "--evidence", str(init_path)],
                text=True, capture_output=True)
            if "Traceback" in crash.stderr or "AttributeError" in (crash.stdout + crash.stderr):
                failures.append("the gate CRASHES on its own --init skeleton:\n" + crash.stderr)
            # The skeleton is placeholder-filled, so it must be BLOCKED (cleanly), never accepted.
            init_errors = gate.evaluate(lint, components, build, skeleton, root)
            if not init_errors:
                failures.append("the unedited --init skeleton PASSED the gate — placeholders are "
                                "clearing the width floors")

        # And on the real fixture: swap a filled candidate field for a raw `--template` placeholder
        # and confirm it is refused, so the guard is doing work rather than being always-on.
        placeholder_ev = json.loads(json.dumps(evidence))
        placeholder_ev["content"]["arc"]["candidates"][0]["audience_question"] = \
            "<the question this room is actually asking>"
        errs = gate.evaluate(lint, components, build, placeholder_ev, root)
        if not any("placeholder" in e for e in errs):
            failures.append("a raw --template placeholder in a candidate field passed the codex gate")

        # An unattested icon names WHICH icon and the row that attests it — a docs-only run spent
        # seven gate runs guessing the row shape and finally emptied the declared icons to pass.
        _msgs = gate.attestation_faults({"z1"}, {"icon-bike"}, [], [{"id": "icon-bike", "result": "pass"}])
        _icon = " ".join(m for m in _msgs if "icon" in m)
        if not ("icon-bike" in _icon and '"result": "pass"' in _icon and '"observed"' in _icon):
            failures.append("an unattested icon does not name the icon and the icon_checks row shape: " + _icon[:300])
        _zone = " ".join(m for m in _msgs if "hotspot" in m)
        if not ("z1" in _zone and "hotspot_checks" in _zone):
            failures.append("an unattested hotspot does not name the zone and the row: " + _zone[:300])
        if gate.attestation_faults({"z1"}, {"i"}, [{"id": "z1", "result": "pass", "observed": "the label clears the bar"}],
                                   [{"id": "i", "result": "pass", "observed": "a bicycle for the rides KPI"}]):
            failures.append("fully attested zones and icons were refused")

        # A self-review cannot have a fresh context. The gate used to demand fresh_context: true of
        # EVERY reviewer while allowing self-review under a waiver — so a run with no subagents had
        # to write a false record to pass (a real docs-only run did exactly that).
        rf = gate.reviewer_faults
        if rf({"origin": "isolated", "identity": "critic-a", "fresh_context": True}, waived=False):
            failures.append("an isolated reviewer with a fresh context was refused")
        if not rf({"origin": "isolated", "identity": "critic-a", "fresh_context": False}, waived=False):
            failures.append("an isolated reviewer WITHOUT a fresh context passed")
        if rf({"origin": "self-review", "identity": "the builder", "fresh_context": False}, waived=True):
            failures.append("an honest self-review (fresh_context false) under a waiver was refused: "
                            + "; ".join(rf({"origin": "self-review", "identity": "the builder",
                                            "fresh_context": False}, waived=True)))
        if not rf({"origin": "self-review", "identity": "the builder", "fresh_context": True}, waived=True):
            failures.append("a self-review claiming a fresh context passed — that record is false")
        if not rf({"origin": "self-review", "identity": "the builder", "fresh_context": False}, waived=False):
            failures.append("a self-review with no critic-independence waiver passed")

        # A VISUAL-LANGUAGE page is drawn with the KIT's own calls (k.frame, k.text): the gate read only `dk.<helper>`
        # calls, so such a page was "absent from the build script" and a template deck could not pass on Codex.
        _vlb = root / "build_vl.py"
        _vlb.write_text("import deckkit as dk, visual_languages as vl\n"
                        "def slide_01(prs, k):\n    k.cover(k.new_slide(), title='A')\n"
                        "def slide_02(prs, kit):\n    s = kit.new_slide(ground='flip')\n    kit.frame(s, title='B')\n"
                        "def slide_03(prs, k):\n    pass\n"
                        "def main(prs):\n    look = vl.use('tally', prs)\n    look.closing(look.new_slide(), title='C')\n"
                        "    dk.lint_layout(prs, strict=True)\n", encoding="utf-8")
        _calls, _ = gate.parse_script(_vlb, [])
        def _absent(fn, comps=()):
            errs = []
            gate.check_components({}, {"clusters": []}, {1: {"function": fn, "components": list(comps)}}, _calls, errs)
            return errs
        for fn, comps in (("slide_01", ["cover"]), ("slide_02", ["new_slide", "frame"]), ("main", ["closing"])):
            if _absent(fn, comps):
                failures.append("Codex: a page drawn with the language's own calls was refused: " + "; ".join(_absent(fn, comps)))
        if not _absent("slide_03"):
            failures.append("Codex: an empty slide function passed as a built page")
        if not _absent("slide_01", ["frame"]):
            failures.append("Codex: a component the page never calls passed")

        # PARITY with render_deck --gate-check (2026-12-14): the art director's plan — world, hero,
        # grounds, headlines — and the MACHINE LOOK block reach the Codex hand-off too, through the
        # same design_plan_record / check_design_tells code, recorded the way a Codex host can.
        failures += _design_plan_parity(gate, root)
        _sm = json.loads(json.dumps(evidence))
        _sm["design"]["signature_move"] = "a nice gradient"
        if not any("SAFE CATALOGUE" in m for m in gate.evaluate(lint, components, build, _sm, root)):
            failures.append("Codex: `a nice gradient` passed as the signature move")

        if failures:
            print("\n".join("FAIL: " + failure for failure in failures))
            return 1
    print("ok - Codex delivery gate rejects icon-rasterization and historical bypasses, and "
          "every STRICT_STATS name is a code the linter really emits")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
