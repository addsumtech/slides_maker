#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""sigs — print the exact call contract for several helpers in ONE lookup.

WHY THIS EXISTS, measured. On one 12-page build the author read helper signatures one at a time,
each read costing a full round-trip, and still shipped two call-shape errors that took three more
round-trips to correct: a run tuple passed with the font in the wrong position, and a colour passed
as a hex string where an RGBColor was required. Reading `deckkit.py` around a function answers one
question; planning a slide needs five answers at once, and every extra round-trip re-sends the whole
conversation (measured: ~302k tokens per call by mid-build).

So: name every helper the slide will use, get every signature back together, before writing code.

    python3 scripts/sigs.py text box native_chart takeaway_rail source_note
    python3 scripts/sigs.py --search sankey          # find helpers by name/docstring
    python3 scripts/sigs.py --full venn              # whole docstring, not just the head

Covers deckkit and designed_charts. Exits 1 if any name is unknown, with near-miss suggestions —
a typo must not read as "no such helper, hand-roll it", which is the failure this guards against.
"""
from __future__ import annotations

import argparse
import difflib
import inspect
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

# `register_surface` is here for the same reason the other two are: this lookup is where an agent
# finds out what already exists, and SKILL.md tells it that a name matching NO helper means "you
# supply the geometry". Leaving the surface kits out of it therefore did worse than hide them — it
# told anyone asking for `halftone` or `starburst` to hand-roll the thing that had just been built.
MODULES = ("deckkit", "designed_charts", "register_surface", "citations", "ornaments", "image_fx",
           "image_series", "display_type", "visual_languages", "native_art", "sci_figs", "scene", "line_words")

# The three call-shape errors that actually cost round-trips on a real build. They are properties of
# the API that no single signature line states, so they are printed with every lookup rather than
# left in one helper's docstring where only that helper's reader would find them.
CONTRACTS = """\
CALL-SHAPE CONTRACTS (the ones that have actually gone wrong):
  · a text RUN is (text, size, color, bold, italic[, font])  — font is the SIXTH item. Runs live in
    paragraphs: text(slide, x, y, w, h, [[run, run], [run]]) is TWO paragraphs.
  · MEASURING takes a DIFFERENT run shape than PLACING. measure_text(runs, w, size) wants a FLAT
    list of (text, bold) 2-tuples — not the paragraphs text() takes. SKILL.md tells you to use the
    pair together ("measure or anchor, never hand-pick a y"), so the mismatch is hit on the first
    honest attempt: passing text()'s paragraphs raises `not enough values to unpack (expected 2)`.
        h = dk.measure_text([(body, False)], w, 14)      # measure
        dk.text(s, x, y, w, h, [[(body, 14, dk.DEEP, False, False, dk.FONT)]])   # place
    🔴 …and the SAME LINE SPACING. `text()` takes `line_spacing=`; `measure_text` assumed its own
    default and nothing tied them together, so measuring at the default and placing at 1.16
    reserves ~4% too little. Measured: a divider derived from that return was drawn through the
    last line of the block above it, and BOTH linters passed the page — the geometry they check
    is computed from the same short number. Pass the value to both:
        h = dk.measure_text(runs, w, 12, line_spacing=1.16)                     # measure AT it
        dk.text(s, x, y, w, h, paras, line_spacing=1.16)                        # place AT it
    🔴 The measure and the place must name the SAME face. measure_text takes `font=` — pass it
    whenever you place in anything but the deck default, above all MONO. Measured: the same
    command string is 4.04in in Helvetica and 5.44in in Courier, so measuring mono text in the
    default face under-reports it by 26% and the box is then built to the wrong size, which every
    later check happily agrees with.
        h = dk.measure_text([(cmd, False)], w, 12, font=dk.MONO)                 # measure IN MONO
        dk.text(s, x, y, w, h, [[(cmd, 12, dk.DEEP, False, False, dk.MONO)]])    # place
  · text runs / set_font and box(fill=, grad=) take an RGBColor, "RRGGBB" or (r, g, b). box(line=) and
    anything else typed RGBColor must BE RGBColor. When unsure, wrap: RGBColor.from_string(h).
  · picture(slide, PATH, x, y, w, h, fit=…) takes the path SECOND — before the geometry, unlike
    every other placing helper. Passing it after w/h raises a `stat: path should be string … not
    float`, which reads as a broken file rather than a swapped argument.
  · value_fmt IS TWO DIALECTS, split by who renders the number. native_chart / native_dual_axis /
    native_donut / native_pareto hand it to POWERPOINT, so it is an EXCEL number-format code
    ('0.0%', '#,##0', '0.0"x"') — and native_chart raises a lecture if you pass '{...}'. sankey,
    iso_bars and the designed_charts recipes format in PYTHON, so there it is a format STRING
    ('{:.0f}', '{:.0%}'). Crossing them is silent on the sankey/iso side: the literal text
    '0%' is printed onto every node. Excel dialect for native_*, Python dialect for everything else.
  · ONE TYPE SIZE PER PARAGRAPH. lint_layout measures a paragraph's INK at its LARGEST run size, so
    a 38pt number inline with 10.5pt CJK is scored as multi-line 38pt text and "collides" with
    whatever sits below — while the frames themselves are provably fine. The fix is never a bigger
    gap; it is two blocks:
        y = place(x, y, [[("257万1,037", 38, …, FONT)]])          # the number
        place(x, y + 0.08, [[("人 · 在日外国劳动者", 10.5, …, EAFONT)]])   # its unit, separately
    Measured on one deck: 7 of the first 20 build-time criticals were this single mistake.
  · A COMPONENT OWNS ITS AXIS — never hand-derive one to overlay on it. dot_strip / dumbbell_board /
    timeline(spacing='value') reserve their own label gutter, so an axis_scale() you build from the
    same (x, w) does NOT land where theirs did. Measured: a 1.00 parity line computed that way was
    drawn to the RIGHT of the 1.18 dot — the chart contradicting its own numbers, and no lint can
    see it. Either set the component's `lo` to the threshold so the axis origin IS the reference
    (best — geometry becomes true by construction), or drop the overlay and say it in the caption.
  · highlight= SELECTS A SERIES; emphasize= selects a BAR. On a SINGLE-series column/bar chart
    highlight is a no-op that greys everything — which silently deletes a semantic-colour binding
    the whole page rests on. One series → emphasize=<category index>.
  · native_chart(kind="bar") plots the FIRST category at the BOTTOM. Feed the list ASCENDING for it
    to read as a descending ranking top-to-bottom. A ranking rendered upside down still lints clean.
  · source_note() anchors to the canvas floor and then LIFTS clear of whatever it finds — on a full
    page that walks it up INTO the content (measured: landed at y=3.88 on a 5.6in canvas, straight
    through a data row). On any dense page pass an explicit `y`, and reserve that strip when you
    compute the page's content bottom. Call it LAST either way.
  · A COLOUR TOKEN IS SCOPED TO ITS GROUND. A muted grey chosen for a light canvas measures ~3:1 on
    the dark bookend; a text-safe accent for the light ground measures ~2.9:1 on it. Keep a token
    per ground and resolve by ground (`mute_for(bg)`, `on(fill)`), never by name — the failure is
    invisible in the build and legible only in the render.
  · A HAND-MADE SHAPE KEEPS THE THEME SHADOW. add_shape() stamps <p:style> with the theme's soft
    drop shadow; `shadow.inherit = False` writes an empty effectLst that PowerPoint honours and
    LibreOffice IGNORES — so the render and the visual critic still see it. Pass every hand-made
    shape through deckkit._flat().
"""


# A RUNNABLE call per form component. Only 1 of 19 docstrings carried a copyable call, which is the
# gap between "form-selection.md told me to use a timeline" and "I hand-rolled a timeline out of box
# + text" — and a hand-rolled form re-introduces exactly the geometry the component guarantees away.
#
# Every one of these is EXECUTED by scripts/smoke_deckkit.py. A scaffold that does not run is worse
# than none: it is copied once, fails, and teaches that the tool cannot be trusted. The test is the
# guarantee; the author of this dict is not.
EXAMPLES = {
    # photo_backdrop() places the photo FULL-BLEED and returns the content rect on a solid panel
    # over the image's calmest region, plus the ink to use on it. `alt` is required and an alpha
    # under 0.88 raises: a scrim only dims linework, it does not remove it.
    "photo_backdrop": 'x, y, w, h, ink = dk.photo_backdrop(\n'
                      '    s, "skyline.png",\n'
                      '    alt="a city skyline under an open sky",\n'
                      '    credit="Photographer / CC BY-SA")     # placed INSIDE the panel\n'
                      'dk.text(s, x, y, w, 1.0, [[("The claim", 30, ink, True, False)]])\n'
                      '# panel="left"|"right"|"bottom" overrides the measurement;\n'
                      '# panel="none" gives the safe rect and an ink chosen from the image\'s own\n'
                      '# luminance - and then the contrast is yours to own.',

    # headline() draws WHERE the title sits (header | hero | lower_third | rail | none) and RETURNS
    # the body rect; build the page inside it with skeleton(band=...). The planned pages are
    # measured by the hand-off gate against the Design plan's `headlines:` line.
    "headline": 'body = dk.headline(s, "lower_third", "The claim, inside the picture",\n'
                '                   kicker="Result", image="skyline.png", alt="a city skyline")\n'
                'R = dk.skeleton(s, "statement", band=body)   # the stage above the title\n'
                '# "hero": the sentence IS the visual · "rail": title down a left rail\n'
                '# (CJK sets vertically) · "none": no visible title, the outline keeps it',

    # display_type() — one line of 120-400pt foreground ink; running off the canvas needs bleed=.
    "display_type": 'dk.display_type(s, -0.3, 1.0, "970", size=260, color=dk.DEEP,\n'
                    '                bleed="the numeral is the page; cropped at the trim on purpose")\n'
                    'dk.text(s, 5.6, 3.6, 3.8, 0.8, [[("hours watched, H1", 18, dk.DEEP, True, False)]])',

    # vertical_title() — a CJK title in vertical columns (bodyPr vert="eaVert").
    "vertical_title": 'dk.vertical_title(s, 0.6, 0.5, 1.2, 4.4, "真正能感觉到的地方", color=dk.DEEP)',

    # skeleton() RETURNS NAMED RECTS for one of the eight page ARCHITECTURES and paints nothing.
    # `plan_rhythm.py` proposes which kind each slide gets; this is how you build it.
    "skeleton": 'R = dk.skeleton(s, "split")            # statement split island dashboard\n'
                '                                       # band rail gallery full_bleed\n'
                'lx, ly, lw, lh = R["lead"]\n'
                'dk.box(s, lx, ly, lw, lh, fill=dk.DEEP)\n'
                'dk.text(s, lx + 0.25, ly + 0.2, lw - 0.5, lh - 0.4,\n'
                '        [[("the argument", 18, dk.WHITE, True, False)]])\n'
                'sx, sy, sw_, sh_ = R["support"]\n'
                'dk.text(s, sx, sy, sw_, sh_, [[("what qualifies it", 14, dk.DEEP, False, False)]])',
    # bento RETURNS RECTS and paints nothing — the shape most likely to be got wrong, because
    # every other form component in this dict draws. Written as a loop so the return value is
    # visibly the thing you build from.
    "bento": 'for i, (bx, by, bw, bh) in enumerate(\n'
             '        dk.bento(s, 0.6, 1.2, 8.8, 3.9,\n'
             '                 [(2, 2), (2, 1), (1, 1), (1, 1), (4, 1)], cols=4)):\n'
             '    fill = dk.DEEP if i == 0 else dk.TINT\n'
             '    surface = dk.skin_card(s, bx, by, bw, bh, fill=fill, emphasis=(i == 0))   # the language\'s card\n'
             '    dk.text(s, bx + 0.2, by + 0.15, bw - 0.4, bh - 0.3,\n'
             '            [[("tile %d" % i, 16 if i else 22,\n'
             '               dk.on(surface), i == 0, False)],\n'
             '             [("what it says", 14, dk.on(surface), False, False)]])   # ink picked for what it sits on',
    # qr_panel needs a PRE-RENDERED png unless segno/qrcode is installed; `size` is held to the
    # 10:1 scan rule and the caption/URL are sized from the CANVAS, not from the code.
    "qr_panel": 'dk.qr_panel(s, 0.7, 2.4, 1.8, "https://example.org/preprint",\n'
                '            caption="Scan for the preprint",\n'
                '            contact="you@lab.nl", image="qr.png")',
    "timeline": 'dk.timeline(s, 0.7, 2.0, 8.6, [("1979", "first"), ("2026", "now", "caption")],\n'
                '            highlight=1)',
    # the counts must BALANCE: 250 - (40 + 12) = 198, and 198 - (9 + 5) = 184. Change one number
    # and it raises with the sum — that refusal is the component, not the boxes.
    "consort_flow": 'dk.consort_flow(s, 0.6, 1.1, 8.8, 3.9, [\n'
                    '    ("Assessed for eligibility", 250,\n'
                    '     [("Did not meet criteria", 40), ("Declined", 12)]),\n'
                    '    ("Randomised", 198,\n'
                    '     [("Lost to follow-up", 9), ("Withdrew consent", 5)]),\n'
                    '    ("Analysed", 184, []),\n'
                    '])',
    # NAVIGATION. A long deck is answered from its appendix, and a backup slide you cannot reach
    # live is one you did not prepare. `targets=` wires the contents page to the slides it names.
    "agenda": 'dk.agenda(s, 0.7, 1.6, 6.6,\n'
              '          ["Where we were", "What changed", "What is left"],\n'
              '          active=1)                         # active= is also the progress page\n'
              '# targets=[page_a, page_b, page_c] links each row to its page (one per row) — pass the deck\'s real pages',
    "back_link": 'home = dk.add_slide(prs)\n'
                 'dk.back_link(s, home, label="Back to agenda")   # width is measured from the label',
    "link": 'q = dk.box(s, 0.7, 3.4, 3.2, 0.5, fill=None, line=dk.DEEP)\n'
            'backup = dk.add_slide(prs)\n'
            'dk.link(q, backup)                       # a shape JUMPS to a slide\n'
            'run = dk.text(s, 0.7, 4.1, 5, 0.4,\n'
            '              [[("Preprint", 12, dk.DEEP, False, False, dk.FONT)]]\n'
            '              ).text_frame.paragraphs[0].runs[0]\n'
            'dk.link(run, "https://doi.org/10.1000/xyz")   # a RUN opens a URL',
    # CITATIONS. The reference line is DERIVED from the .bib entry, never retyped beside it.
    "reference_page": 'import citations as cit\n'
                      'db = cit.parse_bibtex(open("refs.bib", encoding="utf-8").read())\n'
                      'keys = ["lustig2007", "schlemper2018"]        # in CITED order\n'
                      'cit.reference_page(s, [db[k] for k in keys], style="numeric")\n'
                      '# the marker that goes on the slide, for key i (1-based):\n'
                      '# cit.in_text(db[keys[0]], "numeric", 1)  ->  "[1]"',
    "set_link_color": 'dk.set_link_color(prs, dk.DEEP)   # links in the deck ink, not Word-blue',
    "stat_row": 'dk.stat_row(s, 0.7, 2.0, 8.6, [("8", "x", "faster"), ("99", "%", "coverage")])',
    "step_list": 'dk.step_list(s, 0.8, 1.0, 8.0, [("Collect", "gather the inputs"),\n'
                 '                                ("Train", "fit the model")])',
    "segmented_bar": 'dk.segmented_bar(s, 0.8, 2.0, 8.4, 0.5, [46, 30, 24],\n'
                     '                 labels=["Cloud", "Devices", "Other"])',
    # tiers are LABEL STRINGS; `values=` is the SEPARATE display kwarg — and when numeric it is what
    # makes the taper value-proportional, which is the whole guarantee. Passing (label, value) tuples
    # paints "('Visitors', '12k')" onto the band: tier_stack renders each tier with str(lab).
    "tier_stack": 'dk.tier_stack(s, 1.0, 1.0, 6.0, 3.4,\n'
                  '              ["Visitors", "Trials", "Paid"], values=[12000, 3000, 410],\n'
                  '              mode="funnel")',
    "leaderboard": 'c1, c2 = dk.palette(2)   # two distinct category colours on ANY palette (one-accent languages too)\ndk.leaderboard(s, 0.6, 1.0, 5.0,\n'
                   '               [(c1, "alpha", 42), (c2, "beta", "18", "sub")])',
    # a CHECK FOR UNDERSTANDING (teaching / training): the learner chooses, the answer is revealed.
    # On a presented deck pass build=anim.Build(s) and call .apply() after it — the answer then lands
    # on the next click; with no build (as here) it is drawn at once, for a self-read deck.
    "check_question": 'dk.check_question(s, 0.7, 0.6, 8.6, 4.7, "Which change doubles the pressure of a gas?",\n'
                      '                  ["Halve the volume", "Double the volume", "Halve the temperature"],\n'
                      '                  answer=0, why="At fixed temperature P x V is constant, so halving V doubles P.")',
    # an ACTIVITY prompt: try · predict · discuss · think-pair-share (its three steps drawn as a row)
    "prompt_card": 'dk.prompt_card(s, 0.7, 1.0, 8.6, 3.2, "Where in your home is energy lost as heat?",\n'
                   '               kind="think-pair-share", minutes=3)',
    "scorecard": 'dk.scorecard(s, 0.6, 1.0, 2.5, 1.8, "Users", 1234, delta="3.2pp")',
    "meter_bar": 'dk.meter_bar(s, 0.6, 2.0, 4.7, 0.62, value="62%")',
    "dot_strip": 'dk.dot_strip(s, 0.6, 2.0, 8.0, [("A", 70), ("B", 100), ("C", 180)], 0, 200)',
    # cells is cells[row][col] = criteria x options, and 0..4 in the default ball mode
    "eval_matrix": 'dk.eval_matrix(s, 0.8, 1.6, 8.4, ["Option A", "Option B"],\n'
                   '               ["speed", "cost", "risk"],\n'
                   '               [[4, 2], [3, 4], [1, 3]], recommend=1)',
    "heat_matrix": 'dk.heat_matrix(s, 1.2, 1.4, 6.2, 3.2, [[10, 20, 30], [40, 50, 60]],\n'
                   '               ["North", "South"], ["Jan", "Feb", "Mar"], scale="div")',
    "table": 'dk.table(s, 0.6, 1.5, 6.0, [["Metric", "Value"], ["Dice", "0.91"]], highlight=1)',
    "native_chart": 'dk.native_chart(s, 0.6, 1.0, 6.0, 3.2, ["Q1", "Q2", "Q3"],\n'
                    '                [("revenue", [3, 5, 4])], kind="column")',
    "org_tree": 'dk.org_tree(s, 0.6, 0.6, 8.8, 4.4,\n'
                '            ("CEO", [("Eng", [("Web", [])]), ("Sales", [])]))',
    "position_map": 'dk.position_map(s, 0.8, 0.8, 8.4, 4.2,\n'
                    '                [("A", 1, 1), ("B", 9, 8), ("C", 5, 2)], highlight=1)',
    "image_grid": 'dk.image_grid(s, *dk.content_band(s),\n'
                  '              images=[["gt_c1.png", "zf_c1.png", "ours_c1.png"],\n'
                  '                      ["gt_c2.png", "zf_c2.png", "ours_c2.png"]],\n'
                  '              col_labels=["Reference", "Zero-filled", "Ours"],\n'
                  '              row_labels=["Case 01", "Case 02"],\n'
                  '              metrics=[["--", "26.1", "34.6"], ["--", "25.4", "33.9"]],\n'
                  '              highlight_col=2, caption="PSNR (dB), 8x undersampled")',
    "small_multiples": 'dk.small_multiples(s, 0.6, 0.6, 8.8, 4.2,\n'
                       '                   [("A", [1, 2, 3]), ("B", [2, 2, 2]), ("C", [1, 5, 9])],\n'
                       '                   categories=["x", "y", "z"], highlight=2)',
    "iso_bars": 'dk.iso_bars(s, 0.8, 1.4, 8.4, 3.4, [10, 90, 40],\n'
                '            labels=["a", "b", "c"], highlight=1)',
    "iso_stack": 'dk.iso_stack(s, 0.6, 1.1, 9.0, 4.0,\n'
                 '             [("Base", "x"), ("Mid", "y"), ("Top", "z")])',
    "iso_prism": 'dk.iso_prism(s, 2.0, 4.0, 1.2, 1.2, 1.0, "3E6E9E")',
    "sankey": 'dk.sankey(s, 0.5, 1.1, 9.0, 3.8,\n'
              '          [("Capital", "LabA", 100), ("Capital", "LabB", 30),\n'
              '           ("LabA", "Compute", 100), ("LabB", "Compute", 30)],\n'
              '          value_fmt="${:.0f}B", col_labels=["out", "labs", "back"])',
    "venn": 'dk.venn(s, 0.6, 1.1, 5.2, 4.0, ["Fast", "Cheap", "Good"],\n'
            '        zones={"123": "pick two"})',
    "unit_grid": 'dk.unit_grid(s, 0.6, 1.7, 8.8, 3.2, 34, "1 square = 1 attributed painting",\n'
                 '             filled=34, fill="A63A2A")',
    "source_note": 'dk.source_note(s, "Crunchbase Q1 2026", as_of="30 July 2026")',
    # SKILL.md's 🔴 "when a COMPONENT exists, BUILD that component" rule names waterfall, gantt and
    # dumbbell_board BY NAME. They had no scaffold, and --example answered "it is a primitive — you
    # supply the geometry", i.e. the tool told the author to do the one thing the rule forbids.
    "gantt": 'dk.gantt(s, 0.6, 1.4, 8.8,\n'
             '         [("Design", 0, 3), ("Build", 2, 7), ("Ship", 7, 9)],\n'
             '         axis_min=0, axis_max=10, ticks=[0, 2.5, 5, 7.5, 10],\n'
             '         tick_labels=["Q1", "Q2", "Q3", "Q4", ""], today=6)',
    # rows = (name, sub, v_before, v_after, scale_lo, scale_hi, unit) — SEVEN items, per-row scale
    "dumbbell_board": 'dk.dumbbell_board(s, 0.6, 1.4, 8.8,\n'
                      '                  [("Latency", "p95", 120, 48, 0, 140, "ms"),\n'
                      '                   ("Cost", "per run", 90, 61, 0, 100, "$")])',
    "funnel": 'dk.funnel(s, 1.0, 1.0, 6.0, 3.4,\n'
              '          ["Visitors", "Trials", "Paid"], values=[12000, 3000, 410])',
    "pyramid": 'dk.pyramid(s, 1.0, 1.0, 6.0, 3.4,\n'
               '           ["Vision", "Strategy", "Execution"])',
    # designed_charts forms render a transparent PNG you then place with dk.picture(fit="contain").
    # `dc` is `import designed_charts as dc`; the path is yours.
    "waterfall": 'dc.waterfall("waterfall.png",\n'
                 '             [("Start", 120), ("Q1", 25), ("Q2", -12), ("", None)],\n'
                 '             total_label="End")\n'
                 'dk.picture(s, "waterfall.png", 0.8, 1.2, 8.4, 3.6, fit="contain",\n'
                 '           alt="How 120 at the start becomes the end value")',
    "distribution": 'dc.distribution("dice.png",\n'
                    '                [("baseline", [0.81, 0.86, 0.79, 0.9, 0.84]),\n'
                    '                 ("ours", [0.88, 0.92, 0.9, 0.94, 0.89])],\n'
                    '                value_label="Dice", highlight=1)\n'
                    'dk.picture(s, "dice.png", 0.8, 1.2, 8.4, 3.6, fit="contain",\n'
                 '           alt="Dice of both methods, one dot a case")',
    "marimekko": 'dc.marimekko("mix.png", [("EU", 5, [3, 2]), ("US", 9, [4, 5])],\n'
                 '             ["hardware", "services"], width_label="$B")\n'
                 'dk.picture(s, "mix.png", 0.8, 1.2, 8.4, 3.6, fit="contain",\n'
                 '           alt="Sales by region and kind")',
    "radar": 'dc.radar("profile.png", ["speed", "cost", "risk", "reach", "effort"],\n'
             '         [("baseline", [2, 4, 3, 2, 5]), ("ours", [5, 3, 2, 4, 3])],\n'
             '         axis_range=(0, 5), highlight=1)\n'
             'dk.picture(s, "profile.png", 0.8, 1.2, 8.4, 3.6, fit="contain",\n'
                 '           alt="Both options on five criteria")',
    # The four clinical / evidence recipes. Each one's DEFAULT is the thing a hand-roll gets wrong
    # (a linear axis for ratios, a line for survival, a correlation for agreement, a stretched ROC).
    # 🔴 Every number below is a PLACEHOLDER — an effect size, interval, survival time or AUC on a
    # slide comes from the source, never from a scaffold.
    "forest_plot": '# placeholder numbers: every estimate and interval comes from the source\n'
                   'dc.forest_plot("forest.png",\n'
                   '               [("Trial A", 0.82, 0.61, 1.10, 120),\n'
                   '                ("Trial B", 0.74, 0.55, 0.99, 200)],\n'
                   '               summary=("Pooled", 0.77, 0.63, 0.94), xlabel="Hazard ratio")\n'
                   'dk.picture(s, "forest.png", 0.8, 1.2, 8.4, 3.6, fit="contain",\n'
                 '           alt="Effect of each study with its interval")',
    "km_curve": '# placeholder data: times and events (1 = event, 0 = censored) come from the source\n'
                'dc.km_curve("km.png", [\n'
                '    ("Control", [3, 5, 8, 12, 15, 20], [1, 1, 0, 1, 1, 0]),\n'
                '    ("Treated", [6, 9, 14, 18, 24, 30], [1, 0, 1, 0, 1, 0]),\n'
                '], xlabel="Months")\n'
                'dk.picture(s, "km.png", 0.8, 1.2, 8.4, 3.6, fit="contain",\n'
                 '           alt="Survival of both arms over time")',
    "bland_altman": '# placeholder data: one pair of measurements per subject, from the source\n'
                    'dc.bland_altman("agreement.png",\n'
                    '                [10, 11, 12, 13, 14, 15, 16, 17, 18, 19],\n'
                    '                [10.5, 10.8, 12.4, 12.9, 14.6, 14.8, 16.7, 16.9, 18.5, 19.1],\n'
                    '                names=("MRI", "CT"))\n'
                    'dk.picture(s, "agreement.png", 0.8, 1.2, 8.4, 3.6, fit="contain",\n'
                 '           alt="Difference of the two readers against their mean")',
    "roc_curve": '# placeholder data: true labels and model scores come from the source\n'
                 'dc.roc_curve("roc.png",\n'
                 '             [("Model", [0, 0, 1, 1, 0, 1], [0.1, 0.4, 0.35, 0.8, 0.2, 0.7])])\n'
                 'dk.picture(s, "roc.png", 2.6, 1.0, 4.8, 4.3, fit="contain",\n'
                 '           alt="ROC curve of the model")   # keep it square',
    # The editorial forms. frosted_panel RETURNS the content rect and the ink measured on the
    # glass; mark() is a run, used INSIDE a text() paragraph; the ornaments are motif-tagged.
    "frosted_panel": 'bd = dk.picture(s, "skyline.png", 0, 0, 10, 5.625, fit="cover",\n'
                     '                alt="a city skyline under an open sky")\n'
                     'x, y, w, h, ink = dk.frosted_panel(s, bd, 5.4, 0.8, 4.0, 2.2)\n'
                     'dk.text(s, x, y, w, h, [[("The claim", 24, ink, True, False)]],\n'
                     '        anchor=dk.MSO_ANCHOR.MIDDLE)',
    "mark": 'dk.text(s, 0.6, 0.6, 8.8, 1.6, [[\n'
            '    ("BUILD THE SMALLEST ", 36, dk.DEEP, True, False),\n'
            '    dk.mark(("OBJECT", 36, dk.DEEP, True, False), "D4FF3A"),\n'
            '    (" THAT ASKS A QUESTION", 36, dk.DEEP, True, False)]])',
    # picture(shape=) clips a photo to an editorial form; focus aims the cover crop.
    "picture": 'dk.picture(s, "skyline.png", 0.6, 0.8, 2.6, 2.6, fit="cover", shape="ellipse",\n'
               '           focus=(0.5, 0.0), alt="a city skyline under an open sky")\n'
               '# shape="arch"|"snip"|"notch"|"blob"; rotation=-4 tilts a pinned print',
    "scribble": 'import ornaments as orn\n'
                'orn.scribble(s, 0.6, 3.6, 3.6, 1.0, "1A1A1A", loops=3, seed=2)   # a pen coil',
    "brush_stroke": 'import ornaments as orn\n'
                    'orn.brush_stroke(s, 0.6, 1.2, 4.2, 0.8, "F2C230", seed=4)    # the swash first\n'
                    'n = dk.text(s, 0.9, 1.3, 3.8, 0.6, [[("ONE NUMBER", 28, dk.DEEP, True, False)]])\n'
                    'dk.overlap_intent(n, "the number sits on its brush swash")',
    "scallop": 'import ornaments as orn\n'
               'orn.scallop(s, 7.4, 1.0, 1.5, "2F5BEA")\n'
               'n = dk.text(s, 7.4, 1.0, 1.5, 1.5, [[("12", 36, dk.WHITE, True, False)]],\n'
               '            align=dk.PP_ALIGN.CENTER, anchor=dk.MSO_ANCHOR.MIDDLE)\n'
               'dk.overlap_intent(n, "the count sits on its badge")   # declared on the TEXT',
    "use": 'import visual_languages as vl\n'
           'k = vl.use("drafting", prs, ground="auto")       # 11 native languages: ink poster cutpaper drafting starlit broadsheet journal tally chalkboard interface wayfinding\n'
           'k.cover(k.new_slide(), kicker="Schematic 01", title="A modular bike shelter", project="Bike shelter, phase 1")\n'
           'k.section(k.new_slide(), number="01", title="The frame")\n'
           'k.points(k.new_slide(), title="Three parts", items=[("Base", "One cast plate."), ("Posts", "Bolted, not welded."), ("Roof", "A single sheet.")])\n'
           'k.quote(k.new_slide(), quote="Build the quiet part first.", attribution="Design note")\n'
           'k.data(k.new_slide(), number="12", label="bikes under one roof")\n'
           'k.closing(k.new_slide(), title="Questions", line="Thank you.")\n'
           's = k.new_slide()                                 # an ORDINARY page in the same look\n'
           'import register_surface as rs\n'
           'x, y, w, h = rs.ground(s, k.name, role="content", index=7)   # k.name, never another language\'s\n'
           'rows = ["1.  Why a shelter", "2.  How it is built"]\n'
           'size = 24 * min(prs.slide_width.inches, prs.slide_height.inches) / 7.5   # scaled with the canvas\n'
           'rows_h = sum(dk.measure_text([(r, False)], w - 0.8, size, font=k.face("body")) + 0.18 for r in rows)\n'
           'body, hdr = rs.card(s, k.name, x, y + max(0.0, (h - rows_h - 1.1) / 2), w, rows_h + 1.1, label="Agenda")\n'
           'top = hdr.top.inches + hdr.height.inches + 0.2 if hdr else body.top.inches + 0.45   # below the label\n'
           'dk.text(s, body.left.inches + 0.4, top, body.width.inches - 0.8, rows_h, [k.runs(r, size) for r in rows],\n'
           '        space_after=8)                            # k.runs: the language\'s own face and ink',
    "points": 'import visual_languages as vl\n'
              'k = vl.use("ink", prs)                         # or any native language — no pictures needed\n'
              'k.points(k.new_slide(), title="三道工序",\n'
              '         items=[("洗盏", "器净，心先静"), ("候汤", "水沸，如蟹眼"), ("分茶", "浅斟，留七分")], seal="序")',
    "ink_ridges": 'import native_art as na\n'
                  'na.ink_ridges(s, color="1D1C1A", layers=na.INK_LAYERS["land"], keep_clear=[(7.0, 0.5, 1.0, 3.0)])',
    "clipped_block": 'import native_art as na\n'
                     'na.clipped_block(s, 7.0, 3.0, 4.0, 4.0, -9, fill="D7FF3B")   # a rotated block, cut to the page',
    "starfield_png": 'import native_art as na\n'
                     'na.starfield_png(s, base="0B1430", ink="F3EBD8", glow="F1D9A6", seed=3,\n'
                     '                 keep_clear=[(1.0, 1.0, 6.0, 1.6)])     # the sky as background; none where words go\n'
                     'dk.text(s, 1.0, 1.0, 6.0, 1.6, [[("A year in review", 36, dk.RGBColor(0xF3, 0xEB, 0xD8), False, False)]])',
    "radial_glow": 'import native_art as na\n'
                   'na.radial_glow(s, 5.0, 2.8, 3.0, "F1D9A6")         # a rim-free glow behind a figure',
    "horizon_glow": 'import native_art as na\n'
                    'na.horizon_glow(s, 4.6, "F1D9A6", "D9B36C")        # clear at its top, warm at the page foot',
    "crescent": 'import native_art as na\n'
                'na.crescent(s, 8.6, 1.0, 0.8, "D9B36C", "0B1430")     # moved onto the page if asked off it',
    "ring": 'import native_art as na\n'
            'na.ring(s, 2.5, 2.8, 3.2, "D9B36C", w=1.25)                # the rim of a round picture window',
    "polyline": 'import native_art as na\n'
                'na.polyline(s, [(1, 4.5), (4, 3.8), (7, 4.4)], "1E3A5F", w=1.5)   # open; clamped onto the page',
    "chalk_path": 'import native_art as na\n'
                  'na.chalk_path(s, [(1, 4.0), (5, 4.1)], "F3F1EA", seed=2)   # dragged twice; deterministic for a seed',
    "chalk_box": 'import native_art as na\n'
                 'na.chalk_box(s, 1.0, 1.0, 3.6, 1.8, "F2D16B", seed=4)\n'
                 'dk.text(s, 1.3, 1.3, 3.0, 1.2, [[("Catch the light", 22, dk.RGBColor(0xF3, 0xF1, 0xEA), True, False)]])',
    "chalk_ellipse": 'import native_art as na\n'
                     'na.chalk_ellipse(s, 3.0, 2.8, 1.4, 1.1, "F2A9B8", seed=9)   # circle a figure in chalk',
    "chalk_underline": 'import native_art as na\n'
                       'na.chalk_underline(s, 1.0, 1.6, 4.0, "F2D16B", seed=5)   # a double chalk underline',
    "chalk_arrow": 'import native_art as na\n'
                   'na.chalk_arrow(s, 4.2, 2.8, 5.4, 2.8, "F3F1EA", seed=40)   # only between steps that ARE in order',
    "board_frame": 'import native_art as na\n'
                   'x, y, w, h = na.board_frame(s, "7A4F2A", "E8E2D2")   # a framed board; content goes in x, y, w, h',
    "route": 'import native_art as na\n'
             'na.route(s, [(1.0, 4.0), (5.0, 4.0), (6.2, 2.8)], "E3242B")   # a line: draw it ONLY through points in order',
    "roundel": 'import native_art as na\n'
               'na.roundel(s, 2.0, 2.0, 0.8, "1", fill="E3242B", ink="FFFFFF", size=24, face="Arial")   # a 1-3 char code',
    "sign_panel": 'import native_art as na\n'
                  'x, y, w, h = na.sign_panel(s, 1.0, 1.0, 6.0, 1.2, fill="1B2A41")   # an enamel sign; text inside x, y, w, h',
    "ui_window": 'import native_art as na\n'
                 'x, y, w, h = na.ui_window(s, 1.0, 0.8, 7.0, 4.2, fill="FFFFFF", line="D9DCE3", drop="E3E6EC", bar=0.5)\n'
                 'dk.text(s, x + 0.4, y + 0.4, w - 0.8, 1.0, [[("Settings", 24, dk.DEEP, True, False)]])   # below the bar',
    "ui_button": 'import native_art as na\n'
                 'na.ui_button(s, 1.0, 5.6, "Get started", size=16, fill="2563EB", ink="FFFFFF", face="Arial")   # width measured',
    "ui_device": 'import native_art as na\n'
                 'x, y, w, h = na.ui_device(s, 7.6, 0.8, 2.6, 5.0, "phone", frame="111318", screen="2A2E36")\n'
                 '# the screen rect: put the screenshot there at ITS aspect (a tall picture → "phone", a wide one → "browser")',
    "chip": 'import native_art as na\n'
            'na.chip(s, 0.8, 0.6, "Q3 REVIEW", size=12, fill="C6F432", ink="0E0E10", face="Arial")   # one line, measured',
    "chip_width": 'import native_art as na\n'
                  'w = na.chip_width("会员资格", 12, "Arial")               # an em per CJK character, plus the padding\n'
                  'na.chip(s, 9.0 - w, 0.6, "会员资格", size=12, fill="C6F432", ink="0E0E10", face="Arial",\n'
                  '        ea_face="Hiragino Sans GB")',
    "share_bar": 'import native_art as na\n'
                 'na.share_bar(s, 0.8, 4.6, 8.4, 12 / 40, track="E7EAF1", fill="2438F0")   # 12 of 40: YOUR numbers',
    "vl_extras": 'import visual_languages as vl\n'
                 'k = vl.use("broadsheet", prs)        # words only YOU give: masthead=, edition=, inside=, tags=\n'
                 'k.cover(k.new_slide(), title="Every street needs a night for fixing things", masthead="The Repair Weekly",\n'
                 '        edition="No. 12", inside=["The idea", "The evening"])\n'
                 'k.points(k.new_slide(), title="How it works", tags=["Idea", "Evening"],\n'
                 '         items=[("Bring it broken", "Anything that switches on."), ("Fix it together", "Your hands do the work.")])\n'
                 'k = vl.use("tally", prs)             # total= draws a share bar: plain numbers, number <= total\n'
                 'k.data(k.new_slide(), number="12", label="of 40 neighbourhoods have a shelf", total="40")',
    "slot_picture": 'import image_series as ims\n'
                    'plan = ims.load("series.json")                 # validated by: image_series.py check\n'
                    'ims.slot_picture(s, plan, "hero", 0.6, 0.6, 3.2, 4.2, image_dir=".")   # arch + alt + +gen tag',
    "chroma_cutout": 'import image_fx\n'
                     'cut = image_fx.chroma_cutout("subject_on_key.png", key="00FF00")   # a generated subject on a flat key\n'
                     'dk.picture(s, cut, 1.0, 0.6, 3.0, 3.0, fit="contain", alt="the subject, cut out")',
    "feather": 'import image_fx\n'
               'f = image_fx.feather("skyline.png", radius=0.1)       # edges fade into the ground\n'
               'dk.picture(s, f, 1.0, 0.6, 8.0, 4.4, fit="contain", alt="a city skyline")',
    "grain_background": 'import register_surface as rs\n'
                        'rs.grain_background(s, "F3EBDD", strength=5)   # a paper ground; text stays crisp\n'
                        'dk.text(s, 0.8, 0.8, 8, 1, [[("On paper", 28, dk.DEEP, True, False)]])',
    "stacked": 'import display_type as dt\n'
               'dt.stacked(s, 0.6, 0.6, 5.0, ["BRING IT", "BROKEN"], color=dk.DEEP, face="Impact")',
    "two_tone": 'import display_type as dt\n'
                'dt.two_tone(s, 0.6, 0.6, 8.0, 1.2, "Bring it broken.", ["broken."], size=40,\n'
                '            color=dk.DEEP, accent=dk.RGBColor(0xB2, 0x3A, 0x28), face="Georgia")',
    "outlined": 'import display_type as dt\n'
                'if dt.covers("Arial Black", "07"):   # installed here AND draws every character (else: boxes)\n'
                '    dt.outlined(s, 0.6, 0.6, 3.0, 2.0, "07", color="B23A28", face="Arial Black")   # a hollow number\n'
                'else:                                # no such face here (Linux): set the number as text\n'
                '    dk.text(s, 0.6, 0.6, 3.0, 2.0, [[("07", 96, dk.DEEP, True, False, "Arial Black")]])',
    "collage": 'import visual_languages as vl\n'
               'vl.collage(s, (5.0, 0.4, 4.6, 4.8), ["skyline.png", "gt_c1.png", "ours_c1.png"],\n'
               '           seed=3, keep_clear=(0.4, 0.6, 4.2, 2.4))   # tilted prints + tape',
    # The visual-language scaffolds are whole pages that run AS PRINTED after the --example preamble: they use the
    # pictures bundled with the skill (vl.sample_picture — a drawn stand-in where a package ships no pictures),
    # never a file the reader does not have. vl_cover once used
    # "skyline.png" and no `prs`, and failed when a non-Claude agent ran it (audit 2026-10-09).
    "vl_cover": 'import visual_languages as vl\n'
                'k = vl.use("editorial", prs)               # image-led; fonts="both": faces on macOS AND Windows\n'
                'photo = vl.sample_picture("photo/hall-repair.jpg")   # a BUNDLED sample photo: put YOUR picture\'s path here\n'
                'k.cover(k.new_slide(), kicker="A repair café", title="Bring it broken, take it home working", image=photo)\n'
                'k.image_text(k.new_slide(), kicker="What you find", title="Tools on every bench",   # image= is required here\n'
                '             body="Volunteers bring the tools; you bring the broken thing.",\n'
                '             image=vl.sample_picture("photo/tools-tray.jpg"))',
    "vl_drawn": 'import visual_languages as vl\n'
                'k = vl.use("starlit", prs)                 # a DRAWN language: every page without a picture\n'
                'k.cover(k.new_slide(), kicker="2026 in review", title="A year of small repairs", subtitle="For everyone who came")\n'
                'k.section(k.new_slide(), number="01", title="What we fixed")\n'
                'k.points(k.new_slide(), title="Three things we learned",   # 2 to 4 points\n'
                '         items=[("Start small", "One table, one evening."), ("Teach, do not fix", "Your hands do the work."),\n'
                '                ("Keep a list", "What is not fixed comes back.")])\n'
                'k.quote(k.new_slide(), quote="Nothing here is too broken to try.", attribution="A volunteer")\n'
                'k.data(k.new_slide(), number="212", label="things mended this year")\n'
                'k.closing(k.new_slide(), title="Thank you", line="See you in the new year.")\n'
                '# image_text needs a picture on every language: image=vl.sample_picture("photo/tools-tray.jpg")',
    "vl_tally": 'import visual_languages as vl\n'
                'k = vl.use("tally", prs)                   # extras, YOUR words: tags= (points), total= (data)\n'
                'k.points(k.new_slide(), title="Where the quarter went", tags=["Grew", "Flat", "Fell"],   # one tag per point\n'
                '         items=[("Visits", "Up on every weekday."), ("Repairs", "About the same as spring."),\n'
                '                ("Waiting list", "Down by half.")])\n'
                'k.data(k.new_slide(), number="12", label="of 40 neighbourhoods run a repair night",\n'
                '       total="40")                         # a share bar: plain numbers, number <= total',
    "vl_broadsheet": 'import visual_languages as vl\n'
                     'k = vl.use("broadsheet", prs)         # extras: masthead=/edition= (any page, remembered), inside= (cover), tags= (points)\n'
                     'k.cover(k.new_slide(), title="Every street needs a night for fixing things",\n'
                     '        subtitle="How a repair evening works, and why it spreads.",\n'
                     '        masthead="The Repair Weekly", edition="No. 12", inside=["The idea", "The evening", "The numbers"])\n'
                     'k.points(k.new_slide(), title="How it works", tags=["Idea", "Evening"],\n'
                     '         items=[("Bring it broken", "Anything that switches on."), ("Fix it together", "Your hands do the work.")])',
    "vl_journal": 'import visual_languages as vl\n'
                  'k = vl.use("journal", prs)               # extras: running= (any page, remembered), authors=/abstract= (cover), margin= (points)\n'
                  'k.cover(k.new_slide(), title="Faster scans, same answers", subtitle="A lab-meeting update",\n'
                  '        authors="A. Author, B. Author", running="Lab meeting: reconstruction",\n'
                  '        abstract="We compare three reconstructions at four accelerations.")\n'
                  'k.points(k.new_slide(), title="What we compared", margin="All runs on one scanner.",\n'
                  '         items=[("Three methods", "Same data, same metric."), ("Four accelerations", "From 2x to 8x.")])\n'
                  'k.image_text(k.new_slide(), title="Error grows with acceleration",   # the FIGURE page: numbered for you\n'
                  '             body="Error against acceleration for three methods.", caption="Source: an illustrative figure",\n'
                  '             image=vl.sample_picture("figure/illustrative-curves.jpg"))   # YOUR figure, placed whole',
    "vl_chalkboard": 'import visual_languages as vl\n'
                     'k = vl.use("chalkboard", prs)         # extras: doodle= (cover, closing), ordered=True (points)\n'
                     'k.cover(k.new_slide(), kicker="Science: lesson 3", title="How photosynthesis works",\n'
                     '        doodle="lucide:sun")              # one icon, fetched once from the icon library (network), then cached\n'
                     'k.points(k.new_slide(), title="Three steps", ordered=True,   # arrows only when the points happen IN ORDER\n'
                     '         items=[("Light in", "Leaves catch sunlight."), ("Water up", "Roots pull water."),\n'
                     '                ("Sugar out", "The leaf makes food.")])\n'
                     'k.closing(k.new_slide(), title="Questions?", line="Next week: the water cycle.")',
    "vl_interface": 'import visual_languages as vl\n'
                    'k = vl.use("interface", prs)   # extras: crumb= status= (remembered; drawn in the bar of cover/section/points), actions= toggles= (cover),\n'
                    '                               # tags= (points), total= (data), actions= (closing)\n'
                    'k.cover(k.new_slide(), kicker="Product tour", title="One board for every request",\n'
                    '        crumb="Launch › Overview", status=("Live", "on"), actions=["Get started", "Watch demo"],\n'
                    '        toggles=[("Auto-sync", True), ("Public link", False)])\n'
                    'k.points(k.new_slide(), title="Three settings", items=["Approvals first", "One source of truth",\n'
                    '         "A weekly digest"], tags=[("Required", "pending"), "On", "New"])   # state colours the chip dot\n'
                    'k.data(k.new_slide(), number="12", label="of 40 teams switched", total="40")   # a progress bar 12/40\n'
                    'k.closing(k.new_slide(), title="Start with one team", line="Free for the first month.",\n'
                    '          actions=["Start free"])',
    "vl_wayfinding": 'import visual_languages as vl\n'
                     'k = vl.use("wayfinding", prs)   # extras: line= (any page, remembered), ordered= interchange= (points),\n'
                     '                                # board= (data)\n'
                     'k.cover(k.new_slide(), kicker="Roadmap 2027", title="Four stops to launch", line="A")\n'
                     'k.points(k.new_slide(), title="Four stops", ordered=True, interchange=[2],   # a route ONLY when ordered\n'
                     '         items=["Sign up", "First project", "Invite a teammate", "Upgrade"])\n'
                     'k.points(k.new_slide(), title="What we offer", items=["Support", "Training", "Hosting"])   # a directory sign\n'
                     'k.data(k.new_slide(), number="96.4%", label="Harbour line on time", board=[("North loop", "93.1%")])\n'
                     'k.closing(k.new_slide(), title="Questions?", line="Thank you.")',
    "vl_herbarium": 'import visual_languages as vl\n'
                    'k = vl.use("herbarium", prs)          # no extras; PL. 1, PL. 2 … are the page numbers (derived)\n'
                    'k.cover(k.new_slide(), kicker="Field survey · spring", title="The trees on our street",\n'
                    '        subtitle="A neighbourhood count of what grows where")   # the kicker is typed on the label card\n'
                    'k.points(k.new_slide(), title="What the survey found",\n'
                    '         items=[("Plane trees lead", "Two in five on the main road"), ("Young oaks arrive", "Planted since last year"),\n'
                    '                ("Shade is uneven", "Half the canopy on the east side")])   # a specimen over each label\n'
                    'k.data(k.new_slide(), number="214", label="trees counted in one afternoon")   # the number on a specimen tag',
    "vl_airmail": 'import visual_languages as vl\n'
                  'k = vl.use("airmail", prs)            # no extras; the small stamps on points are numbered 1 2 3\n'
                  'k.cover(k.new_slide(), kicker="Exchange programme", title="Six cities, one summer",\n'
                  '        subtitle="How our students travelled and stayed in touch")   # the title where the address goes\n'
                  'k.data(k.new_slide(), number="6", label="cities on three continents")   # the stamp\'s denomination\n'
                  'k.closing(k.new_slide(), title="Write home", line="The next intake opens in March")   # the sealed back',
    "vl_vinyl": 'import visual_languages as vl\n'
                'k = vl.use("vinyl", prs)              # the black sleeve; ground="cream" for the cream sleeve\n'
                'k.cover(k.new_slide(), kicker="Season two", title="Songs from the night bus")   # printed on the album sleeve\n'
                'k.points(k.new_slide(), title="This season", items=["The driver", "The baker", "The nurse", "The listener"])   # A1 A2 B1 B2\n'
                'k.data(k.new_slide(), number="12", label="episodes this season")   # on the record\'s label, a tonearm on it',
    "vl_receipt": 'import visual_languages as vl\n'
                  'k = vl.use("receipt", prs)            # the till slip; ground="carbon" for the canary carbon copy\n'
                  'k.points(k.new_slide(), kicker="Household budget", title="Itemised",\n'
                  '         items=[("Rent and bills", "Fixed, paid on the first"), ("Groceries", "A little over plan")])   # 01 02 …\n'
                  'k.data(k.new_slide(), number="18%", label="of income saved this month",\n'
                  '       note="Up from twelve per cent")   # the number set to the right, as the total',
    "vl_comic": 'import visual_languages as vl\n'
                'k = vl.use("comic", prs)               # newsprint; ground="noir" for the black page with one hot red\n'
                'k.cover(k.new_slide(), kicker="Team story", title="How we shipped in six weeks",\n'
                '        subtitle="A launch told panel by panel")   # the title in a caption block on a burst\n'
                'k.quote(k.new_slide(), quote="Ship the smallest thing that works.", attribution="The product lead")   # a balloon\n'
                'k.data(k.new_slide(), number="6", label="weeks from idea to launch")   # the number in a burst',
    "vl_pixel": 'import visual_languages as vl\n'
                'k = vl.use("pixel", prs)               # handheld green; ground="arcade" for the night screen\n'
                'k.cover(k.new_slide(), kicker="Spring game jam", title="Build a game in one weekend")   # the title screen\n'
                'k.points(k.new_slide(), title="The rounds", ordered=True,\n'
                '         items=[("Pitch", "Friday night"), ("Build", "All Saturday"), ("Play", "Sunday afternoon")])   # 1-1 1-2 1-3, a path\n'
                'k.data(k.new_slide(), number="42", label="teams finished", total="50")   # a score with an HP bar filled to 42/50',
    "vl_bricks": 'import visual_languages as vl\n'
                 'k = vl.use("bricks", prs)              # grey baseplate; ground="blue" for the blue plate\n'
                 'k.cover(k.new_slide(), kicker="Platform review", title="Built from small parts")   # a brick build beside it\n'
                 'k.points(k.new_slide(), title="The modules",\n'
                 '         items=[("Accounts", "Sign-in and roles"), ("Billing", "Plans and invoices"), ("Search", "One index for all")])   # a brick each\n'
                 'k.data(k.new_slide(), number="12", label="services, one platform")   # the number on a tower of bricks',
    "vl_boardgame": 'import visual_languages as vl\n'
                    'k = vl.use("boardgame", prs)           # classic board; ground="felt" for the deluxe felt table\n'
                    'k.cover(k.new_slide(), kicker="New starters", title="Your first month, square by square")   # the board centre\n'
                    'k.points(k.new_slide(), title="The route", ordered=True,\n'
                    '         items=[("Day one", "Laptop and badge"), ("Week one", "Meet your team"), ("Month one", "Ship a fix")])   # a pawn hops 1 2 3\n'
                    'k.data(k.new_slide(), number="30", label="days to your first release")   # the square the pawn lands on',
    "vl_circuit": 'import visual_languages as vl\n'
                  'k = vl.use("circuit", prs)             # green solder mask; ground="matte" for the matte black board\n'
                  'k.cover(k.new_slide(), kicker="Hardware review", title="The sensor board, rev C")   # buses converge on a chip\n'
                  'k.points(k.new_slide(), title="What changed",\n'
                  '         items=[("Power", "A quieter regulator"), ("Radio", "Half the standby draw"), ("Sensors", "Two more channels")])   # U1 U2 U3 on one bus\n'
                  'k.data(k.new_slide(), number="38%", label="less power in standby")   # the number on a large chip',
    "vl_topo": 'import visual_languages as vl\n'
               'k = vl.use("topo", prs)                # survey paper; ground="night" for the night relief\n'
               'k.cover(k.new_slide(), kicker="Field season", title="Mapping the upper valley")   # a summit beside the title\n'
               'k.points(k.new_slide(), title="The route up", ordered=True,\n'
               '         items=[("Base camp", "Day one"), ("The ridge", "Day two"), ("The summit", "Day three")])   # a trail climbs to 3\n'
               'k.data(k.new_slide(), number="2,410", label="metres at the top")   # the summit\'s spot height',
    "vl_scoreboard": 'import visual_languages as vl\n'
                     'k = vl.use("scoreboard", prs)          # night match; ground="turf" for the striped pitch\n'
                     'k.cover(k.new_slide(), kicker="Season review", title="The quarter we came back")   # lit on the scoreboard\n'
                     'k.points(k.new_slide(), title="The lineup",\n'
                     '         items=[("New clients", "Nine signed"), ("Renewals", "All but one"), ("Pipeline", "Twice last year")])   # shirts 1 2 3\n'
                     'k.data(k.new_slide(), number="118%", label="of the quarter\'s target")   # on the LED board',
    "vl_periodic": 'import visual_languages as vl\n'
                   'k = vl.use("periodic", prs)            # lab white; ground="dark" for charcoal with glowing tiles\n'
                   'k.cover(k.new_slide(), kicker="Chemistry week", title="What everything is made of")   # a wall chart of the table\n'
                   'k.points(k.new_slide(), title="Three building blocks",\n'
                   '         items=[("Carbon", "The backbone of life"), ("Oxygen", "What we breathe"), ("Iron", "In blood and bridges")])   # a tile each\n'
                   'k.data(k.new_slide(), number="118", label="elements named so far")   # the number in a giant tile',
    "vl_recipe": 'import visual_languages as vl\n'
                 'k = vl.use("recipe", prs)              # gingham tablecloth; ground="kraft" for butcher paper\n'
                 'k.cover(k.new_slide(), kicker="Sunday baking", title="A loaf in three hours")   # the index card\n'
                 'k.points(k.new_slide(), title="Method", ordered=True,\n'
                 '         items=[("Mix", "Flour, water, salt, yeast"), ("Prove", "Ninety minutes, covered"), ("Bake", "Forty minutes, hot")])   # numbered steps\n'
                 'k.data(k.new_slide(), number="40", label="minutes in the oven")   # the number on a kitchen timer',
    "vl_stainedglass": 'import visual_languages as vl\n'
                       'k = vl.use("stainedglass", prs)        # limestone; ground="nave" for the night nave with glowing glass\n'
                       'k.cover(k.new_slide(), kicker="Heritage week", title="Light through old windows")   # a rose window beside it\n'
                       'k.points(k.new_slide(), title="Three windows",\n'
                       '         items=[("The east rose", "Restored in spring"), ("The lancets", "Cleaned and releaded"), ("The porch", "Next year")])   # an arcade\n'
                       'k.data(k.new_slide(), number="640", label="panes cleaned by hand")   # the number on the rose\'s clear centre',
    "vl_calendar": 'import visual_languages as vl\n'
                   'k = vl.use("calendar", prs)            # paper on oak; ground="night" for black stock at night\n'
                   'k.cover(k.new_slide(), kicker="Countdown", title="Thirty days to launch")   # the current page of the pad\n'
                   'k.points(k.new_slide(), title="This week",\n'
                   '         items=[("Monday", "Freeze features"), ("Wednesday", "Final review"), ("Friday", "Ship")])   # day cells 1 2 3\n'
                   'k.data(k.new_slide(), number="30", label="days to go")   # the giant red date',
    # An ORDINARY page (agenda, list, chart) in a language's look: `rs.ground` paints the furniture and returns the
    # content rect, `rs.card` gives the language's card. Also printed for `--example rs.ground` / `rs.card`.
    "ground": 'import visual_languages as vl, register_surface as rs\n'
              'k = vl.use("journal", prs)\n'
              's = k.new_slide()                           # an ORDINARY page: k.new_slide(), never dk.add_slide\n'
              'x, y, w, h = rs.ground(s, k.name, role="content", index=2)   # furniture; the content rect in inches\n'
              'rows = ["1.  Why a repair café", "2.  How an evening runs", "3.  What to bring"]\n'
              'size = 24 * min(prs.slide_width.inches, prs.slide_height.inches) / 7.5   # scaled with the canvas\n'
              'rows_h = sum(dk.measure_text([(r, False)], w - 0.8, size, font=k.face("body")) + 0.18 for r in rows)\n'
              'card_h = rows_h + 1.1                       # the card fits its words, with room for the label band\n'
              'body, header = rs.card(s, k.name, x, y + max(0.0, (h - card_h) / 2), w, card_h, label="Agenda")\n'
              'top = header.top.inches + header.height.inches + 0.2 if header else body.top.inches + 0.45   # below the label\n'
              'dk.text(s, body.left.inches + 0.4, top, body.width.inches - 0.8, rows_h, [k.runs(r, size) for r in rows],\n'
              '        space_after=8)\n'
              'dk.a11y_title(s, "Agenda")                  # an ordinary page names its own title for screen readers',
    "sticker_outline": 'import image_fx\n'
                       'st = image_fx.sticker_outline("cutout.png")      # needs a transparent cut-out\n'
                       'dk.picture(s, st, 6.6, 0.6, 2.6, 3.4, fit="contain", alt="a cut-out subject")',
    "a11y_title": 'dk.text(s, 0.6, 3.6, 8.8, 1.0, [[("Bring it broken, take it home working", 34, dk.DEEP, True, False)]])\n'
                  'dk.a11y_title(s, "Bring it broken, take it home working")   # the title screen readers navigate by',
    "decorative": 'import ornaments as orn\n'
                  't = orn.tape(s, 6.0, 4.4, 1.6, 0.42, "F2D16B")     # pale tape on the page ground\n'
                  'dk.decorative(t, "washi tape is ornament; no meaning rides on seeing it")',
    "squiggle": 'import ornaments as orn\n'
                'dk.text(s, 0.6, 0.6, 6.0, 0.8, [[("The claim", 30, dk.DEEP, True, False)]])\n'
                'orn.squiggle(s, 0.7, 1.45, 3.4, 0.3, "E5483B")   # under the claim',
    "tape": 'import ornaments as orn\n'
            'pic = dk.picture(s, "skyline.png", 3.0, 1.2, 3.6, 2.7, fit="cover", rotation=-3,\n'
            '                 alt="a city skyline under an open sky")   # a pinned print\n'
            'orn.tape(s, 4.1, 0.98, 1.4, 0.4, "F2D16B", holds=pic)   # holding it to the page',
}
EXAMPLES["card"] = EXAMPLES["ground"]      # rs.card is shown on the same ordinary page


def _vl_scaffolds():
    """A runnable `vl_<name>` scaffold for every registered visual language that has no hand-written one, generated
    from its manifest (scripts/vl_specs/<name>.py) — so a new language is shown the moment it is registered, and the
    smoke suite runs it. Drawn languages replay their sample copy; image-led ones use a bundled picture of their kind."""
    try:
        import vl_specs
        reg = vl_specs.load()
    except Exception:                      # the manifests are plain data; if they cannot load, show nothing extra
        return {}
    out = {}
    for n, sp in reg.items():
        key = "vl_" + n
        if key in EXAMPLES:
            continue
        head = ['import visual_languages as vl',
                'k = vl.use("{}", prs)   # {} ({}) — generated from scripts/vl_specs/{}.py'.format(
                    n, sp["display"]["en"], sp["display"]["zh"], n)]
        if sp["kind"] == "drawn":
            def _arg(f, v):
                if f == "image" and isinstance(v, str) and not v.startswith("/"):
                    return "image=vl.sample_picture({!r})".format(v)     # a bundled picture (or its stand-in), from any folder
                return "{}={!r}".format(f, v)
            body = ["k.{}(k.new_slide(), {})".format(page, ", ".join(_arg(f, v) for f, v in fields.items()))
                    for page, fields in sp["samples"]["copy"]]
        else:
            water = sp["samples"]["kind"] == "watercolour"
            pic = "watercolour/rooftop-garden.jpg" if water else "photo/hall-repair.jpg"
            words = (("A small city garden", "A balcony can grow a season of vegetables", "Half an hour of watering a day is enough.",
                      "A balcony gardener") if water else
                     ("A repair café", "Bring it broken, take it home working",
                      "The visitor holds the screwdriver; the volunteer only guides.", "How every repair begins"))
            body = ['pic = vl.sample_picture({!r})   # a BUNDLED sample picture: put YOUR picture\'s path here'.format(pic),
                    'k.cover(k.new_slide(), kicker={!r}, title={!r}, image=pic)'.format(words[0], words[1]),
                    'k.quote(k.new_slide(), quote={!r}, attribution={!r}, image=pic)'.format(words[2], words[3]),
                    'k.closing(k.new_slide(), title="Questions", line="Thank you.", image=pic)']
        out[key] = "\n".join(head + body)
    return out


EXAMPLES.update(_vl_scaffolds())
EXAMPLES["vl_figures"] = (
    'import visual_languages as vl\n'
    'k = vl.use("journal", prs)                          # any language: the same four calls\n'
    'k.chart(k.new_slide(), title="Repairs doubled in a year", categories=["Q1", "Q2", "Q3", "Q4"],\n'
    '        series=[("Repairs", [40, 52, 66, 81])], lead=3, takeaway="The last quarter was the busiest yet",\n'
    '        source="Door register (sample data)")       # lead= the bar / series / row / step the TITLE is about\n'
    'k.table(k.new_slide(), title="Three ways to fix a lamp", rows=[["Way", "Cost", "Time"],\n'
    '        ["Repair cafe", "Free", "One evening"], ["Shop", "Paid", "A week"], ["New lamp", "Full price", "A day"]], lead=0)\n'
    'k.process(k.new_slide(), title="An evening runs in three steps", steps=[("Sign in", "Write down the fault"),\n'
    '          ("Repair", "You hold the screwdriver"), ("Test", "Ten minutes on the bench")], lead=1)\n'
    '# a page DRAWN for its content (most of a deck\'s content pages): --example vl_compose')
EXAMPLES["vl_compose"] = '''import visual_languages as vl, scene as sc
k = vl.use("tally", prs)                            # any language: both pages wear it
LEFT = {4, 9, 13, 18, 22, 27, 31, 34, 38}

def bench(k):                                       # the deck's picture, drawn ONCE, in k's colours: forty things on a bench
    fixed, left = k.blocks(2)                       # soft colours by kind, the same hues on every page: .fill .edge .ink .text
    w = sc.World()
    for i in range(40):                             # draw YOUR thing as itself: a house, a bottle, a cell
        kind, tall = left if i in LEFT else fixed, 2.4 + 0.5 * (i * 7 % 5)
        w.rect("thing%d" % i, 1.5 * i, 10 - tall, 1.2, tall, fill=kind.fill, line=kind.edge)
        w.rect("dial%d" % i, 1.5 * i + 0.3, 10.3 - tall, 0.6, 0.6, fill=kind.edge, lod=0.1, decor=True)
    w.rect("bench", -20, 10, 100, 0.5, fill=k.color("ink"), bleed=True)
    return w

s = k.new_slide(ground="flip")                      # this page turns against the deck; "field" = the lead's soft colour
x, y, w, h = k.frame(s, title="Thirty-one of forty went home working", headline="none",    # "hero" | "rail" | "none"
                     source="Door register (sample data)")
px, _, pw, _ = k.paper                              # inside the sheet or border this language draws
bench(k).shoot(s, cx=30, view_w=62, ground=(10, y + h - 0.3), window=(px, y, pw, h))        # far: the whole evening
point = k.blocks(1, lead=0)[0]                      # the strong colour; ask again on each page, it follows the ground
k.text(s, x, y, 0.3 * w, 0.6 * h, "31", 150, point.text, True, "numeral", anchor="middle")
k.text(s, x + 0.32 * w, y, 0.5 * w, 0.6 * h, "of 40 things came in broken\\nand went home working", 26, anchor="middle")

s = k.new_slide()
x, y, w, h = k.frame(s, title="Most of the nine left broken were waiting for a part", source="Door register (sample data)")
px, _, pw, _ = k.paper
bench(k).shoot(s, cx=33, view_w=20, ground=(10, y + h - 0.3), window=(px, y, pw, h))        # near: the same bench'''

# sci_figs: a COMPUTED figure is a PNG placed with dk.picture (no title baked in — the slide's title carries the
# claim); a CONSTRUCTED one draws native shapes on `s`. Geometry fits a 10in canvas and grows with a wider one.
_SF = 'import sci_figs as sf\n'
EXAMPLES.update({
    "kspace_pair": _SF + 'sf.kspace_pair("kspace.png")                 # image= YOUR slice (path or 2-D array); default: phantom\n'
                         'dk.picture(s, "kspace.png", 0.5, 1.0, 9.0, 4.2, fit="contain", alt="an image and its k-space")',
    "undersampling": _SF + 'sf.undersampling("us.png", "random", 4)      # cartesian|random|radial|spiral|vd_random_2d, R\n'
                           'dk.picture(s, "us.png", 0.5, 1.0, 9.0, 3.6, fit="contain",\n'
                           '           alt="sampling mask, zero-filled reconstruction and its error")',
    "aliasing_1d": _SF + 'sf.aliasing_1d("alias.png", f_signal=7, f_sample=8)   # raises unless f_sample < 2 f_signal\n'
                         'dk.picture(s, "alias.png", 0.5, 1.0, 9.0, 3.6, fit="contain",\n'
                         '           alt="a 7 Hz sine sampled at 8 Hz and the 1 Hz alias through the same samples")',
    "coil_sensitivity": _SF + 'sf.coil_sensitivity("coils.png", n_coils=8)   # simulated maps, coil images, RSS\n'
                              'dk.picture(s, "coils.png", 0.5, 1.0, 9.0, 3.4, fit="contain",\n'
                              '           alt="eight coil sensitivities, the coil images and their root-sum-of-squares")',
    "pulse_sequence": _SF + 'sf.pulse_sequence("gre.png", "gre")          # "gre" | "se"; gradient areas checked\n'
                            'dk.picture(s, "gre.png", 0.5, 1.0, 9.0, 4.3, fit="contain", alt="gradient-echo timing diagram")',
    "test_statistic": _SF + '# placeholder statistic: the observed value and df come from YOUR test\n'
                            'sf.test_statistic("t.png", 2.3, df=12, tails="two")   # p and critical values computed\n'
                            'dk.picture(s, "t.png", 0.5, 1.0, 9.0, 3.6, fit="contain",\n'
                            '           alt="t distribution with rejection region, observed statistic and p-value")',
    "ci_coverage": _SF + 'sf.ci_coverage("ci.png", n_intervals=20, level=0.95)   # simulated; the count is computed\n'
                         'dk.picture(s, "ci.png", 0.5, 1.0, 9.0, 4.2, fit="contain",\n'
                         '           alt="twenty confidence intervals, the ones missing the true mean highlighted")',
    "bias_variance": _SF + 'sf.bias_variance("bv.png")                  # measured on polynomial fits, not sketched\n'
                           'dk.picture(s, "bv.png", 0.5, 1.0, 9.0, 4.2, fit="contain",\n'
                           '           alt="bias squared, variance and test error against model complexity")',
    "optimizer_paths": _SF + 'sf.optimizer_paths("opt.png", "rosenbrock")   # gd, momentum, Adam really run\n'
                             'dk.picture(s, "opt.png", 0.5, 1.0, 9.0, 4.3, fit="contain",\n'
                             '           alt="optimizer trajectories over the Rosenbrock contours")',
    "encoder_decoder": _SF + 'sf.encoder_decoder(s, 0.5, 1.0, 9.0, 4.0, channels=(64, 128, 256, 512, 1024))\n'
                             '# labels={"input": "输入", "output": "输出", ...} for a Chinese deck',
    "cnn_pipeline": _SF + 'sf.cnn_pipeline(s, 0.5, 1.2, 9.0, 3.6, [("input", 224, 3), ("conv1", 112, 64), ("conv2", 56, 128),\n'
                          '                 ("conv3", 28, 256), ("conv4", 14, 512)], head="classifier")',
    "transformer_block": _SF + 'sf.transformer_block(s, 2.0, 0.9, 6.0, 4.0, "encoder", norm="post", n=6)   # or "decoder"; "pre"',
    "unrolled_network": _SF + 'sf.unrolled_network(s, 0.5, 1.0, 9.0, 3.8, iterations=10, shared=True)',
    "graph": _SF + 'sf.graph(s, 0.5, 1.0, 9.0, 4.2, ["data", "model", "loss", "optimizer"],\n'
                   '         [("data", "model"), ("model", "loss"), ("loss", "optimizer"), ("optimizer", "model", "update")],\n'
                   '         layout="layered", highlight=["loss"])      # "force" | "circular"; direction="TB"',
})

# Printed once above the scaffolds: the names they assume, as the first lines of a build script that runs from any
# folder. A scaffold run without them failed on `prs` (audit 2026-10-09).
PREAMBLE = """\
# ── every scaffold below assumes a build script that starts like this (it runs from any folder) ──
import sys; sys.path.insert(0, {scripts!r})
import deckkit as dk, designed_charts as dc
prs = dk.blank_deck(13.333, 7.5)        # the canvas (formats.blank_deck("<name>") for another)
s = dk.add_slide(prs)                   # the page most scaffolds draw on (a visual-language deck starts EVERY
                                        # page with k.new_slide() instead, so leave this line out there)
# A file name such as "skyline.png" stands for YOUR file; the vl_* and ground scaffolds use pictures bundled
# with the skill. End the script with dk.lint_layout(prs, strict=True) and then
# prs.save("<deck folder>/<deck>.pptx"): strict raises on a CRITICAL so a broken page is never saved
# (the default strict=False only prints, and the file still saves).
"""

# The same preamble for a visual-language deck: its pages start with k.new_slide(), so the ordinary `s` (an empty
# page when nothing draws on it — spec §5.6) is left out.
PREAMBLE_VL = "\n".join(l for l in PREAMBLE.splitlines()
                         if not l.startswith("s = dk.add_slide(prs)") and "page with k.new_slide() instead" not in l) + "\n"

# minimum content-rect width a component needs to lay out (inches) — the placed scaffold raises below it instead of
# letting labels collide; measured on the 3:4 matrix (Task 6) and recorded here with the reason in a comment
PLACE_MIN_W = {
    "consort_flow": 5.5,    # measured 2026-10-15: at 5.0in an exclusion box's reasons wrap to 4 lines past its card
    "sankey": 5.0,          # measured 2026-10-15: at 4.75in its node columns stand as uneven cards (6.21 vs 6.36in)
}
# a component the example leaves to place itself at the foot: its keyword x/y/w and the note's height
_FOOT = {"source_note": 0.3}
# a component placed by an ANCHOR, not a rect: its w/d/h are the object's own size (iso_prism's h is its extrusion),
# so only the anchor moves into the content rect
_ANCHOR = {"iso_prism": {"ox": "x + w / 2", "oy": "y + h - 0.6"}}
# a component that draws ABOVE its y: the placed y leaves that headroom inside the rect (eval_matrix's recommend tab
# rises 0.32in above the grid — on wayfinding it landed on the sign strip's edge)
_TOP_OVERHANG = {"eval_matrix": 0.34, "dumbbell_board": 0.25}     # dumbbell's value labels sit above each row
# a component that draws beside its x..x+w: inset (left, right) so that ink stays in the rect — meter_bar sets its value
# to the RIGHT of the bar; timeline centres its end labels on the end dots, half a label outside
_SIDES = {"meter_bar": (0.0, 0.9), "timeline": (0.35, 0.35)}


_ANY_LANGUAGE = ("vl_compose", "vl_figures", "ground", "card")


def _use_call(lang, ground=None):
    return "vl.use({!r}, prs{})".format(lang, ", ground={!r}".format(ground) if ground else "")


def _lang_head(lang, ground=None):
    """The lines that open a page of visual language `lang` and name its content rect (x, y, w, h)."""
    return ("import visual_languages as vl, register_surface as rs\n"
            "k = {}\n".format(_use_call(lang, ground)) +
            "s = k.new_slide()                           # every page of a language deck starts here\n"
            "x, y, w, h = rs.ground(s, k.name, role=\"content\", index=1)   # the language's content rect (inches)\n")


def unplaced_example(name, lang, ground=None):
    """An example `placed_example` cannot place, still runnable as printed in language `lang`: the language's page and
    rect first, then the example as written (its own coordinates — move them into x, y, w, h)."""
    src = EXAMPLES[name]
    if "vl.use(" in src:
        return src                                     # already a visual-language scaffold
    return (_lang_head(lang, ground) + "# not placed automatically: move its coordinates into the rect x, y, w, h\n" +
            src.replace("dk.add_slide(prs)", "k.new_slide()"))


def placed_example(name, lang, ground=None):
    """`EXAMPLES[name]` placed in visual language `lang`'s content rect — the code an agent runs as printed after
    `prs = dk.blank_deck(...)`. The example's ONE drawing call with literal geometry gets the rect's x, y, w (and h
    when the component takes one); `dk.add_slide(prs)` becomes `k.new_slide()`; comments are kept."""
    import ast
    import inspect
    import deckkit as dk
    import designed_charts as dc
    import sci_figs as sf
    mods = {"dk": dk, "dc": dc, "sf": sf}
    src = EXAMPLES[name]
    if name in _ANY_LANGUAGE:                         # pages any language wears: they open in the one asked for
        import re
        return re.sub(r'vl\.use\("\w+", prs\)', _use_call(lang, ground), src)
    if "vl.use(" in src:
        raise ValueError("{}: a visual-language scaffold already — print it with --example {}".format(name, name))
    tree = ast.parse(src)
    hits = []
    for c in ast.walk(tree):
        if (isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute) and getattr(c.func.value, "id", "") in mods
                and c.args and getattr(c.args[0], "id", "") == "s"):
            fn = getattr(mods[c.func.value.id], c.func.attr)
            params = list(inspect.signature(fn).parameters)
            lit = lambda a: isinstance(a, ast.Constant) and isinstance(a.value, (int, float))
            if c.func.attr in _ANCHOR:
                anchor = _ANCHOR[c.func.attr]
                geo = [(anchor[params[i]], a) for i, a in enumerate(c.args) if i < len(params) and params[i] in anchor
                       and lit(a)]
            elif "x" in params and "y" in params:     # a placement rect — w/h elsewhere may be an object's own size
                geo = [(params[i], a) for i, a in enumerate(c.args) if i < len(params)
                       and params[i] in ("x", "y", "w", "h") and lit(a)]
            else:
                geo = []
            if geo:
                hits.append((c, geo, params))
    lines = src.splitlines(keepends=True)

    def _chars(line_no, byte_off):    # ast's col offsets count UTF-8 BYTES; the source is sliced by characters
        return len(lines[line_no - 1].encode("utf-8")[:byte_off].decode("utf-8", "ignore"))

    def _span(node):
        return (sum(len(l) for l in lines[:node.lineno - 1]) + _chars(node.lineno, node.col_offset),
                sum(len(l) for l in lines[:node.end_lineno - 1]) + _chars(node.end_lineno, node.end_col_offset))
    edits = []
    if len(hits) > 1:
        raise ValueError("{}: {} drawing calls with literal geometry — no single placement; place it by hand in the "
                         "rect rs.ground() returns".format(name, len(hits)))
    if hits:
        c, geo, params = hits[0]
        up = _TOP_OVERHANG.get(name)
        left, right = _SIDES.get(name, (0.0, 0.0))
        def _expr(p):
            if p == "y" and up:
                return "y + {}".format(up)
            if p == "x" and left:
                return "x + {}".format(left)
            if p == "w" and (left or right):
                return "w - {}".format(round(left + right, 3))
            return p
        edits += [(_span(a), _expr(p)) for p, a in geo]
    elif name in _FOOT:
        call = next(c for c in ast.walk(tree) if isinstance(c, ast.Call) and getattr(c.func, "attr", "") == name)
        end = _span(call)[1] - 1
        edits.append(((end, end), ", x=x, y=y + h - {}, w=w".format(_FOOT[name])))
    else:
        raise ValueError("{}: no drawing call with literal geometry to place".format(name))
    out = src
    for (a, b), rep in sorted(edits, reverse=True):
        out = out[:a] + rep + out[b:]
    out = out.replace("dk.add_slide(prs)", "k.new_slide()")
    head = _lang_head(lang, ground)
    if name in PLACE_MIN_W:
        head += ("if w < {0}:\n    raise ValueError(\"{1} needs a content rect at least {0} in wide; this one is %.2f in "
                 "— use a wider canvas or split the content\" % w)\n").format(PLACE_MIN_W[name], name)
    return head + out

# A module prefix as a build script writes it — `vl.use`, `rs.ground`, `k.cover`. A non-Claude agent looked up exactly
# these and was told "no helper named" (audit 2026-10-09).
_PREFIX = {"dk": "deckkit", "dc": "designed_charts", "rs": "register_surface", "vl": "visual_languages",
           "na": "native_art", "orn": "ornaments", "ims": "image_series", "dt": "display_type",
           "k": "Kit", "kit": "Kit", "Kit": "Kit", "sf": "sci_figs", "sc": "scene"}
_PREFIX.update({m: m for m in MODULES})


def _canon(name, reg):
    """The registry key for a name as a build script writes it: `vl.use` -> `use`, `rs.ground` -> `ground`,
    `k.cover` / `vl.cover` -> `Kit.cover`. A helper an earlier module shadows is registered as `<module>.<name>`."""
    if name in ("scene.World", "sc.World"):
        return "World"
    if name in reg or "." not in name:
        return name
    pre, _, base = name.partition(".")
    mod = _PREFIX.get(pre)
    if mod is None or not base:
        return name
    if mod in ("Kit", "visual_languages") and "Kit." + base in reg and not (base in reg and reg[base][0] == mod):
        return "Kit." + base
    if mod == "Kit":
        return name
    hit = reg.get(base)
    if hit and hit[0] == mod:
        return base
    try:
        fn = getattr(__import__(mod), base)
    except Exception:
        return name
    if inspect.isfunction(fn):
        reg[mod + "." + base] = (mod, fn)
        return mod + "." + base
    return name


def load():
    out = {}
    for m in MODULES:
        try:
            mod = __import__(m)
        except Exception as e:                       # a broken import must not look like a missing name
            print(f"sigs: cannot import {m} ({type(e).__name__}: {e})", file=sys.stderr)
            continue
        for name, fn in vars(mod).items():
            if name.startswith("_") or not inspect.isfunction(fn):
                continue
            if getattr(fn, "__module__", None) != m:  # skip re-exports, keep each helper's real home
                continue
            out.setdefault(name, (m, fn))
    # The visual-language page functions are METHODS of the kit `visual_languages.use()` returns. They were
    # invisible here, so `sigs.py cover` answered with deckkit.cover — a different call — and `section`,
    # `quote`, `data` resolved to nothing (a docs-only run, 2026-10-04). Listed as Kit.<name>.
    try:
        import visual_languages as _vl
        for name, fn in vars(_vl.Kit).items():
            if not name.startswith("_") and inspect.isfunction(fn):
                out.setdefault("Kit." + name, ("visual_languages", fn))
        import scene as _sc                          # the drawing: World() and what it can hold (an agent looked it up, 2026-12-24)
        out.setdefault("World", ("scene", _sc.World))
        for name, fn in vars(_sc.World).items():
            if not name.startswith("_") and inspect.isfunction(fn):
                out.setdefault("World." + name, ("scene", fn))
    except Exception as e:
        print(f"sigs: cannot list the visual-language kit ({type(e).__name__}: {e})", file=sys.stderr)
    return out


# Guarantees for forms that have a scaffold but are NOT in component_audit.FORM_GUARANTEE (that
# dict drives the geometry audit's EMITTERS set, so adding names to it changes what the audit
# suppresses — a separate concern from what --example prints). Without these, --example printed the
# filler "a form component" while SKILL.md promises "plus the guarantee it makes".
_EXTRA_GUARANTEES = {
    "points": "2 to 4 points, measured; a roomier layout is tried before anything is refused, never truncated; "
              "vertical only for CJK text (ink), one iso layer per point (drafting), one icon per point when icons= "
              "is given (cutpaper); one star per point (starlit), one ledger row per point (tally), chalk boxes sized "
              "to their words with arrows only when ordered=True (chalkboard)",
    "ink_ridges": "ridges fade into mist and never pass the page; over every keep_clear rect the crest stays "
                  "below the text, falling away on a shoulder rather than a cliff",
    "clipped_block": "drawn as its polygon cut to the page, so PowerPoint's editing view shows nothing past "
                     "the slide edge",
    "slot_picture": "the slot's own frame shape, focus and alt text from series.json (the keyed PNG for a "
                    "cut-out), tagged +gen.<slot> — the tag the image-series delivery gate reads from "
                    "the saved file",
    "gantt": "every bar keyed to ONE shared axis_scale, so durations are comparable across lanes",
    "dumbbell_board": "a per-row scale, and direction-aware value labels placed OUTWARD so they "
                      "cannot collide with the dumbbell",
    "funnel": "a taper whose band width tracks value/max — a 5% tier is drawn at 5%, not clamped "
              "up to a legible minimum that would contradict its own label",
    "pyramid": "the same value-proportional taper as funnel, narrow-top-first",
    "waterfall": "floating step bars on the running cumulative, with rises/falls/totals coloured "
                 "distinctly and no increment double-counted against its own total",
    "distribution": "the SPREAD, not just the mean — every observation overlaid, n printed, and a "
                    "refusal below n=3 rather than a bar that hides the sample",
    "marimekko": "cell AREA = the absolute quantity (width = size, height = its split), which a "
                 "100%-stacked bar throws away",
    "radar": "zero-anchored spokes on a shared range, so profile area is not inflated by a "
             "cropped axis",
    "forest_plot": "a LOG axis for ratios by default (0.5 and 2 read as the same size of effect), "
                   "every interval checked to contain its own estimate, and the pooled estimate "
                   "drawn as a diamond",
    "km_curve": "survival computed from raw times and events and drawn as a STEP — the estimate "
                "changes only at an observed event — with censoring ticks and numbers at risk",
    "bland_altman": "the bias and 95% limits of agreement (bias ± 1.96·SD of the differences), "
                    "drawn and labelled — agreement, not a correlation; unpaired or too-short data "
                    "is refused",
    "roc_curve": "a square canvas with the chance diagonal and the AUC computed from raw labels and "
                 "scores; a single-class or non-binary outcome is refused",
    "agenda": "one row per section with the active one accented, and — with `targets=` — every row "
              "wired as a real PowerPoint slide jump, so the contents page works while presenting; "
              "a targets list that does not match the items is refused rather than half-wired",
    "back_link": "a chip whose width is MEASURED from its label (and widened when the label's face "
                 "does not resolve here, where the measurement is a stand-in's), so the label never "
                 "wraps through the chip's own edge",
    "reference_page": "every line and every marker derived from the SAME .bib entry, so a retyped "
                      "year cannot drift; an entry with no author/title/year is REFUSED rather "
                      "than printed with `n.d.`; each DOI is clickable in the deck's own ink",
    "set_link_color": "the DECK's hyperlink colour, because a renderer paints a linked run in the "
                      "theme's hlink colour whatever fill the run itself carries",
    "frosted_panel": "the blur is the picture region really under the panel, and the ink clears "
                     "4.5:1 against the glass's dark and light ends at the lightest wash that "
                     "allows it — or it refuses",
    "mark": "the highlight is a run property, so it follows the glyphs through every wrap, and an "
            "ink under WCAG on it is refused",
    "kspace_pair": "the k-space is a real centred 2-D FFT of the image shown, so its bright centre is the "
                   "image's own low frequencies",
    "undersampling": "the reconstruction is |IFFT(mask · FFT(image))| computed at the mask drawn, and the "
                     "sampled share printed is the ACHIEVED one, not the nominal R",
    "aliasing_1d": "the alias drawn passes through every sample (f − round(f/fs)·fs), and sampling at or "
                   "above Nyquist is refused rather than drawn as an alias",
    "coil_sensitivity": "coil images are sensitivity × object and the combination is their computed root "
                        "sum of squares",
    "pulse_sequence": "slice rephaser and readout prephaser AREAS are checked to balance at the echo "
                      "(assertion, not eyeballed), TE runs RF centre to echo, the 180° sits at TE/2",
    "test_statistic": "critical values and the p-value are computed from the distribution drawn (normal "
                      "or Student t), and the shaded areas are exactly those",
    "ci_coverage": "every interval is a real t-interval from a simulated sample, and the cover count "
                   "printed is counted from them",
    "bias_variance": "bias², variance and test error are measured over hundreds of refits, and the "
                     "marked best degree is where the measured error is lowest",
    "optimizer_paths": "each trajectory is the optimiser actually run on that surface; a run that "
                       "diverges is labelled, never dropped",
    "encoder_decoder": "skip connections join blocks of the SAME resolution; lower row = coarser, "
                       "wider block = more channels",
    "cnn_pipeline": "block height tracks the spatial size given and every block prints its exact S² × C",
    "transformer_block": "each residual bypasses exactly its own sublayer; post-LN and pre-LN placed as "
                         "in the paper / current practice; the decoder's cross-attention takes K, V "
                         "from the encoder",
    "unrolled_network": "the measured data feeds EVERY data-consistency block, and elided iterations "
                        "keep their real indices",
    "graph": "edges docked on node edges; a long edge is routed past the layers it skips, never "
             "across a node; a cycle still lays out",
    "link": "a slide jump or a URL, with the scheme checked — a link target can come from the "
            "material the deck was built from, and javascript:/file:/data: in a delivered deck is "
            "somebody else's machine",
}


def _guarantee(name):
    """The one geometric promise the component makes and a hand-roll loses, or None."""
    if name in _EXTRA_GUARANTEES:
        return _EXTRA_GUARANTEES[name]
    try:
        import component_audit
        return component_audit.FORM_GUARANTEE.get(name)
    except Exception:
        return None


def show(name, mod, fn, full=False):
    try:
        sig = str(inspect.signature(fn))
    except (TypeError, ValueError):
        sig = "(signature unavailable)"
    if name.startswith("Kit."):                  # a method of the kit: k = visual_languages.use("<name>", prs)
        sig = sig.replace("(self, ", "(", 1).replace("(self)", "()", 1)
        print(f"\n{'─' * 78}\n{name}{sig}    # k = visual_languages.use(\"<language>\", prs); k.{name[4:]}(...)")
    else:
        print(f"\n{'─' * 78}\n{name if name.startswith(mod + '.') else mod + '.' + name}{sig}")
    doc = inspect.getdoc(fn) or "(no docstring)"
    if full:
        print("\n" + doc)
        return
    # the head of a docstring is the "what is this for" line; the rest is usually parameter detail
    para = doc.split("\n\n")
    print("\n" + para[0].strip())
    if len(para) > 1:
        rest = " ".join(" ".join(para[1:]).split())
        print(f"\n{rest[:420]}{' …  (--full for all)' if len(rest) > 420 else ''}")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Print exact call contracts for slide-maker helpers.")
    ap.add_argument("names", nargs="*", help="helper names, e.g. text box native_chart")
    ap.add_argument("--search", metavar="TERM",
                    help="find helpers whose name or docstring contains TERM (plain text, any case); "
                         "'a|b' matches either word")
    ap.add_argument("--full", action="store_true", help="print whole docstrings")
    ap.add_argument("--list", action="store_true", help="list every helper name")
    ap.add_argument("--example", action="store_true",
                    help="print a RUNNABLE call for each named form component")
    ap.add_argument("--in", dest="lang", metavar="LANGUAGE",
                    help="with --example: place each component in this visual language's content rect")
    ap.add_argument("--ground", metavar="GROUND", help="with --in: the language's ground (default: its first)")
    a = ap.parse_args(argv)
    # checked when typed: --ground without --in was ignored, and an unknown language failed only when the printed
    # script ran (the Phase 2 review's M8)
    if a.ground and not a.lang:
        print("sigs: --ground goes with --in <language> (it picks that language's ground)", file=sys.stderr)
        return 2
    if a.lang:
        import vl_specs
        langs = vl_specs.load()
        if a.lang not in langs:
            print("sigs: --in {!r}: no such visual language — one of {}".format(a.lang, ", ".join(langs)), file=sys.stderr)
            return 2
        if a.ground and a.ground not in langs[a.lang]["grounds"]:
            print("sigs: --ground {!r}: {} has the grounds {}".format(a.ground, a.lang, ", ".join(langs[a.lang]["grounds"])),
                  file=sys.stderr)
            return 2
    reg = load()
    if not reg:
        print("sigs: no helpers found — is this running from the skill's scripts/ dir?", file=sys.stderr)
        return 2

    if a.list:
        for m in MODULES:
            names = sorted(n for n, (mm, _f) in reg.items() if mm == m)
            print(f"\n{m} ({len(names)}):")
            for i in range(0, len(names), 5):
                print("  " + "  ".join(f"{n:<22}" for n in names[i:i + 5]))
        return 0

    if a.search:
        # 'a|b' (or grep-style 'a\\|b') is EITHER word. It was one literal substring, so an agent
        # that searched the way it greps found nothing and was told so (measured 2026-10-03).
        import re as _re
        terms = [t_.strip() for t_ in _re.split(r"\\?\|", a.search.lower()) if t_.strip()] or [""]
        hits = [(n, m, f) for n, (m, f) in reg.items()
                if any(q in n.lower() or q in (inspect.getdoc(f) or "").lower() for q in terms)]
        if not hits:
            print(f"sigs: nothing matches {a.search!r}")
            return 1
        for n, m, f in sorted(hits):
            show(n, m, f, a.full)
        print(f"\n{len(hits)} match(es).")
        return 0

    if not a.names:
        ap.print_help()
        return 2

    if a.example:
        # a page name (`section`) is the kit's page function, as on the plain lookup path
        a.names = [_canon(n, reg) for n in a.names]
        a.names = [n if (n in EXAMPLES or n in reg or "Kit." + n not in reg) else "Kit." + n for n in a.names]
        miss = [n for n in a.names if n not in EXAMPLES]
        if len(miss) < len(a.names):
            # a language deck starts every page with k.new_slide(): the ordinary `s` would stay an empty page
            only_vl = all("vl.use(" in EXAMPLES[n] for n in a.names if n in EXAMPLES)
            print(PREAMBLE_VL.format(scripts=HERE) if (a.lang or only_vl) else PREAMBLE.format(scripts=HERE))
        for n in a.names:
            if n in EXAMPLES:
                g = _guarantee(n)
                body = EXAMPLES[n]
                if a.lang:
                    try:
                        body = placed_example(n, a.lang, a.ground)
                    except ValueError as e:
                        body = unplaced_example(n, a.lang, a.ground)
                        print("sigs: {} — printed with the language's page and rect; it runs as printed".format(e),
                              file=sys.stderr)
                print(f"\n# {n}" + (f" — {g}" if g else "") + f"\n{body}")
        # A real helper with no scaffold is NOT a licence to hand-roll it — that is the exact
        # failure this tool exists to prevent, and SKILL.md's 🔴 component rule forbids it by name.
        # Only a name that resolves to no helper at all is "you supply the geometry".
        for n in miss:
            if n in reg:
                m, f = reg[n]
                print(f"sigs: no copy-paste scaffold for {n!r} yet — its signature and docstring "
                      f"are below. Build the COMPONENT from them; do NOT hand-roll a substitute "
                      f"out of box/text (SKILL.md Step 4, 🔴 component rule)."
                      + (" A whole deck in a visual language, every page called: --example use."
                         if n.startswith("Kit.") else ""), file=sys.stderr)
                show(n, m, f, a.full)
            else:
                near = difflib.get_close_matches(n, reg, n=3, cutoff=0.6)
                print(f"sigs: no helper named {n!r}"
                      + (f" — did you mean {', '.join(near)}?" if near else
                         " — check `--list` before you build it yourself"), file=sys.stderr)
        # 🔴 The contracts print on the --example path TOO. They used to not, and that made
        # --example a STRICTLY WORSE lookup than the plain one it was meant to shortcut:
        # `sigs.py text` printed 68 lines including "RGBColor vs hex"; `sigs.py --example text`
        # printed 9 and dropped every contract. Measured: a build script written from --example
        # output died on `ValueError: assigned value must be type RGBColor` — one of the three
        # contracts this block exists to state, withheld by the flag whose whole purpose is
        # saving the round-trip that error then costs. A scaffold shows the SHAPE of one call;
        # the contracts are what stop the call being wrong in a way no lint can see.
        # …as COMMENTS here, so the whole output still runs as printed (a non-Claude agent pastes all of it; the
        # contracts as bare prose made line 17 a SyntaxError — the 2b placement test, 2026-10-15)
        print("\n# " + "─" * 76)
        print("\n".join(("# " + l) if l.strip() else "#" for l in CONTRACTS.rstrip("\n").splitlines()))
        # 1 only for a name that resolves to NO helper: a helper whose signature printed is an answer, and a
        # non-zero exit after printing it read as total failure (non-Claude run, 2026-10-05)
        return 1 if any(n not in reg for n in miss) else 0

    missing = []
    a.names = [_canon(n, reg) for n in a.names]
    for n in a.names:
        kit = "Kit." + n if not n.startswith("Kit.") and "." not in n else None
        if n in reg:
            m, f = reg[n]
            show(n, m, f, a.full)
            if kit and kit in reg:               # two helpers share the name — say which is which
                print(f"\n(also: {kit}, the visual-language page function — a different call)")
                show(kit, *reg[kit], a.full)
        elif kit and kit in reg:
            show(kit, *reg[kit], a.full)
        else:
            missing.append(n)
    print("\n" + "─" * 78)
    print(CONTRACTS)
    if missing:
        for n in missing:
            near = difflib.get_close_matches(n, reg, n=3, cutoff=0.6)
            print(f"sigs: no helper named {n!r}"
                  + (f" — did you mean {', '.join(near)}?" if near else
                     " — check `--list`, and do NOT hand-roll it before checking"), file=sys.stderr)
        return 1
    return 0


try:                                            # console safety: a legacy code page must
    from _console import safe_stdio             # degrade a tick, never kill the report
    safe_stdio()
except Exception:
    pass


if __name__ == "__main__":
    sys.exit(main())
