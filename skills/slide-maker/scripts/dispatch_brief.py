#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Write the deck's dispatch brief ONCE, then point every subagent at it.

Why this exists
---------------
Measured on a real 14-slide build: nine subagent dispatches cost **41,203 output tokens —
~12.5 minutes**, the most expensive turn class in the whole pipeline, at ~4,600 tokens per
dispatch. Almost none of that was per-dispatch information. Every prompt re-stated the same
interview answers, the same absolute paths, the same search cap, the same auto-waiver state and
the same CONTRACT CARD; what genuinely differed was a lens letter, a section range, or a round
number — a few dozen tokens.

Prose cannot fix this. "Don't repeat yourself in dispatch prompts" is exactly the class of
instruction this skill keeps proving gets skipped, because nothing reports it: the dispatch
works, the subagent does its job, and the bill arrives as wall clock nobody attributes. So the
repetition is removed structurally — the shared part becomes a FILE the subagent reads, and the
dispatch prompt becomes a pointer.

There is a fidelity dividend, and it may matter more than the minutes. `references/critic-panel.md`
requires the CONTRACT CARD to be assembled from the approved plans "declarations only, never
rationale" at EVERY critic dispatch, and warns that reconstructing it from memory is how a
declared contract quietly stops matching what was approved. A file written once and read by all
is the same card every time, by construction.

What it does NOT do
-------------------
It does not invent content. The brief is written by the coordinator, from the approved plans;
this tool creates the skeleton, refuses to hand out a prompt while required sections are still
unfilled, and prints the pointer. A brief that lies is still a brief that lies — being in a file
does not make it true.

The brief is written to a SCRATCH path, never into the deliverable folder
(`references/checkpoint-convention.md`: plan files never ship beside the deck).

Usage
-----
  python3 scripts/dispatch_brief.py init  --deck <deck-dir>          # create + print the path
  python3 scripts/dispatch_brief.py check --brief <path> [--role design] # gate: all sections filled?
  python3 scripts/dispatch_brief.py prompt --brief <path> \\
          --role critic --lens A --round 2                           # print the dispatch prompt
  python3 scripts/dispatch_brief.py prompt --brief <path> \\
          --role critic --lens AB --round 1                          # the fast tier's sole critic
  python3 scripts/dispatch_brief.py prompt --brief <path> \\
          --role section --section 2 --slides 6-10
"""
import argparse
import os
import re
import sys
import tempfile

# Sections the brief must carry. Each maps to the thing a dispatched agent otherwise has to be
# told inline, every single time. The TODO marker is what `check` looks for.
TODO = "<<FILL>>"
SECTIONS = [
    ("Deck", "absolute path of the deck dir + the .pptx filename"),
    ("Interview answers", "purpose · audience · time · delivery context · primary goal · "
                          "density · tone · language · template decision · review tier (chosen "
                          "at the POST-BUILD question, not the interview — 'pending' before it)"),
    ("Mode", "standard, or a per-deck AUTO WAIVER (say which, and that checkpoints post as FYI)"),
    ("Search cap", "planned / spent, and 'do not search at all' when the deck is local-sourced"),
    ("Source material", "what it is and where it lives, the condense/verbatim/hybrid answer, and "
                        "the WEB-SUPPLEMENT answer: (a) source only / (b) named gaps only / "
                        "(c) free within a cap — plus the gaps you named. On (a), a claim the "
                        "source cannot settle stays flagged, never filled from memory"),
    ("Contract card", "assembled from the APPROVED plans — declarations only, never rationale. "
                      "Full required field list: references/critic-panel.md -> 'The CONTRACT CARD'"),
    ("Approved plans", "absolute path of each APPROVED plan file, `pending` until it is approved. The "
                       "design dispatch reads the content plan from here; a section author needs both"),
]

# The plan FILES, which the brief POINTS AT rather than copies (audit 2026-10-29: the design prompt said
# the approved content plan was "in the deck brief", and the brief had no slot for it). Written `pending`
# by init, because the planner is dispatched before any plan exists; each role below cannot start until
# the plans it reads are named AND exist.
PLAN_KEYS = ("content plan", "design plan")
PLANS_NEEDED = {"design": ("content plan",), "section": ("content plan", "design plan")}

ROLE_PROMPTS = {
    "critic": (
        "You are an INDEPENDENT CRITIC applying **LENS {lens} ONLY** for the slide-maker skill.\n"
        "🔴 Read `{skill}/agents/critic.md` and apply ONLY lens {lens} (plus the shared "
        "high-recurrence box). Read `{skill}/references/review-rubrics.md` for your lens, and the "
        "ONE per-purpose section matching this deck's purpose — not the other eight.\n"
        "🔴 Read the deck brief and CONTRACT CARD at `{brief}` before you open a slide.\n"
        "Round {round}. Judge the RENDERED PIXELS in `{renders}`; the deck is `{deck}`.\n"
        "You judge, you do not co-design. Return the review JSON your brief specifies; it is "
        "validated by `validate_review.py critic`, so a non-conforming review is rejected."),
    "critic_sole": (
        "You are the SOLE CRITIC of the `fast` review tier for the slide-maker skill: you carry BOTH lenses.\n"
        "🔴 Read `{skill}/agents/critic.md` and run lens A (content · fidelity · narrative) and lens B "
        "(design · layout · legibility) as two passes over the whole deck (plus the shared "
        "high-recurrence box) — list both in `coverage.passes` and fill both lens audits and both probes, "
        "as critic.md asks of a sole critic. Read `{skill}/references/review-rubrics.md` for both lenses, "
        "and the ONE per-purpose section matching this deck's purpose — not the other eight.\n"
        "🔴 Read the deck brief and CONTRACT CARD at `{brief}` before you open a slide.\n"
        "Round {round}. Judge the RENDERED PIXELS in `{renders}`; the deck is `{deck}`.\n"
        "You judge, you do not co-design. Return the review JSON your brief specifies; it is "
        "validated by `validate_review.py critic`, so a non-conforming review is rejected."),
    "section": (
        "Author ONE section of this deck as a Python module, per the slide-maker skill.\n"
        "🔴 Read the deck brief and the CONTRACT CARD at `{brief}` first, then the APPROVED content plan "
        "`{content_plan}` and design plan `{design_plan}`.\n"
        "🔴 Copy the scaffold in `{skill}/references/examples/section_example.py`: import the "
        "shared `style`, expose `build_section(prs)`, one function per slide with its plan-row "
        "docstring, and set START_PAGE so page numbers stay continuous.\n"
        "You own SECTION {section} — slides {slides}. Do not restyle: palette, type and chrome all "
        "come from `style.py`, which is already fixed.\n"
        "Self-render just your section to check it, then return the finished module path plus a "
        "one-line slide -> function index so the coordinator never has to grep for a slide."),
    "planner": (
        "You are the CONTENT PLANNER for this deck, per the slide-maker skill.\n"
        "🔴 Read `{skill}/agents/content-planner.md` and work to it, plus "
        "`{skill}/references/content-plan-spec.md` and the CONTENT lens of "
        "`{skill}/references/review-rubrics.md`.\n"
        "🔴 Read the deck brief at `{brief}` — it carries the interview answers, the source "
        "material and the search cap. Honour the cap exactly and report planned/spent.\n"
        "If the brief gives a talk length, plan what is SAID to fill it (about 200 Chinese characters or 140 words of "
        "notes per minute): how to read the figure, why the step matters, what the result does not show — never padding.\n"
        "CONTENT ONLY — no design, no colour, no layout."),
    "design": (
        "You are the ART DIRECTOR (slide-design agent) for this deck, per the slide-maker skill.\n"
        "🔴 Read `{skill}/agents/slide-design.md` and work to it.\n"
        "🔴 Read the deck brief at `{brief}`, then the APPROVED content plan at `{content_plan}` — the "
        "message is locked; you design on top of it and never re-open it.\n"
        "Design the deck at the BOLDNESS the brief derives from the purpose (conservative · balanced+ · bold · "
        "experimental — never raise it on your own), and inside the floors: one clear peak page, type drama, pages whose form "
        "is the idea, and light/dark pacing — interior beats that flip against the deck's ground, decided in "
        "the Deck rhythm's `grounds:` line, and a `hero:` page whose number or words reach 2.5x the deck's typical "
        "top type size with the lead colour at full strength. Density is balanced (one short sentence per point beside a visual) unless the brief "
        "records the user's own text-heavy choice — prose goes to the speaker notes. A visual language is a "
        "vocabulary, not the layouts: compose the signature, densest and key-data pages for this content. "
        "Icons are the default on categorical content; reach for a deckkit component before hand-building "
        "a form (`python3 {skill}/scripts/sigs.py --list`).\n"
        "🔴 THE REGISTER comes with the purpose (`python3 {skill}/scripts/purposes.py --brief <purpose>`, its "
        "REGISTER line): evidence (academic — assertion-evidence, real figures, restraint), readout, or world. "
        "Decide the plan's `world:` line from it: when the subject has a real space or object at its centre (a shop, "
        "a product, a city, an organism, a site all do) AND it can be drawn so a stranger names it at a glance "
        "(never abstract tiles standing in for a place — then the photographs carry it), draw "
        "it ONCE with `scene.World` and make each slide a camera on it (wide, closer, pull back; Morph joins "
        "them — `slide_world_*` in references/examples/build_example_generic.py), else `world: none — "
        "<category>: <why>`. One ground for the deck is fine; the `hero:` page — where the content plan's deck "
        "message lands — is painted in its own colour.\n"
        "COLOUR: soft blocks on a neutral ground. Before choosing hues, list the KINDS OF THING the content keeps showing (the parts of "
        "a model, the options compared, the actors, the stages) and give each its own pale hue, the same on every page; the "
        "one thing the deck is about gets the LEAD, the only strong colour. White or barely tinted paper, dark ink, flat "
        "fills with dark words in them, context in grey. Peers of one kind share a colour: no rainbow over equal items. "
        "Where a page opens ONE thing up, its parts are the kinds there: tell them apart, or keep the lead for the part that "
        "matters and set the rest in its wash or grey. A page or cover motif whose every block is the lead has no lead. "
        "Colour belongs to things, never to chapters or moods. A dark page is "
        "welcome where it earns it (cover, claim, headline result), always the deck's own ink as the ground, so it belongs to "
        "the rest. Take the hues from the subject, then `python3 {skill}/scripts/palette_audit.py --scheme "
        "<lead>,<kind>,<kind>…` prints every tone with its ratio for the plan's palette line. Look at the built page and "
        "judge it: one hue everywhere is monotone, every block equally strong is a toy box, everything faint has no "
        "peak. A brand, template, chosen visual language or stated wish comes before this.\n"
        "In every register: no eyebrow over each title, no running corner label, no row of "
        "equal number tiles, no headline that repeats the number under it; colour from the subject's own "
        "material or encoding a measure, never a stock pair (cream + muted red, black + neon, navy + a hot orange). "
        "The render lint names each of these as MACHINE LOOK.\n"
        "INTERIOR PAGES, each by its own job. For every page first name the ONE thing the eye must land on (a number, "
        "the bend in a curve, the step that fails, a phrase) and what it reads next; pick the form after that, from how "
        "the items relate: an order, a part of a whole, a contrast, a cause, a place. Three equal columns with an icon "
        "each say only 'here are three things' — right for a true set of equals, once. The two or three pages where the argument turns "
        "(the claim, the key step, the result) are each composed big: a number or phrase at poster size, or the "
        "evidence filling the page, with its conclusion marked ON it rather than in a box beside it. A headline result "
        "is never only the tallest bar of an ordinary chart. A comparison of "
        "values is a native `deckkit.table()` (its cells take formulas as typed) or a native chart, never loose text "
        "boxes. On a presented deck a mechanism, path or trend may be drawn in its own direction, "
        "`with b.step(wipe='left')`; everything else keeps the plain reveal.\n"
        "THE THREAD: read the takeaways in order as one paragraph. Where a page does not follow from the one before, "
        "carry the link on the page itself (repeat the term, answer its question, keep its colour or object) — do not "
        "reorder an approved plan; name the gap in your return.\n"
        "🔴 BEFORE writing the plan, build the MATERIAL PROBE yourself (slide-design.md §8; not on a registered or provided "
        "template, a copied example or a 1-2 slide job: record that as its waiver): the signature page "
        "in the deck's `build_<deck>.py`, rendered and looked at; the plan's `material probe:` line carries its PNG "
        "and the safe-version sentence. Keep its code — it becomes the anchor proof's `signature` slide.\n"
        "Return the Design plan with every required field, including the gate line, as markdown in "
        "slide-design.md's Output shape — it is recorded with design_plan_record.py."),
}


def _skill_root():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _default_brief_path(deck_dir):
    name = os.path.basename(os.path.abspath(deck_dir.rstrip("/"))) or "deck"
    return os.path.join(tempfile.gettempdir(), "slide-maker-brief-{}.md".format(name))


def cmd_init(args):
    path = args.out or _default_brief_path(args.deck)
    if os.path.exists(path) and not args.force:
        sys.stderr.write("dispatch_brief: {} already exists — pass --force to overwrite, or edit "
                         "it in place (that is the normal case: write it once, reuse it).\n"
                         .format(path))
        return 1
    lines = ["# Deck brief — read this before doing anything",
             "",
             "Written ONCE by the coordinator, read by every dispatched agent. If something here",
             "is wrong, fix it HERE — the agents all read this copy, so a fix reaches all of them.",
             ""]
    for name, hint in SECTIONS:
        body = (["{}: pending".format(k) for k in PLAN_KEYS] if name == "Approved plans" else [TODO])
        lines += ["## {}".format(name), "*({})*".format(hint)] + body + [""]
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    print(path)
    print("\nFill every {} section, then:  dispatch_brief.py check --brief {}"
          .format(TODO, path), file=sys.stderr)
    return 0


def _unfilled(path):
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    missing = []
    for name, _hint in SECTIONS:
        if name == "Approved plans":
            continue                  # per ROLE, in _plan_faults — the planner runs before any plan exists
        m = re.search(r"^##\s+" + re.escape(name) + r"\s*$(.*?)(?=^##\s|\Z)",
                      text, re.M | re.S)
        body = (m.group(1) if m else "")
        body = re.sub(r"^\*\(.*?\)\*\s*$", "", body, flags=re.M)   # drop the hint line
        if not m or TODO in body or not body.strip():
            missing.append(name)
            continue
        # SUB-FIELD check. A section can be "filled" and still be missing the one answer a
        # downstream agent needs — which is how a required field becomes decorative. Only the
        # answers with a fixed, machine-checkable vocabulary are asserted here; prose is not.
        if name == "Source material":
            low = body.lower()
            said_none = any(k in low for k in ("no source", "无用户素材", "无素材", "none provided",
                                               "no material", "no user material"))
            answered = any(k in low for k in ("source only", "仅用源", "named gaps", "点名的缺口",
                                              "free within", "上限内自由", "web-supplement",
                                              "web supplement", "不搜索", "do not search"))
            if not (said_none or answered):
                missing.append(name + " → the WEB-SUPPLEMENT answer (source only / named gaps only "
                                      "/ free within a cap). Provided material is where the gap is "
                                      "least visible: it is complete for its own purpose, not the "
                                      "deck's. Name the gaps you can already see, or say none.")
    return missing


def _plans(path):
    """{"content plan": "<path>" | "pending" | None, …} as the brief's Approved plans section names them."""
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    m = re.search(r"^##\s+Approved plans\s*$(.*?)(?=^##\s|\Z)", text, re.M | re.S)
    out = {k: None for k in PLAN_KEYS}
    for k in PLAN_KEYS:
        hit = re.search(r"^\s*[-*]?\s*" + k + r"\s*[:：]\s*(.+?)\s*$", m.group(1) if m else "", re.M | re.I)
        if hit:                         # `/path/plan.md` (approved 14:20) — the path is what is read, whatever is said after it
            v = hit.group(1).strip()
            ticked = re.match(r"`([^`]+)`", v)
            cut = re.match(r"(.+?\.(?:md|txt|json))(?=$|[\s,;(（—–])", v, re.I)
            out[k] = ticked.group(1) if ticked else v if os.path.isfile(os.path.expanduser(v)) else cut.group(1) if cut else v
    return out


def _plan_faults(path, role):
    """What the brief is missing for THIS role to start: each plan it reads, named and present on disk."""
    faults = []
    plans = _plans(path)
    base = os.path.dirname(os.path.abspath(path))
    for k in PLANS_NEEDED.get(role, ()):
        v = plans.get(k)
        if not v or v.lower() == "pending" or TODO in v:
            faults.append("Approved plans → `{}:` is {} — the {} dispatch reads that file, so name the "
                          "APPROVED plan's absolute path there".format(k, "missing" if not v else repr(v), role))
            continue
        fp = os.path.expanduser(v)
        if not os.path.isabs(fp):
            fp = os.path.join(base, fp)
        if not os.path.isfile(fp):
            faults.append("Approved plans → `{}:` names {}, which does not exist".format(k, v))
    return faults


def cmd_check(args):
    if not os.path.exists(args.brief):
        sys.stderr.write("dispatch_brief: no brief at {}\n".format(args.brief))
        return 2
    missing = _unfilled(args.brief) + (_plan_faults(args.brief, args.role) if args.role else [])
    if missing:
        sys.stderr.write("dispatch_brief: NOT READY — still unfilled: {}\n"
                         "  A dispatched agent reads this file instead of being told inline, so an\n"
                         "  unfilled section is information that reaches NOBODY.\n"
                         .format(", ".join(missing)))
        return 1
    print("brief ready: {}".format(args.brief))
    return 0


def cmd_prompt(args):
    if not os.path.exists(args.brief):
        sys.stderr.write("dispatch_brief: no brief at {} — run `init` first\n".format(args.brief))
        return 2
    missing = _unfilled(args.brief)
    if missing:
        sys.stderr.write("dispatch_brief: refusing to emit a dispatch prompt — the brief still has "
                         "unfilled sections: {}\n".format(", ".join(missing)))
        return 1
    if args.role == "critic" and not args.lens:
        sys.stderr.write("dispatch_brief: --lens is required for a critic dispatch: A = content · "
                         "fidelity · narrative, B = design · layout · legibility (the standard and "
                         "thorough tiers dispatch one critic per lens), or AB = the fast tier's SOLE "
                         "critic, which runs both lenses as two passes.\n")
        return 1
    if args.role == "section" and not (args.section and args.slides):
        sys.stderr.write("dispatch_brief: --section and --slides are required for a section "
                         "dispatch.\n")
        return 1
    plan_faults = _plan_faults(args.brief, args.role)
    if plan_faults:
        sys.stderr.write("dispatch_brief: refusing to emit a {} dispatch prompt — {}\n"
                         .format(args.role, "; ".join(plan_faults)))
        return 1
    plans = _plans(args.brief)
    deck_dir = os.path.dirname(os.path.abspath(args.brief))
    role = "critic_sole" if (args.role == "critic" and args.lens == "AB") else args.role
    if args.role == "critic":
        # The review stage's TELL THE USER line (progress.py) — said once, on the first critic dispatch.
        try:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import progress
            _d = args.deck if args.deck and os.path.isdir(args.deck) else os.path.dirname(args.deck or "")
            progress.announce(_d or os.getcwd(), "review", out=sys.stderr)
        except Exception:
            pass
    print(ROLE_PROMPTS[role].format(
        skill=_skill_root(), brief=os.path.abspath(args.brief),
        lens=args.lens or "", round=args.round, section=args.section or "",
        slides=args.slides or "", deck=args.deck or "<deck>.pptx",
        renders=os.path.join(args.deck or deck_dir, "render") if args.deck else "render/",
        content_plan=plans.get("content plan") or "pending",
        design_plan=plans.get("design plan") or "pending"))
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("init", help="create the brief skeleton")
    p.add_argument("--deck", required=True, help="deck directory (names the scratch file)")
    p.add_argument("--out", help="explicit path (default: a scratch path, never the deck folder)")
    p.add_argument("--force", action="store_true")
    p.set_defaults(fn=cmd_init)

    p = sub.add_parser("check", help="are all required sections filled?")
    p.add_argument("--brief", required=True)
    p.add_argument("--role", choices=sorted(r for r in ROLE_PROMPTS if r != "critic_sole"),
                   help="also require what THIS role reads (design: the content plan; section: both plans)")
    p.set_defaults(fn=cmd_check)

    p = sub.add_parser("prompt", help="print the short dispatch prompt")
    p.add_argument("--brief", required=True)
    p.add_argument("--role", required=True, choices=sorted(r for r in ROLE_PROMPTS if r != "critic_sole"))
    p.add_argument("--lens", choices=["A", "B", "AB"])
    p.add_argument("--round", default="1")
    p.add_argument("--section")
    p.add_argument("--slides")
    p.add_argument("--deck", help="deck dir, for the render path")
    p.set_defaults(fn=cmd_prompt)

    args = ap.parse_args()
    return args.fn(args)


try:                                            # console safety: a legacy code page must
    from _console import safe_stdio             # degrade a tick, never kill the report
    safe_stdio()
except Exception:
    pass


if __name__ == "__main__":
    sys.exit(main())
