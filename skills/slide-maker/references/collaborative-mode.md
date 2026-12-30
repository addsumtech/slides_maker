# Collaborative mode — opt-in, checkpoint-gated building

**Default is the standard checkpoint flow** (interview → 🔴 checkpoints → build → critic loop →
show). Collaborative mode is
**opt-in**: run it when the user asks to "see options/directions first", "let me check
before you build it all", wants to be involved, or for a brand-defining deck where the
*direction* is theirs to choose. Standard mode may **offer** it in one line
("want me to show you three directions first?") — but don't force it.

Why it's worth having: the critic loop optimizes toward *objectively good*, but it
can't read **preference**. Fixing direction at a cheap gate costs ~100× less than
after a finished deck. So collaborative mode front-loads the *subjective* calls behind
cheap approvals, then hands the bulk to the same engine as standard mode.

Direction previews are **real slides on one HTML comparison page**: `scripts/option_pages.py` builds every
option as a .pptx in the user's own words, renders it, and puts the pages side by side behind *one link* the
user opens in a browser to pick from. What they approve is what the deck's own code drew. Only when a pick has to be
rebuilt from its tokens (a quiet preset, an own description, HTML sketches on a machine without LibreOffice)
render **one real slide in the chosen style** and confirm it before the full build.

## Table of contents
- The four gates (each cheap to change; expensive work deferred)
  - Gate A — Direction + archetypes
  - Gate B — Content plan (the Step 1 CONTENT checkpoint)
  - Gate C — Design plan (the Step 2 DESIGN checkpoint)
  - Gate D — Draft (the build + critic loop, Steps 4–5)
- Principles that keep it cheap and robust

## The four gates (each cheap to change; expensive work deferred)

### Gate A — Direction + archetypes
> **Note:** Gate A is not collaborative-mode-only — on the Q1(c) *design-a-clean-one*
> branch it runs BY DEFAULT (SKILL.md Q1(c); named carves there), because that is the one
> branch where the look is invented from nothing and the user has seen no options.
1. **Run `python3 scripts/option_pages.py --brief "<what the user asked for, and their answers>"` and work from what it
   prints.** One screen holds the method, the same for every agent: the occasion, the words, how the set is chosen, what can
   carry an option, what makes one look finished, the loop. The user picks from REAL SLIDES: every option is built as a .pptx
   in the user's own words and rendered. Three options (one is enough only when the user has already NAMED the look; the design
   plan then records `direction_gate`: `"n/a - user supplied the look"`). **Which three is settled by two questions**
   (section 2 of the screen; `words.json` records the first as `use`, and the build refuses another mix):

   | the deck is … | a ready-made look fits | none fits |
   |---|---|---|
   | **watched** (a gala, a launch on a stage, a story, small children) | 1 ready-made + 2 new | 3 new |
   | **read** (compared, decided on, learned from) | 1 ready-made + 1 new + 1 structured | 2 new + 1 structured |

   The user's own wish goes before the table (`"use": "asked: <their words>"`). What each kind asks beyond that screen:
   - **the new designs, made for this topic** (`"draw"`), at the level of the ready-made templates; give them the work. Each
     is carried by something else: a drawn thing, a picture made for it, very large type, light or pattern over the whole
     page; and no two share their colours or their composition (six ideas of one line each come first, the build compares the pages). When neither the topic nor the trade it is about has an object of its own (a policy, a budget; a
     quarterly review of repair shops has the bicycle on the stand), take a visual language that fits, another one than the set already offers, and draw one or two of its pages, the steps first
     (`--new "<Name>" --on <look>`). The template carries the rest, so this is also the safer one;
   - **a ready-made visual language** (`"vl"`), where one was made for this kind of occasion. Judge it by the user, not the
     title, with `--looks` and `--try` (`references/interview-protocol.md` → "Does a ready-made look fit THIS user?").
     Where none was, leave it out; `native_fit` in `words.json` records the nearest one and why it does not fit;
   - **a STRUCTURED deck** (`{"name": …, "form": …, "rationale": …, "accent": "#…", "bg": "#…"}`; a form you wrote adds
     `cover` and `skeleton`), the deck most people expect of a report, a review, a bid, a class with much to explain: soft
     blocks, one icon family, numbered steps, the chart with its message beside it. One stands in a set for a deck that is read, none
     where it is watched. **It has thirteen forms, and you choose one**: `python3 scripts/option_pages.py --forms` lists each with the
     deck it is for and, under them, the order to choose in; `cards` is for when nothing more particular is
     true. **The thirteen are a start, not the limit.** Say in one sentence how the parts of this deck relate: when no form says
     that (they come round again, narrow down, face each other, work at the same time and hand over, follow a road …), or the user
     described how their pages are built, **you write the form**: `option_pages.py _directions --new "<Name>" --like <the nearest>`
     starts it, with the method and the kit at its top. It keeps the colours, icons and sizing of the others, and the
     command below tries it with other counts and longer words. `rationale` holds that one sentence.
     **`bg`, the page itself, is chosen too: white is one common answer, not the only one.** First what the user said or
     brought (a colour, "dark", "warm", their other decks). Else where the deck is seen: white for print and dense tables; white
     or a barely cool grey for a lit meeting room; a soft off-white for long reading, teaching, culture, care, food; a deep tone
     (navy, forest, plum, charcoal: the one the topic suggests) for a stage, a launch, an evening, a screen in a dim room.
     Keep a structured page very pale or deep, and the hues in the blocks (the form `statement` and a page of one
     sentence stand on a full colour by design). Set
     `bg` alone: words, quiet fields and charts follow. `rationale` says why this page colour;
   - *only on request, as a fourth:* **a quiet preset** (`"dna"`, read each `when` in `scripts/presets.py`), when the
     user asks for that register (minimal, dark business, terminal, …) or for more to choose from.
   - **Presets are the FLOOR you beat, not the menu you satisfy.** The library exists so a rushed deck
     never looks defaulted — but whenever this content has a register the library doesn't quite reach
     (a subject with its own visual world — deep-sea sonar, a manuscript archive, a specific brand
     universe), **synthesising a bespoke direction is a first-class peer of preset-selection, weighed on
     every deck — not a fallback only for "a topic no preset fits".** A bespoke register that carries a
     named motif + palette + type + its own **guard** (register floor) + runs through all pages (item
     (q)) is as legitimate as any preset, and is often the stronger, more daring answer. The "describe
     your own" slot is the *user*-initiated path; this is the *agent*-initiated one — reach for it when
     the content earns it.
   - **The look runs through EVERY page, not just the cover** — a user reported a style that lived only
     on the first and last page. That is why an option is three to five pages, and why the built `style.py` must
     do the same (step 7 and `agents/slide-design.md`, register-signature self-verify).
   🔴 **The rule is PAIRWISE and checkable: any two directions must differ on ≥2 of
   {palette mood · type attitude · density/scale · COMPOSITION ENVELOPE}.** Light-vs-dark and
   warm-vs-cool are *knobs on one design*; the composition envelope — WHERE the ink sits — is the
   axis that makes two previews read as different decks before a word is read. When an axis is
   LOCKED (a brand accent, a mimic target), it leaves the divergence set and the ≥2 rule applies to
   what remains — a constraint relocates variance, it never licenses convergence. Each is
   grounded in `design-by-purpose.md` and named with a one-line rationale (e.g.
   *Editorial* — serif, airy, gravitas; *Keynote* — dark, high-contrast, energetic;
   *Corporate* — light, crisp, institutional). Each direction is a **style module** with
   the standard interface (see `references/examples/style_example.py`).
   - **How many — the count rule is set by whether an image tool is in play:**
     - *"design a clean one" / no image tool* (this gate's recommended-default home) → **3** options, as
       above, shown as A/B/C; **describe-your-own is the next slot (D)** — the own-letter is dynamic,
       so a 4th option added on request never collides with it.
     - *"generate a template with an image tool"* → the look runs through Q1(d)'s **style gate**
       (generated-template.md), which shows **3** best-fit image-backed styles, not this HTML gate.
     - The lighter "unsure / brand-defining" opt-in offer → **2–3** is fine.
     Present the pick through the host's natural UI: structured choices when available, or a short
     direct question in plain chat.
2. Capture each direction as a small **design-token object** (`name`, `rationale`, the
   palette hexes `bg/ink/grey/mute/line/light/accent` + an `accents` list, `font_display`,
   `font_body`, `density`, **`cover`** (`centred | low-left | split-vertical | full-bleed-type`)
   and **`skeleton`** (the 8 canonical `statement | split | island | band | rail | dashboard |
   full-bleed | gallery` — five render faithfully, the other three map to a nearest representative
   FOR THE PREVIEW while the real token passes through unchanged) — the last two are the composition
   axis, and an unknown value is a hard error rather than a silent fallback. A ready-made option needs
   only its name: `{"vl": "broadsheet"}` or `{"dna": "swiss"}`, and option_pages.py fills in the rest.
   The option drawn for the topic adds `"draw": "<module>.py"` (step 3); the structured one has none of the three, only its `form`
   (a ready one by name, or `"<module>.py"`, the one you wrote).
   (`cover_motif` / `ambient_motif`, raw HTML motifs, still mark a direction as invented where no real
   page can be rendered.) Keep the **fonts portable** (Georgia, Arial/Helvetica, 'Times New Roman',
   Consolas, Verdana — present on macOS+Windows; Chinese, Japanese and Korean have no such face, so take one this
   machine has from `references/multilingual.md` → "Font choices" and ask which system the deck is shown on) so the
   preview and the eventual pptx agree. This same token set seeds the chosen
   direction's `style.py` later, so there's **one source of truth** and no HTML→pptx drift. Write the
   directions to a `directions.json` in a disposable `_directions/` subfolder of the deck folder.
3. 🔴 **Build the options as real pages, in the deck's `_directions/` folder:**
   - **`words.json`**: the words every option shares, taken from the user's request and material — a
     title and subtitle, 2-4 points (with an icon each for a structured option), 3-5 steps; a `moment` for a deck that lives on one thing
     said large (an award, a draw, a reveal), a small chart only for a deck with figures (`option_pages.py --help`
     prints the shape, and what to do while the figures are still to come; the forms `sidebar` and `tabs` also want a `nav`, the section each page belongs to). They are a draft to choose a look by, not the content plan. **Never invent a figure**: with
     no real numbers yet leave `chart` out, or set `"sample": true` and the page says so itself.
   - **`python3 scripts/option_pages.py _directions --new "<Name>"`** writes the start of an option of your own, with the
     routes, the standard and the drawing kit at its top.
     Read `references/examples/option_drawn_example.py` first (one finished, for another
     topic; take the method, not the look). `--on <look>` starts pages on a ready-made look instead, with the
     steps page already composed round a `thing()` you draw. For a drawn thing: find the ONE thing a stranger would recognise this
     topic by, look up its real shape and proportions, draw it once as a `scene.World` that takes a
     state, then let it do each page's work — the cover shows it at its most striking, each point sits on
     the part it is about, each step is the thing a little further on, the numbers take its material.
     Boxes, straight lines and dots are not a drawing, however they are made, and neither is one picture
     repeated beside every item; shapes in one flat colour read as clip art, so the main ones carry light.
   - **`python3 scripts/option_pages.py _directions --images photos|illustrations|none`** builds and
     renders all of them, a few seconds a page (a deck that is not 16:9 adds `--size WxH` in inches, such as
     `--size 7.5x13.333`), and prints every fault with a ✗: an option that did not build, a page of your own
     that nothing carries, a small drawing (under a fifth of the page) or the same one for every item, an
     option laid out like the plain one or like another of your own, words missing from a page, a layout fault, and everything `directions_diversity.py` checks — a pair matching on ≥3 of the four
     axes, no option invented for the topic, and the picture rules. **`--images` is what
     `direction_gate.images` will record:** a deck WITH pictures (the user's, generated or fetched)
     offers a visual language that fits, and a deck with **NO pictures (`none`) a NATIVE** one that fits (the list
     and per-topic fit: `references/interview-protocol.md` → "A native visual language when the deck has no
     pictures"), the reason recorded as `native_fit` in `words.json`; where none fits, every option is made for
     the topic and the record says why.
     Fix each ✗ and run it again. Both hand-off gates read the `pages` record it leaves in
     `directions.json`. This is not distrust of the pick; it is that the agent writing the directions and
     the agent judging their difference are the same mind, and that mind's failure mode is confident,
     well-argued sameness.
4. **Look at the pages yourself** (`_directions/pages/all.jpg`, then `A-1.jpg` … at full size) before the user does:
   words crossing a line of the drawing, a thing cut at an edge, an empty half, a drawing nobody would
   recognise. Name the three weakest points of each of your own options and mend them. **Then one fresh reader, once**: the
   command prints the short text to give them with `all.jpg`; mend or replace what they find weakest or made for another
   occasion. Then the page is ready: `_directions/directions.html` shows the pages of each option
   side by side in the same words, so only the design differs. *(No LibreOffice on this machine:
   `python3 scripts/archetypes_html.py directions.json _directions/directions.html "Deck Title"` still
   draws HTML sketches; record why in `direction_gate.waived`.)*
5. **Give the user the link** — the `file://…/directions.html` path to copy into a browser.
   Each direction has a **"Pick this one"** button (and a describe-your-own textarea); the
   page copies a short **paste-back line** to the clipboard — `I pick direction B — Keynote`, or
   `I pick <own-letter> (my own): <text>` — which the user pastes back into chat (the page can't
   message the session). Parse that line for the choice. Also collect **knobs** — density
   (minimal/moderate/dense), accent colour, font pairing, light/dark.
   - **Always include a final "describe your own" option** (the last, auto-lettered slot). The shown
     directions are only your *opening proposals*; the author may have a look in their head you
     didn't guess. If they pick it, they **type their intention** — a reference deck/site, a brand, a
     mood, a colour, a constraint ("like our website", "warmer", "a serif on dark") — and you
     **synthesize a new direction token-set from that description**, regenerate the HTML link, and
     bring it back (step 5 loop). A blend ("B's palette with A's serif") is a valid describe-your-own
     too.
     Never force one of your rendered directions.
   - *(Optional, when a host browser tool or headless Chrome is available, you may screenshot
     the page to show inline too — but the link is the deliverable the user reviews.)*
6. Apply knobs — or a describe-your-own free-text intention (the own-letter slot: **D** on the usual
   three, E when a fourth was added) — by editing the **token-set** and re-running
   `option_pages.py` (seconds) until the user consents.
7. On consent: **the pick fixes the REGISTER (palette · type · composition · the interior register
   signature), not the DARING — it is a launchpad, not a finished design.** The gate chose a
   *language*; the deck still has to say something in it. So the slide-design boldness/signature-move
   gate runs in full on the picked direction (`agents/slide-design.md` §1 + self-verify (h)/(k)): the
   deck still owes a `boldness` dial and one **`signature move` this preset would not have made** — a
   choice no template (or preset) would have. "Picked a preset → rendered the preset" does **not**
   discharge the design step; a deck that is a faithful preset with no bespoke move is a
   template-with-extra-steps and the critic's distinctiveness axis treats it as a finding. Then:
   **(a)** turn the chosen token-set into the deck's `style.py` (the standard
   style-module interface) — **including its COMPOSITION: the `cover` token is implemented as the
   style's cover composition** (the deck has ONE cover and the user chose its shape; a style.py
   that carries the palette but builds a default-centred cover has quietly discarded half the
   pick), **and the `skeleton` token is recorded at the top of `style.py` as
   `# composition: skeleton=<value> (rhythm-map plurality)` for the slide-design agent** — it
   becomes the rhythm map's PLURALITY skeleton (the most-used home base; the ≥4-distinct-skeletons
   rotation still holds — a direction's skeleton is its default, never a uniform). Then **render
   ONE real slide in it** (deckkit + `render_deck`) and
   confirm it matches what they picked — this closes the gap between the tokens and the pptx before the
   costly build; **(b)** optionally persist it to the active template registry (profile.md +
   the style module) so it's a reusable registered template next time — collaborative mode
   *grows the registry* — **best done at hand-off (Step 6), after the critic loop, so the
   profile's Notes can carry what the vetted deck proved** (the Step-6 "save this look?"
   offer IS this persist — one save, one owner, on an explicit yes; the chosen `style.py`
   survives the (c) cleanup, so nothing is lost by deferring; `references/user-taste.md`
   §"Consented-look mining"); then **(c) clear up**: a DRAWN pick is the start of the deck, not a
   sample — move its module next to `style.py`, keep its object as the deck's own world and redraw its
   pages with the approved content. A STRUCTURED pick keeps its form on every page:
   `k = structured_pages.use(direction, prs, words)`, then one call per slide: `k.cover`, `k.points` (2-4 things side by side),
   `k.steps` (3-5 in order), `k.chart`, `k.compare` (options against the same criteria), `k.relation` (items on a ring, a funnel, layers, a road,
   lanes, two sides), as often as the content asks, and
   `k.page(title)` for anything else (the frame drawn, the room left returned; `k.fitted` sizes such a page like the others). Read the top of `scripts/structured_pages.py` first: it
   is the whole recipe; a page it prints as too full needs fewer words or a second page. Its options page was drawn by this same code, so (a)'s `style.py` and test render are not needed. The soft blocks keep its
   hues, one per kind of thing; its icon family marks the categories; the layouts inside the frame change with the content; pictures
   and one page in full colour come where the content earns them. The user likes the kind but not the form: name another `form` and build again. Move `directions.json`, `words.json` and a form you wrote to the deck's folder (the hand-off gate and the build read them there) and delete the
   rest of `_directions/` (the page, `pages/`, the rejected modules): don't leave demo files littering
   the user's Downloads. Then continue to Gates B–D and build the **full** deck in the chosen style.

### Gate B — Content plan (the Step 1 CONTENT checkpoint)
This gate **is the content checkpoint surfaced as a gate** — present the **content-planner's**
work only: the deck's **arc** and the **per-slide takeaways** (the story, not the styling — no
thinner "outline"). Approve before any design or build work — this catches structural /
content-direction errors while they are cheapest to fix. Confirm scope here too ("9 slides —
this arc, proceed?").

### Gate C — Design plan (the Step 2 DESIGN checkpoint)
This gate **is the design checkpoint surfaced as a gate** — present the **slide-design** agent's
work: the **Design language** (the direction fixed at Gate A, now expanded into a full spec), the
**form ledger** + **rhythm**, the **per-slide design**, and the **image opt-in list** (each row
carrying its source token per the REFERENT RULE, `references/image-generation.md`), plus the
**motif line** (device + meaning + how a stranger reads it), the **`boldness:` +
`signature move:` lines with the `carried_by:` slides** (the declared risk and where it does
structural work — the fields the critic's distinctiveness axis will later hold the deck to), the
branch's **gate line** (`direction gate:` with its `diversity:` verdict / `style gate:`) and — on any deck
that names a real entity, including a roster slide — the
**`logo plan:` line WITH its evidence token** (plus a roster slide's **`entity marks:`** line); Gate C shows the same fields as SKILL.md's
🔴 CHECKPOINT — DESIGN spec. Approve
before building all slides — this catches form / layout / motion direction errors before the
costly build. Confirm any scope shift here too ("9 slides in *Editorial* — proceed?").

### Gate D — Draft (the build + critic loop, Steps 4–5)
Build the **full** deck in the approved content + design plan — single-author by default, or
**section fan-out** for large decks (`large-deck-orchestration.md`) — then run the
**critic panel** and show the user. Iterate on their feedback as normal.

## Principles that keep it cheap and robust
- **Truthful previews via one source of truth:** the HTML link and the chosen `style.py`
  are driven by the **same design tokens** (palette/fonts/motif), and the chosen direction is
  **confirmed with one real pptx render** before the full build — so approve ≈ ship with the
  fidelity gap closed, not hand-waved.
- **Previews are disposable:** once the user picks, delete `directions.html` and the rejected
  token-sets — but MOVE `directions.json` to the deck root and keep it: the hand-off gate re-scores
  the direction set from it (deleting it failed a test build's gate, 2026-11-27). Only the chosen
  `style.py`, `directions.json` and the real deck survive. Clean up after the choice; never hand back a folder
  full of demo files alongside the deliverable.
- **Diff-based iteration:** freeze what the user approved; change only what they
  flagged; show before/after. Don't re-litigate settled gates.
- **Knobs over rebuilds:** parameterize the style module so visual tweaks re-render a
  few archetype slides, not the whole deck.
- **Critic at the gate:** previews shown to the user should already pass a quick
  critic — the human resolves *taste*, not bugs.
- **Async fallback — split by how Gate A was triggered:** in *opt-in collaborative mode*, Gate A
  never hard-blocks — if the user goes quiet, pick the best-fit direction yourself and **flag it**
  (post the directions link + your pick, so they can veto later). But when Gate A runs as the
  *default direction gate on the Q1(c) design-clean branch* (SKILL.md), it is checkpoint-grade:
  silence does not waive it — post the link, state what you're waiting on, and stop (only the
  explicit per-deck AUTO WAIVER converts it to auto-pick + FYI). Gates B and C ARE the Step-1/Step-2 🔴
  checkpoints: silence does not waive a 🔴 stop (only an explicit per-deck "decide everything
  yourself" directive does — SKILL.md, "The per-deck AUTO WAIVER"). At B/C, post the compact
  checkpoint table (per the 🔴 CHECKPOINT convention), state in one line exactly what
  confirmation you're waiting on, and stop — do all still-possible non-committal prep (asset
  gathering) but build no slides past the gate.
- **Compose, don't fork:** collaborative mode reuses everything — the interview,
  `design-by-purpose.md`, the style-module + section machinery, the critic panel,
  `anim.py`. It only adds *approval gates*; the building engine is the same as standard mode.
