# Codex runtime adapter

## Runtime routing — pick the profile first (was runtime-routing.md)

Choose a profile from **capabilities first**, then use the provider as a default. Do not infer
that a model can run the Codex delivery path merely because it is made by OpenAI.

| Profile | Use when | Workflow |
|---|---|---|
| `codex` | Local Codex has a writable workspace, shell execution, PPTX rendering, and artifact return. | Full Codex adapter and delivery gate. |
| `openai-gpt-bridged` | A GPT Store GPT has Code Interpreter plus an Action/connector that can execute the bundled slide-maker scripts in a workspace and return artifacts. | Full Codex adapter and delivery gate, with `runtime: openai-gpt-bridged` in evidence. |
| `openai-gpt-sandbox` | A GPT Store GPT can write files with Code Interpreter but cannot guarantee LibreOffice/Chrome rendering or run the gate through a bridge. | Use Codex planning, visual-contract and critic packet formats, but label the hand-off `bridge verification pending`; do not claim final delivery-gate pass. |
| `shared` | Kimi, Claude Code, and any runtime without the Codex execution bridge. | Use the original shared slide-maker workflow unchanged. Do not run Codex-only evidence gates or reinterpret advisory component findings. |

### GPT Store setup

For a GPT Store GPT that must ship verified PPTX files, enable **Code Interpreter & Data Analysis**
and configure one Action that exposes a workspace runner. The runner must accept the build script,
assets, evidence and PPTX; run `render_deck.py`, `lint_deck.py`, `component_audit.py`,
`codex_visual_contract.py`, and `codex_delivery_gate.py`; then return the resulting files and logs.
Keep the Action domain scoped to that runner and provide the required privacy-policy URL for a public
GPT. Without this bridge, the GPT can prepare the same plan and files but cannot honestly attest a
final local render or delivery-gate result.

### Paste into GPT Store Instructions

```text
Runtime profile: openai-gpt-bridged only when a slide-maker execution Action is available and returns
the PPTX, rendered PNGs, lint JSON, visual-contract result, component audit, and Codex delivery-gate
result. In that profile, follow the Codex adapter exactly and put runtime: openai-gpt-bridged in the
evidence record. If the Action is unavailable, use profile openai-gpt-sandbox: create the same content
plan, direction preview, visual-contract manifest, and critic packet, but label final bridge verification
pending and never claim a render, independent critic, or gate pass that did not run. Do not use the
Codex adapter in non-OpenAI runtimes; use the shared slide-maker workflow instead.
```

## Purpose and boundary

Use this file **only for the `codex` or `openai-gpt-bridged` runtime profiles** in
the Runtime routing section above. It raises OpenAI execution reliability without changing Claude Code's
or Kimi's established path: do not alter their panel sizing, checkpoint UI, or the global meaning of
an advisory. The shared skill still owns content fidelity, craft, and the normal critic protocol; this
adapter closes the gap where an execution-capable OpenAI runtime can compress several visual decisions
into one build pass and then mistake a clean hard-lint for a good deck. A GPT Store sandbox without the
bridge may prepare these artifacts, but cannot claim the final gate passed.

**The skill folder.** `SKILL` names the folder that holds `SKILL.md` (the path this skill was loaded from); set it
once per shell with `export SKILL="/absolute/path/to/slide-maker"`. A command written `python3 "$SKILL/scripts/…"`
runs from any working directory. A command written `python3 scripts/…` means the same file under `$SKILL`: it
runs as written only from inside that folder, so prefix it with `"$SKILL/"` when you are in the deck folder.

The adapter has two kinds of rules:

- **Universal floors made explicit in Codex:** rendered proof, a readable type floor, pixel checks,
  and an independent content + design review record.
- **Truth floors reach this gate as blocking errors, not warnings.** `DATUM SCALE` (a bar whose
  length no longer matches the number it claims) and `ASSET NOT USABLE` (a picture that decoded to
  nothing, to one flat colour, or not at all) are computed by `deckkit` at BUILD time and replayed
  by `lint_deck.py`, so they arrive in `lint.findings` with `severity: "error"` and `check_lint`
  blocks on them like any other. There is no waiver: a chart that misstates its own data and a
  frame with no image in it are not judgment calls. If a bar genuinely should not be measured,
  do not tag it — an untagged bar is unchecked, which is an honest state, unlike a waived one.
- **Accessibility floors (`STRICT_WARNINGS`): remediate or waive, never ignore.** `ICON CONTRAST`
  and `NON-TEXT CONTRAST` are WCAG 1.4.11's 3:1 floor for marks that carry meaning. `TEXT CONTRAST` is
  WCAG 1.4.3's 4.5:1 for text under 14pt, or under 18pt and not bold, on a fill — the finding names the
  nearest ink that keeps the hue; use it. The set is `lint_deck.A11Y_BLOCKING`, read by both runtimes. They arrive as
  per-slide *warnings*, a stream the gate previously had no strict path for at all — so a deck
  could ship an icon at 2.69:1 and pass. To waive one, record
  `{"kind": "a11y", "warning": "<CODE>", "reason": "<why this mark is decorative>"}`; a decorative
  flourish whose meaning is carried by an adjacent label is a legitimate waiver, and a bare "ok"
  is refused. For a mark that is pure decoration you BUILD (a pale washi tape, a hairline flourish),
  prefer declaring it in the build script: `dk.decorative(shape, "<why nothing rides on seeing it>")`.
  The lint then never raises the warning for that shape and prints the exemption with its reason;
  the deck-level waiver stays for marks you cannot edit. Only floors with an arithmetic answer live here: a ratio either clears 3:1 or it
  does not. Density, component reach and form variety stay judgment calls — forcing a judgment
  through a waiver form turns it into a rubber stamp.
- **Taste-sensitive calls that stay explainable:** components, icon dosage, and form variety. Do not
  turn these into quotas. When the normal component or icon choice is intentionally wrong for this
  deck, record a slide-specific waiver and explain why.

Never use this adapter to prohibit bespoke work. A bespoke composition may still be the signature
move; the gate only rejects an *unexamined* hand-roll that duplicates a library component's known
geometry guarantees.

## Codex runbook

Read this before Step 2, then carry its evidence through the remaining steps. **Step 2 is
BRANCH-INVARIANT on the Codex path too** (SKILL.md Step 2): the design plan + design checkpoint run on
every Q1 choice, including a generated visual identity — a hero / style gate confirms the LOOK, it is
NOT the design checkpoint. Record the checkpoint as `design.checkpoint` in `.codex-deck-evidence.json`
(the shared path uses `design_plan.checkpoint` in `.deck-gates.json`); `render_deck.py` reads BOTH and
REFUSES a full render until one of them carries a recorded design plan + checkpoint, so the plan cannot
be reconstructed post-hoc at the delivery gate.

**The design plan is the art director's FILE, on this path too.** Write it to `agents/slide-design.md`'s
Output shape — its Deck rhythm carries the `grounds:`, `hero:`, `headlines:` and `world:` lines — and record
it: `python3 scripts/design_plan_record.py <design-plan.md> --deck <deck-dir> --dispatched` (a host with no
subagent tool adds `--waived "<why>" --category no-dispatch-on-host` instead of `--dispatched`).
`codex_delivery_gate.py` holds the BUILT deck to it with the same code as `render_deck.py --gate-check`:
a `world: <the place> — slides <n-m> — <why>` line needs those slides drawn as cameras on ONE
`scene.World` (`slide_world_*` in `references/examples/build_example_generic.py`; never abstract tiles
standing in for a place — then `world: none — <category>: <why>`), the `hero:` page must carry the peak and
be painted apart from the ground, and a MACHINE LOOK the render lint names is fixed on the slides or kept
with a written reason in `design.machine_look.kept`. The same gate holds the shared text budget (a third of
the slides over it blocks; only a user who chose text-heavy waives it, `{"kind": "density"}` in `waivers`)
and drawn charts (bars put together from rectangles become `native_chart`, or `design.form_reach.waived` says why not).

0. 🔴 **ASK and RECORD the four unartifacted answers with one command each — you have no choice UI, so nothing else is carrying these axes for you.**

   ```bash
   python3 scripts/deck_gates.py interview <deck-dir> --lang zh    # prints the 4 questions
   python3 scripts/deck_gates.py interview <deck-dir> \
       --set language=中文 --set density=balanced --set length="medium 9-15" --set goal=inform
   ```

   `--lang en|zh|ja|ko|es|pt|fr|ru|ar` prints them in the USER's language (SKILL.md says to ask in it and then shows only English; this carries nine). Running it with no `--set` lists what is still unanswered and exits 1, so it doubles as the pre-flight. These four — plus `.mode` and `.record` — `length` was required here first, one axis at a time, and the same failure then moved to LANGUAGE: a real build never asked it and no gate noticed. The list is shared with `render_deck --gate-check` (`deck_gates.INTERVIEW_AXES`), so the two paths cannot disagree about what an interview answers.

0. **Ask the whole interview, in plain text, before anything else.** This runbook used to begin at
   Step 2, which left the impression that the interview is the part a bridged runtime can compress.
   It is the opposite: with no choice UI there is no menu doing the remembering for you, so the
   questions have to be *typed*, and the ones that get dropped are the ones no artifact later
   demands. Ask SKILL.md's direct-question fallback in full — template · purpose/audience/delivery ·
   source material · **HOW MANY SLIDES** · style/language — as ONE compact message
   in the user's own language, then record the answers in `interview.record`. *(Review effort is
   NOT an interview axis: it is asked at the post-build review question, after the first clean
   render, with the rendered deck posted — see step 7.)*
   - 🔴 **Two CONDITIONAL questions, asked only when the deck is that kind.** They are here as
     well as in `references/interview-protocol.md` because this runbook is the Step 0 a bridged
     runtime actually reads, and a question that lives only in the other file is a question this
     runtime never asks — which leaves two gates reporting NOT CHECKED forever while looking green.
     - **The room can interrupt** (defense · committee · grant panel · board readout · a talk with
       Q&A): *"Which questions are you expecting, and which of them do you want a slide ready
       for?"* → `"content": {"qa": [{"question": …, "slide": <the backup that answers it>}]}`.
     - **The deck cites published work** (defense · journal club · lab meeting · grant · review):
       *"Do you have a .bib, and do you want `[1]` or `(Smith, 2020)` markers?"* →
       `"content": {"citations": {"bib": …, "style": …, "keys": [...]}}` in cited order, built with
       `citations.reference_page`. No .bib → cite from what they gave you and say so; never retype
       references from memory.
     - Both stay OPTIONAL: nothing recorded is NOT CHECKED, which is right for a deck with neither.
   - 🔴 **Never fabricate a fake multiple-choice form**, and never present a menu the user cannot
     click. Numbered lines answered in free text are the correct shape here.
   - 🔴 **A missing answer is a QUESTION, not a default — and a deck is never silently ONE slide.**
     If no length and no time budget were given, ask. If the user declines, derive the count from
     what the CONTENT supports and state that number before building. (Measured: decks arriving at
     one page. The evidence template compounded it — `slide_count: 10` sat above a `slides` list
     showing exactly ONE row, and a template's example teaches louder than its numbers, so both
     lists now show several.)
   - **Offer the same escape the choice-UI hosts offer**: "decide everything yourself" is a real
     answer, and it triggers the per-deck AUTO WAIVER — every checkpoint still gets POSTED as an
     FYI, the stops are what disappear. Silence is not that answer; only saying so is.
1. **Make design visible before building.** On the `design a clean one` branch the user picks from REAL SLIDES, on Codex
   as everywhere. Run `python3 "$SKILL/scripts/option_pages.py" --brief "<the ask and the answers>"` and work from the screen it
   prints: it is the whole method, short enough to arrive uncut. **It also settles which three**: a deck that is watched gets three
   looks, one that is read two looks and a structured deck; one look at most is ready-made and only where it fits, the others are new designs that
   differ in what carries them, in colours and in composition. The build refuses another mix, and so does the gate. Give this step the time you would give a third of the deck.
   Post the link it ends with AND the contact sheet `_directions/pages/all.jpg` in the chat, one line per option, and wait
   for the pick; never a prose palette description. If the user says to decide, record the auto carve and the rejected
   alternatives. **Your own image tool is free here: for an occasion, a launch or a story let at least one option be carried by a
   picture you made for it** (`python3 "$SKILL/scripts/generate_images_codex.py" --help`, or the built-in tool), looked at before it goes on a page.
   Shapes in one flat colour, twenty parts to a drawing and a row of cards are what users turned down as rough.
   **Pick the look for the SUBJECT, not the reflex — run the topic contest in
   `references/design-by-topic.md` FIRST** (domain → apt presets → ANTI-PICK, the guardrail vetoes,
   the CLICHÉ GUARD: no reflex `dark_tech`/`synthwave` for "AI/tech", `terminal` for every dev deck),
   and record `design.style_pick` (`<preset|bespoke> for <domain> · beat <rival> · anti-pick avoided:
   <cliché>`, or `n/a — <locked look>`) — the evidence scaffold carries it, and both
   `codex_delivery_gate.py` and `render_deck.py --gate-check` require it, so produce it from the
   contest up front rather than by failing the gate. A bespoke register from
   `references/bespoke-registers.md` (adapt, never transplant) beats every preset when the subject
   has a visual world of its own. **On the GENERATE-A-TEMPLATE (image-tool) branch the SAME contest
   runs** — it shortlists the 3 generated styles and its ANTI-PICK/CLICHÉ GUARD governs the generated
   HERO's art-direction (no reflex neon/HUD sci-fi hero for "AI/tech", no green-globe for climate;
   `references/image-generation.md` CLICHÉ GUARD). `style_pick` is required on that branch too.
   Build and render the THREE anchor slides before the rest, as the normal anchor-proof rule requires
   (signature · the densest planned page · the key data/conclusion page — SKILL.md Step 4). One build
   script, one render call; `design_plan.signature_proof` is the role-bearing list both gates check.
2. **Write a focused build contract.** Declare type tokens before coding. On a 10in-wide 16:9 canvas,
   target body text at least 13.5pt for presented/text-heavy delivery and 12pt for self-read; a larger
   display token (normally at least 32pt) must create a real focal point. Reduce copy or split slides
   before reducing the body token. For CJK paragraphs leave deckkit line spacing unset unless the plan
   names a different, tested value.
   🔴 **The type floors above are for a PROJECTED canvas.** A surface printed at actual size — an
   A0/A1 conference poster — is read at a fixed distance, so its point sizes are absolute and these
   numbers do not apply: A0 wants display ≥90pt · section ≥36pt · body ≥24pt, 55–90% of the board
   covered, and methods + limitations as required content. `scripts/check_surface.py` enforces that
   contract on both paths, recovering the format from the built canvas size, and also enforces the
   safe-zone / `columns_ok` / social-chrome rules for every other non-16:9 surface — rules that were
   in `references/canvas-formats.md` and consumed by nothing. Record the surface as
   `design.format` when it is not `wide`; waive required sections with
   `design.surface_sections_waived`.
   🔴 **The accessibility floors are held on BOTH paths from one list.** `STRICT_WARNINGS` here is
   now derived from `lint_deck.A11Y_CODES` rather than restated, and `render_deck.py --gate-check`
   holds the same codes in its `a11y` section. Before that, this path held the two WCAG contrast
   codes and the shared path held nothing, so the same deck was accessible or not depending on
   which runtime shipped it. Missing alt-text, an untitled or duplicate-titled slide, and a
   scrambled reading order now block on both. Waive in writing with an `a11y` waiver and repeat it
   in the hand-off note.
   Also run `python3 scripts/palette_audit.py --inks …` at the palette step: it simulates
   deuteranopia/protanopia/tritanopia and names any pair that stops being two colours, which
   contrast ratios cannot see — two hues at different lightness always clear a ratio and can still
   be one colour to a dichromat.
   🔴 **A type contract is HALF a build contract — APPLY the register, do not just name it.** This
   step listed type tokens and nothing else, so a run following this runbook picked a preset in
   step 1, wrote its name into `design.style_pick`, and then hand-set colours: the register's
   *structural* half was never set at all. One call carries all three tokens —
   `p = presets.apply("<the style_pick preset>")` sets the palette, the geometry
   (`radius` — `0` squares every box-based component and `node()`, which is how `brutalist` /
   `swiss` / `ink_wash` / `blueprint` reach their own "no rounded cards" guard — and `rule_w`,
   which scales every card border, divider and node outline), and the **ground**
   (`set_ground`, painted by `add_slide()`; 8 of the 18 registers are dark, and before this
   existed a `dark_tech` deck shipped its light ink on a white canvas at 1.18:1). Read the
   returned dict for `surface` / `guard` / `image_prompt`.
   🔴 `scripts/check_style_applied.py` **is a hard gate on this path and on the shared one**:
   `design.style_pick` naming a preset while the build script never calls
   `presets.apply("<that name>")` is a BLOCK, because both gates already demanded the
   declaration and nothing verified it. A deliberate departure is a named waiver
   (`design.style_pick_waived`), not silence. A `bespoke` / `generated` / `n/a — <locked look>`
   pick is skipped by definition — those are not preset-based.
   🔴 And it checks the CALL, which is the weaker half. `scripts/check_register_pixels.py` is the
   other hard gate on both paths: it reads the deck's RENDERED PNGs and blocks when deckkit's own
   chromatic identity is what shipped while the declared hues are absent, when a declared colour
   reached no pixel at all, or when the canvas repeats a recent deck's from `taste.md`'s LOOK
   HISTORY. **This is the only check that can see a bespoke or generated register**, because those
   have no `presets.apply()` call for the source-level gate to find — so the pick this runbook most
   encourages was, until it existed, the pick nothing verified. Waive in writing with
   `design.register_pixels_waived`; render before the gate runs, since a pixel check with no pixels
   reports NOT CHECKED rather than clean.
2z. 🔴 **A viewer must be able to DECODE every mark — and the checks now measure that, so the
   plan sentence will not save you.** Three findings a first human reader raised on a deck that had
   cleared every gate, each now countable:
   * `MOTIF_UNEXPLAINED_AT_FIRST_USE` — key the loud motif ON THE SLIDE IT DEBUTS. A legend four
     slides later used to clear the check and does not now; SKILL.md always called the deferred
     reading a failed test written as a passing sentence.
   * `UNNAMED_REPEATED_MARK` — four or more identical marks with no text within reach are reported.
     A bracket and one word beside the group clears it. Measured: nine unlabelled rules shipped on
     a cover and the reader's first question was what they were.
   * the `icon_family: none` waiver's CATEGORY is checked against the built file — `motif-dominant`
     requires a loud motif to actually exist, `tiny-deck` a deck of 1-2 slides, `template-locked` a
     real template rather than `blank_deck()` — and it must name EVERY slide the gate flagged, not
     one of them. Icons are the DEFAULT on categorical content; the carve is real but narrow.

2a. **Plan the deck's ARCHITECTURE before building any page, and build it from the helper.**
   `lint_deck` demands >=4 distinct page skeletons on an 8+-slide deck and reports three adjacent
   slides sharing 75% of their structure — but both fire AFTER the build, when varying the
   architecture means re-laying pages that are already written. One deterministic call proposes the
   whole sequence (~40ms, no model round-trip, which matters on this path):

       python3 scripts/plan_rhythm.py --roles <role,role,…> --carry <n,m> [--home <skeleton>]

   Then build each page from `deckkit.skeleton(slide, "<kind>")` — it returns the named rects for
   one of `statement · split · island · dashboard · band · full_bleed · rail · gallery`, and
   `python3 scripts/sigs.py --example skeleton` hands back a runnable call. `--home` makes a chosen
   composition the plurality, which is required whenever a direction gate picked one. Measured on
   identical content: 8 distinct skeletons planned against 2 improvised. It is a PROPOSAL — override
   any row the content argues with, and record the deviation in `design`.

2x. 🔴 **Keep the register you invent.** At hand-off run `python3 scripts/save_register.py <deck-dir>`: it appends the invented register to `<registry root>/registers.md` (the same root `registry.py` resolves for this runtime, so a non-Claude host keeps its own collection, and reading spans every root so a machine that has both does not split the collection in two), reading the pick, palette, signature move and `motif_generates` straight out of the evidence record — nothing is re-described. Measured before it existed: four kept in the library against nine shipped and lost. **You do not have to remember this**: `codex_delivery_gate.py` prints the reminder, with the exact command, whenever a deck's `style_pick` reads as invented and the name is not already in the collection — a NOTE, never a hold, because keeping one is the user's call. Read that file at the design step beside the preset gallery.

2u. 🔴 **The direction you rendered and the deck you ship must be the same one.** `codex_delivery_gate.py` runs `check_direction_applied.py`: ground, accent presence, display/body faces and `centred` vs `low-left` are compared against the picked entry in `directions.json`. Record a deliberate move per axis in `design.direction_deviations` — an unrecorded one is the version the user cannot see. And a direction's `cover_motif`/`ambient_motif` must DRAW (svg / a styled box), never describe: the preview renders them, so prose ships as text on the sample tiles.

2w. 🔴 **Build the register's SURFACE with `register_surface.py`, not by hand from the prose.** `ground(slide, reg, role=…, index=n)` paints the register's furniture and returns the content rect that is left; `card(slide, reg, x, y, w, h)` returns its card FORM; the marks (`halftone`/`starburst`/`boomerang`/`zigzag`/`tri`/`scanlines`/`color_band`) are callable alone for a bespoke look. **All 18 registers have a kit**; a name that is not a register RAISES rather than silently giving you a plain page, and painting a surface before `presets.apply()` set the palette says so instead of dying on a blend. `python3 scripts/sigs.py ground card halftone …` resolves these the same way it resolves deckkit's helpers — look them up before hand-rolling a mark. Kits scale to any canvas the format table supports (13.33in, portrait, A0/A1 posters). `codex_delivery_gate.py` NOTES a deck that declared a kitted register and built none of its surface.
2s. 🔴 **Editorial forms are library calls — look them up, do not hand-roll them.** A photo in a
   circle / arch / chamfered / notched card / blob is `picture(..., fit="cover", shape=…, focus=…)`;
   a tilted pinned print is `picture(..., rotation=-4)` held by `ornaments.tape(..., holds=pic)`; one
   word on a highlighter block is `dk.mark(run, color)` inside a `text()` paragraph (never a box
   behind the word — it drifts off when the line wraps); hand-made marks are `ornaments.squiggle` /
   `scribble` / `brush_stroke` / `scallop` (motif-tagged — a number set ON a brush swash or badge is
   declared with `overlap_intent` on the TEXT); a die-cut sticker is `image_fx.sticker_outline` on a
   transparent cut-out; real frosted glass over a photo is `frosted_panel` (it returns the ink to use).
   `python3 scripts/sigs.py --search "mask|tape|glass|highlight|ornament"` finds all of them and
   `--example <name>` hands back a call the smoke suite runs. Both gates measure rotated shapes where
   they paint, so tilted prints and vertical margin labels are checked like any other shape.

2t. 🔴 **An image-led deck runs the SERIES pipeline.** When the picked direction is image-led, record
   `"design": {"imagery": "series", "image_series": "<deck>/series.json"}` in the evidence file, write
   the plan (`references/image-generation.md` → "Image-led decks — the SERIES exception": every slot's
   `meaning`, `referent` and `kind`), then run, in order, the command each step prints:
   `python3 scripts/image_series.py check <deck>/series.json` →
   `python3 scripts/image_series.py prompts <deck>/series.json <deck>/assets/generated` →
   `python3 scripts/generate_images_codex.py <deck>/assets/generated/image_prompt_manifest.json --only <key-id>`
   (LOOK at the key image) → the same command with `--style-ref <the key image>` instead of `--only` →
   `python3 scripts/image_series.py cutout <deck>/series.json --dir <deck>/assets/generated` →
   `python3 scripts/image_series.py qc <deck>/series.json --dir <deck>/assets/generated`. Place every
   slot with `image_series.slot_picture(s, plan, "<id>", x, y, w, h, image_dir=…)` (`plan =
   image_series.load("<deck>/series.json")`; a build script outside `scripts/` first does
   `sys.path.insert(0, "<skill>/scripts")`) — never
   `dk.picture` for a series image: the delivery gate blocks an image-led deck with no slot placed
   through it, a generated picture with no slot, and a generated person beside a name/role/quote with
   no visible 'fictional' label. `python3 scripts/sigs.py --example slot_picture` prints a call the
   smoke suite runs.

2vl. 🔴 **A template (a visual language) is the deck's base, not its layouts: DRAW at least half of the content pages
   yourself.** Every slide between the cover and the closing is a content page; a 7-slide deck has five, so three or more
   are composed, the densest and the one the deck is remembered by first. When the picked direction is a visual
   language (`"vl"` in `directions.json`) — or the USER named one ("make it editorial"): then there was no
   competition to stage, so record `design.direction` as `{"branch": "user-named", "look": "visual language:
   <name>", "user_words": "<their words, verbatim>"}` and `design.direction_gate` as `"n/a - user supplied the
   look"` (no preview directions; the gate checks the two agree and that the look names the recorded
   `visual_language`) — read `references/visual-languages.md`, then in the build
   script: `k = visual_languages.use("<name>", prs)`, each slide inside its own `def slide_NN(prs, k):` (the gate
   maps every `design.slides[].function` to a `def` in the build script and reads the calls inside it, so
   module-level calls read as "function absent"). **A composed page**:
   `k.new_slide()` (`ground="flip"` or `"field"` on two or three pages), `k.frame(s, title=…, headline="hero" | "rail" |
   "none")` for its title and the room `x, y, w, h` it leaves, then YOUR drawing in it with
   `k.blocks()`, `k.text()`, icons, or one `scene.World` that runs across several pages. Run
   `python3 "$SKILL/scripts/sigs.py" --example vl_compose --in <name>` for two whole pages, and read
   `references/visual-languages.md` → "Compose the content pages". The page functions
   `k.cover / section / image_text / points / quote / data / closing(k.new_slide(), …)`, and `k.chart / table / process`,
   are the standard pages for the rest; the lint names a deck built only from them (`STANDARD PAGES`): redraw pages until
   it is gone. `python3 "$SKILL/scripts/sigs.py" k.cover k.points k.frame` prints the kit's own calls (a bare `cover` is deckkit's, a
   different call; `points` takes 2 to 4 items). Record it with the command
   `python3 "$SKILL/scripts/visual_languages.py" --gates <name> --ground <ground> --deck "<deck folder>" --for "<what the deck is for>"`
   prints: six values, that ground's own palette hexes included (Codex evidence: the same six under
   `design`). Build with `use(name, prs, ground="auto")` — it prints the ground it chose (the contrast one
   after a run of cream decks; printed boards stay light) and the `--gates` line as a template with two `<…>`
   blanks to fill; it does not run as printed. The delivery gate blocks a recorded language that
   was not applied, or an unknown ground.
   `python3 "$SKILL/scripts/sigs.py" --example vl_cover vl_drawn rs.ground` prints whole pages the smoke suite runs
   (an image-led cover on a bundled photo, a drawn deck, an ordinary page); `vl_tally`, `vl_broadsheet`,
   `vl_journal`, `vl_chalkboard`, `vl_interface` and `vl_wayfinding` show each language's extras. The full order, canvas to `--gate-check`, with
   every command run end to end: `references/visual-languages.md` → "Build a visual-language deck, in order".

2v. 🔴 **An invented register gets a KIT, not hand-built style code.** `register_surface.register(name, ground=…, card=…, forbids=…)` — then `ground()`/`card()` work for it as for a preset, and `check_register_guard` enforces the prohibitions it declares. `python3 scripts/register_surface.py --new "<name>"` scaffolds one with the contracts wired; `python3 scripts/bespoke_kits.py --sample <out.pptx>` renders the four library registers (`current` · `transit-signage` · `ledger` · `k-space`) to adapt from. `save_register.py` records the kit file at hand-off. 🔴 **Write the kit into the DECK FOLDER** (`--out <deck-dir>/surface_<name>.py`): `check_register_guard` loads `surface_*.py` from beside the deck, which is the only reason a bespoke register's prohibitions are enforceable at gate time — the gate runs in a fresh process and a kit that was never imported there does not exist. The gate also tells you whether an invented register has a kit at all.

2y. 🔴 **`presets.apply()` gives you a PALETTE, not a register.** It sets palette, geometry tokens
   (radius/rule_w) and ground — nothing else. Measured: the same page through all 18 presets came
   out differing only in ground colour, corner radius and rule weight, with none of memphis's
   coloured header bands and none of bauhaus's primitives. Each preset's **`surface`** field is an
   executable spec ("rounded cards with colored header bands"; "one oversized filled PRIMITIVE as
   the hero shape") — read it from the dict `apply()` returns and BUILD it, or you have shipped a
   palette wearing a register's name. `scripts/check_register_guard.py` enforces the machine-
   settleable half of each **`guard`** on both paths (7 of 18 registers declare prohibitions; the
   rest are reported as NOT CHECKED, never as clean).

2b. **The motif is a BUILT thing, not a described one — and both tiers have primitives.** The
   delivery gate requires `design.motif_generates` (background · markers · the one PAGE whose
   GEOMETRY is the motif), and a runbook that stops at "describe it" is how that page gets
   hand-rolled out of raw boxes — the failure `register_mark` was written for, one tier up.
   The QUIET signature is `deckkit.register_mark(slide, kind, corner=…)`; reach past the
   graphic-neutral `arcs`/`rule`/`ticks`/`ordinal`/`grid` for a subject-world kind — `seal` ·
   `stitch` · `trace` · `contour` · `caliper` · `hatch` — or the corner looks like every other
   deck's. The LOUD page is `deckkit.motif_page(slide, kind, legend="<what it MEANS>")`, whose
   kinds name RELATIONS, not looks: `seam` (a crossing) · `conduit` (accumulation along a line) ·
   `strata` (depth) · `radial` (dispersion) · `lattice` (coupling) · `orbit` (a cycle) ·
   `aperture` (focus) · `terrace` (staged advance) — pick the relation your CONTENT has, then swap
   in your subject's own material. `legend=` draws the key that satisfies the STRANGER TEST;
   without one anywhere the lint reports `MOTIF_UNEXPLAINED`, and on a deliberately FIGURATIVE
   device that advisory is the expected result — say so in the plan rather than adding a key you
   do not want.

**The deck's GENRE may declare required content — `check_purpose.py`, on both gate paths.** EIGHTEEN of the nineteen
genres in `design-by-purpose.md` carry sections their audience is asked to judge against, so a deck
missing one is not a lean deck: **grant** (aims · feasibility · risk) · **committee** (progress ·
plan · **ask**) · **journal club** (attribution · critique) · **clinical case** (presentation ·
investigations · management · outcome) · **defense** (contributions · limitations · future work) ·
**conference talk** (contribution · evidence · limitations) · **job talk** (track record · research
plan · fit) · **exec readout** (the ask · the number · the risk) · **research meeting** (lab/group meeting: what
changed · open questions) · **work status** (outcome · the ask · risks) · **product pitch** (positioning ·
benefits · proof · next step) · **teaching** (objectives · worked example · recap · check for understanding) ·
**student presentation** (introduction · conclusion · references) · **client proposal** (their goals · scope ·
timeline · investment) · **investor pitch** (problem · market · business model · team · the ask) · **training**
(objectives · practice · knowledge check · recap) · **all hands** (agenda · updates · recognition · q&a) ·
**celebration** (gala, awards night, wedding, graduation: thanks). Each
genre's playbook — arc, content rules, design conventions, failure modes — prints with
`python3 scripts/purposes.py --brief "<purpose>"`; read it before planning. 🔴 The nineteenth, **webinar**, has no list on
purpose — it is a delivery MODE, not a genre, and `check_purpose` says so and asks you for the
GENRE rather than silently checking nothing. Matching is word-START boundary for Latin (naive
substring made three of these VACUOUS: `ct` inside a-CT-ion, `fit` inside bene-FIT) and plain
substring for CJK. 🔴 **This binds from the RECORD, and the Codex schema has no
`purpose` key** — so it reads `interview.record` (the user's own answers), the `content.
audience_brief` `who` + `decisions`, and any `design.purpose` you add. On a SUPERVISED Codex run
`delegated_picks` records no purpose axis at all, so `interview.record` is frequently the only place
the genre is written down: **put the user's own words there**. A genre outside the registry binds to
nothing and reports NOT CHECKED — never a guessed section list. Extend the (multilingual) terms with
`design.purpose_section_terms`; waive with `{"purpose": {"waived": "<why>"}}`. Each genre also
carries one fidelity rule beyond never-invent, printed every run — and on a clinical case that rule
is DE-IDENTIFICATION, the one irreversible item in this runbook.

**Clinical / evidence-synthesis FORMS exist now — do not hand-roll a scatter.**
`deckkit.consort_flow` (participant flow whose ARITHMETIC IS ENFORCED — the only claim in this skill
no other gate can check, since a wrong number is a well-formed shape) · `designed_charts.forest_plot`
(ratios on a LOG axis) · `designed_charts.km_curve` (a STEP from raw times+events, censoring ticks,
numbers at risk) · `designed_charts.bland_altman` (bias ± 1.96·SD of the DIFFERENCES, never a
correlation) · `designed_charts.roc_curve` (square + chance diagonal + AUC). A confusion matrix is
`heat_matrix` with the axes labelled Predicted/Actual. Full rules and the when-each-is-wrong:
`references/clinical-evidence-figures.md`. 🔴 Only `consort_flow` is in `FORM_GUARANTEE` (it draws on
a slide); the four chart recipes write a PNG, so `component_audit` cannot see them and the ROUTING is
their only backstop — which is why they are named here.

**Standard science figures exist too — compute or construct them, never sketch.** `scripts/sci_figs.py`:
native diagrams `encoder_decoder` (U-Net) · `cnn_pipeline` · `transformer_block` · `unrolled_network` ·
`graph` (layered / force / circular), and PNG figures `kspace_pair` · `undersampling` · `aliasing_1d` ·
`coil_sensitivity` · `pulse_sequence` · `test_statistic` · `ci_coverage` · `bias_variance` ·
`optimizer_paths`. Get the call with `python3 scripts/sigs.py --example <recipe>` and run it as printed;
a figure that cannot be drawn readably RAISES with what to change (more room, fewer levels). CJK labels
on the PNG recipes need `font=deckkit.EAFONT`. Routing: `references/schematic-diagrams.md` §1.

**The user's own files — checked against themselves, and every slide number traced to them.** For a
`provided` deck, before planning run `python3 scripts/source_check.py material <file> …` (the same files
as `content.sources`). Each `M-…` finding — a total that is not the sum of its rows/columns, shares off
100%, the same table in two files disagreeing — is a question for the user (auto mode: decide and say so
in the hand-off), recorded as `content.material_check: [{"id": "M-…", "resolution": "…"}]`. After the
build, `python3 scripts/source_check.py numbers <deck.pptx> --source <file> …` lists every slide number the
files do not state, with the closest file figure; fix the slide, or add a `content.numbers` row
(`source_value` · `derived` · `from_image` · `not_a_claim` — the evidence template shows each);
run it on the deck folder with `--write-rows` and the unambiguous rows (one file figure that rounds to the
slide's, or the same figure in another unit) are written for you, tagged `auto` — read them, decide the rest. The
delivery gate runs both checks on the `provided` sources; a claim-ledger row whose `source` is a URL
traces the numbers it states. Images, scanned PDFs and .doc/.xls are UNREADABLE — ask for an export.

**Brand kit — when the user's answer to the template question is "our brand"** (a company / lab /
product deck, and they hand over a logo, a brand-guide PDF, an old on-brand .pptx/.potx, or just hex
codes and font names). Never guess a brand palette from the company's name: no file and no hex means
ASK. Download nothing with the script — fetch files with your own tools first and pass local paths.
Run these in order; each prints the exact `NEXT:` command, so follow those lines:

```bash
python3 scripts/brand_kit.py list                                   # a saved kit? then: use <name> <deck-dir>
python3 scripts/brand_kit.py extract logo.svg guide.pdf old.pptx --hex "#0B5FFF" --font "heading=Inter" \
        --out <deck-dir>/brand.json                                 # writes a DRAFT
python3 scripts/brand_kit.py review <deck-dir>/brand.json           # paste its table to the user
#   auto mode: review --auto prints an interview.picks row (axis template) — record it verbatim
python3 scripts/brand_kit.py confirm <deck-dir>/brand.json --primary "#0B5FFF" --accent "#FF7A00" \
        --neutral "#0B2545" --neutral "#F2F5F9" [--heading-font … --body-font … --cjk-font … --lang zh-Hans]
python3 scripts/brand_kit.py style <deck-dir>/brand.json            # writes <deck-dir>/brand_style.py
#   build script: import brand_style as bs; B = bs.apply(); draw with bs.INK/bs.ACCENT/…; place B['logo']
python3 scripts/brand_kit.py check <deck>.pptx --brand <deck-dir>/brand.json
python3 scripts/brand_kit.py save <deck-dir>/brand.json --name <name>   # at hand-off, for the next deck ($SLIDE_MAKER_REGISTRY=<dir> saves elsewhere)
```

`confirm` refuses to run without `--primary`, checks every face is installed (an absent one gets a
named installed FALLBACK, marked), checks a CJK face has the deck's glyphs (`--lang`), and records the
text/ground contrast pairs; `style` and `check` refuse a DRAFT or a kit edited after `confirm`. Record
`"brand": {"file": "brand.json"}` at the TOP LEVEL of `.codex-deck-evidence.json` (the `--init`
scaffold shows the key): `codex_delivery_gate.py` then fails on `COLOUR OFF BRAND` · `FONT OFF BRAND` ·
`LOGO MISSING` · `LOGO GROUND` · `NO CJK FACE`, each naming slide and shape. Tints and shades of brand
colours, achromatic greys and pictures pass by construction; a co-branded deck records
`"entity": "multi"` in that object (no logo rule). Waive with `{"brand": {"waived": "<which slides,
whose palette, who approved>", "waived_category": "co-branded | user-approved-deviation |
third-party-material"}}`. No `brand` key means no brand gate.

**Two gates the TEMPLATE branch adds, both shared with `render_deck.py --gate-check`** (they run on
every deck, and they are the two that most often fire on a Codex run because they need no recorded
interview answer at all — each reads the built file itself):

- **`check_template_profile.py`** — a registered template's `profile.md` must be OBEYED. It binds
  by the DECK's own fingerprint (layout names + canvas size), not by a recorded template name, so a
  run that compressed the interview away is still held to the template's accumulated rules:
  `LAYOUT OFF PROFILE` · `FONT OFF PROFILE` · `TITLE COLOUR OFF PROFILE` ·
  `UNCOVERED TEMPLATE FURNITURE`. Deviating is legitimate design; record it as
  `{"template_profile": {"waived": "<why this deck differs>"}}` in the evidence file.
- **What `--deliverables` now writes, and what to say about it at hand-off.** Beside the .pptx it
  parks `<deck>.pdf` **re-exported through LibreOffice's PDF/UA filter** — the plain export
  produced a tagged PDF carrying ZERO `/Alt` values, so every image description the a11y gate
  demanded stopped at the .pptx, in the artifact that actually gets emailed — and
  **`<deck>-notes.pdf`**, the speaker handout: one page per slide, the slide above its own notes.
  A deck with notes on no slide gets no handout and says so; a LibreOffice that rejects either
  filter leaves the plain file in place and says what is missing. Name both in the hand-off note:
  a deliverable the user is not told about is one they do not use. (The accessible copy is a
  SEPARATE export from the render's on purpose — putting the filter on the rasterization path
  changed a pixel check's verdict on a different LibreOffice version.)
- **The COVERAGE tally.** The gate prints `[--] COVERAGE: N check(s) could NOT bind and therefore
  checked nothing`, one row each. Read it before reporting a clean gate: a check that could not
  bind checked nothing, and on this runtime the usual cause is a field the interview did not ask
  for. It is not an error and it is not coverage either.
- **`check_template_profile.py` + `derive_template_contract.py`** — a registered template's look
  must be OBEYED. 🔴 Record the template you used as an `interview.picks` row
  (`{"axis": "template", "source": "stated", "value": "<registered name>"}`; the `--init` scaffold
  shows it): the gate binds by that name FIRST and by the deck's own fingerprint only as a
  fallback, and for a DESIGNED registry template — one that ships a `style.py` and no .pptx — the
  recorded name is the ONLY thing that catches a deck which declared the template and then built
  in stock colours, because such a deck has none of the template's colours and binds to nothing.
  Errors: `LAYOUT OFF PROFILE` · `FONT OFF PROFILE` · `TITLE COLOUR OFF PROFILE` ·
  `PALETTE OFF PROFILE` · `UNCOVERED TEMPLATE FURNITURE`. If you REGISTER a new template, run
  `python3 scripts/derive_template_contract.py <name> --write` so it gains a contract — a template
  without one reports NOT CHECKED forever, which is how 10 of 11 registered templates sat
  unverifiable. Waive with `{"template_profile": {"waived": "<why this deck differs>"}}`.
- **`check_talk_time.py`** — a talk must fit its SLOT. Record the budget as
  `"content": {"talk_minutes": <minutes>}` (the `--init` scaffold shows it); the gate estimates the
  spoken length from the SPEAKER NOTES as a band (130-150 wpm for any word-delimited script ·
  180-220 CJK characters per minute; Thai/Lao/Khmer are NOT CHECKED by name, and a per-slide
  budget such as `10 minutes each` is read as no budget) and errors with `OVER THE SLOT` when the deck is long even at the fast end, naming how
  many slides' worth to cut. `TIGHT` / `UNDER THE SLOT` / `ONE SLIDE EATS THE TALK` are reported,
  not errors. No budget, or notes on fewer than half the slides, is NOT CHECKED — never clean.
  Waive with `{"talk_time": {"waived": "<why the slot is not what it says>"}}`.
- **`check_qa_backup.py`** — the questions you prepared for must be ANSWERABLE from the deck.
  Record them as `"content": {"qa": [{"question": "…", "slide": <n>}]}` (the `--init` scaffold shows
  it); the gate reads the BUILT file's real slide actions and errors on `PREPARED BUT UNREACHABLE`
  (a backup slide nothing links to — during questions it can only be reached by arrowing),
  `NO SLIDE`, `NO QUESTION` and `MALFORMED`. `NO WAY BACK` is reported, not an error. Nothing
  recorded is NOT CHECKED — never clean. Build the links with `dk.link` / `dk.agenda(targets=)` /
  `dk.back_link` (`references/navigation-and-qa.md`); waive with
  `{"qa_backup": {"waived": "<why the answer lives somewhere else>"}}`.
- **`check_citations.py`** — the markers, the reference list and the .bib must agree. Record
  `"content": {"citations": {"bib": "refs.bib", "style": "numeric", "keys": [...]}}` (keys in CITED
  order; the `--init` scaffold shows it) and build the page with `citations.reference_page`, which
  derives every line from the entry rather than from a second retyped copy. Errors:
  `DANGLING MARKER` · `NOT IN THE LIST` · `NO SUCH ENTRY` · `INCOMPLETE ENTRY` (no author/title/year
  — it refuses to print `n.d.`). `UNCITED` is reported, not an error. Nothing recorded is NOT
  CHECKED. Waive with `{"citations": {"waived": "<why a marker resolves elsewhere>"}}`; the craft is
  in `references/citations-and-bibliography.md`.
- **`check_fonts_resolve.py`** — the faces the deck NAMES must resolve on the machine that MEASURED
  it. Not portability (unknowable) but measurement: every wrap/fit guard sits on
  `deckkit._measure_lines`, so a named-but-absent face makes the build and the lint agree with each
  other and both disagree with the render. Record
  `{"fonts": {"waived": "<why a substituted measurement is acceptable here>"}}` only when a
  substituted measurement genuinely is acceptable — the usual fix is
  `deckkit.use_platform_fonts()` or installing the face. 🔴 `use_platform_fonts()` moves only the
  LATIN faces (FONT/MONO); for an East-Asian face it changes nothing, so set `deckkit.EAFONT` to a
  CJK face that resolves on this machine (macOS: Hiragino Sans GB, PingFang SC, Heiti SC, Songti SC;
  Linux: Noto Sans CJK SC; Windows: Microsoft YaHei) and rebuild — the finding names the face and
  how many East-Asian characters it draws. The check reads the face per SCRIPT and follows a
  template's theme, including an Office theme's per-script face picked by the run's `lang`, and
  deckkit resolves a family by its font files' own name tables, so a face listed by the OS but
  missing from matplotlib's index (PingFang, Heiti SC) is measured as itself.


3. **Treat categories as a visual-system decision.** In the per-slide design ledger, mark every slide
   as categorical or not. If the deck names roles, input types, product pillars, tools, or stages,
   choose one icon family and use it where it clarifies those categories. For each categorical slide,
   record the actual icon asset and its hash. A zero-icon result is allowed only when that list is
   empty or every omitted slide has a slide-specific reason; icons do not replace a mechanism diagram
   or evidence. **Do not use `qlmanage`, Quick Look, Preview thumbnails, screenshots, or crop-and-resize
   workarounds to make icon PNGs.** Generate them through `scripts/icons.py` / `icon_png()` from the
   source SVG, preserving transparent alpha; Codex evidence records the rasterizer and the gate rejects
   a recorded icon whose shortest edge is below 256px or whose PNG has no alpha channel. This is a
   Codex-only execution rule: it prevents thumbnail blur without changing the shared icon workflow.
3b2. **The DIRECTION competition is re-scored at delivery — `design.direction_gate` BLOCKS
   without it.** Same shape and same reason as the arc competition: the look was either chosen
   from rendered alternatives or it was not, and both are recordable.

   ```json
   "direction_gate": {"candidates": "directions.json", "picked": "<the one chosen>", "images": "photos"}
   "direction_gate": "n/a - <locked template | mimic | user supplied the look | tiny ask>"
   ```

   `images` (`photos | illustrations | none`) states the KIND of pictures the deck will carry — the user's, or
   ones you generate or fetch — or none. `none` while `image_sources` records `generated`/`sourced` pictures (or
   `imagery` is `series`) is refused as a contradiction. With pictures, at least ONE candidate is a visual language
   (`visual_languages.direction("<name>")`: photos → editorial / soft / collage, illustrations → storybook),
   or the gate holds the deck; the set's named `waived` is the escape.
   **When no ready-made look fits this user**, offer none, with or without pictures: its place goes to one more design made for the topic. Record in the options' `words.json` (the build leaves it with the options, and this gate reads it there; beside `images`, as below, is the same) `"native_fit": {"language": "none", "nearest": "<the closest one>", "why":
   "<what it does not fit>"}` (the three questions: `references/interview-protocol.md` → "Does a ready-made look fit
   THIS user?"). Otherwise, with `images: none`, at least ONE candidate is a native language (`visual_languages.direction("<a native language>")` — <!-- vl:list-drawn -->`ink` · `poster` · `cutpaper` · `drafting` · `starlit` · `broadsheet` · `journal` · `tally` · `chalkboard` · `interface` · `wayfinding` · `herbarium` · `airmail` · `vinyl` · `receipt` · `comic` · `pixel` · `bricks` · `boardgame` · `circuit` · `topo` · `scoreboard` · `periodic` · `recipe` · `stainedglass` · `calendar`<!-- /vl -->) and the record carries `native_fit` BESIDE `images`; `codex_delivery_gate.py`
   holds a set without it:

   ```json
   "direction_gate": {"candidates": "directions.json", "picked": "<the one chosen>", "images": "none",
                      "native_fit": {"language": "ink", "why": "a talk on tea craft: culture and ritual"}}
   ```

   `codex_delivery_gate.py` runs `"$SKILL/scripts/directions_diversity.py"` over the candidates ITSELF, so
   a verdict you type is not evidence the check ran. It scores two things a preset list quietly
   fails: a PAIR that is one idea in two colourways, and a set with no invented register at all.
   Measured on a real build — the author caught the first by eye and never noticed the second: the
   "bespoke" candidate carried a palette, a cover and a skeleton but no `cover_motif`, so the user
   chose from three presets and a colourway. If the set genuinely stands, record
   `"waived": "<why>"` beside it.

   It also reads the `pages` record that `python3 "$SKILL/scripts/option_pages.py" _directions --images …`
   leaves in `directions.json`: the user picks from REAL slides, at least one option made for the topic by you
   (`--new "<Name>"` starts it; `references/examples/option_drawn_example.py` is a finished one). The steps are
   Gate A 1-4 of `references/collaborative-mode.md`, the same for every agent; run the printed `NEXT` line each time.

3c. **Every CONTENT IMAGE is sourced by the REFERENT RULE, and the plan says so in
   `design.image_sources` — the delivery gate BLOCKS without it.** This step exists because the
   gate got the requirement before this runbook did: `codex_delivery_gate.py` refuses a plan whose
   `design.image_sources` is missing, and an adapter that never mentions the field turns a design
   contract into a mystery failure at hand-off. One row per content image, each carrying its
   evidence token (grammar + the REFERENT RULE: `references/image-generation.md`), or the single
   string `"n/a - <why>"` on a deck with no content images.

   Classify the image's DEPICTED SUBJECT, not the slide topic: **real & specific** (a named place,
   a real product, a real person) → a REAL licence-clear photo; **generic-concrete** ("a warehouse")
   → generation is fine; **abstract** → native forms, no photo. A generated image CLAIMING
   photographic reality of a real thing is a fidelity bug, not a style choice.

   ```bash
   python3 scripts/fetch_images.py fetch "<subject>" --out <deck>/assets/sourced --slide N --limit 3
   python3 scripts/image_qc.py <deck>/assets/sourced --at <planned WxH inches> --contact-sheet
   #   ^ OPEN the sheet — reject watermarks, scaffolding, ugly or wrong-subject shots; --fix any
   #     EXIF ROTATION finding (this render loop ignores the flag, measured, so the photo would
   #     land sideways in a box sized for the wrong aspect with every gate green)
   python3 scripts/fetch_images.py adopt <deck>/assets/sourced <chosen file>
   python3 scripts/fetch_images.py ledger <deck>/assets/sourced --tokens    # the plan rows
   python3 scripts/fetch_images.py ledger <deck>/assets/sourced --credits   # the lines to RENDER
   ```

   `fetch_images.py` writes `sources.json`, and `check_image_provenance.py` (which the delivery
   gate calls) holds the plan against it. Two rows that fail there and nowhere else: a
   `searched (Commons, Openverse), none found → generated, flagged illustrative` rung with no
   RECORDED search behind it — and a search recorded as `unreachable`, which is a connectivity
   failure and never evidence that no photo exists — and an attribution-required photo whose credit
   never reaches a SLIDE (`deckkit.source_note` at the plate, or one line on
   `deckkit.sources_page`). The ledger's `--credits` output is that text.

   On the generate-a-template / plated branch, ground the prompt in what the subject actually looks
   like — `image_prompts.py --facts <visual-facts.md>` carries attributes you wrote after LOOKING
   at real reference photos. `generate_images_codex.py --ref-dir` stages those references beside
   the generation and REQUIRES `--ref-intent` (`generic-concrete` · `stylized-illustration` ·
   `fallback-rung`): a reference makes a fake ACCURATE, and a real subject that has a usable photo
   is not on that list — place the photo.

3a. **Write the shared record with `scripts/deck_gates.py`, not by hand.** The Codex path keeps
   its own `.codex-deck-evidence.json`, and the two files are different schemas — but a Codex run
   that also produces `.deck-gates.json` (any build script calling `deckkit.declare_delivery`
   does) gets the same benefit: `deck_gates.py init <deck-dir> --slides N` writes a fully SHAPED
   skeleton, and `deck_gates.py check <deck-dir>` reports EVERY shape problem at once. The
   delivery gates deliberately stop at the first problem in a section (their later checks read
   what the earlier one validated), so on a hand-typed record that costs one round-trip per wrong
   SHAPE — measured at six on one real build. 🔴 It is a shape pre-flight and never the gate: it
   never opens the .pptx.
   **Record the BUILDS choice while you are there** — `deckkit.declare_delivery(OUT, "presented",
   builds="static")` when the user opted out of appear-builds, so `NO BUILDS` stops firing on a
   deck that is static because they chose that, without `--static` being retyped every run.

3b. **Iterate through `deck_cycle.py`, not through hand-run steps — this is where the adapter's
   own worst time sink lives.** `python3 scripts/deck_cycle.py build_<deck>.py [--render]` runs
   build + lint (+ render + render-lint) in ONE call, which matters more on a bridged runtime than
   anywhere else: every step asked for separately is a full round-trip. 🔴 **It also carries the
   LOOP BREAKER, and the breaker is why this step is not optional here.** When the same fault
   (same slide, same lint code) survives 3 consecutive runs it escalates, and the next run is
   REFUSED if the build script changed only in its NUMBERS — an AST fingerprint blind to numeric
   literals decides that, not your intention. Re-derive the slide's layout by measurement
   (`fit_text`, measured ink, a form helper) and it runs; if a constant genuinely is the fix,
   `--nudge-again "<why>"` runs it and records the reason. A runtime that hand-runs
   `python3 build.py` then `lint_deck.py` gets neither the round-trip saving nor the guard, and the
   uncapped nudge loop is the one loop in this pipeline with no other ceiling.
3c. **Versions — the same commands as the shared path.** Every build `deck_cycle.py` completes is
   snapshotted into `<deck-dir>/.versions/vNNN/` (it prints `── versions` and the version name).
   - Before showing the user a version: `python3 "$SKILL/scripts/deck_versions.py" snapshot "<deck folder>" --keep`.
   - After a critic round or a feedback rebuild: `python3 "$SKILL/scripts/deck_versions.py" diff "<deck folder>"`
     (default: the last two; or name `vA vB`). It prints the changed NUMBERS first — re-check each one
     against its source — then every slide (an inserted, removed, moved or retitled slide is one row),
     and writes `versions-diff_vA_vB.html` in the deck folder; give the user that file:// link.
   - Go back: `… restore "<deck folder>" vNNN` (whole deck; the current state is snapshotted first) or
     `… restore "<deck folder>" vNNN --slides 7` (slide numbers as in vNNN; needs one `def slide_NN(prs)`
     per slide, called once from `main()`; it replaces that function in the build script and prints the
     `deck_cycle.py` rebuild line to run next). A refusal names the cause and the alternative.
   - `… list "<deck folder>"` ends with `HAND-OFF LINE: version: …` — paste it into the hand-off note.
   No gate reads versions; nothing blocks without them.
4. **Make component decisions auditable.** Run `component_audit.py --json` after the build. For every
   detected cluster, use one of the audit's suggested components in the mapped slide builder or record
   a waiver with the exact slide, pattern, and bespoke reason. A real component emitter is accepted when
   it is called in that same slide builder and listed in the per-slide ledger; a deck-level
   `suppressed_by` value alone is not a Codex exemption. Do not waive a generic tile row merely because
   it already renders cleanly.
5. **Protect fragile local relationships in a visual contract.** Before the final render, create
   `visual-contract.json` for every manually composed local risk that a broad deck scan can miss:
   a callout next to a title, a component value next to a neighbouring diagram, or an icon whose glyph
   carries a specific meaning. Each zone names its exact text target or geometry, what it must clear,
   and a minimum `0.12in` gap; each semantic icon records the actual `lucide:*` build token and a
   sentence explaining its job. The manifest opens `{"schema": "slide-maker-codex-visual-contract/v1",
   "zones": [...], "icons": [...]}` (empty lists are legal). After render, run `codex_visual_contract.py` to recompute these checks
   against the final PPTX and produce small PNG crops for review. This is intentionally not a generic
   box-overlap lint: it makes the few high-risk relationships explicit without penalising deliberate
   overlays or bespoke composition.
6. **Resolve the palette as a MATRIX before building, and run the mechanical pre-flight before the
   first render.** Two checks that this adapter used to leave entirely to prose, both of which the
   shared path has since mechanised:
   - `python3 scripts/palette_audit.py` — computes every accent x ground pair at once and splits each
     hue into a FILL-only and a TEXT-safe token. The two-token rule was always stated; it is still
     easy to break, because the rule is per-PAIR and a build touches dozens. Record the resolved
     split in the evidence record's design section. 🔴 **The Codex delivery gate does NOT check
     contrast today** — `palette` and `contrast` appear nowhere in `codex_delivery_gate.py`, while
     the shared `.deck-gates.json` requires a `palette` field precisely because one deck shipped four
     separate contrast violations. Until the gate catches up, this step is the only thing standing
     between a Codex deck and that failure, so do not skip it on the grounds that nothing enforces it.
   - `python3 scripts/preflight_check.py <deck>.pptx --build build_<deck>.py` before the first
     whole-deck render, with `--selfread` / `--static` to match the delivery mode. It decides the
     mechanical half of PRE-FLIGHT — speaker-notes coverage, build timing, native charts, the as-of
     date, leaked `<slot>` text, a literal stride constant in a placement loop, a bar of sample
     means — plus four hard FAILs no geometry check can see: mono overflow, a mono face absent from
     the render box, **Latin -> full-width adjacency** (`原生 PPTX 。`, a defect that shipped on 5 of
     12 slides of a real deck and was caught only by a human at 5x zoom), and a non-positive text
     box. Exit 1 means not ready; `NOT CHECKED` + exit 2 means it could not run, which is never the
     same as clean. The five judgment items it prints as still-yours stay yours.
6b. **Read the composition cues before writing the review.** `python3 scripts/composition_cues.py
   <deck-dir>` reports seven measured cues per page and the deck-wide RANGE for each, from renders
   already on disk (~0.6s for 14 pages, no extra render pass). The RANGE is the point: a FLAT range
   is the finding no per-page look can produce — a deliberately dead deck that linted perfectly
   clean reported 6 of 7 cues flat. Cite the number, not the adjective. 🔴 REPORTED, NOT GATED:
   a quiet register and a cluttered mess share a low colorfulness, and this skill protects the
   first, so never turn it into a threshold.

7. **Ask the post-build review question first, then review by lens.** Once the render self-check
   is clean, post the rendered deck (contact sheet + slide PNG paths) and ask the ONE post-build
   question — `fast` (pre-selected default, ~10–20 min) · `standard` (~30–60 min) · `thorough`
   (~1–2 h) · `none` — with cost and what-is-skipped stated in the option text, exactly as
   SKILL.md's post-build review question specifies. In plain Codex chat this is a typed question,
   not a fake form. `none` is only ever the user's own typed answer. Then, at `standard` or `thorough`, dispatch the
   normal two focused critics separately: content/fidelity and design/layout/legibility. Each final
   review is a separate JSON file, has full-deck coverage, declares its lens, consents, and records the
   SHA-256 of the final PPTX it reviewed. The review must also record `reviewer: {origin, identity,
   fresh_context}`. `origin: isolated` or `human` is the normal path, with `fresh_context: true`;
   `self-review` is allowed only with a named `critic-independence` waiver — `waivers[]: {"kind":
   "critic-independence", "lens": "<content|design|general>", "reason": "<12+ characters>"}` — records
   `fresh_context: false` (the builder has the build context; say so), and must be reported as
   self-audit, never as independent consent. The design review's `probes` must include one `hotspot_checks` row for every visual-contract
   zone and one `icon_checks` row for every semantic icon, each with an observed-pixels note. A review
   that lists both lenses is not a substitute for two independent records in this adapter. For a full
   `thorough` panel, also preserve the arbiter's final fix-confirmation JSON; the original skill's
   `thorough light` route remains two focused critics.

   🔴 **Write the effort tier into the evidence record, and its tier-specific companion field —
   the gate reads them and no other file names them.** `review_effort` must be `fast` |
   `standard` | `thorough` | `none`; `standard` needs nothing extra. The other tiers each
   require one more key, and the gate rejects a companion still holding its `<placeholder>`:
   - `fast` → **`fast_basis`**: a >=12-character record of HOW the tier was reached — the user's
     post-build answer, or `post-build default — auto/not asked` on a non-interactive run.
     `fast` is the post-build DEFAULT, so the basis is not an opt-in proof but an honesty
     record: chosen-with-the-deck-visible and defaulted-because-nobody-was-there are different
     facts and the hand-off `review:` line must tell them apart. At `fast` the single
     `general`-lens review carries BOTH lenses' probe rows — including the visual-contract
     `hotspot_checks`/`icon_checks` the gate cross-examines.
   - `none` → **`none_opt_in`**: a >=12-character record quoting the user declining review AT the
     post-build question, with the rendered deck visible. 🔴 `none` is never a default, never
     derived, never an auto pick — the gate refuses the tier without the quoted decline, and
     refuses it again if any critic review is attached (record the tier that actually ran). The
     deterministic visual-contract recompute still runs at `none`; only the critic attestation
     is waived with the loop.
   - `thorough` → **`thorough_panel`**: `{scope: "light"|"full", record: "<>=12 chars>"}`.
     `scope: "full"` additionally requires the **`arbiters`** entries the gate cross-checks.

   Run `python3 scripts/codex_delivery_gate.py --init <path>` to get the rest of the skeleton
   (`interview`, `arbiters`, `waivers`, …); it is the authoritative shape of the record.

## Evidence record and gate

Create the hidden record beside the deck once the design direction is known:

```bash
python3 scripts/codex_delivery_gate.py --init .codex-deck-evidence.json
```

Fill it from actual artifacts, not memory. The v2 record binds the final PPTX and build script to their
SHA-256 hashes; stores the source/claim ledger, content and design checkpoint records, **both
competitions — the CONTENT arc (`content.arc`: the arc that won, the ones it beat with the clause that
lost each, and `arc_divergence.py`'s verdict; `python3 scripts/arc_divergence.py --template` prints a skeleton and
the CLOSED list of `shape` values the gate accepts) and the DESIGN direction** (`design.direction`), **the
governing picture** (`design.concept`: chosen + the two it beat), per-slide form
ledger, four clean-branch direction tokens and preview, final rendered signature proof, categorical
icon assets, visual-contract manifest/result, and two separate critic JSON files.
🔴 **`design.material_probe` is required here too, as of this change.** Step 2 opens by BUILDING one
real page — the slide the signature move lands on, in the register you invented — rendering it, and
LOOKING at it, before the plan's twenty declarations are written; the record is that PNG (bound to a
SHA-256 and to the final PPTX, as every proof here is) plus the one sentence that is the whole test:
*what would the SAFE version of this page have been?* If the honest answer is "about the same thing",
the register is a look rather than a move. It was enforced by `render_deck.py --gate-check` and
**absent from this gate entirely**, so a Codex-verified deck skipped a Step-2 floor — the runtime
asymmetry this file exists to close. Claim the carve instead when the look is not yours to invent:
`{"waived": "<which template / mimic / how many slides>", "waived_category":
"registered-template | provided-template | mode-a-mimic | tiny-ask"}`. 🔴 `conservative` is NOT a
carve here, unlike `signature_proof` — that one proves a RISK survived the build and a deck that took
none has nothing to prove; this one asks what the device is MADE of, and restraint is a material
decision too. The carve list and the waiver rules live in `scripts/material_probe.py`, imported by
every gate path, because a per-gate copy is exactly the drift `anchor_proof.py` was created to stop.
🔴 **EVERY deck carries `content.audience_brief`** — `who` plus >=3 `{decision, needs}` rows:
what the room has to DECIDE, in the order they will face it, written BEFORE the research so the
frame aims the gathering. The evidence skeleton shows the shape; `scripts/audience_brief.py` is the
contract this gate enforces (a brief whose rows are "understand X" comprehension goals is rejected
— that is the subject brief in disguise, and the measured failure it exists for is a traveller
deck that verified survey-chain lengths and never asked what a day costs). Each `content.arc`
candidate must carry `serves_goal` — scored on the recorded goal before elegance.
🔴 **EVERY deck carries `blind_read`** — the check that reads the PICTURE rather than the file, and
the one gate here that needs an actor outside the author. `scripts/blind_read.py packet <deck>`
emits PNG paths plus a fixed question list and **nothing else**; an independent reader answers it
without seeing this evidence file (`agents/blind-reader.md`), and `blind_read.py compare … --write`
records the answers together with the disagreements it COMPUTED. There is no verdict field to write
`ok` into — that is the whole difference from `render_selfcheck`, whose limit is that a lazy `ok`
passes. Findings triage to **hard** (clipped/overlapping text, an on-screen contradiction, a
placeholder, an empty page, planned icons the reader cannot see → `fixed`), **ask** (a written
`resolution`), and **note** (judgement, for the critic, no answer owed). The reader can be wrong:
`refuted` is a legal exit and a fake fix is not. Measured on a shipped 15-page deck: ten hard
findings, one of them a body-vs-source-line number contradiction that had already cleared the
provenance gate, the critic, and fifteen `ok` self-check verdicts. No independent reader in this
runtime? REPLACE `answers` and `findings` with `{"waived": "<why no independent reader read this deck>",
"waived_category": "no-reader"}` (both keys; a category beside unanswered `answers` is not a waiver) — it
records that the deck shipped **unread**, which is a different statement from claiming it was read.
🔴 **Memory on any runtime: `scripts/memory.py recall --step <step>`** is the one entry point — profile,
dials, no-gos, taught rules and cached brand/venue facts for that step, ending in its `NEXT:` commands
(`references/user-taste.md` → Memory). 🔴 **The taste ledger is consulted at design time** — `scripts/taste_ledger.py list --binds-at
design --format prompt` prints what THIS user has already corrected by hand on earlier decks, and
`design_plan.taste_applied` records one row per active entry (`applied: true`, or `applied: false`
with `why_not`). An empty ledger asks nothing, which is the normal fresh-install case. The gate
checks that each rule was CONSIDERED, never that it was obeyed — a taught rule can be right to
break, and a written deviation is design. Entries leave the ledger by being **promoted** to a
deterministic gate (`retire <id> --gate <CODE>`), never by being forgotten.
An argument deck with evidence also records `content.counter_evidence` — the results that WEAKEN its
claims, each `shown on slide N` or `omitted — why`; advisory, printed by the gate, never an error
(`scripts/counter_evidence.py`).
🔴 **EVERY deck carries `content.open_ledger`** — one row per claim the SOURCE ITSELF marks as not
yet established (future work · an open gate · "cannot establish" · a roadmap item · a TODO), each with
the locator that says so, and none of them may appear on a slide in the ESTABLISHED voice. This is a
different failure from inventing and the claim ledger cannot see it: the claim really is in the source,
promoted from hypothesis to result, so it verifies clean. `[]` is legitimate and records that the sweep
happened — the gate blocks the missing KEY, never the count, and mirrors `render_deck.py --gate-check`
exactly, because a floor kept in one runtime only is how the other quietly stops enforcing it.
🔴 **A WEB-RESEARCHED deck (`source_mode: "web"`) additionally carries the three research floors from
`content-planner.md` §2(e):** `content.coverage` (the domain enumerated + swept), `content.lifecycle`
(every featured product/version/entity checked live-vs-discontinued as of today — a headlined
dead/renamed thing is a defect, not a warning), a `content.provenance` digest (`checked/confirmed/fixed/cut`,
each fact corroborated ≥2 *independent* credible sources; MED facts labelled "per public reporting"), and a
`confidence` tier on every `claim_ledger` row. `codex_delivery_gate.py` now requires all four for a web deck,
so the Codex path and the shared content checkpoint enforce the same floors — closing the gap where a
no-source deck shipped thin and headlined two discontinued products.
*(All three were missing. This record bound the design competition to a hashed `directions.html` while
recording nothing about the arc — backwards by the skill's own reckoning, since a wrong form costs one
slide and a wrong arc costs the design plan and the build under it. `design.concept` had simply never
been added after `render_deck.py --gate-check` began requiring it, so a bridged run could satisfy this
gate with a design nobody had chosen a concept for and then fail the shared one.)* Every proof is
re-read and the critic/signature/visual-contract proofs must name the final deck hash. Keep the record
with `.deck-gates.json`; it is a workflow artifact, not a user-facing deck document.

After the final render and lint, produce the component JSON and run the gate:

```bash
# `--json` takes a PATH (it does not print to stdout — redirecting it writes the human report
# instead, and the gate then refuses the file with "cannot read gate input").
python3 scripts/lint_deck.py <deck>.pptx --renders render --json lint-final.json
python3 scripts/component_audit.py build_<deck>.py <deck>.pptx --json > components-final.json
python3 scripts/codex_visual_contract.py <deck>.pptx \
  --manifest visual-contract.json \
  --build-script build_<deck>.py \
  --renders render \
  --crops visual-crops \
  --out visual-contract-final.json
python3 scripts/codex_delivery_gate.py \
  --lint lint-final.json \
  --components components-final.json \
  --build-script build_<deck>.py \
  --evidence .codex-deck-evidence.json \
  --receipt .codex-delivery-receipt.json

python3 scripts/codex_handoff_guard.py \
  --receipt .codex-delivery-receipt.json \
  --deck <deck>.pptx
```

The gate blocks a Codex hand-off on remaining hard lint, missing pixel checks, undersized body text,
unresolved card/type/leading warnings, **four or more distinct deck-level monotony signals with at
least one structural among them** (the same composite `lint_deck.SAMENESS_CODES` drives on the shared
path — imported, never copied, and deliberately a COMPOSITE rather than seven more per-warning rows,
because any single monotony signal is legitimate on its own and a per-warning bar would refuse decks
the shared gate correctly ships), an untraced content plan, missing checkpoint evidence, a stale
signature image, unexplained component clusters, missing required icons, a failed visual-contract zone,
icon-semantic drift, absent design proof, **an unrecorded palette split** (`design.palette` — the
resolved FILL-only vs TEXT-safe pair per `palette_audit.py`; a hue that reads fine as a fill can
measure 2–4:1 as small text on the same tint), or a focused critic record that fails the normal JSON schema,
skim checks, reviewer-provenance requirement, or visual-probe coverage. Fix the deck first. A waiver is
valid only when it names the exact issue and a meaningful reason; it is a design decision, not a generic
`accepted` flag. It cannot waive source traceability, final-render binding, visual-contract recomputation,
or critic schema validity.
The gate also re-runs `component_audit.py` against the recorded final PPTX and build script, so a stale
or hand-authored component JSON cannot certify the deck.

It also runs `canon_probe.py` on the recorded PPTX — three rules from the presentation canon that a
built file can DECIDE, each calibrated on 29 delivered decks / 349 slides with 0 measured false
positives there, and each reported as a numbered `canon:` error:

- **`NOTES ECHO SLIDE`** — Mayer's redundancy principle. Speaker notes that repeat the slide split
  the audience's attention. Fires when the notes are ≥75% the same text as the slide, OR when ≥85%
  of the NOTES is verbatim slide text — the second half matters because the real failure lifts one
  or two lines rather than the whole page, and the symmetric measure scores that only ~0.6. Write
  the notes as the next layer: the why, the caveat, the example, the answer the page invites.
- **`CATEGORY TITLE`** — a bare enumerated label (`Overview` / `Background` / `Agenda`). Cover, divider,
  section and closing roles are exempt, and `Timeline` / `Roadmap` are carved out because they name
  the artifact ON the page, not the kind of page. The judgement half — whether a title that IS a
  sentence actually asserts this page's point — stays with the critic, measured to resist
  automation: overlap with the planned takeaway scores the SHARPEST titles lowest.
- **`CHART SAYS IT TWICE`** — Tufte. Data labels on every point AND a value axis/gridlines print the
  same number twice. `native_chart` cannot produce the combination, so this bites on hand-edited
  charts and on decks that arrived from elsewhere.

None of these is waivable by a generic `accepted` flag: each names one page and one fix.

The receipt is written only after `CODEX DELIVERY GATE: PASS`; the final hand-off guard hashes the
actual PPTX again. **Do not hand off a Codex-verified deck, expose its file link, or use an output
citation unless `CODEX HANDOFF GUARD: PASS` is in the current run log.** If a different backend is
required, disclose it as an **unverified draft — Codex gate not applicable**, rather than treating a
clean render or generic PPTX inspection as equivalent proof.

This command is **not** part of Claude Code's hand-off and must not be added to its default pipeline.


## Codex PPTX routing — HARD RULE

**Codex PPTX routing — HARD RULE.** In the `codex` profile, a deck that is presented as a
Codex-verified delivery **MUST** use this skill's DeckKit build path and its corresponding render,
lint, component-audit, visual-contract, critic, and delivery-gate artifacts. A generic PPTX helper
or another presentation skill may inspect or convert the resulting file, but **MUST NOT replace the
DeckKit build path**. If the user or host requires a different build backend, label the result
**unverified draft — Codex gate not applicable** and do not claim a Codex-verified hand-off. This
rule resolves any conflicting generic presentation instruction in favour of the active
`slide-maker` skill.
