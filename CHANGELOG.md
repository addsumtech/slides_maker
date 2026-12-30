# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the
project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html). Each
section is a distilled summary — the full notes live on the
[GitHub releases page](https://github.com/addsumtech/slides_maker/releases).

## [Unreleased]

- **A retired Codex model no longer stops the pictures**: when `~/.codex/config.toml` names a model the account has lost, the image script now
  says so in Codex's own words and goes on with one the account lists; `--model NAME` picks one. It used to say only "no image produced".
- **Three options to pick from, and two questions settle which**: a deck that is watched (a gala, a launch on a stage, a story) gets three looks; one
  that is read, decided on or learned from gets two looks and one structured deck. A ready-made look takes one place at most, and only where it
  fits; every other look is designed for your topic, and no two of those share what carries them, their colours or their composition. What you ask
  for yourself goes first. The build and both hand-off gates hold it, whichever agent does the work. One command,
  `option_pages.py --brief "<your request>"`, prints the whole method on one screen, the same for every agent, with what the occasion asks for.
- **An option of its own may be carried by more than a drawn object**: a picture made for it, very large type on strong colour, or light and pattern
  over the whole page. The drawing kit has light (`na.lit`, `na.metal`, `na.haze`, curves), the set shows a page for one thing said large, and
  the agent looks at the whole set on one contact sheet, mends its weakest points and has it read once by a fresh reader before you see it.
- **Where a free image tool is at hand, one look of a watched deck is carried by a picture made for the occasion**; the method says so on the one
  screen every agent reads, where before Codex could miss it. It also asks that inner pages carry the idea as the cover does, not a list on a ground.
- **The deck is held to the Chinese, Japanese or Korean face you chose**: the record of a picked option named only its Latin one.
- **A Chinese, Japanese or Korean face named for a run of text now reaches those characters**: `text()` and `set_font()` used to give it to the Latin
  letters alone, so an agent that chose Songti for a title saw it in the deck's other face. A Latin face, or none, works as before.
- **Why a ready-made look was offered or left out is written once, in `words.json`, on every host**: the build leaves it with the options, where both
  hand-off gates read it. Claude and Codex keep gate records of different names, and an agent could write it where its own gate did not look.
- **What a second Codex run of the options still missed is on that one screen or in the build**: no notes and review files beside the pages, one
  picture in the same cut on two pages (the build says so), where to take a symbol that a few lines would not make recognisable, and how to scatter
  sparks without the slanting rows a formula makes.
- **A ready-made look is offered only when it fits you**: the agent sees all thirty in one picture (`--looks`), tries the likely ones on in your own
  words (`--try`), and judges them by the audience and the occasion, by whether their world says something true about the subject, and by
  whether their pages can carry your content. When none fits, none is offered, and the record names the nearest look and why it was left out.
  Both hand-off gates used to refuse such a set.
- **Every drawn look has a process page of its own**: a moon that fills on its way across the page, the tracks of a record, a stair of bricks, a metro
  line, a plant that grows, a jar filled layer by layer, a window being glazed, a climb to the summit. All but four drew the same row of cards
  joined by arrows. The words keep their size and stay editable; more than five steps, tall pages and steps with pictures keep the cards.
- **Thirteen drawn looks make the bars of a chart out of their own material**: bricks stacked to the value, chalk hatching, an ink wash, halftone dots
  under a heavy line, engraved rules, chips with gold pads. They are PowerPoint's own fills, so the data is still edited as before. The other looks
  keep plain colour, where it read better.
- **A step's name that just fits its line no longer leaves an empty line under it**. The exporter of the website's template library
  (`vl_library_export.py`) writes a process and a chart page of every look beside the seven it had.
- **A deck about a party is not taken for the party**: a budget, a plan to approve or a study of an annual gala gets the pages of a report.
- **An evening is planned as an evening**: galas, award nights, weddings and graduations are a kind of deck of their own, read by a hall and hosted by a
  person. A company's year-end party used to be planned as a staff meeting with a readout.
- **A part the frame cuts no longer vanishes without a word**: a wheel at the edge of a drawn step picture is shown cut, and what a camera leaves
  out is named, in the build and beside the option it belongs to.
- **Figures still to come look like it**: while there are no numbers, the sample chart shows equal bars marked with a dash. Made-up unequal bars
  looked like a result, on the question the meeting was called for. The options are also held to what you turned down on earlier decks.
- **A giant character is measured by the character**: one standing whole on the page was refused as running off it, for the empty lead of its line.
- **On Codex, a LibreOffice that the sandbox stops is named at once**, with what to do about it, and one that hangs is ended together with everything
  it started. A render that is stopped from outside leaves none running. It used to wait for minutes and say that no PDF came out.
- **The classic structured deck comes in thirteen forms, not one**: soft cards, a ruled brief for a board, a report with a title bar and a
  conclusion strip, a contents rail for a course, section tabs for a defence, tables, tiles of unequal size, four fields, large statements for a
  stage, a coloured panel, a hub with its parts, stairs, and a house on pillars. They come from published guides and template libraries, take the
  same words, colours and icons, and work in wide, 4:3 and portrait decks. The page's own colour is chosen by the user's wish and by where the deck is seen
  (white for print, off-white for long reading, a deep tone for a stage), and words, quiet fields and charts follow it. `option_pages.py --forms` says what each is for, and
  `structured_pages.use` keeps the chosen one on every page of the finished deck, with a page that holds options against the same criteria in
  one editable table. Every page's visible heading is its real title in PowerPoint. The cards look as they did.
  The thirteen are a start, not the limit: when the user describes another structure, or the parts of a deck go round, narrow down, face each
  other or follow a road, the agent writes a form of its own (`--new "<Name>" --like <form>`). It keeps the colours, icons and sizing, and
  is tried with other counts and longer words, and held against the ready ones, before anyone sees it. Blocks left half empty, a pale outline
  that says nothing on the cover, a shape beside the words with nothing on it, a small mark that never changes, and a shape that only the cover
  has are named with what to do about them.
  Six relations are ready to stand on: a ring, a funnel, layers, a road, lanes and two sides, drawn and sized for any count, page shape and
  language. They carry a form of its own, or one page of a ready form, and leave the cover and the composition to the agent. The checks also
  run on every page the agent composes in the finished deck, not only on the pages shown to choose from.
  Each page finds its own size: it is tried first and judged by the check the finished deck goes through, so wide 16:9, 4:3, square and
  portrait pages, a wide typeface or long German words all keep every word whole and in its place, and a page that holds too much is
  named with what to do about it.
- **The colour you name is the colour you get**: the classic structured deck took only the hue of your colour, so a dark navy came out as a bright
  blue title bar, a charcoal as a light grey, and a dark red deck had a navy cover. Your colour now fills the bars, panels and numbers as it
  is, wherever white words can stand on it, and a dark one whole panels and covers too; a lighter one still gets a darker tone of itself.
- **A Chinese noun keeps its ending**: the system's word list splits "library", "volunteer" or "marketing department" before the last character, so a
  title could break there. It no longer does.
- **Japanese lines break between phrases**: a narrow card, a heading or a title could break inside a verb, or before the particle that belongs to
  a word. A noun or verb now keeps the kana that belong to it, on one more line where that is needed.
- **"Sample data" is said in the deck's language**: Japanese and Korean decks had it in English; any other language can give its own note.
- **What the file says is what the slide shows**: 3,5 % and 1.234,5 are read as one number each, in every reader and in the comparison of two
  versions; an empty cell stays empty and does not become 0; tables, tracked insertions, headers and text boxes of a Word file and a
  workbook whose stored size is wrong are read whole; a csv saved by Excel on a Chinese or a Western Windows opens. A source line is
  recognised in some thirty languages. The material check also reads the running text: shares in a sentence that miss 100 %, and a figure
  that is not the total of the column it names, are put to you, and it says what it did not compare.
- **Charts do not mislead**: losses keep their colour in PowerPoint (they were drawn white), a line runs from point to point and no longer
  swings past the data, a label row never drops names in silence, and `value_labels=True` puts the numbers on the bars in the deck's own
  notation. A bar chart put together from rectangles, a bar axis that does not start at zero, hollow bars under zero and a photo lying on
  its side are named, in files made without the kit too. The count of named components is no longer asked about at hand-off; a drawn chart is.
  Four districts are no longer joined by a line: where no kind is named, dates, months and amounts make a line, names make columns, and more
  than eight names make bars with a row for each. The head of a card is no longer measured as the page's headline.
- **The parts line up and pass the skill's own checks**: content, columns and rows start under the first letter of the title and a clear step
  below its rule, where a chart used to begin left of the title and a card to sit on the rule. The names of overlapping circles stand clear of
  every circle however long they are, isometric blocks show the two sides that face you and carry their value over the middle, a
  stack's upper layer covers the lower one, and an empty rating ball can be seen. Every part is now tried on an ordinary page against the
  checks a finished deck goes through. A chart writes 61,2 where the words around it do, though nobody named the language.
- **The deck is held to the option you picked, as you saw it**: the comparison looked for the options in one folder only and never ran when they
  were in another, and it read what an option declared about itself, which its own pages do not always follow. The pages are now measured when
  they are drawn, and a ground, an accent, a typeface or a cover title that left them is named before hand-off.
- **Fewer false alarms**: a caption close under a very large figure, a figure taken for the headline, the same source under every chart and
  "to be decided" inside a sentence are no longer reported. A result against the deck that is recorded as shown on a slide is looked for there.
- **Page faults are named with the render**: hero size, ground flips, headline pages, alt text and contrast were measured only at hand-off, after the
  reviews; every full render now lists what would be refused, all at once.
- **One or two slides are a small job**: `deck_gates.py init <dir> --slides 1` leaves out the arc, the design plan and the blind read, and keeps the
  interview, the sources, a verdict per slide and the critic. It is refused on more than three slides.
- **Records read plans as people write them**: bold or quoted lines, table rows, "Folie 6", a path with a note after it, all checks on one line. The
  interview can be asked in any language, `composition_probe.py compare --record` writes its own measurements, one page of a deck with slide
  numbers can be rendered on its own, and leftover template text is listed.
- **Fewer false alarms**: a row of arrows, a mark that carries its own number, a panel a card is meant to cross, and the large disc of the hub form are
  no longer reported. The hub's pages look exactly as before.
- **Safer and the same on every system**: a photo search downloads only pictures, from public addresses, up to 60 MB. Every text file and helper program is
  read as UTF-8 (a Chinese Windows stopped at the preflight), and every script answers `--help`.
- **The guide no longer contradicts itself**: how large the one big number may be, who builds the probe page, what happens to a finding that survives
  two rounds, the size a picked option is built at, and what to say when LibreOffice cannot be installed.

## [7.0.0] — 2026-12-25

- **A finished deck on every template**: 30 decks, 424 slides, one for each visual language, to play online or download from
  slides.addsumtech.com. The README links nine of them, opens with the news, and shows how a deck is made in one new figure.
- **The options you pick from are real slides**: when there is no template, the options page used to draw every look with the same HTML boxes,
  so the look invented for your topic could show a cover ornament and a colour, never its own pages. Each of the four options is now built
  as a real .pptx in your own words and rendered: one or two drawn for the topic (its own object, on the cover, under the points, through
  the steps), one ready-made visual language with a link to a finished deck in it, and quiet ones. One command does it for every agent
  (`option_pages.py`), it names an option that is only boxes, and both hand-off gates read its record. The option you pick is the start of the deck.
  An option can also take a ready-made look and draw one or two of its pages for the topic (`--new "<Name>" --on <look>`).
  One option is always the classic structured deck: soft blocks, one icon family, numbered steps, the chart with its message beside it. It
  needs a name and an accent colour, and it shows on the options page what such a deck will look like (it was words and hairlines).
- **The checks no longer argue with a classic page**: step numbers 1 2 3 4 are not a row of dashboard figures, and icons that each stand over
  their own name are not unnamed marks. `palette_audit --scheme` gives each block an icon-disc tone that stands out on the block itself. The
  lone-glyph warning measures “ ” in the Chinese face they are drawn in and wraps inside the box's insets; it missed a quoted question whose
  last character stood alone on a second line.
- **A Chinese or Japanese title breaks between its words**: it was broken wherever the lines came out even, in the middle of "three metres", on fourteen of
  the thirty visual languages with one test title. The breaks now come from the system's own word list (ICU), never between a number and its unit, and a
  list's first comma no longer leaves three characters on a line of their own. A herbarium page with no words of its own says "plate" in
  Chinese in a Chinese deck, not PL.
- **Long axes stay readable**: a sequence of more than twelve times, dates or years is labelled every n-th tick; 49 half hours were three-line shreds.
  Names at the ends of lines that finish close together no longer sit on one another, and a second series never takes the first one's colour.
- `scene.World.poly()` draws any outline (a hull, a leaf, a gate) in the thing's own units; the camera cuts it at the frame.
- `scene.fit()` gives the camera that shows a drawing as large as its window allows, one camera for all the states of a sequence, and
  `scene.callout()` starts its line at the side of the words that faces the part (it hung above them and could run through them).
- The `consulting` preset printed CONFIDENTIAL at the foot of every page. Nobody had said so; the line is gone, a stamp is yours to give.
- **Notation stays right**: `text()` and `table()` set QKᵀ, dₖ, CO₂, 10⁻³ (and `d_{model}`) as real super/subscripts. The lint names a
  symbol that is flattened elsewhere in the deck, typed-out `d_k`, and text that runs under opaque shapes drawn after it. Addresses, file
  names and code keep their braces. The √ beside Chinese text takes a face whose root sign sits against its symbol.
- **Editable by default**: a from-scratch deck saves a page's title as a real title placeholder (outline view works) when one line is
  clearly the largest wording on the page, and a straight arrow's end that meets a box at a side's midpoint is attached to that box.
  A data table drawn from loose text boxes is named in the lint.
- **Nothing beside the slide**: the off-slide title that `a11y_title()` writes for screen readers and the outline is set in no ink. It
  showed above the slide in PowerPoint's editing window, where it read as text that had slipped off the page.
- **Marks keep their width**: words with ° “ ” … — in them and no Chinese, Japanese or Korean beside them name their own face in the
  East-Asian slot at save. PowerPoint could take these marks from the Chinese face there, a full em wide, so a line that fitted broke
  in two (a table grew over the foot line of its page).
- **Between the pages**: the blind reader also reports where the thread broke and one fact told two ways; a conflict quoted from both
  pages must be fixed or answered.
- **Interior pages**: the art director's brief asks what the eye must land on before choosing a form. Three or more pages of equal icon
  columns are named in the lint (advisory; a row joined by arrows is a sequence and is left alone).
- **Soft blocks, one lead**: with no brand, template or visual language, each kind of thing in the content gets its own pale hue and the
  deck's subject the one strong colour, on a neutral ground. A page that opens one thing up tells its parts apart. `palette_audit.py --scheme <lead>,<kind>,…` prints the tones at their contrast
  floors. Dark pages stay, in one deep tone (the deck's ink); one from another hue family is named as MACHINE LOOK. The hero and flip
  checks also accept a pale field.
- Sub/superscripts in `equation_native()` and `eq_par()` are no longer shrunk twice; a numbered set typed flat (x1, x2, x3) is named.
- **Formulas read as they were written**: in Computer Modern a tall closing bracket was drawn as another sign (")" as "!", "}" as ")", "⌋" as "%"),
  a fault in matplotlib's own table that is now read correctly. Letters in `equation_native()` are set in a drawn italic, with room before an
  upright neighbour or a raised script: in "O(n² · d)" the O ran into the bracket. `equation_png()` returns a picture as wide as the formula,
  not 8 inches of mostly empty canvas.
- **When you have already named the look**, `option_pages.py` shows that one option's real pages and says what to record. It used to report that
  no option had been invented for the topic, and fail.
- `slide_transition()` writes its length the way PowerPoint saves it (a 2010 extension beside a plain fallback); the bare form failed a
  schema check. A second transition on one slide is refused, and the lint's file-structure check reads the wrapped form.
- The build-time ruler counts letter spacing: a tracked line or vertical column was measured short of the ink it draws.
- A blank line inside a text box is no longer reported as TEXT NOT VISIBLE, and a covered line below one is still caught.
- **PowerPoint asked to repair a deck**: `table()` given its rule colour as an (r, g, b) tuple or "#RRGGBB" wrote that text into the file.
  It is converted now, and the lint fails any deck holding a colour that is not RRGGBB.
- **Visual languages: figure pages.** Every language draws a chart, a table, a process or a titled page for your own drawing in its own
  type, cards and rules: `k.chart()`, `k.table()`, `k.process()`, `k.frame()` (native, editable). `lead=` gives the thing the title is
  about the strong colour and keeps the rest soft; `k.blocks(n)` hands out soft colours by kind. `journal`, `tally`, `receipt` and
  `calendar` draw their own versions.
- **A template deck designs its pages like a deck of your own**: the language is the base, and each content page is composed for its
  content. `k.new_slide(ground="flip")` turns one page dark (a dark deck's page lifts to a mid tone), `"field"` puts it in the lead's
  soft colour, and every kind of thing keeps its hue across them. `headline="hero" | "rail" | "none"` on the figure pages moves the
  title inside the language's paper and frame. `k.text()` sets your own words in its faces; a block from `k.blocks()` has `.fill`,
  `.edge`, `.ink` and `.text`. The guide teaches this first; the chart, table and process pages count as stock pages.
- **A drawn world works inside a template**: `scene.World.shoot(window=…)` shows the scene in one part of the slide, cut at its
  edges, and `k.paper` is the inside of whatever sheet, border or band the language draws, so a city or a shelf runs from edge
  to edge of the page's own paper. `k.ramp()` makes a scale (cool to hot) from the language's own hues. The parts of one drawing are
  no longer listed as collisions with each other, and `overlap_intent()` on one keeps its Morph key and world tag.
- **Soft colours keep their hue**: a cool block on a warm paper no longer comes out grey (blue on kraft was #929291). The part of
  the paper that cancels the colour is left out of the mix; the lightness, and every colour on a neutral ground, stay as they were.
- **Template decks on Codex and other agents**: the Codex guide asks for composed pages (it still said one page function per
  slide), and its delivery gate reads the kit's own calls: a page drawn only with `k.frame()` or `k.text()` was refused as "absent
  from the build script". `--describe <language>` ends with two composed pages, in that language. A language's own page and a
  drawn world no longer count as hand-made cards in the component audit. The lint advises (`STANDARD PAGES`, never blocking) when
  most content pages are the language's own standard pages, and prints the command for a composed one. The build check no longer
  asks an author to move words a language set on its own drawing (topo printed 18 such warnings on its own sample).
- The lint measures the photo behind a title without the title's own edges: white on a dark photo (over 5:1) was reported as 2.5:1.
- `sigs.py --example vl_compose --in <language>` opens in that language; it printed the example's own, and pasted, the deck changed language.
- **receipt and calendar hold real content**: on a landscape page the slip is a wide bill with a tear-off stub and the pad spans most of
  the page, so the same words set larger. A narrow page whose items would set small takes the itemised bill too, and line items share one size.
- **No character left alone**: a language's page is planned on the words the file will hold (Chinese with Latin loses its typed spaces and
  half-width marks when drawn), so lines break where the plan put them; body text, clause-broken quotes and Chinese axis names no longer
  end on one character. A chart's axis names and legend are set in the language's own Latin face.
- **Diagrams wear the language too**: `node`, `flow_chain`, `hub_spoke`, `kpi_card`, `icon_card`, `spec_card`, `flow_compare` and eight
  more drew white boxes and fixed colours on every language's ground, some unreadable on dark ones. A deck with no language is unchanged.
- **A drawing is measured where it is drawn**: words in the empty part of a diagonal, a chalk ring or an L-shaped panel, or on a card
  laid over a drawing, were reported as touching it. On 24 finished decks 336 such reports became 90; the dropped ones on the six pages
  checked by eye were all false. A map that fills the page now stops at the language's border and leaves the border's line whole:
  `k.paper` is the inside of it from the moment `k.new_slide()` returns.
- **The deck statistics read what is on the page**: the sheet a visual language draws its page on (a calendar pad, a receipt, a recipe
  card: 9 of 30 languages) counted as content, so an empty page read 76-91% full and "all large cards". It is the page now, and a drawn
  map or hill as wide as the slide is a picture. The title is the one the author gave, not a small line above it. A tilted large figure is
  measured by its letters, not its line box. Centred text is no longer compared by its left edge.
- A route, trend line or curve drawn as one open shape is read as a line, as a connector is: its own stations, or a field behind it, are no
  longer an OVERLAP. A filled or closed shape half over a card still is.
- `equation_native` and `equation_omml` set a minus sign for `-`, as LaTeX does: "(b − a)²" was drawn with a hyphen. Hyphens inside
  `\mathrm{}` and `\text{}` stay.
- Vertical text (a Chinese title or label set in columns) is measured down its column at build time, as the delivery lint already did. Read as
  one line per character it came out a third too long, and a rule that started below the label stopped the save.
- Notes about our own checking left on a slide ("not verified against the paper", and the like in Chinese) are named in COPY TELLS.
- The talk-time note says how long notes that fill the slot are.
- `anim.Build.step(wipe="left")` draws an arrow, path or trend line in its own direction.
- **Brand step from a website** (#10): the pin moves from `easybrandkit@0.4.0` to `easybrandkit@0.5.0`, a security release. It no
  longer starts a browser found through a relative `PATH` or `CHROME_PATH` entry, or in the folder it is run from. It does not use a
  system or `HTTPS_PROXY` proxy; where a site cannot be read, the step asks for the logo, hex codes and font names as before.
  The step now also has the agent open the saved logo and show it to the user first: on some sites a social-media icon is saved as the logo.

## [6.5.0] — 2026-12-15

**Science figures, computed or constructed, never sketched (`scripts/sci_figs.py`).**
- Native, editable diagrams: `encoder_decoder` (U-Net), `cnn_pipeline`, `transformer_block` (encoder/decoder,
  post-LN/pre-LN), `unrolled_network`, and `graph` (layered DAG with long edges routed in one lane, force, circular).
  Connectors dock on box edges; colours, cards and the type floor follow the active visual language.
- Transparent-PNG data figures: `kspace_pair` (a real centred FFT), `undersampling` (cartesian / random / radial /
  spiral / variable-density, labelled with the achieved acceleration), `aliasing_1d`, `coil_sensitivity`,
  `pulse_sequence` (GRE / SE, gradient balance asserted), `test_statistic`, `ci_coverage`, `bias_variance`,
  `optimizer_paths`.
- A figure that cannot be drawn readably or correctly raises and says what to change. Scaffolds via
  `sigs.py --example <recipe>`; routed from `references/schematic-diagrams.md`. CJK labels on the PNG recipes need
  `font=deckkit.EAFONT`.

**World and camera, purpose registers, and a hero page with its own colour.**
- `scripts/scene.py`: when the subject is one real place or object (a street, a shelf, a machine, a cell), draw it
  once and make each slide a camera on it; Morph joins consecutive cameras into one move. The design plan's
  `world:` line names it, and the hand-off gate checks the planned slides really show it. A world is drawn only when
  a stranger would name it at a glance — never abstract tiles standing in for a place.
- Purposes carry a register (evidence, readout, world). Every register keeps the light/dark turns and a hero page:
  one ground is fine, but the hero page is painted at least 55% off the deck's ground and carries the content plan's
  deck message. Evidence decks put a subject-derived motif on the cover and closer.
- Nothing hangs off the page: scene shapes and motif pages are clipped to the canvas, and a declared bleed more
  than 2.5 in past the trim is the critical lint `BLEED_TOO_FAR`.

**Machine look and decodability now hold the hand-off.**
- `MACHINE LOOK` (an eyebrow over every title, a running corner label, rows of equal number tiles, a headline that
  repeats the number under it, stock AI palettes) blocks hand-off unless fixed or kept with a written reason
  (`design_plan.machine_look.kept`); the critic counts each printed tell as a major.
- `READ_UNREADABLE` from the blind read clears only with a fix on the page. Comparison graphics state their
  question and label each mark.
- Advisory, never a block: the blind read asks whether the close answers the opening (`READ_CLOSURE`), and
  `content.counter_evidence` records results that weaken the deck's claims, printed on every gate path.

**The Codex hand-off enforces what the shared gate does.**
- `codex_delivery_gate.py` now runs, through the shared code, the art director's plan against the built deck
  (world, hero, grounds, headlines), `MACHINE LOOK`, the text-density budget, form reach, the safe-catalogue
  signature move, and a no-dispatch-on-host plan beside an isolated critic. Until now these held on the shared path
  only. `check_gate_parity.py` pins the shared modules so the two paths cannot drift again; the Codex runbook says how
  to record the plan.

**Smaller changes.**
- A plan waived as `no-dispatch-on-host` in a run whose critic loop ran is refused as a contradiction.
- On a CJK deck (`EAFONT` set), typed spaces at CJK–Latin boundaries are removed by default; set
  `deckkit.CJK_SPACING = "spaced"` when the user asks for them.
- Lint: a diagram's structural repeats (`deckkit.REPEAT_TAG`) are exempt from `DUPLICATE_TEXT`;
  `CONNECTOR_IN_BOX` no longer flags a line lying wholly on a panel.
- The visual-language gallery moved to slides.addsumtech.com; the README opens with the new 45-second promo.

## [6.4.0] — 2026-12-04

**Russian, Arabic, Hindi, Thai and more: language tags read from every major script, a complex-script font, right-to-left paragraphs.**
- The language tag is now read for Russian / Ukrainian, Arabic / Persian / Urdu, Hebrew, Hindi, Thai, Greek,
  Vietnamese and German too.
- `deckkit.CSFONT` sets the font for Arabic, Hebrew, Devanagari and Thai text (`<a:cs>` on every run, and the theme's
  script slots); new lint warning `CS_NO_FONT` names the face when such text has none. Measured: a Hindi deck's title
  and body came out in two different designs from the renderer's fallback.
- Arabic and Hebrew paragraphs save right to left (`rtl="1"`, right-aligned where they were left), and `bullet()`
  puts the marker on the right for them. Before, an Arabic paragraph was left-aligned with its full stop at the start
  of the line. The layout itself (accent rules, chart and table order) is not mirrored.
- `deck_gates.py interview --lang ru|ar`.
- English and Chinese decks are unchanged byte for byte.

**Languages beyond English and Chinese: the deck's language tag, French spacing, Japanese faces, a seven-language interview.**
- A deck saves with its language on every run (`lang="fr-FR"`, `"ja-JP"` …), read from its text (Chinese, Japanese,
  Korean, French, Spanish, Portuguese) or set with `deckkit.LANG`. Every run used to inherit `en-US` from the stock
  parts, so PowerPoint spell-checked a French or Spanish deck as English. English decks are unchanged byte for byte;
  Chinese decks render pixel-identically.
- A French deck gets a non-breaking space before `; : ! ? »` and after `«`, so the mark never starts a line.
- New lint warning `JA_IN_CHINESE_FACE`: Japanese text set in a Chinese face (e.g. Hiragino Sans GB) renders with
  low, small kana and Chinese kanji shapes; it names the Japanese face. The theme's Japanese and Korean font slots
  now carry the deck's East-Asian face.
- `deck_gates.py interview --lang` prints the four questions in Japanese, Korean, Spanish, Portuguese and French too.

**A from-scratch deck saves with its own theme and master (New Slide in PowerPoint matches the deck).**
- It used to ship on python-pptx's stock Office theme
  (Calibri, Office-blue accent) with a 4:3 master, so in PowerPoint a New Slide came out Calibri on Office blue with
  its body placeholder running off a 16:9 page, an inserted chart or shape took the Office palette, and Design >
  Variants recoloured nothing. Saving a `blank_deck()` deck now writes the look the slides already have into the
  theme (ground and ink, six accents by use, heading and body faces including East Asian) and the master (title and
  body sizes, title alignment and weight, background), and stretches the master and layouts to the canvas. The slides
  are not touched: renders of the example and visual-language sample decks are pixel-identical before and after.
  Decks opened from a template keep their own theme.
- `text()` / `set_font()` take a colour as an RGBColor, `'RRGGBB'` hex or an `(r, g, b)` tuple, like `box()`; anything
  else is refused with a message that says what a colour can be (a tuple used to fail as "assigned value must be type RGBColor").

**Every genre's playbook audited against its sources, and detail floors for all genres.**
- Each playbook rule now traces to a named source, is corrected where the source said otherwise (investor deck size by
  use; Sequoia vs Kawasaki attribution; builds used sparingly in a research talk; the all-hands "wow" moment optional;
  what student presentations are actually graded on), or is labelled a house rule. ~40 sourced detail rules added
  (RAG legend and colour words; units and one highlight colour on exec charts; client accountabilities and payment
  terms; RQ labels and slide numbers in a defense; monthly, labelled traction charts; dated metrics; image credits).
- Fixes from two end-to-end test builds (an English investor pitch, a Chinese student presentation): a bare
  slide count is stored with its unit; `--fast` freshens unchanged PNGs so the blind-read packet accepts them; the
  design plan is kept in `<deck>/.slide-maker/` so the gate survives a wiped scratchpad; `source_check` never
  auto-records a number inside a sentence as a rescaled figure; the design dispatch follows the derived boldness
  instead of hardcoding BOLD; a review may name `playbook: <genre>` as its overlay; `picks` exits 0 after a
  successful write; `directions.json` is kept at the deck root; a `fast` round under auto with majors open runs
  one more round automatically; detail-floor sizes are canvas-relative; the generic example uses `slide_background`.
- Second round from the two test builds and a user review: `CUT_UNIT` (a declared bleed that slices one unit of a
  repeated row is overflow, not bleed); grouped author-year markers `(A, 2019; B, 2020)` are parsed, in ASCII or full-width punctuation;
  reference lines keep "et al." for Latin-script works in a Chinese deck (GB/T 7714) and add no full stop after
  `?`/`!`; `reference_page` heading follows `y`, takes `w=`, uses the body face for CJK and measures rows with
  `measure_text`; `HEADLINE_CROWDED` picks the largest FONT, not the tallest block (`_max_font_pt` never existed);
  the contrast backing composites translucent fills; the file-level text height reads line spacing; `stat_row`
  captions scale with the canvas; the design dispatch asks the art director for the material probe.
- `DETAIL_FLOORS`, printed with every brief: mark tight, one face per kind, results on the slide, reproducible from
  the screen, readable floor, decodable marks, scale by role, colour never the only signal.

**Formulas at reading size, answers marked where they are named (feedback on the first real lesson deck).**
- New build-time warning `FORMULA_OVERSIZE`: an `equation_omml` / `equation_native` formula set past 44pt (the
  title's size). Equations now carry their effective size in the shape name so this is decidable.
- The teaching playbook and the art director's hero rule: the hero is a number or words, never a formula; an
  answer is revealed by a tight mark on the option's label, not a ring round a whole drawing.
- `prompt_card` refuses a box too short for its prompt and names the height it needs.
- Teaching / training: "discuss first, then reveal" — every check and activity slide shows its answer on the slide
  on the click after the room commits, even when animation was declined (then on the next slide); answers that live
  only in the speaker notes are a named failure mode. The interview's builds question carries this carve.
- One face per slide for formulas: `equation_omml`'s fallback math face now follows the deck's body face (sans deck →
  STIX Sans, serif deck → Computer Modern) and the teaching playbook asks for every formula on a slide as an equation object.
- `check_question` sizes its revealed explanation to the text at 16pt instead of shrinking it to ~11pt;
  `preflight_check` counts a component that stages its own reveal (`build=b`) as a Build step.

**Genres: a playbook for every everyday deck, and checks that make a lesson a lesson.**
- `purposes.py` carries a playbook per genre — arc, content rules, design conventions (applied inside the
  chosen look, never instead of it), failure modes and sources — printed by `purposes.py --brief "<purpose>"`
  and automatically when `deck_gates.py picks --set purpose=…` records it, so every runtime plans from it.
- Five new genres: student presentation, client proposal, investor pitch, training/onboarding, all-hands/keynote.
  Teaching gains a *check for understanding* section and an age-band question; work status gains *risks*;
  the pitch gains *proof* and *next step*. Everyday wording now binds in English and Chinese (class presentation, fundraising
  roadshow, annual meeting, new-hire training, client proposal, sales pitch …), where before it bound nothing and went unchecked.
- New components `check_question` (choose, answer revealed on the next click) and `prompt_card`
  (try · predict · discuss · think-pair-share), themed by whatever direction the deck uses.

**Toolchain: editable 2-D equations, vector icons, lighter photos, PyMuPDF 2.x.**
- `equation_omml()`: fractions, roots, big operators with limits, `\left…\right` and `\binom` go in as a
  real PowerPoint equation (OMML, click-editable) with the `equation_png` picture as its `mc:Fallback`.
  LibreOffice (≥24.2.7) shows the fallback, so the render loop and the PDF are unchanged.
- Icons: `icon_png()` keeps the recoloured SVG beside the PNG and `picture()` embeds it as `asvg:svgBlip`
  (PNG fallback) — sharp at any size in PowerPoint 2019+/365 and LibreOffice 24.2+. Gradient icons stay
  PNG-only. New render finding `SVG BLANK IN RENDER` (LibreOffice tdf#172094); `deckkit.SVG_ICONS = False`
  turns the vector off.
- `picture()` stores a JPEG/PNG over 1 MP at 300 ppi of its shown size (`max_ppi=None` keeps it): a
  6000 px camera photo in a 4 in frame goes from 20 MB to 0.3 MB.
- `import pymupdf` replaces `import fitz` (a FutureWarning from PyMuPDF 2.0); floor PyMuPDF ≥ 1.24.3.
- Icon rasterizing via headless Chrome: Chrome 158 on macOS writes the screenshot and then exits 2 in teardown,
  which threw every icon away when cairosvg/rsvg-convert were absent; the fresh, inked PNG is now the verdict.

## [6.3.0] — 2026-11-25

**User memory: the skill remembers who you are and what you keep asking for — on any agent runtime.**
Past decks already left hints (a taste profile, rules the user corrected by hand), but they were reached through
prose spread over SKILL.md and its references, so an agent that skipped a reference lost them, and a requirement
voiced mid-build was only kept if someone remembered it at the hand-off. This release adds one entry point that any
runtime (Claude Code, Codex, or any other agent) runs per step, and lets memory grow from use.

- **`scripts/memory.py recall --step <interview|content|design|build|critic|handoff>`** prints the memory that step
  should use in one bounded block — a new `## PROFILE` section in `taste.md` (role, field, organization, audiences,
  venues, languages, brand, habits), DIALS, NO-GOs, the last look, every active taught rule (in full; the existing
  `taste_applied` gate checks all of them) and cached brand/venue facts — ending in the exact `NEXT:` commands.
  It uses the registry root `registry.py` resolves, including the host-neutral fallback, and keeps all memory in
  that one root.
- **Continuous capture.** `memory.py note` logs a requirement, correction, veto or fact verbatim at any step, keyed
  by a closed vocabulary (`memory.py keys`) so recurrence is counted, not guessed.
- **Memory that evolves.** `memory.py close <deck-dir>` at the Step-6 close snapshots the deck's `taste_applied`
  and lists proposals: the same request on two or more decks (or one the user marked standing) becomes a standing
  preference, a newer opposite request updates the row, a rule skipped on three decks in a row or a line not
  confirmed for a year is put back to the user. External facts (an organization's brand guide, a venue's speaker
  spec) are researched by the agent's own web tool and cached with source, date and expiry (`memory.py ref`).
- **Consent tiers.** The observation log is evidence and steers nothing; DIALS and NO-GOs are written at the close
  and announced with an easy veto; a PROFILE line or a new taught rule binds every future deck, so it is written
  only on the user's yes (`accept … --confirmed`). `memory.py forget` removes any line.
- **Privacy by construction.** Email addresses, phone/ID/card-length numbers, street addresses and postcodes, and
  URLs carrying credentials are refused in every stored string; profile facts also refuse sensitive categories
  about the user (health, money, religion, politics, sexuality, immigration status). All data stays under the
  user's home, never in the skill.
- **Returning users start with a memory.** A user who built decks before this release is asked once whether the
  records their past decks left (`.deck-gates.json` / `.codex-deck-evidence.json`, never the slides) may be read;
  `memory.py seed` turns recurring recorded answers into confirm-first proposals. A new user is never asked.
- **Design moves.** The headline can leave the header (`headline()` with a measured `headlines:` line), type can be
  the image (`display_type`, `vertical_title`), Morph transitions (`anim.morph`, fade fallback), and presented decks
  get one-line provenance. `headline()` measures the title in the face it renders in; a dark deck's ground flip goes
  to a tinted mid tone instead of white, at most three flips.
- **Chinese copy.** Half-width punctuation inside a Chinese clause becomes full-width in `text()` / `table()` (only
  after a Chinese character); new copy tells catch on-slide self-reference, a repeated "not X but Y" and English caps
  kickers in a Chinese deck.
- **Interview.** Recommends the generated-template option when the topic lives on atmosphere.
- **CI.** The SkillHub 200-file package check left GitHub CI; `scripts/build_skillhub.py` still enforces it when
  building the local upload zip.

## [6.2.0] — 2026-11-08

**Design strength restored and gated, a SKILL.md an agent can read to the end, and a run the user can see.**
A blind comparison against the older v4.2.0 showed the newer skill had become timid: every slide on one quiet
ground, no page that shouts, and agents skipping half of a 325 KB SKILL.md. This release measures that, fixes what
was measured, and holds the fixes with gates on the built deck. On the two briefs re-run with the final version
(a product launch and a city guide), blind side-by-side judging preferred it over both v4.2.0 and 6.1.0 on all eight
sheets, each pair shown in both orders. Two briefs, one run each: a direction, not a guarantee.

- **Light/dark pacing is planned and built.** The Design plan's Deck rhythm ends with `grounds: flips <slides> —
  why` (two or more interior pages on the flipped ground) or `grounds: single — <conservative | visual-language |
  template-locked | tiny-deck>: why`; `--gate-check` reads the rendered pages and refuses a planned flip that is not
  there. Register kits paint the quiet ground on every content page, so a flip is painted on purpose with
  `dk.slide_background`.
- **One hero page, measured.** `hero: slide <n>` names the page the deck exists for; its largest type must reach
  2.5x the deck's typical top size on the built file (or `hero: none — <conservative | template-locked | tiny-deck |
  image-led>`).
- **The art director's Design plan is a file the gate re-reads** (`scripts/design_plan_record.py`): it must carry
  `agents/slide-design.md`'s Output sections and its self-verify checks, and records whether a dispatched art
  director wrote it. On a host that can dispatch subagents, the art director and the critic are subagents.
- **Balanced density by default**, also for a delegated pick; a density waiver now counts only when the
  user chose text-heavy.
- **A visual language is a vocabulary, not the deck's layouts**: stock page functions for the standard pages, the
  signature, densest and key-data pages composed for the content.
- **SKILL.md 325 KB → 250 KB, nothing lost.** Script- and gate-backed detail and the long incident accounts moved
  verbatim into `references/` (setup and gate rules into `troubleshooting-faq.md`, the research budget into
  `content-plan-spec.md`) with a named-trigger pointer left in place; the component catalogue, the render self-check
  and the design method stay inline. `check_skill_lossless.py`: every baseline line accounted for.
- **The user sees the run.** The first full render opens the contact sheet on a desktop session (not CI, not SSH;
  `SLIDE_MAKER_NO_OPEN=1` turns it off), and the commands that mark each stage print one line to tell the user.
- **Numbers.** `source_check.py` reads the Codex evidence record, accepts a derived figure in the slide's own unit
  (e.g. ten-thousands of yuan) and treats month labels as dates; `--write-rows` records the unambiguous rows.
- **Brand step from a website** (#8): offers `easybrandkit@0.4.0` (pinned) and runs it only on a yes.
- **For maintainers:** `scripts/design_benchmark.py` (advisory design numbers) and `scripts/design_bench/`
  (gallery content as test material, blind side-by-side sheets). README: the twelve example decks are back.

## [6.1.0] — 2026-10-31

**Brand kits, slide-by-slide versions, and every number held to the user's own files.**
A company or lab deck can now be built from the user's logo, brand guide or old deck and checked for off-brand
colours and fonts; every rebuild is kept as a version that can be compared slide by slide and rolled back; and a
deck built from the user's material has every number on its slides traced to those files, with the files checked
against themselves first. Two end-to-end runs (one as Claude, one as a docs-only non-Claude agent) drove a round of
fixes to the gates, their scaffolds and the isolation of a user's own profile.

- **Brand kit** (`scripts/brand_kit.py`). `extract` reads a logo (SVG or raster), a brand-guide PDF, an old
  .pptx/.potx and explicit hex codes and font names into one draft spec, every value with its source; `review`,
  `confirm` (roles, installed faces, CJK glyph coverage, contrast), `style` (the palette and faces the build
  imports), `check` (off-brand colours, faces and logo use in the built deck, calibrated so tints of a brand colour
  pass) and `save` / `list` / `use` for reuse. A `brand` gate section on both runtimes.
- **Deck versions** (`scripts/deck_versions.py`). Each completed build is snapshotted into `.versions/`; `diff`
  aligns slides (an inserted, deleted or moved slide reads as one event), lists every changed number first and
  writes a side-by-side page; `restore` rolls back the whole deck, or single slides through the build script's own
  source. The hand-off can say how many slides changed since the version the user last saw.
- **Numbers traced to the user's files** (`scripts/source_check.py`). Every number on the built slides must be
  found in the files listed in `content.sources` (pdf, docx, pptx, xlsx including percent formats, csv, markdown,
  text, html); a rounded, re-scaled or computed figure is recorded with its source value or its expression and
  re-checked, a figure read off a picture is counted as not machine-checked, and the report names the closest file
  figure for a mistyped one. `material` checks the files against themselves (totals that are not the sum of their
  parts, shares off 100%, the same table in two files disagreeing) and each finding needs a recorded resolution.
  Scientific notation, abbreviated scales, a percent against a stored fraction, percent-formatted charts,
  year-month dates and GB18030 csv files are read as written. Both gates run it.
- **The registry override is exclusive.** With `SLIDE_MAKER_REGISTRY` set it is now the only registry root for
  reads and writes, and the taste ledger lives in it; before, reads fell through to the user's own profile, so an
  isolated run or a test still scored against it. Every test now runs isolated, and a guard keeps it so.
- **Gates and scaffolds agree.** The record scaffolds carry the fields the gates read (arc candidates, a one-row
  "n/a" image list, a note that a material-only deck needs no provenance section); the Codex template shows every
  delegated-pick axis; a self-review records that it had no fresh context instead of being made to claim one; an
  unattested icon or hotspot names the ids and the row that attests it; `deck_gates.py picks` and `merge` record
  picks and plan fragments (and refuse the Codex evidence's section names).
- **Rules stated once.** Review tiers, the fan-out threshold, the auto-mode review tier, the purpose keywords, the
  imagery vocabulary and the strict build-time lint in every scaffold now say the same thing everywhere, with a test
  holding them together; a confirmed provenance row may cite the user's own file.
- **Layout.** A two-line CJK title's accent rule sits below its last line; fonts are measured in the face the
  renderer draws (including lining figures of old-style faces), and CJK line breaks, the spaces at a break and
  mixed Chinese and Latin runs follow one rule set for the layout, the delivery lint and the measure.
- **Tooling.** CI runs as four parallel jobs; two lint passes reuse their measurements (identical output on 628
  decks); `scripts/build_skillhub.py` builds the SkillHub package (198 files, no images, every module importing)
  and CI refuses one that is over the limit.
- **Docs.** The READMEs lead with `npx skills add`, describe first use for every assistant, and show the visual
  styles as one template library with full-size previews.

**Upgrading:** a `.deck-gates.json` written before 6.1.0 needs `content.sources` (`[]` when the deck has no user
material), and a setup that relied on `SLIDE_MAKER_REGISTRY` falling back to `~/.claude/slide-templates` must point
it at the folder it means.

## [6.0.1] — 2026-10-23

**A package with no pictures works, every direction preview draws, and text is measured as LibreOffice sets it.**
SkillHub accepts no image files; without the bundled pictures the direction preview, the runnable examples and the
contract check now still work. Twenty-two direction previews that raised in 6.0.0 draw again, and a round of layout
fixes measures figures, mixed Chinese and Latin lines, line ends and baselines the way the render sets them.

- **A package with no pictures.** Without `assets/`, the direction preview takes the library's copy of each sample
  from slides.addsumtech.com, laid over the palette cover (which shows if the picture cannot load);
  `vl.sample_picture()` returns the bundled picture or draws a plain stand-in for the examples, the sample decks and
  the contract's pages; the contract skips the bundled-sample check. With assets, nothing changes.
- **Direction previews.** Eleven languages (`herbarium`, `airmail`, `vinyl`, `receipt`, `comic`, `bricks`,
  `circuit`, `topo`, `periodic`, `stainedglass`, `calendar`) declared a cover the preview does not draw, and `comic`
  a skeleton it does not draw, so choosing them in the direction gate raised (22 of 60 language x ground previews).
  Their manifests now name covers the preview draws, and the contract refuses one it cannot. The style-sample label
  is dark on its white strip, readable on dark grounds.
- **Measured as LibreOffice sets it.**
  - Figures of an old-style face (Didot, Hoefler Text, Georgia) are measured in the lining face they are drawn in:
    "1:250" and "214" no longer break as "1:25 / 0" and "21 / 4".
  - CJK line ends follow the render: one closing mark hangs, an opening quote or bracket never ends a line, and a
    break moves back to keep a Latin word whole (a full-width comma after "WikiGPT-5" takes the whole word to the
    next line, not its last letter), in the layout and in the delivery lint.
  - In mixed CJK and Latin lines a space takes the script before it and the autospace between scripts is counted;
    bold and italic of `.ttc` families are measured in their own faces; a one-word field keeps the same headroom as
    the rest; credit chips hold their CJK lines.
  - `vl_native2.stack()` centres and bottoms the plan it made, with no false refusals, and `first_baseline()`
    follows the render's line model (pixel's coin stands on the digits' baseline again).
- **Delivery lint.** A card is a body that a drawing bounds (open traces, outline sets and halftone dots are no
  longer cards); vertical text is read as columns; a page's own frame band is not a column rule.
- **README.** The visual-language section sits under the template gallery: twelve looks, three to a row, each
  opening its language in the library, now a section of slides.addsumtech.com (`#languages`, `/cn/#languages`);
  `/languages/` redirects there.

## [6.0.0] — 2026-10-22

**Thirty visual languages, and a page to browse them.** Fifteen new drawn languages join the library (thirty in
all), each with two designed grounds, seven composed pages and bundled samples, and slides.addsumtech.com/languages/
shows every language's pages on both grounds, its palette and type, and the line that asks for it, generated from
the skill in one command.

- **Fifteen new languages.** `herbarium`, `airmail`, `vinyl`, `receipt`, `comic`, `pixel`, `bricks`, `boardgame`,
  `circuit`, `topo`, `scoreboard`, `periodic`, `recipe`, `stainedglass` and `calendar`: drawn, no pictures needed,
  each offered for its own topics (nature, travel, music, budgets, stories, games, modular systems, processes,
  hardware, geography, sports, science, cooking, heritage, timelines). They are documented in
  `references/visual-languages.md` ("The fourth set", "The fifth set"), and each has a runnable
  `sigs.py --example vl_<name>`. The fifth set's extras keep the meanings they already had: `ordered=True` on
  `points` (`boardgame`, `topo`, `recipe`, `pixel`) and `total=` on `pixel`'s `data`.
- **The library page.** `vl_library_export.py --site <slides_maker-site>` writes the page's data and renders
  (`--only`, `--no-render`, and `--check` for stale data, missing or unfingerprinted renders and orphan media); every
  manifest carries a public `blurb`. The README links the page. Its gallery keeps the original fifteen, and a badge
  and an "N more are only in the library" line are generated from the registry (`vl:vl-badge`, `vl:gallery-more`),
  with counts past twenty spelled out.
- **Credits on any picture page.** `credit=` beside `image=` on every page that carries a picture: set on the
  picture it credits, at the caption size and never under 12pt, clear of the footer band. CJK credits are measured
  as they render, and `credit=` without `image=` is refused.
- **Layout core.** `_flow` aligns right (`align="r"`); a balanced title measure always holds its widest word; a
  no-break space keeps its words on one line; `native_art.multipoly` draws many polygons as one shape;
  `eval_matrix` takes `size=` for its labels (heads, label column and marks follow).
- **Fixes.** The register guard no longer counts a photograph as an oversized primitive; direction-page cover motifs
  keep off the words at any window width, and memphis covers stay in their slide; `deck_gates.py init` after
  `interview --set` keeps the recorded answers; `dispatch_brief.py --lens AB` prints the fast tier's sole critic;
  pixel reads go through `pil_compat.pixels()` (Pillow 14 removes `Image.getdata()`); broadsheet's points page drops
  the initial on one-line bodies; a language written in `scripts/vl_langs/` loads on first use, so a deck in an
  image-led language never imports the native modules.
- **Fewer files.** `component_tiers.py` moved into `vl_contract.py`, `surfaces.py` into `register_surface.py` and
  `collage.py` into `visual_languages.py`; `runtime-routing.md` is now the opening section of `codex-runtime.md`,
  and `semantic-color-contract.md` is section 6.1 of `design-intelligence-addendum.md`. Commands keep their names,
  but code that imports those three modules directly must import from their new homes, hence the major version.
  Two regression scripts that nothing ran now live in `tests/` and run in CI.

## [5.9.0] — 2026-10-16

**The visual languages become a system.** The fifteen languages share one checked contract, every general
component wears the language it is placed in, each language was reworked where measurement found it weak (and the
maintainer approved every change on before/after sheets), and a sixteenth language can be started with one command.

- **One manifest per language.** Each language's data lives in `scripts/vl_specs/<name>.py`, checked by
  `scripts/vl_contract.py` (`check_vl_contract.py`): grounds and their contrast, at least four designed series
  colours per ground, the type scale and its floors, extras that mean one thing across languages, the words a
  language derives, and how far each language's look is from every other's. The docs' lists and counts are
  generated from the manifests (`vl_docs.py`).
- **Components wear the language.** Charts, timelines, process steps, comparisons, KPI cards and the other general
  components take their colours, faces, cards, rules, markers and numerals from the language and its ground, stay
  readable on dark grounds, and can be placed inside the language's content area (`sigs.py --example <form> --in
  <language>`). Ordinary decks draw exactly as before.
- **The languages, reworked.** Quotes scale with their length and credits are set at 16pt or more (and never shrink
  under 12pt); cover titles wrap before they shrink (at most 15%) and avoid a lone last word; dark grounds are
  designed, not inverted; rules end at the words they serve; every type role is designed at 12pt or more (10pt for
  furniture); `ink` moves to xuan paper and cinnabar so it no longer reads as `editorial`; and page fixes in each of the fifteen. The thirty bundled samples are re-rendered.
- **Adding a language.** `new_visual_language.py <name>` drafts the manifest and its code
  (`scripts/vl_langs/<name>.py`); `check_vl_contract.py` names every undecided field and every page still to
  compose, and a half-made language never breaks the others. `visual_languages.py --describe <name>` prints a
  language's card with an example that runs as printed. The steps and rules are in
  `references/visual-language-authoring.md`.
- **Fewer dead ends for agents that read only the docs.** The blind-read, taste-ledger, build-shape and
  audience-brief summaries no longer print a pass beside their own section's fault; the GROUND REPEAT waiver its message names exists (`deliberate repeat: <why>`); a second deck no longer
  renders over another deck's `render/`; `--gates` says which ground it recorded; `sigs.py` checks `--in` and
  `--ground` when typed.
- **Lint.** ORPHANED PUNCTUATION no longer flags a full stop attached to a Latin word (the estimate wraps per
  character; a renderer breaks Latin only at spaces).
- **Pillow 13.** Every font is now measured with Pillow's BASIC layout engine. Under Pillow 13.0.0 on Linux,
  measuring a word could raise `raqm_layout() failed` and stop a build; widths now match macOS, where every
  measurement was tuned.

## [5.8.0] — 2026-10-10

**The release about decks with no pictures.** Eleven drawn visual languages (`ink`, `poster`, `cutpaper`,
`drafting`, `starlit`, `broadsheet`, `journal`, `tally`, `chalkboard`, `interface` and `wayfinding`) draw their
whole surface with native, editable shapes, so a deck with no photos and no image tool still gets a finished look;
with the four image-led languages of 5.7.0 that makes fifteen. Each lays out only the caller's words: a masthead, a
breadcrumb, a line code or a total comes from you, and the few words a language derives (page and point numbers,
structural labels in the page's own script, a way-out sign) are listed in the docs. A deck with no pictures is
offered the language that fits its topic and records why. An audit of every language then made all of them measure
by script with headroom, refuse rather than drop what they cannot draw, leave a refused page as they found it, and
build pages their own lint passes; `lint_deck` also learned the values PowerPoint repairs that LibreOffice renders.

### Two more native visual languages — a product screen and a metro map

`interface` makes every page an app screen: a window with the caller's breadcrumb and status chip in its bar, the
caller's actions as measured buttons with a pointer resting on the first, a settings panel of toggles as wide as its
words, a settings list with a state chip per point, a chat bubble for a quote (an initials avatar only when the
attribution is a name, honorifics skipped), a dashboard card whose progress bar prints its total, a dialog to close,
and a screenshot in a phone or browser frame chosen by the picture's own aspect and never cropped. `wayfinding`
makes the deck a network: lines converging on an interchange for the cover, a station-name sign for each section, a
departure board for a figure, a way-out sign to close, and a strip map for the points only when the caller says they
happen in order — otherwise a directory sign, because a route claims an order. Every stop label sits at its own
station, a line too light for its ground runs on a dark casing, a roundel's number takes whichever ink reads on its
colour, and a longer line code is set smaller or in a pill (one too long even for a pill is refused, naming
`line=`). Both have a light and a dark ground and are offered for their topics: a product launch, an app, a SaaS or
feature tour for `interface`; a roadmap, a process, onboarding, a journey or a city for `wayfinding`. An explicit
breadcrumb or status is drawn or the page is refused by name, never dropped by a tighter layout. New drawing
primitives in `native_art` (routes with an optional casing, stations, interchanges, roundels, enamel signs, app
windows, toggles, measured buttons, device frames, chat bubbles) each have a runnable `sigs.py --example`.

### Every visual language, audited

All thirteen languages of the time were run against generated long copy on landscape, square and portrait
canvases, with their pictures, and by an agent working from the docs alone. Every language now measures by
script and with headroom: a Latin word inside Chinese is one unit and is never split, a CJK character counts at
least an em (as the lint counts it), a single word is held to the full column, and a wrapping display field is set
in exactly the lines it was measured in, so a renderer cannot re-wrap a title into a lone last word. The image-led
languages gain a `points` page, so every language has the same seven page functions. A drawn language refuses
`image=` on a page that draws no picture, naming the pages that do; every picture is placed upright (EXIF) and
converted to 8-bit in a format a pptx embeds, and an unreadable file is refused naming the page and the file. A
refused page leaves its slide as it found it. The kits' own pages pass the delivery lint: composed overlaps are
declared, the lint reads only a custom shape's filled paths, and a background picture that is a texture over one
colour counts as that colour for contrast where the text sits. `--gates` prints the hues measured on the bundled
samples, so the palette it records passes the register-pixels gate; printed next steps run from any folder and
never overwrite a shipped file; `sigs.py --example` scaffolds run as printed. Glyph widths and loaded fonts are
memoised, which makes every visual-language build faster with byte-identical output.

### Five more native visual languages — borrowed from the world

`starlit` (a night sky, points as a constellation, the figure in a glow), `broadsheet` (a masthead strip, a headline
cover, newspaper columns opening on a raised initial, a pull quote between rules), `journal` (a running head, an
abstract, numbered whole figures with captions and sources, margin notes), `tally` (a fine grid, heavy type, pill
tags, a giant number with its share of the caller's total) and `chalkboard` (a framed board, chalk boxes sized to
their words, arrows only when the points are in order). Every page in both orientations and two grounds. Words the
kit cannot invent — a masthead, an edition, an Inside list, tags, a running head, authors, an abstract, a margin
note, a total, a doodle — come only from the caller; page and figure numbers, the end mark and the structural labels
(in the page's own script: the Chinese, Japanese or Korean word for Abstract, Inside, Figure, Page and
Note) are derived. A deck with no pictures is offered the one that fits its
topic. Also: `register_surface.register()` refuses a name another file already registered (it silently replaced
the kit before), and a replaced slide background drops its old picture.

### Four native visual languages — no pictures needed

`ink` (misty ink ridges, vertical Chinese and Japanese, a carved seal, an ensō around the figure), `poster` (the
headline is the picture, one saturated field per page), `cutpaper` (a layered paper diorama, the title card tucked
between hills) and `drafting` (a numbered drawing sheet, one iso layer per point, a dimensioned figure) join the four
image-led languages. They draw their surface with native, editable shapes, so a deck with no pictures and no image
tool gets a finished look; each has a light and a contrast ground and a new `points` page. Words the kit cannot
invent (a seal's characters, a highlighted word, icons, a project name) come only from the caller. A deck with no
pictures now offers the native language that fits its topic and records why (`direction_gate.native_fit`, on both
runtimes). Long copy gets a roomier layout before anything is refused (vertical Chinese set across, a full-width
staircase, a grid of cards, a numbered parts legend), verified on 10in 16:9, 4:3, square and A4-portrait canvases.

### PowerPoint safety

`lint_deck` now reads the saved file for values PowerPoint repairs or deletes but LibreOffice renders: angles out
of range, negative shadow distances, alphas and gradient stops out of range, `spPr`/`rPr` children out of schema
order, and duplicate shape ids. These are CRITICAL. It also reports shapes past the slide edge, which PowerPoint shows while
editing (advisory; quiet for a declared bleed). Found when a look-dev deck rendered cleanly and PowerPoint repaired
it.

## [5.7.0] — 2026-10-05

**The release about decks led by their pictures.** Four complete visual languages (`editorial`, `soft`,
`collage` and `storybook`) turn your own words and pictures into a finished deck: system fonts on macOS
and Windows, a light paper and one contrast ground each, six page layouts in landscape and portrait, and
text that is measured and refused rather than truncated. An image-led deck can carry one art-directed
image series across most pages, compared against its key image and gated on both runtimes, and a deck
that carries pictures (the user's, generated or fetched) is offered at least one visual language among
its directions. Underneath sit the editorial drawing primitives (masked and rotated pictures, native
highlights, ornaments, frosted glass), rotated shapes measured where they paint, CJK and Korean line
ends measured the way the renderer sets them, and new floors for small-text contrast and low-resolution
images. An end-to-end build of a real deck on the `collage` language then found four lint defects on
kit-built pages; they are fixed below.

### Generated or fetched pictures also bring a visual language to the table

The rule that a deck with pictures offers at least one visual language among its directions now counts pictures
you generate or fetch, not only the user's own. Before, a deck with no material, an image tool and a generated
image series could only record `images: none` — which switched the rule off — or `photos`, as if the user had
sent them. `direction_gate.images` now states the KIND of picture whoever made it, and both runtimes' gates read
it against the deck's own records: `none` while `image_sources` says `generated`/`sourced` (or `imagery` is
`series`) is refused as a contradiction. The user's own figures (`provided`) do not count — a paper's plots are
not a photo deck.

### Kit-built decks no longer trip false layout findings

Found by building a real 10-slide deck end to end on the `collage` language. A visual-language kit stamps
`+vl.<name>` on every shape it draws, which turns a declaration's name into `deckkit-overlap+vl.collage:<why>`
— a spelling three readers did not know: the render-time OVERLAP check (12 false findings on a three-print
collage cover), the build-time TEXT_OVERLAP check, and DATUM SCALE (a decorative or kit-stamped datum bar
silently dropped out of the truth check). All three now read the name's `+` tokens. Separately, UNEVEN CARD
HEIGHTS no longer treats a shape nested inside another card (a photo inside its print border) as a sibling —
on a generated corpus of 120 card rows it went from 4 false positives / 0 missed to 0 / 0.

### Visual languages: a contrast ground each, chosen against your recent decks

Every visual language now has its own light paper and ONE contrast ground — `editorial` on warm-black
`ink`, `soft` on plum-indigo `dusk`, `collage` on dark-grey `slate`, `storybook` on green `meadow` paper —
each with inks that pass 4.5:1 on its ground and its cards. `vl.use(name, prs, ground="auto")` reads the
look history and takes the contrast ground when the last three decks already sit on the light one (the
register-pixels GROUND REPEAT distance); a printed board always stays light, and no history means light.
`auto` prints what it chose and the `--gates … --ground …` command that records it; the gate on both
runtimes validates the recorded `vl_ground`. `--sample` builds both grounds; the watercolours are tinted
onto the meadow paper rather than leaving pale patches.

### Low-resolution images are caught at build time

A picture whose effective resolution on the slide is under 72 ppi is a `LOW_RES_IMAGE` warning, under
36 ppi a critical (long side 1.5in or more, crops applied, vector and declared-decorative images exempt;
`dk.low_res_intent(shape, reason)` records a deliberate one). Read by both runtimes.

### Small text must clear 4.5:1 — and deckkit's own helpers now do

`lint_deck` reads each run's size and weight, so WCAG 1.4.3 needs no guess: text under 14pt, or under 18pt
and not bold, needs 4.5:1 on a resolved backing. It is `TEXT CONTRAST`, held at hand-off with the other
a11y floors (a 12.5pt caption at 3.38:1 used to pass the gate). The callout label and `consort_flow`'s
exclusion label were themselves 4.27:1 (accent on tint): their text is now moved the least distance that
reaches the floor (E3004F → DC014D), while the accent bar keeps the exact accent. The collage language's
washi tape is declared decorative — it was a NON-TEXT CONTRAST on every collage page.

### Measurement: over-wide words and the text inset

A token wider than the line (a URL, an identifier, "99.9%" at display size, a long German compound) is
measured the way the renderer breaks it — at `/ . _ - ? & =`, then per character, on a new line — instead
of as one line. `measure_text` and `fit_text_size` subtract the text box's own left/right inset, which is
why a Japanese headline that measured one line rendered two.

### render_deck and lint

`render_deck.py --help`; renders land beside the deck by default (where the gates read them); a `--slides`
list that covers every slide is a full render, not a probe; printed next-step commands are quoted. The
13.333x7.5 PowerPoint page is a registered canvas (`wide13`). `TEXT NOT VISIBLE` models paragraph spacing,
text-on-image contrast honours a highlight, and a rotated overlapping pair is reported once.

### East-Asian faces follow the script

A run the deck's East-Asian face cannot draw — Korean under a Chinese face (Hiragino Sans GB has no
Hangul) — gets that script's face of the same register, read from the installed face's character map, in
`text()` and `retrofit_ea`; `CJK_NO_EA` now names a face for the deck's own script.

### Screen-reader titles, and helpers that pass the floors under every preset

`deckkit.a11y_title(slide, text)` gives a slide its title for screen readers — a TITLE placeholder above the canvas,
first in reading order, nothing drawn — the "off-canvas title" the docs had long called the sanctioned trick, which
no helper made (a plain text box there is an OFF_CANVAS critical). Every visual-language page declares its own, so a
kicker set above a title no longer holds the hand-off on READING ORDER. Under every shipped preset, deckkit's own
helpers now clear TEXT CONTRAST (`consort_flow`, `corner_tab`, `org_tree`, `segmented_bar`; 19 palettes x 64 examples:
0 findings), the readable-ink pickers fall back to pure black (it, or white, always clears 4.58:1), and TEXT CONTRAST
judges only a size and weight the run itself carries — an inherited 28pt template title is not "12pt text". Both
runtimes print the right remedy per accessibility code.

### Smaller fixes

An explicit `generate_images_openai.py --size` is honoured (each item's aspect picks the size only when it
is left off) and `--moderation` is sent to generations only; image-series prompts carry absolute paths; the
series gate reads labels as whole, non-negated words and notes a slot placed twice, on another slide, or a
qc report older than its images; a visual-language image that is neither a file nor a slot says how to
pass the plan (or lists the plan's slots); the overflow refusal leads with the total height. `ground="auto"` resolves
on the deck's real canvas in `direction()` (`W=`, `H=`) and `--gates` (it reads the built deck; a printed board stays
light), and `--gates` prints commands with `deck_gates.py`'s full path, so they run as printed from any folder.
LOW_RES_IMAGE reads pictures in placeholders and in scaled groups at the size they are drawn. Components (node,
chip, callout, bullets, …) measure their text inside `text()`'s insets; `measure_text` takes a plain string.
`lint_deck.py --help`; `declare_delivery("self-read")`; a half-made blind-read waiver names the missing field.
A deck with the user's photos or illustrations now OFFERS at least one visual language among its directions: the
direction-gate record states `images: photos | illustrations | none`, and both runtimes hold a picture deck whose
set has none (a named `waived` is the escape). A data page with no picture sets its figure big, with the label and
note beside it on a landscape slide; a storybook page given a portrait illustration takes a tall frame instead of
shrinking it into a wide one (the quote page showed a sliver). The soft language's colour shape behind a number now holds it, centred: a circle for one figure, a pill of the same
height for wider numbers ("02", "120", "40%") — it was a line-high circle from the text's left edge, so a "1" sat
off-centre and the "2" of "02" stood outside it. On the Codex runtime a look the user NAMED is recorded as `design.direction` branch `user-named` (the look and their
own words) instead of four preview directions nobody asked for — `direction_gate` already had that carve.


### CJK line ends are measured the way the renderer sets them

`measure_text` (and every lint check that counts lines) now follows how LibreOffice breaks CJK lines
under the deck default `hangingPunct="1"`, probed one mark at a time: in pure-CJK text one closing mark
(a full-width comma, full stop, enumeration comma, semicolon, colon, exclamation or question mark) hangs past the measure instead of wrapping; a closing bracket, or a second mark, takes
the character before it down; an opening bracket never ends a line. Checked against 122 rendered cases:
pure-CJK text now matches the render in 90 of 94 (was 25 of 94); text that mixes in Latin or digits keeps
the old conservative count (the renderer's autospace is not modelled). Found when a two-line Chinese title
read as three lines to lint. Korean wraps at spaces (a word wider than the whole line breaks between
syllables) and is now measured that way: on 60 rendered Korean cases the under-counts (the direction that
hides an overflow) fell from 11 to 0, and on 3,000 generated ones no count is lower than before. Hanging
follows the deck: a template that does not declare `hangingPunct="1"` is measured without it
(`deckkit.deck_hangs_punct`; `lint_layout` reads it from the deck it lints).

### Visual languages: four complete image-led looks

Picking a visual language now gives a whole finished deck. `scripts/visual_languages.py` offers four —
`editorial` (bleed photographs, serif display, pull quotes), `soft` (arch / ellipse / blob frames,
pastel ground, rounded cards), `collage` (tilted taped prints, heavy headlines, highlighter and
squiggles) and `storybook` (a watercolour series feathered into paper) — each with a palette whose text
inks pass contrast, system fonts that exist on macOS AND Windows by default (`fonts="mac"` unlocks
Mac-only faces), East-Asian faces chosen per SCRIPT (Han, kana, Hangul), a ground and card registered
with register_surface, and six page functions (cover, section, image_text, quote, data, closing) in a
landscape and a portrait layout. Text is flowed by measured height and refused — never truncated — when
it cannot fit; titles never end in a lone word or one or two CJK characters, and a title or quote with
clause punctuation breaks after its clauses ("Bring it broken. / Take it home working.", and the same at CJK
clause punctuation) when they fit. The direction preview shows
each language's bundled, labelled style sample, and a new gate on both runtimes blocks a recorded
language that was not applied. `sigs.py` lists the kit's page functions as `Kit.cover` … `Kit.closing`;
`visual_languages.py --gates <name>` prints the whole record, the language's palette hexes included;
ordinary pages started with `k.new_slide()` count as in the language. `k.runs()` sets digits in a lining
face wherever the language's face has old-style figures (Georgia), and the pages draw through it; a collage
numeral is outlined only when its face can draw every character (a Chinese, Japanese or Korean number, or a
machine without Impact, gets a text run — never tofu); a token wider than the column at the floor size is
refused, as are an `image_text` page without an image and an image list a page cannot place.

New general primitives: `display_type` (stacked headlines sized by REAL glyph width — measure_text
called a too-wide single word "one line" and the render broke it mid-word —, two-tone, and outlined
marks drawn as pictures because LibreOffice renders a native hollow run filled), `surfaces.grain_background`
(a tiled grain/paper ground in the slide background), `collage` (taped prints that never cover more than
a quarter of a neighbour or enter the text-safe rect) and `image_fx.feather`.

### Image-led decks: an art-directed image series

The image rule — plates only on the few slides that earn them — stays the default. A deck whose picked
direction is **image-led** (`design_plan.imagery: "series"`, Codex `design.imagery`) may now carry ONE
art-directed image series across most pages, the way the image-led "visual language" decks studied
on skillry.dev do. `scripts/image_series.py` checks the plan (`series.json`: an art direction, a
palette, a render mode, and per slot a frame, a subject, a meaning line, a referent and a people kind),
writes the prompts with the render mode and the no-text rule INSIDE each prompt, compares every
generated image with the key image (`qc`, with a contact sheet), and places each slot with its frame,
focus and alt text (`slot_picture`), tagging it `+gen.<slot>` through the shared shape-name composer.
`generate_images_codex.py` gains `--only <id>` (make the key image first and look at it) and
`--style-ref <key>` (every other image matches its look, not its subject); the metered
`generate_images_openai.py` gains the same two flags (the key image goes to the edits endpoint) and
sizes each slot from its aspect, and a Codex run that produces nothing now prints WHY, read from its
own session (an account on the FREE plan has no image tool). `image_series.py cutout` keys every
cut-out slot off the plan's own key colour with `image_fx.chroma_cutout` — despilling an edge band,
because the opaque mixed pixels of a soft edge carried a visible green outline — and refuses a
background that is not the key colour (a watercolour cut-out returned on cream paper lost its own
cream highlights when keyed anyway), not flat, a subject touching the frame edge, or a key that leaves
no subject. `check` also refuses a subject that names people under a non-person kind.

A new delivery gate, shared by `render_deck.py --gate-check` and `codex_delivery_gate.py`, reads the
tags from the saved file: it blocks a generated picture with no planned slot, an image-led deck with no
slot placed, a series image placed without `slot_picture` (recognised by its bytes), a misspelt
`imagery` value or an unreadable plan, and a generated person shown beside a credit line (a name
joined to a role), an attributed quote, or team / testimonial wording without a visible "fictional"
label. Checked against 18,133 ordinary English and Chinese lines, the credit-line rule blocks none but
the literal word "testimonials". Team members, customers, testimonials and
real people are never generated; a fictional persona is allowed only with its label. Every other deck
reads the gate as NOT CHECKED and behaves exactly as before.

### Editorial primitives, and rotated shapes measured where they paint

Both geometry gates read a rotated shape's UNROTATED frame. Measured on a probe deck: a correct
vertical margin label was a CRITICAL `OFF_CANVAS` at build time (so `strict=True` refused to save)
and a hard `OVERFLOW` after the render, while the same label laid through body copy produced no
finding in either gate. `scripts/rotgeom.py` is now the one definition of where a rotated shape
paints — exact at 90° multiples, with an exact intersection for tilted pairs — and both gates use
it, including `TEXT_OVER_MOTIF`, `TEXT_GRAZES_SHAPE` and `FOOTER BAND`; text still wraps in its
frame. A new render-time check catches rotated text laid across other text, which the column-based
`TEXT COLLISION` cannot see. Unrotated shapes measure exactly as before — checked on 126 real decks,
byte-identical findings.

🔴 A tilted shape is POSITIONED by where it paints and CLASSIFIED by its own size. The first cut
used a tilted shape's axis box for both, and an independent review found it wrong both ways on probe
and real decks: a thin rail at 9° became a "card" (false hard `TEXT PADDING`), a tilted kicker clear
of the body copy a CRITICAL `TEXT_OVERLAP`, while a 2° strike rule stopped being "thin", a tilted
motif bar became a "ground", and a vertical margin label stole the headline — silencing three checks.
Thin, card, ground, background and headline are now decided from the frame or the true area; text
padding is judged only between text and a card of the same orientation.

On that footing, the drawing vocabulary of image-led editorial decks:

- `picture(shape=…)`: ellipse, arch, snip, notch and blob masks — the test samples the LibreOffice
  render to prove the mask clips — plus `rotation=` and a crop `focus=`.
- `dk.mark()`: a native highlight behind chosen words that follows the wrap, CJK included. An ink
  under WCAG on its highlight is refused, and the contrast gate reads a highlight as that run's
  backing, so a hand-written pair is caught too.
- `scripts/ornaments.py`: squiggle, scribble, brush stroke, tape and scallop — native, editable, and
  tagged as motif so the budget and `TEXT_OVER_MOTIF` see them. `tape(..., holds=pic)` declares the
  one overlap it exists for, and refuses a print it does not touch; without `holds=` nothing is
  waived. `lint_deck` now reads an overlap declaration composed onto a motif, as `lint_layout`
  already did.
- `image_fx.sticker_outline`: a die-cut border grown from a cut-out's own alpha, on a canvas grown by
  the border so a tightly cropped subject keeps it at every edge; an opaque photo is refused, because
  outlining its frame would hand back a bordered rectangle.
- `frosted_panel`: real glass, blurred from exactly the picture region under the panel, with the ink
  judged on the glass's own pixels at the lightest wash that clears 4.5:1. A blur that comes out one
  flat colour is drawn as a box, by the same flatness rule `ASSET NOT USABLE` uses.

Follow-ups from the review's deferred list: `frosted_panel` reports the wash it used (`.alpha`) and
says so when it climbed past 0.65 (a tinted card, not glass), and its documented call centres the
text; `sticker_outline` refuses an image whose transparency is a speck (under 5%), not a cut-out;
`mark()` names a missing size or colour instead of crashing, and with `CJK_SPACING="spaced"` the seam
space after a marked word is no longer painted; the render-time text-on-image check leaves a fully
highlighted run to the highlight check — white on a navy highlight over a light photo was a hard
`TEXT ON IMAGE` at 1.46:1; a crossing pair of rotated labels is reported once; and `lint_deck` reads
an overlap declaration through deckkit's own reader rather than a copy of it. CI runs the motif pages
under a substituted face too, which found the radial key sitting on a ray.

`dk.decorative(shape, "<why>")`: a per-shape declaration that a mark is pure ornament, exempting it
from `NON-TEXT CONTRAST` (WCAG 1.4.11 exempts decoration). Chosen over a blanket exemption for every
ornament, which would let a meaningful mark through unread: the reason is required (language-fair
floor), every exemption is printed with it, and an undeclared pale mark is still held. It composes
with the motif, bleed, overlap and datum declarations in all 120 orders.

A second pass for generality and for agents other than Claude. Probing every primitive with inputs no
test had used found one silent corruption — a plain `(r, g, b)` tuple given to `mark()` was written
into the XML as `val="(212, 255, 58)"` — and a run of errors that named nothing the caller wrote. The
shared colour reader `_as_rgb` now accepts whole-number tuples and refuses anything that is not a
colour by saying so; `picture(focus=…)`, `mark()` sizes, ornament counts and `frosted_panel`'s
backdrop are checked with messages that name the argument; `sticker_outline` refuses an image with
no subject. An agent restricted to SKILL.md, the Codex runbook and `sigs.py` then built a deck with
all seven features: the gaps it hit are closed — `sigs.py --search` takes `a|b`, the helpers answer
to the words a builder types (mask, cutout, ornament), every one has a runnable `--example` the
smoke suite executes, the glass example reads the deck's own canvas size, and the Codex runbook
points at the editorial forms and at `decorative()` beside its a11y waiver.

## [5.6.0] — 2026-09-25

**The release about what a deck is asked to do in a room, and about "passed" that was not
"checked".** Three things a presenter relies on had no support or no check: fitting the time slot,
jumping to a backup slide during Q&A, and citing from the bibliography rather than from memory.
Each is now buildable and gated on both runtimes. The template-profile gate added in 5.5.0 turned
out to bind to one registered template in eleven; designed templates now fingerprint on colour,
and the recorded template is read first. Every run now ends with a coverage ledger that counts the
sections that bound and the ones that were NOT CHECKED, the delivered PDF keeps its alt text
(PDF/UA), and `--deliverables` also writes a speaker handout. Each piece was then audited on inputs
it was not built around, and the defects those audits found are fixed below.

**Three things a deck is asked to do in a real room, that this skill could not do or could not
check.** Each is a gate on both runtimes, each is NOT CHECKED until the author records the field,
and each says so out loud rather than passing quietly.

### The deck against the clock

The interview has always asked for the time budget — "for a talk, give me the time budget and I
will confirm the slide count" — and, measured by grep, nothing ever compared the built deck against
the answer: no words per minute, no per-slide budget, no duration of any kind anywhere in the repo.
`scripts/check_talk_time.py` estimates the spoken length from the SPEAKER NOTES only, because that
is what gets said out loud, and reports a BAND rather than a number: 130–150 words per minute for
Latin, 180–220 characters per minute for CJK. `OVER THE SLOT` blocks, with how many slides' worth of
speech to cut; `TIGHT`, `UNDER THE SLOT` and `ONE SLIDE EATS THE TALK` are notes. No recorded
budget, or notes on fewer than half the slides, is NOT CHECKED and says which — an estimate built
from a third of a talk is worse than none, because it reads like a whole one.

### A deck you can present FROM

`grep hlinkClick scripts/` found the string in one constant listing XML element order
(`_EA_FOLLOWERS`), and `click_action` in no file at all: this library could not make a deck jump. Every "backup slide" it
had ever built was reachable only by arrowing past everything in between, which is exactly why
prepared answers go unused. Now `deckkit.link` (shape → slide, shape/run → URL, with a scheme
allowlist — a link target usually comes from the untrusted material the deck was built from),
`deckkit.agenda(..., targets=[...])` (a contents page you can present from, and the
section-progress page a long deck repeats) and `deckkit.back_link` (the way back, refused rather
than half-wired). `scripts/check_qa_backup.py` reads the questions you recorded in `content.qa` and
checks the BUILT file's real slide actions: a backup slide nothing links to blocks, a slide number
the deck does not have blocks, and a backup you can reach but not leave is a note.

Two defects found by rendering the chip rather than by reading the code: a fixed 1.25in pill wrapped
"Back to agenda" through its own bottom edge, and the replacement priced a
four-character Chinese label exactly as wide as "Back", because a CJK glyph is full-width and the
chrome face is Latin. The width is now measured
per script, and a label too long for its canvas is refused rather than clamped over an unwrapped
caption.

### Citing from the .bib instead of from memory

`sources_page` rendered a list of strings and `source_note` a provenance line of strings; nothing in
this skill had ever read a bibliography, so every citation in every deck it built was typed by hand.
`scripts/citations.py` parses BibTeX (brace-matched, so a `{MRI}`-braced title is not truncated;
LaTeX accents resolved, including `{\'\i}`, with an unknown accent degrading to its base letter)
and derives BOTH the in-text marker and the reference line from the SAME entry — `numeric` or
`author-year`, with `etal=`/`amp=` so a Chinese deck writes its own particles for
"et al." and "&", unspaced, rather than putting English inside a Chinese sentence. 🔴 An entry with no
author, title or year is REFUSED, not printed with `n.d.`: under the never-invent floor a
plausible-looking citation is worse than a missing one, because nobody downstream can tell it from a
real one. `scripts/check_citations.py` then checks the built deck against the .bib —
`DANGLING MARKER`, `NOT IN THE LIST`, `NO SUCH ENTRY`, `INCOMPLETE ENTRY`, and `UNCITED` as a note —
reading full-width CJK markers too, and refusing a .bib path that resolves outside the deck folder.

`citations.reference_page` renders the list with every DOI clickable, and sets the deck's own
hyperlink colour through the new `deckkit.set_link_color`: a renderer paints a linked run in the
THEME's hlink colour whatever fill the run itself carries, so one references page came out half navy
and half Word-blue, decided by which entries happened to have a DOI.

### The audit of the three, on inputs they were not built around

Nine defects, each found by a probe rather than by a test that already passed.

**Citations.** Two papers by the same first author in the same year were BOTH `(Smith, 2020)` —
ambiguous to the reader and indistinguishable to the gate, so an uncited second paper read as
cited; `citations.suffixes()` now assigns the a/b letter in cited order, `reference_page` applies
it to marker and line alike, and a bare marker over two such entries is reported as
`AMBIGUOUS MARKER` rather than as a dangling one. A doubly-braced corporate author cited as
"W. H. Organization" — the braces are BibTeX saying the name is atomic, and they were stripped
before anything read them. `and others` credited an author literally named "others". A `Jr.`
suffix was taken for a given name. A key defined twice was silently resolved to one of the two,
now `DUPLICATE KEY`. A file that parses to zero entries said "no such entry" once per key, sending
the author after the keys instead of at the file; now `NOT A BIBLIOGRAPHY`, once.

**Talk time.** `[A-Za-z0-9]` scored Russian, Greek, Arabic and Devanagari at ZERO words — and a
slide with no scored load reads as a slide with no notes, so a fully-noted Cyrillic deck was
refused with "only 0 of 12 slides carry speaker notes". Any word-delimited script now counts.
Thai, Lao and Khmer are named and NOT CHECKED instead: they have no word spaces, are not CJK, and
no sourced rate for them exists here — the token count would come from where the combining marks
fall, which looks like an estimate and is not. A per-slide budget ("10 minutes each", and its
Chinese equivalent) read as the talk's length made a correctly sized deck look twelve times too
long; it is now read as no budget at all.

**Q&A backup.** `isinstance(True, int)` is True in Python, so a JSON `true` became slide 1 — a
real slide number, checked against a real deck, and wrong.

**And one no gate could see.** The author-year reference page set its marker in the gutter sized
for `[1]`, so `(Smith & van der Berg, 2020a)` wrapped inside half an inch and piled through the
three rows below it. Both lints passed, the citation gate reported clean, and every test was
green; only the rendered picture showed it. Author-year now has no gutter — its marker IS the
opening of the line — and the width check beside it raises rather than stacking.

### The registry gate that could bind to one template in eleven

`check_template_profile.py` exists because a template's `profile.md` was read by two producers and
by no check. Measured now: **10 of the 11 registered templates carry no contract block at all**, and
they are the reason — they ship a `style.py` and NO .pptx, so they have neither layout names nor a
canvas size, and the `match` fingerprint could not describe them. They are not built-in presets
either, so `check_style_applied` does not know them. A deck built from any of the ten was checked
against its template's look by nothing.

Designed templates now fingerprint on COLOUR. `scripts/derive_template_contract.py` writes each
contract FROM the template — the palette out of the style module's own constants (three dialects,
because the registry uses three), the faces out of its own assignments, the profile's backticked
hex tokens when there is no style module — and leaves out whatever it cannot derive. It refuses a
palette that is merely deckkit's defaults, which would match every stock deck ever built, and it
refuses to overwrite a contract that is already there.

🔴 **The check is structural, and the round number was wrong.** A first version asked for 60% of the
declared palette; a 4-slide deck built with modern-dark's own API paints 7 of its 11 colours, so
that floor would have fired on a correct deck one slide shorter. What a deck from a template cannot
avoid is its ground, its ink and at least one accent — so those are the finding and the rest is
reported as coverage.

🔴 **And the fingerprint alone cannot catch the failure that matters.** A deck that declared a
template and then built in stock colours has none of that template's colours, so it binds to
nothing and the gate says NOT CHECKED. The gate now reads the RECORDED template first
(`interview.picks` axis `template`) and falls back to the fingerprint: the same stock deck, bound
by name, is caught twice — `PALETTE OFF PROFILE` and `FONT OFF PROFILE`. An unrecognised name (a
user's own .pptx) falls back rather than failing the deck.

### Two questions the interview never asked

The Q&A-backup and citation gates read `content.qa` and `content.citations`, and Step 0 asked for
neither — `interview-protocol.md` contained the word "backup" zero times and "bibliography" zero
times. That file's own opening states the rule it was breaking: *an axis with no artifact demanding
it is an axis that goes unasked*. Both are now conditional asks — a deck the room can interrupt, a
deck that cites published work — and the content checkpoint echoes what was captured on a
`prepared:` line so the user can veto it before a slide exists. Both stay optional: the gates
report NOT CHECKED when nothing is recorded, which is right for a deck that has neither. The
failure being fixed is the other one, where nobody asks, nothing is recorded, and the gates are
silent forever while looking green.

### The audit of those two, again on inputs they were not built around

**The generator read one dialect family and fell back SILENTLY.** A style module declaring its
palette as `RGBColor(20, 24, 31)`, as a bare tuple, or as a list of hex strings yielded nothing —
and modern-dark ships `ACCENTS_HEX = [...]` today. `set_palette(font=…)`, which is how SKILL.md
itself tells a build to set faces, yielded no faces. Worse than the gaps: a template that HAS a
style module but declares colours in an unreadable shape was derived from its PROSE and reported
only as "from profile.md", which reads exactly like a template with no style module at all. All
four dialects are read now, and the fallback says both sources and flags the gap. (A 3-digit hex
is still NOT read — guessing which expansion was meant is the invention this generator exists to
avoid.) blueprint-tech's contract gained two real accent colours as a result.

**Two ways for the palette check to accuse a correct deck.** A deck grounded in a full-bleed
PICTURE paints no ground colour — blueprint-tech and nvidia-dark both ship hero images — and a deck
set entirely in THEME colours paints no explicit RGB at all. In both the reader cannot see the
ground; that is not the same as the build having ignored its template, and the first version could
not tell them apart. The check now reports what it could not measure, on both gate paths, and
still catches a deck that declares its colours and declares the wrong ones.

**Non-Claude support, measured.** The Codex evidence scaffold showed `picks` rows for `angle` and
`audience` only — no `template` row anywhere in the file — so a Codex run following its own
scaffold never recorded the template, and the record-based binding that catches "declared it, did
not build it" could never engage there. Both `--init` scaffolds now show the row. The Codex runbook
also had no mention of `derive_template_contract.py`, so an agent registering a template on that
runtime would leave it unverifiable forever; and the two conditional Step-0 asks had been added
only to `interview-protocol.md`, which that runbook does not route to — a question that lives only
in the file a runtime never reads is a question that runtime never asks. Both are in the runbook
now.

**Generality, checked across the whole registry rather than on the one template I tuned against.**
No two fingerprints are identical; one pair shares a single colour and binding needs both, so
neither steals the other's deck — verified by building one from each. Decks built from four
templates I never tested against bind to themselves and pass.

### "Passed" was not "checked", and the artifacts that leave the pipeline

**A coverage ledger, on both runtimes.** A gate that could not bind printed its own NOT-CHECKED
line and nothing counted them, so a run ended with "all hand-off gates pass — the deck may be
handed over" whether 24 sections bound or 15 did. Every run now ends with
`COVERAGE: N section(s) ran — X bound, Y NOT CHECKED`, one row per section and the reason it could
not bind. The rows are not failures — a section that does not apply to this deck is correctly
unchecked — but this release exists partly because three such gates were silent on every deck and
each was found by a person reading a transcript rather than by the tool.

**The delivered PDF was dropping every alt text.** Measured: `--convert-to pdf` exports a *tagged*
PDF — `/StructTreeRoot`, `/Marked true`, `/Lang` — carrying NOT ONE `/Alt` value, so every image
description the a11y gate demands stopped at the .pptx, in the one artifact that gets emailed.
The DELIVERED copy is now exported through LibreOffice's PDF/UA filter: `pdfuaid` is declared and
the descriptions are present.

🔴 It is a SEPARATE export, and the first version got that wrong. The filter went on the one export
that also feeds rasterization, on the evidence that the page pixmap hashed identically either way —
on one machine. CI disagreed: `CAPTION NOT ALIGNED`, a PIXEL check reading those PNGs, stopped
firing on a deck built to trip it, on a LibreOffice of a different version. "Byte-identical" was
true of one host and asserted of all of them. The render's PDF is a rasterization intermediate and
is exported exactly as before; the accessible copy is made at hand-off, where the artifact that
leaves is the one that matters. A LibreOffice that rejects the filter leaves the plain deliverable
in place and says the PDF will carry no alt text. WCAG 2.1 AA became the ADA Title II standard in April 2026, which is what makes this
a floor rather than a nicety for the decks this skill is used for.

**A speaker handout, which did not exist.** This skill requires speaker notes and reads them to
estimate the talk's length, then handed over a .pptx and a slide PDF in which the notes are
invisible — the artifact a presenter actually rehearses from was never produced. `--deliverables`
now also writes `<deck>-notes.pdf`: one page per slide, the slide above its own notes. A deck with
notes on no slide gets no handout rather than a run of empty pages, and says so.

### The audit of those three

**The ledger was module state and never reset.** A second gate pass in the same process — a test
harness, an agent importing the module, any embedding — inherited the first pass's rows and counted
its sections again, so one tally described two runs. It resets at the start of every pass. (What
was already right, and is now pinned: a gate that FAILED counts as bound, not as unchecked. It
looked and did not like what it saw, which is the opposite of not having looked.)

**Both new exporters raised instead of degrading.** `render_accessible_pdf` and `render_notes_pdf`
caught only a timeout, so a missing or unrunnable LibreOffice came back as a `FileNotFoundError`
out of a public function rather than as "no accessible copy". They now report and return None, and
the plain deliverable is left exactly where it was — verified by calling them with a soffice path
that does not exist.

**And the same non-Claude gap as last time, in a new place.** The Codex runbook named neither the
accessible PDF nor the speaker handout, so a hand-off on that runtime would park two files and
mention neither. Both are in the runbook now, and the SHARED hand-off checklist — which both
runtimes read — requires naming them in the note, along with the COVERAGE line rather than a bare
"all gates pass".

**Generality, checked on decks the work was not built around.** The PDF/UA export and the handout
both hold on a Chinese deck, a deck with no images at all, A4 portrait and 9:16 story surfaces —
tagged, UA-declared, one handout page per slide in every case, and the 9:16 handout was rendered
and looked at rather than counted.

### Also

- `references/navigation-and-qa.md` and `references/citations-and-bibliography.md`, both routed from
  the *Where things live* table and from the Step-1 content plan, where the audience brief's
  decision list is what tells you which questions need a backup slide.
- The Codex runbook's gate command block now says which command writes `lint-final.json`; it passed
  the file to the gate and never named its producer, and `--json` takes a PATH rather than printing
  to stdout.
- `sigs.py` covers the `citations` module, so `--example reference_page` hands back a runnable call
  and the smoke suite executes it.

## [5.5.0] — 2026-09-19

**The release about coverage that looked complete and was not.** A gate that runs is not a gate that
works, and most of this release is the difference. The template branch passed the whole pipeline on
a real institutional deck while three checks could not see the template's own paint. PRE-FLIGHT 10
read only the Latin font slot, so a Chinese deck whose Chinese face resolved nowhere printed "all 1
font(s) resolve locally: ['Calibri']". deckkit measured Heiti SC and PingFang SC, both installed, in
a stand-in with no CJK glyphs, at 60% of their true width. A purpose check matched `ct` inside
"action". Gate parity was green while a new gate could almost never read the Codex record. Each fix
below ships with a detector verified by putting the defect back.

### Added

- **Genre-required content: `scripts/purposes.py` and `scripts/check_purpose.py`, on both gate
  paths.** `design-by-purpose.md` described each genre's conventions and nothing checked them. Twelve
  of its thirteen genres now declare the sections their audience judges against, each derived from
  that page's own prose: grant (aims · feasibility · risk), committee (progress · plan · ask),
  journal club (attribution · critique), clinical case (presentation · investigations · management ·
  outcome), defense (contributions · limitations · future work), conference talk (contribution ·
  evidence · limitations), job talk (track record · research plan · fit), exec readout (the ask · the
  number · the risk), research meeting (what changed · open questions), work status (outcome · the
  ask), product pitch (positioning · benefits) and teaching (objectives · worked example · recap).
  Speaker notes count, Chinese synonyms are built in, and a section can be waived in writing. The
  thirteenth, webinar, is a delivery mode, not a genre: it is reported as NOT CHECKED with a request
  to record the genre, instead of carrying a guessed list.
- **Clinical and evidence-synthesis forms.** A search of the skill found no Kaplan–Meier, forest
  plot, CONSORT, Bland–Altman or ROC anywhere: it could style a clinical deck and could not draw one.
  `deckkit.consort_flow` enforces the participant arithmetic (each stage minus its documented
  exclusions must equal the next, or it raises with the sum spelled out); `designed_charts.forest_plot`
  puts ratios on a log axis, checks every interval contains its estimate and draws the pooled estimate
  as a diamond; `km_curve` computes a step from raw times and events, with censoring ticks and numbers
  at risk; `bland_altman` draws bias and 95% limits of agreement rather than a correlation;
  `roc_curve` keeps a square canvas and the chance diagonal and computes the AUC from raw labels. All
  five have runnable `sigs --example` scaffolds executed by the smoke suite, and the clinical ones say
  their numbers are placeholders.
- **`scripts/check_template_profile.py`: a registered template's `profile.md` must be obeyed, not
  merely available.** By grep it was read by two producers and by no check. A profile opts in with a
  `## Machine-checkable contract` block and binds by the deck's own fingerprint (layout names and
  canvas size), so a runtime that never recorded which template it used is still checked. A profile
  with no contract is NOT CHECKED, never clean.
- **`scripts/check_fonts_resolve.py`: the faces a deck names must resolve on the machine that
  measured it.** Reported on both gate paths and never blocking, because the machine doing the
  gating need not be the one that did the measuring, and deckkit's own defaults (Calibri, Consolas)
  ship with neither macOS nor Linux.
- **Schema reach: `tests/test_schema_reach.py` and `RECORD_FED` in `check_gate_parity`.** Parity
  compares gate FILES, and it was green while `check_purpose` could almost never bind on Codex: the
  Codex evidence scaffold has no `purpose` key anywhere. A gate fed by a record extraction must now
  be shown, behaviourally, to read both runtimes' real scaffolds.

### Changed

- 🔴 **The template branch: three holes every gate reported clean through**, all found on one real
  institutional template deck. Backing fill now resolves an inherited picture or gradient `<p:bg>`
  and brand furniture painted as SHAPES on the layout or master, with theme colours read through the
  master's `<p:clrMap>`, which is frequently not the identity. Both directions had been wrong:
  white-on-blue was reported as white-on-white, and dark text on a dark band passed silently. On two
  other template decks the fix was not tuned on, false positives went from 10 to 0 on each, while a
  deck with two genuine findings kept both.
- 🔴 **deckkit resolves a family by its font files' own name tables, and picks the face from the
  font's metadata.** matplotlib indexes one name per file, so a family registered anywhere else was
  invisible: `STHeiti Light.ttc` registers Heiti SC yet is indexed as "STHeiti", and PingFang lives in
  macOS's downloadable-asset store, which matplotlib never scans. Five shipped presets set
  `ea = "Heiti SC"`. Across all 459 families installed on the macOS machine this was measured on, the
  sweep went from 31 measured in a stand-in (20 of them CJK, including Hiragino Kaku Gothic ProN) and
  2 measured in another family's face, to 0 and 0; CJK text in Heiti SC and PingFang SC went from 60%
  of its true width to 100%. The face is chosen from the OS/2 weight, width and bold/italic flags in
  CSS weight-matching order, across every file of the family; the old style-NAME rule measured Hoefler
  Text in its Ornaments face and missed that Marker Felt's bold is called "Wide". Against the face
  LibreOffice actually embeds for the same runs, on 48 families whose faces are not simply Regular
  plus Bold, 49 of 78 runs agreed before and 67 of 78 agree now; the rest are LibreOffice's own
  choices (it sets regular Futura and Yu Gothic text in their Bold faces). The index is cached on
  disk, keyed on every font file's path, size and modification time, so one missing default face no
  longer costs every build a 0.5s scan.
- 🔴 **PRE-FLIGHT 10 and `check_fonts_resolve` read ONE face inventory.** Each character is credited
  to the face that actually draws it (East-Asian text from `<a:ea>`, complex scripts from `<a:cs>`,
  the rest from `<a:latin>`), following the run, paragraph, list style and theme, including an Office
  theme's per-script face chosen by the run's `lang`, and reading groups, table cells and fields. An
  English deck built with `EAFONT` set is no longer blamed for a CJK face that draws nothing, and the
  "N face(s) checked" count no longer includes every per-script face an Office theme declares (a
  one-face deck reported 33).
- **Purpose terms match at word starts.** Plain substring matching made three checks vacuous (`ct`
  inside "action", `fit` inside "benefit", `is a` inside "this is a summary"), and a product-pitch
  deck reported nothing missing at all. `check_purpose --selftest` now also checks the two reference
  files that restate the registry, since writing one of them out by hand got a genre name wrong.
- **The skill's prose is in English throughout.** Chinese remains only where it is the mechanism:
  the Chinese writing tics a critic must detect, literals the code matches, values written onto
  slides, phrases a user types, and measured specimens.
- **CJK faces on macOS, restated from measurement.** The documented warning that LibreOffice
  substitutes PingFang SC with a handwriting face did not reproduce: LibreOffice 26.2 embeds
  PingFangSC-Regular and PingFangSC-Semibold, the same faces deckkit now measures. Hiragino Sans GB
  stays the default because it ships in `/System/Library/Fonts` on every Mac. The `PINGFANG ON MACOS`
  lint warning fires only where PingFang does not resolve.
- **`codex-runtime.md` carries what a non-Claude runtime needs:** the twelve genres and their
  sections, and the fact that `use_platform_fonts()` moves only the Latin faces, so a CJK font finding
  is fixed by setting `EAFONT` to a CJK face that resolves.
- **`TEXT_OVERLAP` in the troubleshooting FAQ: do not dismiss it because the render looks clean.**
  LibreOffice wraps a no-wrap line at the box width anyway, for Latin and CJK alike, so the render
  shows two tidy lines where PowerPoint draws one line into its neighbour.

### Fixed

- **`km_curve` ended every curve at its last event.** A curve whose last subject was censored stopped
  in a bare vertical drop with its censor mark floating after it, the x-range was cut at the last
  event, and a group with no events drew nothing. The estimator now carries to the last follow-up.
  Its test had re-implemented the estimator and compared with `zip()`, which passes an empty ladder;
  it now asserts the real function and the plotted line data.
- **`wordmark()`'s CJK fallback could never fire.** It asked whether the font path was `None`, and
  `_font_file` returns a stand-in rather than `None`, so a CJK mark whose face did not resolve
  rendered as tofu.
- **The fonts check blocked every stock build on Linux** until shipped defaults became notes in the
  theme loop as well as the named-face loop; its tests now ask the machine which face resolves
  instead of naming one.
- **The lint fixture chose its face with a predicate that is always true,** so on Linux its PASS deck
  was laid out in Helvetica Neue and measured in DejaVu Sans, a width error of about 13.6%.
- **A test left fixture images in the working directory.** The in-process fixture now writes to a
  private directory.

### Security

From the ClawHub security audit of 5.4.0, each finding checked against this code:

- **Codex image generation: an untrusted prompt no longer reaches an approval-free sub-agent as
  instructions.** The prompt sits between markers carrying a per-job random token and is declared to
  be data; a prompt containing the marker words, a chat special token or a control character is
  refused before any generation. The sub-agent sees only a fixed work name, in a fresh empty directory
  that is its whole workspace, and the result is moved into place afterwards. Every output must be a
  bare image name inside `--out-dir` or the manifest's own folder; `../`, separators, a Unicode slash
  look-alike and symlinks out are refused, and one bad item stops the whole batch.
- **Only this job's Codex transcript is read.** The newest-file fallback could hand a slide a
  sibling job's picture when images were generated in parallel, which is the default, and the
  environment pointer it trusted named the parent session rather than the one that made the image.
  The transcript is now located by the exact thread id `codex exec --json` reports, and its first
  record must name the same id.
- **Unchanged and now declared:** `import deckkit` still installs a missing required package (opt
  out with `SLIDE_MAKER_NO_ENV_CHECK=1`), and the delivery gate still imports `surface_*.py` kits
  found beside the checked deck. `references/security-and-capabilities.md` now lists both. The
  audit's 28 "tool poisoning" findings compare each internal script with the skill-level
  description; every script carries its own docstring.

## [5.4.0] — 2026-09-13

**The release about instruments that were measuring the wrong thing.** Every defect in it has the
same shape: two things that were supposed to agree did not, and one of them reported clean. A
written-reason floor counted codepoints, so the same number meant twice the information in Chinese.
A cover-composition check measured the text BOX, so a flush-left title in a full-width frame scored
dead centre. A build-time footer check asked whether a card reached the footer row while the
render-time one asked whether text ink reached the reserved band — different questions, so the
cheap loop passed a deck the expensive loop failed. A batched gate report put its total in a header
that `tail` removes. The Codex scaffold omitted two fields the Codex gate requires. In each case
the rule already existed and the instrument could not see it, which is why every fix here ships
with a detector that was verified by planting the defect back.

### Added

- **`deckkit.disc()` — a circle.** `box(round=True)` is a rounded rectangle at every radius, and
  `r=d/2` is still a rounded rectangle, so the library could not draw a circle through any public
  helper while using `MSO_SHAPE.OVAL` seventeen times internally. Measured: a deck whose signature
  motif was a two-state ring shipped three rendered iterations with a green SQUARE in its place, with
  no exception and no lint code. Same fill/line grammar as `box`, top-left placement, `h=` for an
  ellipse, flattened so it carries no inherited theme shadow.
- **`deckkit.adopt(shape)` — the public escape hatch.** python-pptx leaves the theme `<p:style>` on a
  hand-added shape, so LibreOffice draws a drop shadow under it; the only cure was the private
  `_flat`, which an author finds by reading the source. Every primitive deckkit lacks arrives through
  `add_shape`, so this is contract rather than implementation.
- **`scripts/canon_probe.py` — the part of the presentation canon that CONVERTS into a measurement.**
  This skill cited Duarte, Minto, CRAP, Mayer, Gestalt and cognitive load, all in prose and none
  measured. Three were made mechanical, each calibrated on 29 delivered decks / 349 slides with zero
  measured false positives: `NOTES ECHO SLIDE` (Mayer's redundancy — notes that repeat the slide,
  caught by symmetric sameness OR by the fraction of the notes that is verbatim slide text, because
  the real failure lifts one or two LINES and scores only ~0.6 on the symmetric measure),
  `CATEGORY TITLE` (a bare `Overview` / `Überblick` / the Chinese and Japanese equivalents, across nine languages, with
  `Timeline`/`Roadmap` carved out because they name the artifact rather than the kind of page), and
  `CHART SAYS IT TWICE` (Tufte — data labels plus a value axis print the same number twice).
  🔴 Two more were tried and REJECTED BY THE DATA, recorded so "tried and it does not work" never
  reads as "nobody thought of it": judging a title declarative scores the SHARPEST titles lowest,
  because a good title re-words its takeaway on purpose; and Gestalt proximity failed four separate
  formulations because a .pptx records coordinates and no notion of which shapes belong together.
  The transferable rule is now in SKILL.md — a principle converts into a gate when its criterion is
  already IN the record, and stays a critic item when the gate would have to guess it.
- **`scripts/check_reason_width.py`** — no written-reason floor may be measured with `len()`.

### Changed

- 🔴 **Written-reason floors counted CODEPOINTS, so every one of them was twice as strict in
  Chinese.** Measured: `audience_brief` rejected an 11-codepoint Chinese brief (display width 22)
  against `MIN_TEXT = 12` while a 12-letter English phrase carrying a third as much passed.
  `written_reason.reason_width` had shipped months earlier and TWELVE sites across six modules never
  reached for it — two of them written the same day as a module that used it correctly. The guard is
  the deliverable, and its FIRST pattern was not a detector: it could not cross the inner `)` of
  `len(str(x.get("k") or "").strip())`, the form ten of the twelve sites used, and reported clean on
  the planted bug.
- 🔴 **The cover axis measured the text BOX, not the ink.** A full-width, left-aligned title centres
  at exactly 50% of the canvas while every glyph hugs the left margin, so a textbook LOW-LEFT cover
  was flagged as centred — and, symmetrically, a genuinely centred cover in an off-centre box passed.
  It now reads `deckkit._ink_rect`, and a fallback says `from_ink: false` so "measured" and "guessed"
  stop looking identical.
- 🔴 **`stat_row` sized its figure block with constants while `fig_size` was a parameter**, so a 44pt
  figure put the caption inside its own last line — at RENDER time only. The first fix used
  `measure_text` and still collided, because it lays out at line_h_factor 1.12 while the renderer
  uses 1.2; it now reads back `_ink_rect`, the same model the linter uses. `divider_c` added: the
  hardcoded `#DDDDDD` is 1.13:1 on a cream ground.
- 🔴 **Gate reports are batched, and now survive being read through `tail`.** All three paths number
  every line `[4/9]` and repeat the total after the list, and `render_deck.py --gate-check` flushes
  stdout before writing its failure block — under a pipe its 30 stderr lines of FAILURES came out
  ahead of 36 stdout `[gates]` lines, so `2>&1 | tail -20` showed nothing but informational chatter
  and NOT ONE failure. Independent checks INSIDE a gate section batch too (`_gate_step`): nine sites
  computed every fault and threw all but the first away, which cost one round-trip per field.
  Measured on one build: 2 faults reported per run before, 9 after, and eight hand-off runs where two
  would have done.
- 🔴 **The build-time footer check is now a superset of the render-time one.** They asked different
  questions — a CARD reaching the footer chrome row versus TEXT ink reaching the reserved band — so a
  low text block passed the cheap loop BY CONSTRUCTION and failed at render. Verified on real decks:
  every slide the render-time check flags is flagged at build time too, firing slightly earlier on
  purpose.
- 🔴 **`declare_delivery` now raises when called before `prs.save`,** and an `EDITED SINCE BUILD`
  mismatch READS THE BUILD SCRIPT's call order instead of asserting that somebody saved over the
  file. Its docstring said "call it beside the save"; `beside` reads as either side, and called first
  it records the previous build's hash on every run.
- 🔴 **`GROUND REPEAT` names every near neighbour with its distance and the threshold,** instead of
  one and a `break` — which made clearing it a search: measured, an author moved off one ground and
  landed inside the next deck's tolerance, three rounds to learn a constraint computable on the first.
- **The Codex `--init` scaffold shows `interview.picks` and `design.composition`,** two fields its own
  gate REQUIRES. Measured end to end: a run that filled the scaffold was blocked by both, having had
  no way to know they existed — the rule was bound on both runtimes and displayed on only one.
- **`deck_gates.py check` recognises a hand-typed record** and says so beside the findings. The
  template was always complete; nothing stopped an author from bypassing it, and a hand-typed record
  gets the field NAMES wrong (measured: `name` for `label`).
- **`motif_legend`'s default placement steps over occupied space** — it and `bottom_callout` both
  anchored to the bottom of `content_band`, so two defaults collided and the build died on
  TEXT_OVERLAP with nothing naming the cause. An explicit `y=` still wins.


## [5.3.0] — 2026-09-03

**The release about the frame, and about declarations that erased each other.** Two themes. The
first: the pipeline gated the comprehension of a SOURCE thoroughly and the FRAME not at all, so a
deck built for an audience could be written about the subject instead and pass every check — Step 1
now decides who the deck is FOR before it gathers anything, and the arc is scored on the recorded
goal before elegance. The second: four functions recorded decisions in the same field and
overwrote each other, which silently disabled the motif budget, two motif lints, and the
verification behind the icon waiver on every kit-built deck. Both were found by attacking shipped
work rather than re-reading it, and both are held by tests that check the property, not the words.

### Changed

- 🔴 **Four declarations shared one field and erased each other — `tag_motif`, `bleed_intent`,
  `overlap_intent` and `mark_datum` all wrote `shape.name` outright, so whichever ran last won.**
  An erased declaration reads exactly like one never made, so nothing reported it. Measured on a
  delivered deck whose entire design is a hand-drawn motif: its surface kit called `tag_motif` and
  then `overlap_intent` on every piece of furniture, and the saved file contained ZERO tagged motif
  shapes — MOTIF_BUDGET counted none, TEXT_OVER_MOTIF and MOTIF_UNEXPLAINED saw none, and the
  `icon_family: none — motif-dominant` waiver could not be verified against the file it made a
  claim about, on **every kit-built deck, not one**. The datum pair was worse: motif-then-datum
  erased the motif, and datum-then-motif produced `deckkit-motif-loud:bars:12.0` — a name that
  parses as a motif whose "reason" is the destroyed datum record. All four now write through ONE
  composer (`_compose_tag`) that parses the name back to a SET of declarations and re-renders it,
  so call order cannot matter — `tests/test_shape_declarations.py` holds all 24 orders, the
  single-declaration spellings byte-for-byte, the reason floor, and (by reading the source) that no
  family member assigns the name directly, because four careful call sites is exactly what was
  there when it broke.
- **The audience brief rejects its own counterfeit.** Attacked with the deck that motivated it: a
  brief whose `decisions` are all "understand X" rows passed untouched — comprehension goals are
  the SUBJECT brief wearing the field's clothes. `audience_brief.faults()` now rejects a brief
  where most rows open with a comprehension verb — the English set (understand, know, learn,
  appreciate, grasp) and its Chinese equivalents, so the check holds on a CJK deck too. A brief
  with a minority of such rows still passes.
- **The recorded goal and the winning arc's `serves_goal` are now displayed side by side** at
  `--gate-check` (and `arc_divergence.check(goal=…)` reports per-candidate `goal_echo`). Reported,
  never blocking — cross-language overlap is legitimately zero — because the measured failure was
  never an empty field: it was that nothing ever put the goal and the clause in one line of output.
- **Non-Claude coverage for the audience brief**: `agents/content-planner.md` opens with §0 (the
  brief comes before reading or searching; carried into §3's `serves_goal`), and
  `references/codex-runtime.md` documents the field beside `open_ledger` — the Codex gate already
  enforced it; now the prose an agent reads says so too.
- **The icon waiver's per-page nature is stated where plans are written** (SKILL.md icon rule):
  the category is a claim about PAGES verified against the built file, a deck-level reason may not
  cover pages it does not reach, and the honest outcome is usually icons where they do work nothing
  else on the page is doing — not zero, not everywhere.

- **Step 1 now decides WHO the deck is for and what they have to DECIDE, before it gathers
  anything — `content.audience_brief`.** The pipeline gated the comprehension of a SOURCE
  thoroughly and the FRAME not at all, so on a deck with no source the brief silently became a
  summary of the SUBJECT. 🔴 **Measured on a delivered deck:** the interview recorded `audience =
  people planning a trip` and `goal = they leave able to plan one`; Step 1 wrote a brief about the
  city, all three arc candidates were generated inside that frame, and the winner was picked
  because *"it is the only candidate whose organising idea also does the organising work … nothing
  is easier to remember a week later"* — a deck-quality test, with the recorded goal never used to
  score. The practical candidate was rejected for becoming *"the same list every travel site gives
  me"*, which for someone planning a trip IS the deliverable. What shipped was a thesis on an 1837
  land survey. The frame also aimed the RESEARCH — chain lengths and inscription years verified,
  daily cost and distances never asked for — and **every gate passed, twice, including a full
  render self-check.** The field takes `who` plus at least three `{decision, needs}` rows; the
  `needs` half is what does the aiming, and a decision without it gathers nothing. Contract in
  `scripts/audience_brief.py`, imported by `deck_gates.py`, `render_deck.py --gate-check` and
  `codex_delivery_gate.py`; the carve is written (`reference-only | external-deck | tiny-ask |
  user-waived`) and "the deck was hard to think about" is refused by name.
- **The arc competition is scored on the recorded goal BEFORE it is scored on elegance.** Every
  candidate now carries a `serves_goal` clause (`arc_divergence.py` requires it), and a set whose
  candidates serve the goal in the same words is reported as `same_goal` — that collapse is the
  field being satisfied rather than the competition being run. An arc chosen for being memorable
  and *then* checked against the goal is an arc chosen for being memorable.
- 🔴 **Why this needed new machinery when the rule already existed.** `checkpoint-convention.md`
  has carried the same lesson since the Paris deck — refuse the obvious PICTURE, never the obvious
  SUBJECT — but scoped to the auto-waiver's *delegated Step-0 picks*. The failing build ran a full
  interview and was therefore never inside that rule's scope. **A correct rule in the wrong scope
  is not a gate.** The rule is now restated in SKILL.md Step 1, where it binds on every deck, with
  the test for the ambiguous case: read the takeaway spine top to bottom, and if it reads as true
  statements ABOUT the subject rather than as answers to what the room must decide, the frame is
  wrong — and bolting the missing topic onto it fixes the symptom and keeps the frame.
  `tests/test_audience_brief.py` (18 assertions) holds all of it, including an AST check that all
  three gate paths import the one contract.

- **The Step-2 MATERIAL PROBE is now a floor on the Codex path too, and its contract lives in one
  module.** `render_deck.py --gate-check` has required the probe — one real page BUILT, rendered and
  LOOKED AT before the design plan's twenty declarations are written, plus the one sentence that is
  the whole test (*what would the SAFE version of this page have been?*) — while
  `codex_delivery_gate.py` **did not mention it at all**, so a Codex-verified deck skipped a Step-2
  floor entirely. That arm now exists, in this runtime's own idiom: the PNG is bound to a SHA-256 and
  to the final PPTX hash like every other proof here, it appears in the `--init` evidence skeleton
  beside `signature_proof`, and `references/codex-runtime.md` explains it. 🔴 `conservative` does NOT
  carve it, unlike the anchor proof — that one proves a *risk survived the build* and a deck that took
  none has nothing to prove; this one asks what the device is MADE of, and restraint is a material
  decision too.
  🔴 **The carve list, the waiver rules and the file key now live in `scripts/material_probe.py`**,
  imported by all three gates. Adding the Codex arm would have made a THIRD hand-written copy of the
  same four-word tuple — and the shared/Codex pair has already diverged once on exactly this kind of
  field: the anchor proof's file key was spelled `path` in one gate and `png` in the other, so a
  bridged run wrote what its own gate demanded and the other rejected it. That is what
  `anchor_proof.py` was created for, and this is the same lesson applied one field earlier. Both
  spellings are therefore the contract: `file_value()` reads `png` or `path`, tested in both
  directions (a `path` probe passes the shared pre-flight, a `png` probe passes the Codex gate),
  while a probe naming no file under either key is still caught. What stays LOCAL is the strictness
  of the artifact check — the shared path opens the PNG and refuses a flat one, the Codex path binds
  it to two hashes — because folding those together would weaken one to the weaker of the two.
  The module gets the two backstops `anchor_proof.py` has, because a four-word tuple is exactly the
  kind of thing a later refactor re-inlines as "obviously harmless": `tests/test_material_probe.py`
  asserts **by AST** that all three gates import it and that none keeps a private copy, and
  `references/maintenance-boundaries.md` carries the row saying what re-inlining would cost — the
  lossless check would score that refactor perfect while the property disappeared.

- **The staleness check no longer commits anything into the repo.** The first version shipped a
  generated `SKILL.sha256` beside the skill — which meant a tree hash that changes on EVERY commit,
  has to be regenerated by hand or by a CI step, and conflicts on every branch merge. It now asks
  GitHub for what it already stores: `git/trees/main:skills%2Fslide-maker?recursive=1` returns a
  blob SHA for every file, and a copy computes the same identity locally with
  `sha1("blob <len>\0" + bytes)` — verified equal to `git hash-object` — so **no artifact is
  generated, none can go stale, and the CI step that existed only to keep it fresh is gone**.
  🔴 **The comparison is deliberately ONE-DIRECTIONAL — does everything I HAVE match main?** An
  installer chooses what it copies (`npx skills add` lands ~55 files where the tree has ~193), so
  demanding an exact set would have reported "differs" on every correct install forever. Its honest
  limit follows from that and is stated in the module: a copy merely MISSING a file added after it
  was installed is not caught; every file it does have being current is what this can prove.
  The notice now NAMES the differing files (capped at three plus a count) — a bare "differs" leaves
  the reader no way to judge whether it matters. Unavailable is still not "current": a truncated
  tree, a rate-limit or an offline machine returns None and the check says nothing, and when the
  content comparison cannot be made it falls back to the old VERSION compare rather than going
  quiet. When the content agrees it does not fetch VERSION at all, so the common case is one call.
- **Audit of the batch above.** Attacked rather than re-read; three things worth recording.
  🔴 **SKILL.md Step 0.0 described the update prompt purely in terms of VERSIONS**, so a copy that
  reports `DIFFERS … at the same version` had no matching explanation anywhere an agent reads
  before asking the user — precisely the gap a non-Claude runtime falls into. Step 0.0 now names
  the `drift: "content"` case, says the three options are unchanged, and states the two things a
  hash cannot tell you: which direction the difference goes, and whether it is instead your own
  edits. A fork or a locally-patched install WILL report this every time; the notice and the prose
  both name `SLIDE_MAKER_NO_VERSION_CHECK=1` rather than letting it become a nag people learn to
  ignore.
  What the audit CONFIRMED rather than fixed, on the Codex path: `user-declined` is present on both
  runtimes; `notes="none"` needs nothing there because `lint_deck` reads `.deck-gates.json`
  whatever the runtime and `NO NOTES` is not in `STRICT_STATS`; and hand-edits are already covered
  more strongly than by the shared path's report — `codex_handoff_guard.py` REFUSES a hand-off
  whose final PPTX does not match its PASS receipt. Also checked: `declare_delivery` called before
  `prs.save()` records no hash rather than a wrong one (the gate then skips, which is the safe
  degradation), a deck built before this change has no recorded hash and is not punished for it,
  `--json` carries `drift`/`differing` for the update-prompt flow, and `local_blobs()` costs 0.06s
  over 192 files.
  One pre-existing asymmetry surfaced and is NOT fixed here: `material_probe` does not exist in
  `codex_delivery_gate.py` at all, so the Step-2 probe the shared gate enforces has never been a
  floor on the Codex path. That predates this batch and deserves its own change.


### Added

- **A copied install can finally tell it is not running what main has.** `check_version.py`
  compared `skills/slide-maker/VERSION`, which only moves on a RELEASE — so every commit between
  releases was invisible, which is precisely the development case. Tested directly: a copy whose
  `SKILL.md` had been truncated to 2,000 bytes of 278,400 — **99.3% of the skill gone** — passed
  `check_version.py --force` silently with exit 0, because its VERSION still read `5.2.0`. The real
  cost, in one session: the installed copy was three commits behind, the check said nothing, and a
  whole deck was built by a skill that did not contain rules the repo had already fixed and pushed;
  it was noticed only because someone happened to `ls` the install path.
  `scripts/skill_fingerprint.py` hashes the tree (paths included, so a rename or deletion moves it;
  caches, OS turds and the fingerprint file itself excluded), `SKILL.sha256` is committed beside the
  skill and says what main hashes to, and the copy shape compares its OWN content against that file.
  **Content first, and usually the only request** — if the trees agree the version necessarily does
  too. A CI step regenerates and fails on a stale fingerprint, because "remember to regenerate it"
  is exactly the habit this repo keeps proving does not hold. Every failure path stays silent: a
  fingerprint fetch that fails falls back to the old VERSION compare, and both unavailable returns
  None, so this can never be the reason a deck did not get built.

### Fixed

- **Three rules whose documented exception could not be recorded — so the record had to lie.**
  Each was hit in one session, and they share a shape.
  🔴 **`material_probe` had NO waiver arm** (`grep -c 'material_probe.*waiv'` → 0 in both gates)
  while SKILL.md says the probe is skipped on "a registered/provided template or a Mode-A mimic …
  or a 1-2 slide tiny ask". A deck on a registered template had to invent a probe artifact and
  write a note into its own record explaining that the gate and the prose disagreed. Both paths now
  take `{"waived": "<which template / mimic / how many slides>", "waived_category":
  "registered-template | provided-template | mode-a-mimic | tiny-ask"}`, share one carve
  vocabulary, and **refuse `conservative` by name** — Step 2 says restraint is a material decision
  too. A bare category with no written reason is refused as well.
  🔴 **`icon_none_category` could not say "the user asked for no icons".** The four values each make
  a claim about the DECK; a deck whose user had asked for no icons was filed `template-locked` — a
  different claim, and one the Codex gate VERIFIES against the built file, so the forced label can
  fail for the wrong reason too. `user-declined` added on both runtimes, with a test that they
  carry the same set.
  🔴 **`NO NOTES` had no recordable opt-out, though its twin does.** `builds="static"` exists so a
  user's decision stops reading as an omission; removing the spoken script is the same kind of
  decision and had nowhere to live, so the warning fired on every lint run forever and was waived
  by hand each time. `declare_delivery(..., notes="none")` records it and the warning stands down —
  **and says so**, so a silenced warning is visible rather than merely absent. 🔴 **The word budget
  is deliberately NOT raised**: the skill's position is that sentences belong in the notes, so a
  deck carrying them on the slides is a real tension worth still seeing, and moving the ceiling
  would use the tooling to endorse what the skill argues against.
- **Hand-edits to a delivered deck were invisible to every tool in the repo.**
  `handoff-and-iteration.md` documented the reconcile procedure the whole time and nothing ever
  said a reconcile was NEEDED. Measured: a user edited a delivered deck in PowerPoint and saved it
  beside the built one; it was found only because the folder had moved. `declare_delivery` now
  records the sha256 of what the build script saved, and `--gate-check` reports `EDITED SINCE
  BUILD` when the file no longer matches. It **reports and never blocks** — hand-editing a
  delivered deck is normal and the right response depends on intent; what was missing was any way
  to know. Its honest limit is documented too: it fires at the gate, not before a rebuild
  overwrites, so run `--gate-check` before regenerating a deck you have handed over.


### Added

- **The research progress deck: the arc it needs, the ledger that keeps it honest, and one geometry
  trap.** Four defects from a single delivered lab-meeting deck, none of which the pipeline could
  have caught.
  **The commonest lab deck there is had no ARC SHAPE.** *What we built · what it showed · why we are
  changing approach* was filed as `problem-turn-evidence` — whose evidence proves the NEW thing, so
  a planner following it puts the prior work's results AFTER the turn, which is exactly where they
  landed and where the user had to reorder them by hand. `method-pivot` names the shape and, more
  importantly, the three things it inverts: the retired approach's RESULTS come **before** the
  pivot, in the order the steps produced them; every step of the retired method carries **what it
  was FOR**, not only what it did (the purposes are what the pivot later contradicts); and the deck
  **ends on STATUS**, because the replacement's slide is not evidence and a deck that stops there
  implies a result it does not have. `design-by-purpose.md` → *Research meeting* carries the same
  three moves on the design side, plus the rule that **an enumerated step owes a result or an
  explicit "not yet reported"** — a later slide cannot argue from a measurement the deck never
  showed.
  🔴 **The OPEN ledger — a fidelity failure the never-invent rule structurally cannot see.** A slide
  asserted that extra respiratory bins helped the reconstruction while the source listed *"tests
  whether each bin helps"* as an open gate. The fact was really in the source; it was promoted from
  hypothesis to result — so the claim ledger verified it and waved it through, because the claim
  **is** traceable. `content.open_ledger` records every claim the SOURCE ITSELF marks as not yet
  established (future work · an open gate · "cannot establish" · a roadmap item · a TODO) with its
  locator, and **no row may reach a slide in the established voice**. `[]` is legitimate and records
  that the sweep happened: both `deck_gates.py check` and `render_deck.py --gate-check` block the
  missing KEY and never the count, the same way `form_reach` blocks the missing decision rather than
  the number. The content checkpoint gains an `open ledger:` line so the user sees the sweep before
  a slide is designed.
  🔴 **`measure_text` now takes `line_spacing=`, and it is the third member of a family `sigs.py`
  already documents.** `text()` accepted any `line_spacing`; `measure_text` assumed its own
  `line_h_factor` and nothing tied them together, so a height measured at the default and placed at
  1.16 reserved ~4% too little. Measured: a divider derived from that return was drawn straight
  through the last line of the block above it, and **both linters called the page clean** — the
  geometry they check is computed from the same short number. The CJK floor still binds after an
  explicit override, so a small spacing cannot push a CJK block under the pitch its script-aware
  default renders.
  Wired the way this repo makes a rule real: the shape in `arc_divergence._SHAPES`, the order it
  implies in `content-planner.md` §3, the design half in `design-by-purpose.md`, the field spec in
  `content-plan-spec.md`, the checkpoint line in `checkpoint-convention.md`, both gate paths, the
  contract in `sigs.py`, and `tests/test_research_pivot.py` over all of it. Adding a required field
  broke seven fixtures, which is the cost of a real gate; they share one constructor and it now
  carries the field.

### Fixed

- **Audit of the change above — three defects, one of them in the fix itself.**
  🔴 **`measure_text(line_spacing=)` was computing the wrong number.** `line_spacing` is an OOXML
  spcPct MULTIPLIER on the face's natural line height; the first version SUBSTITUTED it for
  `line_h_factor` instead of composing with it, so `line_spacing=1.16` bought 3.6% where the truth
  is 16%. That is optimistic in the one direction this module forbids — and it still looked like a
  fix, because 1.16 is larger than the 1.12 default, so the original defect went away. deckkit's own
  `callout` had the correct shape all along (`line_h_factor=_LINT_LINE_H * 1.2` beside
  `line_spacing=1.2`) and the new code did not match it. **The test had enshrined the wrong ratio**,
  which is how nobody would have noticed; it now asserts that 1.16 buys 16%. The CJK floor takes the
  larger of the requested spacing and `CJK_LS`, because the realistic drift is measuring tight and
  then placing at the default.
  🔴 **The Codex path had no binding at all.** `content.open_ledger` was enforced by
  `render_deck.py --gate-check` and `deck_gates.py check` and was absent from
  `codex_delivery_gate.py` — the exact asymmetry this repo has already drifted on twice, and on the
  runtime a non-Claude agent actually uses. It is now checked there, present in the Codex evidence
  SKELETON (a check with no scaffold is a field nobody can fill), and stated in
  `references/codex-runtime.md`, which that runtime reads before Step 2.
  **A non-Claude agent would have met the rule for the first time at HAND-OFF.** The field lived in
  `content-plan-spec.md` with two gates behind it, which satisfies the layering rule but discovers
  it after the deck is built — and this is a CONTENT-time artifact, so the fix is re-reading the
  source. SKILL.md Step 1 now names it beside the claim ledger (a sibling paragraph; the lossless
  check still accounts for 2466/2466 baseline lines). Both block messages also say that a deck with
  no source material writes `[]`.
  One thing the audit CONFIRMED rather than fixed: `arc_divergence.py --template` does print
  `method-pivot`, because that listing is generated from `_SHAPES` rather than hardcoded — but it
  prints it on **stderr** (stdout stays pipeable JSON), and the test that claimed to check it was
  reading stdout only. It now reads both streams.


### Added

- **The type question a lab room actually asks, and the font trap that voids the build's own
  evidence.** Asked for a lab-meeting deck, the pipeline set it in Avenir Next and the user
  corrected it — for a lab or conference setting, they said, the default should be Times New Roman
  or Calibri. Nothing was
  broken — the rule simply was not written anywhere. `design-by-purpose.md` gives every academic
  purpose a **Palette · Density · Layout · Icons · Signature** row and **no type row at all**, so
  the face was inherited from whatever the template profile happened to name, and a characterful
  designer sans reads as marketing in a room that spends its day in papers and posters. The four
  academic purposes (research meeting · conference talk · job talk · thesis defense) now carry a
  `Type:` line pointing at one shared **Type by register** note: Times New Roman for the serif
  register — display, body AND `EQ_MATHFONT`, so a formula looks like part of the argument rather
  than pasted into it — Calibri/Arial for a sans register, Courier New for mono.
  🔴 **The second half is the one with teeth, because it corrupts the build's own evidence.**
  Portability was only ever framed as *will the RECIPIENT have this font*. On macOS, Microsoft
  Office does not install Calibri, Cambria or Aptos system-wide — it carries them INSIDE its app
  folder (`/Applications/Microsoft PowerPoint.app/Contents/Resources/DFonts`). PowerPoint renders
  them; **LibreOffice — the render loop — and the width-measurement path cannot see them at all.**
  A deck set in Calibri on such a machine is laid out against a substitute's metrics, which
  silently voids every measure-never-hand-pick guarantee (`measure_text`, `vstack`,
  `bottom_callout`, `fit_text_size`), and is then "verified" at Step 5 against a render of a face
  nobody will see — with both linters green throughout, because neither knows which font got used.
  `preflight_check.py` item 10 used to answer that case with *"may be fine where the deck is
  presented"*: the wrong risk, stated reassuringly. It now scans the known app-bundle font
  directories and reports the two failures APART — a face that resolves NOWHERE keeps the old
  presenter-machine wording, a face that resolves only inside a bundle is told it laid out against
  a SUBSTITUTE, and when both are present both are said, so a bundled body font cannot swallow a
  genuinely missing math font. The family match is `stem.startswith(family)` and never the
  reverse, because `Cambria.ttc` must not answer for **`Cambria Math`** — measured on a machine
  with PowerPoint installed, Cambria, Cambria Bold and Cambria Italic were all present and
  **Cambria Math was not there at all**, so `EQ_MATHFONT = "Cambria Math"` would have tofu'd every
  formula on a deck whose author had every reason to believe Office guaranteed it.
  Wired the way this repo makes a rule real: the reason in `references/font-guidance.md` (both new
  sections), the trigger in `references/deck-setup.md` §Fonts — the file SKILL.md routes to before
  the first `set_palette` — the per-purpose default where the art director reads it, the check in
  `preflight_check.py`, and `tests/test_font_verifiability.py` holding all of it, including that
  the check stays QUIET on the face it recommends (a check that fires on its own advice is one
  authors learn to ignore).


### Added

- **A photo can now CARRY a page, as a component rather than a hand-roll — `deckkit.photo_backdrop`.**
  `references/image-generation.md` has named three placements for a content image for a long time —
  full-bleed background, side panel, inline figure — and the first of them was the only one with no
  component. Every part existed (`picture(fit="cover")`, `slide_background`, `scrim_overlay`,
  `photo_card`, `bottom_callout`) and the composition did not, so it was assembled by hand each time
  and the same three things went wrong: the panel landed where the picture was busiest, the ink was
  chosen by eye against a photograph instead of against the panel, and the panel was made
  translucent enough to look elegant and too translucent to read.
  The panel's position is MEASURED: `image_fx.quiet_region()` scores the image by local luminance
  variance, and the panel snaps to the clean architectural shape nearest that region — a left, right,
  top or lower band — so the words sit over the least informative part and the subject stays visible.
  It returns `(x, y, w, h, ink)` with the ink resolved against the panel, never against the
  photograph. 🔴 An alpha under **0.88 raises**, because a scrim only DIMS the image's linework and
  a title over a balustrade stays crossed by it (SKILL.md's render self-check has said so for a long
  time and nothing enforced it); `scrim_overlay` remains the component that means a deliberate wash.
  `alt=` is required, so a deck cannot acquire a blocking accessibility finding it would only meet
  at hand-off, and `credit=` places the attribution line inside the panel, which is where
  `check_image_provenance` looks for it.
  🔴 **And it says when NOT to use the panel.** An opaque block over a wide clean sky throws the sky
  away and keeps the clutter; `panel="none"` returns the safe rect with an ink chosen from the
  image's own measured luminance and lets the words sit on the photograph. The measurement can say
  where a picture is calmest and cannot say whether it is calm enough to write on — that is a look,
  and both the docstring and the routing row say so.
  Wired the way this repo makes a capability real rather than merely present: a row in
  `references/form-selection.md` (with the dose rule — a full-bleed plate under a bullet list is the
  oldest way to make a deck look designed and say less), a line in SKILL.md's inline component
  catalogue, its guarantee in `component_audit.FORM_GUARANTEE`, and a runnable `sigs.py --example`
  scaffold that the smoke suite EXECUTES against a fixture whose calm region is measurable.
  Two defects the RENDER found and the tests did not: the credit was placed on the photograph and
  coloured from the calm region's luminance, so a credit at the foot of a bright-sky picture was set
  in dark ink over dark buildings; and a side band on a portrait canvas left 1.9in of measure, which
  is a caption rather than a page — it now falls back to the horizontal band and says why.


## [5.2.0] — 2026-08-30

### Added

- **An INVENTED register can now be a KIT, with the same standing the 18 presets have.** Asked
  whether a bespoke register — one designed from the subject's own world — can carry a distinct
  STYLE rather than just components and a layout, the honest answer was no: its look was hand-built
  in the deck's own `style.py`, so NONE of the kit contracts reached it. No returned content rect,
  no loud-mark invariant, no canvas scaling, no ground-resolved ink, no never-invent rule on the
  chrome, and no gate that could see it — `check_style_applied.declared_preset` returns None for an
  invented look, so `check_register_guard` reported every bespoke deck as unchecked. Meanwhile
  `references/bespoke-registers.md`, the library of four registers proved on real decks, contained
  **zero lines of runnable code**: five prose fields each, which is the right way to teach a
  register and no way to build one.
  `register_surface.register(name, ground=…, card=…, forbids=…)` makes an invented register
  first-class. `forbids` is the part that matters most: what a register REFUSES is what separates it
  from a colourway, and `check_register_guard` now resolves a bespoke name out of the gates record
  and enforces the prohibitions that register declares — verified end to end on a gradient under a
  `ledger` deck. Registering under a preset's name is refused outright, because it would silently
  replace the gallery's look for every later deck that asked for that preset.
  `python3 scripts/register_surface.py --new "<name>"` scaffolds a kit with every contract already
  wired and a runnable three-page preview, so an author fills in furniture rather than re-deriving
  rules. `scripts/save_register.py` records the kit file beside the register at hand-off, so the
  next deck on that subject starts from the built look instead of from a description.
- **The four library registers ship as `scripts/bespoke_kits.py`** — `current` (a live electric bus
  crossing at a node), `transit-signage` (route colour · numbered roundel · buffer stop), `ledger`
  (a ruled account page whose balance rule closes or breaks) and `k-space` (acquired vs skipped
  sampling). Each states its own prohibitions and is checked against them. A motif that NEEDS
  distinct hues derives them instead of reusing the base palette's accents: rendered on `swiss`
  (whose accents are a single red), `current`'s two-colour crossing came out in ONE colour and
  `transit-signage`'s three routes came out as one route — which does not degrade the look, it
  deletes the idea. They are starting points for their family, not looks to paste; the kits paint
  the conduit and the junction and leave the end labels to the deck, because those name the two
  states and a kit that guessed them would be inventing.

- **The 18 presets now BUILD their look, not just their colourway — `scripts/register_surface.py`.**
  Asked whether a no-image-generation deck can actually reproduce these styles, the answer was
  measured rather than remembered: one identical page taken through all 18 presets and RENDERED
  came out as 18 pages differing only in ground colour, ink, accent, one font swap and a line
  weight. memphis had no colour bands and no scattered marks, bauhaus no oversized primitive,
  glassmorphism no glass, risograph no overprint, terminal no scanlines. `apply()` calls exactly
  four things — `set_palette`, `set_geometry`, `set_ground`, the font setters — and every preset's
  `surface` field describes the rest correctly, in prose, for an author to build by hand, which in
  practice meant nobody ever built it.
  A kit is three things: **`ground()`** paints the register's own furniture and RETURNS the content
  rect that is left, the way `title_bar()` returns its content top; **`card()`** gives the
  register's card FORM — a memphis banded card, a bauhaus hard square with a heavy keyline, a riso
  sticker with an offset plate, a frosted glass panel, a terminal output block — which is the half
  that makes the pages differ in SHAPE rather than in colour; and the **marks** (`halftone`,
  `starburst`, `boomerang`, `zigzag`, `tri`, `scanlines`, `color_band`) are public, so a bespoke
  register can borrow one.
  The returned rect is a contract with teeth: a kit that paints a loud mark into it RAISES. That is
  not hypothetical — the first render put a memphis triangle through a card corner and a bauhaus
  disc through the third card while the module's own docstring promised it could not happen, and
  the invariant caught both on the next run. Placement varies by page INDEX, never by a random
  number, so two builds of one deck stay byte-identical. **All 18 registers have a kit** — the
  first six (memphis · bauhaus · risograph · terminal · midcentury · glassmorphism) validated the
  architecture, the other twelve were built against the same `surface` prose, and each one's own
  `guard` shaped it: swiss's `card()` draws NO BOX (a swiss column is a hairline and a measure, and
  boxing it is how a deck claims swiss and looks like every other card deck), ink_wash's ground is
  the quietest in the file because its guard protects negative space, synthwave's LOUD grid horizon appears
  only on a cover or divider while content pages get the faint low-edge register its guard calls
  system rather than stamping, and blueprint's chrome never touches the ONE coral its guard reserves
  for the focal path. An unknown name raises rather than quietly handing back a plain page, and so
  does painting a surface before `presets.apply()` set the palette. Every kit is checked against `presets.FORBIDS` by
  `check_register_guard` in its own test, so a builder that violates the register it claims to
  build fails in CI rather than in a delivered deck. Both `--gate-check` and `codex_delivery_gate`
  NOTE a deck that declared a kitted register and used none of its surface.
- **`check_register_guard`'s backing rule now covers panels, not just cards.** A big primitive with
  ANYTHING substantial sitting on it — a chart, an image, an icon cluster, not only a text box — is
  furniture rather than a hero form, with a floor on how much of it is covered so a stray dot
  cannot launder a real primitive.

- **An invented register now OUTLIVES the deck folder — `scripts/save_register.py`.** The skill
  tells you to keep a look you designed, and `registry.py` could only ever *read*: grep found no
  script anywhere that wrote a register or a look-history line, so the mechanism was "remember to
  edit the markdown by hand", which is not a mechanism. Measured: the example library held **4**
  invented registers while one real user's look history named **9** that had shipped and been
  lost — recoverable only as a one-line title, never as the look. `save_register.py <deck-dir>`
  appends the register to `<registry root>/registers.md`, beside `taste.md`, on whatever runtime is
  hosting; nothing is re-described and nothing re-decided at hand-off, because every field is read
  back out of `.deck-gates.json` (the pick, the palette, the signature move, what the motif
  generates, which slides carry it) and joined to the colours `check_register_pixels` measured on
  the actual render. Preset decks are skipped — they are in the gallery already. It is **idempotent
  on a normalised name**, which is not pedantry: the gates record carries the English pick and the
  look history the human-typed one, so `Section Drawing` and the same name with a Chinese gloss
  appended are one register — comparing strings kept both on the first real run. `--from-history` recovers what a
  look history already names (7 on the author's own profile), `--list` shows the collection.
  `render_deck --gate-check` NOTES an unkept register at hand-off and never blocks: keeping one is
  the user's call about their own collection. Wired into the hand-off checklist's save-this-look
  offer, SKILL.md Step 2 (read the collection beside the preset gallery — not to reuse a look, but
  because a register that already made an argument about X visible is the best start for the next
  X), and `references/codex-runtime.md`, since a non-Claude runtime never reads `agents/`.

- **A declared register must be OBEYED, not merely paletted — `scripts/check_register_guard.py`.**
  Asked whether the 18 presets' styles actually survive without an image tool, the honest answer
  turned out to be no: the same page through all 18 `presets.apply()` calls produced 18 pages
  differing only in **ground colour, corner radius and rule weight**. memphis had none of its
  coloured header bands, bauhaus none of its primitives, glassmorphism no glass card — and on the
  dark registers the cards were still pale blue, because `set_palette` does not rebind `TINT`.
  `apply()` sets palette, geometry tokens and ground; every register's real look lives in its
  `surface` field, executed by the author reading it or not at all.
  Nothing measured the difference. `check_style_applied` verifies the CALL; `check_register_pixels`
  says in its own docstring that it judges COLOUR IDENTITY only. So "declare brutalist, ship its
  palette on rounded cards with soft shadows" cleared every gate — reported as "you call it using the template when it is only a colour
  pairing" (translated from the author's Chinese), verifiable and unverified.
  The new checker reads `presets.FORBIDS`, the machine-settleable half of each preset's own
  `guard`: **rounded** (swiss/brutalist/ink_wash/blueprint set radius=0 for exactly this reason) ·
  **gradient** · **soft-shadow** (`shadow.inherit` left True — the theme shadow a raw `add_shape()`
  forgets to switch off) · **proportional-face** (terminal is mono for EVERY run) · **confetti**
  (bauhaus's guard: one hero primitive, "never a confetti of shapes (that is memphis)").
  🔴 **Only 7 of 18 registers declare prohibitions, and that is the design.** "Photography carries
  ALL the colour", "no diagrams straight on the navy", "no title that isn't a full-sentence
  conclusion" are equally real rules in `guard` and none is decidable from the file without judging
  meaning — they stay prose, and the checker REPORTS which registers it could not check rather than
  letting silence read as a pass. A check that fired on lawful composition would teach the reflex
  to waive it, which is the failure this whole area is about.
  Wired into `render_deck --gate-check` (section `register_guard`) and `codex_delivery_gate.py`
  through the same module.

- **Decodability is measured, not asserted.** Three pieces of feedback from the first human reader
  of a deck this repo built — *"icons are something a deck must include, and this one has none"*, *"I could not
  understand the design of slides 1, 5, 10 and 12"*, *"what do those rules on the first page
  mean?"* (translated from the author's Chinese) — and every automated gate had passed the deck. One root
  cause under all three: **the skill could SAY a visual element was readable, and nothing checked
  whether the sentence was true.** Each fix turns a rule already written in prose into a measurement
  over the built file.
  - **`MOTIF_UNEXPLAINED_AT_FIRST_USE`** — SKILL.md says in as many words that "a reading that
    defers to a later slide is a FAILED test written as a passing sentence", and the check tested
    the opposite: a legend ANYWHERE cleared it. Measured: a loud motif debuted on a cover with
    nothing to read it by, the legend arrived four slides later, the deck passed, and the reader
    asked what it meant. The stranger test is now about first appearance.
  - **`UNNAMED_REPEATED_MARK`** — four or more near-identical marks on one page with no LABEL
    within reach. Such a group was invisible to every existing check: not text, not tagged as a
    motif, and trivially clearing contrast and overlap. Nine unlabelled rules shipped on a cover.
    A label is small and close; the first version asked only "is there text nearby" and a 28pt
    headline 0.22in away cleared them — a page title is not naming your diagram.
  - **The icon waiver's CATEGORY is verified against the built file.** The four classes were
    compared to a list of strings, so any of the four words cleared the gate. `motif-dominant` now
    requires a loud motif to actually exist, `tiny-deck` a deck of 1-2 slides, `template-locked` a
    real template (python-pptx ships eleven named layouts, so "has layout names" proved nothing and
    `blank_deck()` cleared it on the first try). `editorial-register` stays declared: it is a taste
    claim about a look, and inventing a measurement for it would be worse than admitting there is
    none. Measured: `motif-dominant` was accepted on a deck with no motif at all, and the reader's
    first note was that icons should be there.
  Wired into `agents/slide-design.md`, `references/codex-runtime.md` (a non-Claude runtime never
  reads `agents/`) and SKILL.md, with `tests/test_decodability.py` locking both directions of each.

- **The eight page ARCHITECTURES, as `deckkit.skeleton(slide, kind)`** — statement · split · island
  · dashboard · band · full_bleed · rail · gallery, returning named rects and painting nothing, like
  `columns()`. `lint_deck` has demanded ≥4 distinct skeletons (SKELETON VARIETY) on every 8+-slide
  deck for a long time, and the toolkit offered no way to make one: 190 helpers for what goes ON a
  page, none for how a page is COMPOSED, so every architecture was hand-rolled out of box+text, every
  deck, from zero. A required rule with no tool to meet it is the asymmetry SKILL.md's own
  enforcement invariant warns about. Verified where it counts: all eight register as **distinct
  skeletons to lint**, whose fingerprint is geometric — a set differing only in name would score as
  one and the helper would be decoration.
- **`scripts/plan_rhythm.py` — compose the sequence BEFORE building.** SKELETON VARIETY and LAYOUT
  SAMENESS both fire *after* the build, when varying the architecture means re-laying written pages,
  so it got decided one page at a time in the order the content arrived. This maps each slide's role
  to the architectures that suit it, rotates when a role's picks are already in the last two pages,
  and pushes `carried_by` slides toward architectures that can hold a signature move. Deterministic
  arithmetic — **~40ms, no model call, no round-trip**. Measured on identical content: **8 distinct
  skeletons planned against 2 improvised.** A proposal, not a verdict.
- **`scripts/composition_cues.py` — what a page LOOKS like, reported and never gated.** The seven
  cues an unsupervised slide-quality study validated against human ratings (arXiv 2508.19289;
  r ≈ 0.83, beating several commercial vision models), three of which were computed nowhere here.
  🔴 Reported rather than gated on purpose: a number that tracks taste across a corpus does not
  license a threshold on ONE deck — a quiet ink-wash register and a cluttered mess share a low
  colorfulness, and this skill protects the first. Its real output is the deck-wide RANGE per cue,
  because a FLAT range is what a single page's number cannot show: a deliberately dead deck that
  **linted perfectly clean** reported 6 of 7 cues flat. Reads renders already on disk — no extra
  render pass, ~0.6s for 14 pages.

  *Audit of this batch found the failure that matters most and it was not in the code.* All three
  tools shipped **orphaned**: one mention in SKILL.md and nothing else — 0 in `agents/slide-design.md`,
  which builds the rhythm map and was still being asked to compute the skeleton column by hand;
  0 in `references/codex-runtime.md`, which a non-Claude runtime reads instead of `agents/`, so for
  that runtime they did not exist at all; and 0 in `references/examples/`, which is precisely the
  lesson this repo already has on record — a capability that never enters the scaffolding is the
  same as one that was never added. All four are now wired, the example scaffold builds a real
  `gallery` page, and the suite ASSERTS the wiring so an orphan tool fails the build.
  Three more from the same audit:
  - **The planner contradicted a documented workflow rule.** `agents/slide-design.md` requires that
    when the direction gate chose a skeleton token, that skeleton is the rhythm map's PLURALITY —
    the user picked a composition from RENDERED options. The planner rotated evenly and would have
    silently overridden that pick. `--home <skeleton>` now makes it the visible default while both
    floors still hold, and `check()` reports a plan whose plurality is not the declared home.
  - **`skeleton()` returned NEGATIVE rects** on a division that cannot fit — 99 cells, a gap wider
    than the band, `weight` at 0 or 1, a tiny source band. python-pptx accepts those and renders
    garbage far from the cause, and `bento()`, its sibling, already raised on exactly this.
  - **A typo'd `--home` reached the plan**, proposing an architecture `deckkit.skeleton()` cannot
    build — the planner and the builder drifting apart, which this file's own selftest forbids.
  Verified across all nine registered canvases and both flips, CJK and unknown roles, 60-slide
  decks, and L/P/RGBA/4x3/corrupt renders.

  *Why this batch exists:* of twelve blocking gate sections, essentially one pushes upward —
  `agents/critic.md` calls its distinctiveness axis "the loop's ONE upward-pushing lens" and keeps
  it non-blocking. The floors had been raised four times in a row; the ceiling machinery had not
  moved. A deliberately dead deck linted clean, and this repo's own A0 poster passed every gate at
  one skeleton and 59% occupancy.

- **Accessibility is a FLOOR now, held identically on both runtimes.** `lint_deck.py` had computed
  MISSING ALT-TEXT, NO SLIDE TITLE, DUPLICATE SLIDE TITLES and READING ORDER for a long time and
  printed them as advisory `[warn]`s; measured by grep, **no gate on the shared path read any of
  them**, while the codex path held only the two WCAG contrast codes — so the same deck was
  accessible or not depending on which runtime shipped it. `render_deck.py --gate-check` gains an
  `a11y` section and `codex_delivery_gate.py` derives its `STRICT_WARNINGS` from the same
  constants, so the floor cannot drift between them.
  Only the **unambiguous** subset blocks (`A11Y_BLOCKING`). `NO SLIDE TITLE` stays advisory
  deliberately: lint's own message calls an off-canvas title "a sanctioned trick for statement
  slides", and measured on an ordinary well-built 11-slide deck it fired once — on the closing
  slide. A gate that fires on a deck built exactly to spec is not a floor, it is training for the
  waiver reflex.
- **Colour-vision simulation in `palette_audit.py`.** `deckkit.OKABE_ITO` had been recommended for
  years with nothing checking a palette, so the advice only helped whoever already remembered it.
  Contrast and CVD are different questions: two hues at different lightness always clear a ratio
  and can still be one colour to a dichromat. The bar is ABSOLUTE distance after simulation, not
  how much the pair changed — Okabe-Ito's worst red-green pair lands at 68 and the classic
  matplotlib red/green at 56, so any *ratio* cut sits in a 6-point gap that would flag the set this
  skill recommends. Deuteranopia/protanopia (~8% of men) and tritanopia (rarer than 1 in 10,000)
  are reported separately, because Okabe-Ito itself collides under tritanopia.
- **`deckkit.bento()`** — a modular grid of UNEQUAL tiles on one rhythm, the layout `columns()`
  could not make (it gives equal-weight strips; `weights=` varies width within one row). One
  gutter for the whole grid, because unequal gutters are what make a modular layout read as an
  accident, and it raises rather than silently dropping a tile that will not fit.
- **`deckkit.qr_panel()`** — a poster QR code with the three things a bare code is missing: a
  caption saying what it links to, the URL in PLAIN TEXT for the many people who photograph a
  poster instead of scanning it, and the 10:1 size rule (a code read from 5ft wants ~6in). It
  raises rather than drawing a placeholder when no encoder is available: a fake code looks finished
  and scans as nothing.
- **`PROPORTION` and `TEXT BLOCK` on printed boards** — the poster literature converges on ~20-25%
  text / 40-50% graphics and ~50-word blocks, because a board is read standing by someone deciding
  in seconds. This skill's own A0 board was **99% text by composed area** and cleared every check
  that existed. A panel drawn BEHIND text counts as a container, not a graphic (otherwise a bigger
  box buys a pass), and headline-sized runs are excluded as navigation rather than prose — counting
  the title penalised exactly the boards that size it correctly.
- **Landscape poster boards** were still missing after the last round: `poster_a0_land` /
  `poster_a1_land`.

- **`scripts/check_register_pixels.py` — the register a deck declares must reach its RENDERED
  PIXELS, and must not be a previous deck's.** SKILL.md named two rules that "survive no matter
  what" — never ship deckkit's default blue, never reuse the last deck's scheme — and scored
  neither. The nearest gate, `check_style_applied.py`, reads the build SCRIPT for a
  `presets.apply()` call, so it is skipped by definition on the **bespoke** registers this skill
  actively encourages, and a build that calls it and then hand-sets the tokens back passes there
  too. Measured on the deck this repo built in its own session: its entire terminal register was
  set by hand and nothing verified any of it landed. The new checker reads the deck's own PNGs and
  reports `STOCK REGISTER SHIPPED` · `DECLARED PALETTE ABSENT` · `GROUND REPEAT` ·
  `LAST DECK'S SCHEME`, wired into `render_deck.py --gate-check` (section `register_pixels`) and
  `codex_delivery_gate.py` through one shared module. Waive with
  `design_plan.register_pixels_waived`.
  Presence is measured per colour, deliberately NOT by area: on that same 15-page deck the
  signature accent covered 0.65% of its best page, so an area ranking called the deck's own
  palette absent. Colours genuinely absent measured 0.0000% and an antialiased blend 0.093%,
  which is where the threshold sits. The freshness half reads what `taste.md` actually records —
  8 of 10 look-history rows carry one hex, the canvas — because a check demanding two matching
  hexes could never fire on real data, and a gate that reports "fresh" forever is worse than none.
- **A0/A1 poster canvas, and `scripts/check_surface.py` to enforce every format's contract.**
  `formats.py` was producer-only: measured by grep, `import formats` appeared in two files and
  both write formats, so the safe zones, the `columns_ok` rule, the chrome policy and the density
  budget in `references/canvas-formats.md` were advisory by construction — on exactly the surfaces
  where the mistake is least recoverable. The new checker recovers the format from the BUILT canvas
  size and reports `SAFE ZONE` · `COLUMNS` · `DECK CHROME` · `TYPE FLOOR` · `FILL` ·
  `MISSING SECTION`, wired into both delivery paths (section `surface`).
  A conference poster is not a big slide: it is printed at actual size and read at ~5m / ~2m / ~1m,
  so `poster_a0` / `poster_a1` declare **absolute** point floors (A0: display ≥90 · section ≥36 ·
  body ≥24) rather than the canvas-relative rule, which on a 33in board would demand a ~45pt body
  while letting deckkit's 46pt cover cap ship a title nobody can read across a hall. They also
  declare a 55–90% fill range — a real A0 render covered 43% of its board, visibly half empty, and
  passed every gate that existed because lint's surface mode switches the density budgets off —
  and require **methods + limitations** as content: the billboard style that draws people in is
  the style that drops the two things a passer-by cannot reconstruct. Waive with
  `design_plan.surface_sections_waived`.

### Fixed

- **The direction the user PICKED was compared to nothing.** The branch-(c) gate renders four
  directions, the author clicks one, and the choice was recorded as a sentence on the design
  checkpoint's `direction gate:` line — and no check ever asked whether the deck that shipped was
  that direction. Reported by an author on a real deck: *"the B I picked is not the same as the final
  template"* (translated from the author's Chinese). The
  picked direction declared a **Georgia** display face and a **centred** cover; the deck shipped
  Helvetica Neue titles and a low-left cover, because `style.py` set `display=` and every title
  passed `dk.FONT` — the DISPLAY slot was declared and never read. Two neighbouring checks for the
  identical class had existed for a long time (`check_register_pixels`: a declared colour must
  reach the pixels; `check_style_applied`: a declared preset must be called), and the one thing the
  USER personally chose had none.
  `check_direction_applied.py` compares ground, accent presence, display and body faces, and
  `centred` vs `low-left`, and names skeleton and motif as NOT CHECKED rather than guessing at a
  judgement. A deviation is normal design — a freshness gate moves a ground, a contrast floor moves
  an accent — and is recorded per axis in `design_plan.direction_deviations`; an unrecorded one is
  the version the user cannot see. Run by both gate paths from one module, and verified as a
  subprocess, which is how the gate actually runs.
  Two bugs its own selftest caught before it shipped: an EXACT colour match measures 0, and
  `(_dist(...) or 999)` made a perfectly applied accent read as absent; and deriving the body face
  from the median run size called a two-run page's title the body.
- **Both new checks fired only for authors writing in ENGLISH.** Found by auditing them against
  inputs they were not built around, which is where each had a hole. The prose check counted words
  with `.split()`, so a 40-character Chinese motif description was ONE word and slipped through
  entirely — the same blindness as measuring CJK glyph widths with Latin metrics. And the pick was
  read with a regex anchored on `picked … of`, while `references/checkpoint-convention.md` says
  these lines follow the CONVERSATION language, so a deck whose record line is written in Chinese —
  a Chinese label, a Chinese pick-marker, then the direction's name — reported NOT CHECKED, which is the layering failure this repo keeps re-learning one file over. The pick is
  now found by matching a direction NAME in the line — language-independent — with a pick-marker
  (`picked` / `chose` / `selected` and their Chinese equivalents) breaking the tie when the line
  also names the losers,
  as the convention asks it to. A bare `B` still never resolves to `B2`.
- **A deck with no explicit typeface was passing the face axes in silence.** Runs that carry no
  `<a:latin>` inherit the theme's face, which is not the same as matching the picked one; the axes
  now report NOT CHECKED and name why, rather than reporting nothing.
- **A direction's motif fields were rendering the author's notes onto the sample tiles.**
  `cover_motif` / `ambient_motif` are raw HTML by design, so a bespoke register can draw its own
  signature — and nothing checked that what was supplied actually DREW anything. A sentence
  describing the motif appeared as literal text across all four previews, so the author chose a
  direction covered in the author's own notes. `directions_diversity.py` now reports prose in a
  drawing slot: a field with twelve or more words and no svg, shape element or box-making inline
  style. The description belongs in `note`, which the preview already shows.


- **A runtime with no choice UI now has a COMMAND that carries the interview axes, not a
  paragraph asking it to remember them.** `deck_gates.py interview <deck-dir> --lang en|zh` prints
  the four questions in the USER's language — SKILL.md tells every host to ask in that language and
  then shows only English, so the one example contradicted the rule — and `--set language=… …`
  records them. With no `--set` it lists what is still unanswered and exits 1, so it doubles as the
  pre-flight. A host with widgets has the axes carried by the widget; a plain-chat host had nothing
  carrying them, which is why this is a command.
- **The gate's own remedy command did not run as written.** It printed
  `deck_gates.py set <dir> interview.language="…"`, and `set` takes `path value`, not `path=value` —
  so the runtime that most needs the instruction got an argparse error. The regression now EXTRACTS
  the commands from the gate's failure text and executes them, because a gate that answers "how do
  I fix this" with something that does not run has not answered it.

- **The interview asked five questions and recorded three, and LANGUAGE was one of the two that
  vanished.** Checked against this skill's own delivered deck rather than against the docs: the
  `.deck-gates.json` carried `delivery`, `builds` and `content.slides` — and no answer for
  **language, density, length, goal, tone or audience**. The three that survived are exactly the
  three something downstream demanded (`declare_delivery`, the motion manifest, the content gate);
  the ones that evaporated are the ones nothing asked for. Language was never put to the user on
  that build and no artifact, lint or gate noticed. SKILL.md had already diagnosed this pattern —
  for deck LENGTH — and fixed it with a 🔴 line of prose, so the failure simply moved to the next
  unartifacted axis.
  There is a mechanical half as well: the interview is FIVE numbered lines and a choice UI takes
  FOUR questions per call, so "ask them in one batched call" truncates the fifth — which is the line
  language lives on. SKILL.md now says to send two calls, in layer 1, next to the block that gets
  copied.
  `interview.language`, `.density`, `.length` and `.goal` are now REQUIRED by `render_deck
  --gate-check` and by `codex_delivery_gate`, from one shared list (`deck_gates.INTERVIEW_AXES`) so
  the two gates cannot disagree about what an interview answers — the same single-source rule that
  ended the icon drift. 🔴 The field is the EXISTING top-level `interview`, not a new one: the codex
  path has required `interview.mode` / `.record` / `.length` all along and the shared path required
  nothing, which is the `content.slides` asymmetry one field over. `deck_gates.py --init` scaffolds
  the four (a capability that does not enter the skeleton is one the next deck rediscovers by
  failing a gate), the content checkpoint echoes them back on an `interview:` line so a wrong answer
  is caught before a slide exists, and the waiver is written like every other in this repo. Verified
  by running the gate over the very deck that shipped without them — it is held now.

- **A bespoke register's declared prohibitions were enforced in-process and NOWHERE ELSE.**
  Registration happens at import time; the gates run in a fresh process after the build. So the
  `forbids=` that had just been added — the thing that separates a register from a colourway —
  was checked only where the kit module happened to be imported, which at hand-off is never.
  Measured with a scaffolded kit forbidding gradients and a deck drawing one: caught in-process,
  and reported by the real gate as *"a bespoke look has no FORBIDS to check"*. A capability that
  exists in the library and not at hand-off is the shape this repo keeps re-learning, and an
  in-process assertion would have passed the whole time. `register_surface.load_kits()` imports the
  `surface_*.py` beside the deck, `check_register_guard` calls it on both runtimes, and a kit that
  fails to import produces a NOTE naming it rather than a silent "nothing to check" — unregistered
  and clean are different facts. Verified as a subprocess, which is the only way this could have
  been caught.
- **Both gates now say whether an INVENTED register has a kit at all.** Without one its look is
  hand-built and none of the contracts reach it — no content rect, no loud-mark invariant, no canvas
  scaling, no ground-resolved ink, nothing for the guard to enforce — and hand-off is the last cheap
  moment to hear that. The note names the exact `--new` command, and `save_register` now globs with
  `register_surface.KIT_GLOB` rather than a second copy of the pattern.
- Verified on a register the kits were not built around: a scaffolded `tide table` gets the content
  rect, the invariant, the palette-not-set error, all seven canvases, its own prohibition enforced
  by a fresh-process gate, and the kit file recorded by the write-back.

- **The surface kits were composed in inches, and inches do not travel.** A fixed 0.42in memphis
  triangle is 4.2% of the reference canvas's width and 1.3% of an A0 poster's — a format
  `formats.py` supports and `check_surface.py` gates — and bauhaus RAISED outright on portrait 9:16,
  because a `max()` floor on the leftover band pushed the content rect back over the very hero
  primitive it was protecting. Kits now compose in REFERENCE inches and scale to whatever canvas
  they are handed (marks, margins, line weights, chrome type and card internals alike), and bauhaus
  sizes its hero against the short side and takes the FOOT rather than a flank when the page has no
  room beside one. Seven canvases are held in the tests: 16:9 at both widths, 4:3, portrait, square,
  A0 and A1.
- **The kits' own chrome broke two of this skill's oldest rules.** `dk.MUTE` is tuned for a LIGHT
  canvas, and used flat across eighteen registers it measured **2.85:1** on blueprint's navy and
  2.93:1 on editorial_paper's cream — under the 3:1 floor that applies to text at any size, shipped
  on every page. `mute_for(GROUND)` exists for exactly this. And the furniture INVENTED things: an
  "M A I S O N" masthead (a brand the deck does not have), a "REV A" revision letter, an "MCM" year
  badge, a page number of index+11. That is the never-invent rule broken by the chrome rather than
  by the content, which is the harder half to notice. A test now holds the entire vocabulary a
  ground may say and requires every number to be the page's own index.
- **`lint_deck`'s TEXT PADDING treated a chop as a cramped card.** A plain `dk.seal()` on an
  otherwise empty slide reported it, so every `eastern_traditional` and `ink_wash` deck would carry
  the warning for using the device its own register prescribes. One or two glyphs in a near-square
  box is a stamp — `seal`, `year_badge`, `chip`, an icon badge — and the glyph is supposed to fill
  it. Padding still applies to a card holding a line of text, verified with a positive control.
- **`sigs.py` did not know the surface kits existed.** That lookup is where an agent finds out what
  is already built, and SKILL.md tells it a name matching NO helper means "you supply the geometry"
  — so asking for `halftone` or `starburst` actively instructed the author to hand-roll the thing
  that had just been added. `register_surface` is now a module it resolves.
- **Four registers were missing furniture their own `surface` spec names**: risograph's mono chrome,
  brutalist's big raw numeral, museum_memorial's midnight-navy GRADIENT ground, and midcentury's
  orbit. Found by reading each preset's spec against its builder rather than by looking at the
  render and liking it.

- **`check_register_guard` fired on a page built from nothing but deckkit helpers — 4 of the 7
  registers that declare prohibitions.** Found by building one ordinary page (`title_bar` + `box` +
  `text` + `callout`) under each register and running the checker, which is not what its fixtures
  did: every fixture shape was hand-made. Two causes. **(1)** `shadow.inherit` is True whenever a
  shape carries no explicit `<a:effectLst>` — the default state of every text box — and a text box
  has nothing to inherit FROM, because python-pptx writes no `<p:style>` effectRef for one. So four
  text boxes were reported as theme shadows under a message blaming "a raw `add_shape()`". The
  condition is now a live effect REFERENCE with no effect of its own, which is exactly what
  `add_shape()` leaves behind. **(2)** bauhaus called two ordinary side-by-side cards a confetti of
  oversized primitives: deckkit draws a card as a shape PLUS a separate text box, so the existing
  `has_text` exclusion never saw the pairing. A primitive with type set on it is a card, not a hero
  form. Both are locked by a FALSE-POSITIVE FLOOR in the selftest — an ordinary deckkit page must
  be clean under every forbidding register — and that test was verified to go red on a mutant with
  the fixes reverted. A gate that fires on a deck built exactly to spec is not a floor; it is
  training for the waiver reflex.
- **`save_register`'s duplicate test merged registers that merely share a prefix.** `Grid` and
  `Gridiron`, `Rail` and `Railyard`, `Ledger` and `Ledger Line` all came out as one register, and
  the loser disappeared silently under the words "already kept" — the exact loss the file exists to
  prevent, arriving through its own de-duplication. Identity is now by TOKEN, and a gloss has to
  announce itself: it is in the other script (a Chinese gloss after a Latin name) or it arrives
  after an annotation separator (`— the ledger`). A bare Latin word after a Latin name is a different name, and the tie breaks
  toward keeping two entries — a visible duplicate can be merged by the reader; a dropped register
  is gone.
- **The register keep-note existed only on the shared path, and only in codex prose.**
  `codex_delivery_gate.py` now prints it too, from the same module — the icon drift twice over was
  a rule that lived in prose on the codex side and therefore did not exist. It also compared names
  with `in`, so a collection holding that name plus its Chinese gloss was told to keep
  `Section Drawing` at every hand-off while the tool it pointed at answered "already kept".
- **`save_register` read only the registry root it writes to**, while `taste_file()` and
  `list_templates()` have always read across all of them — so a Codex host would have shown an
  empty collection and written a second copy of a register already kept under `~/.claude`. It also
  rewrote the file in place; it now writes temp-then-replace, because an interrupt while adding one
  line should not cost the whole collection. And `--from-history` silently skipped rows naming a
  bespoke look without quotes (`bespoke Section Drawing register`): those are now recovered, rows
  it still cannot read are REPORTED, and a capture that is only the noun (`bespoke register
  invented for…`) is rejected rather than kept as a stub.
- **A mis-shaped `.deck-gates.json` raised `AttributeError` out of `save_register`** instead of
  reporting — the same class that once took down a whole 16-section gate run, at the worst possible
  moment.

- **`presets.apply()` only ever re-themed three of the palette slots, so every register drew
  deckkit's own colours in the other four.** It passed `deep`, `slate` and `accents` — and BLUE,
  TEAL, MAGENTA and TINT are what **33 component signatures default to**. Measured: after
  `apply("terminal")`, a `callout()` on a black-and-phosphor deck came out with a `#E3004F` magenta
  rule on a `#EAF3FA` pale-blue panel. The remap machinery inside `set_palette` — which rewrites
  frozen signature defaults by id — was working perfectly the whole time; it was simply never told
  the register's colours. This is the mechanical half of why one page through all 18 presets came
  out looking like 18 colourways of one page.
  `apply()` now fills the semantic slots (MAGENTA is the highlight, BLUE the primary, TEAL the
  secondary; a register with fewer accents reuses its own rather than inventing a hue), and
  `set_palette` gained the `tint` parameter it was missing so the panel fill can be reached at all.
- **The panel fill is DERIVED, not hand-picked.** `presets.panel()` steps the register's ground 12%
  toward its ink, so a panel is in the register by construction and stays correct if a preset's
  colours are ever retuned — which eighteen hand-picked values would not. Verified across all 18:
  every panel separates from its ground, and every register's ink clears the 4.5:1 body floor on
  its own panel (lowest 8.8:1).


- **Two false positives in the new register-guard checker, both found on real pages rather than
  fixtures.** A large TITLE BLOCK was counted as an oversized primitive — a text box's `prstGeom`
  is `rect` like any square — so a bauhaus page carrying exactly one hero circle was reported as
  confetti; every fixture was text-free, which is precisely why they missed it. And the register
  was resolved by substring search, so a BESPOKE deck whose `style_pick` read "…beat
  blueprint-the-preset because…" was checked as `blueprint`: a substring cannot tell the register a
  deck DECLARES from the rival it says it BEAT. It now uses `check_style_applied.declared_preset`,
  which already owns that parse including the three-way confidence it needed for the
  generated-template branch — one parser, one answer.
- **Audit of the decodability batch — the same drift I had just fixed, one file over.**
  `codex_delivery_gate.py` kept its OWN hand-copied `ICON_NONE_CATEGORIES`, under a comment saying
  to keep it identical to the shared path's. So when the shared path learned to CHECK each category
  against the built file, the codex path went on comparing a string to a list, and a deck was
  `motif-dominant`-and-fine on one runtime and rejected on the other. Both now take the list AND
  the verifier from one source; the suite asserts it.
- **`UNNAMED_REPEATED_MARK` fired on two lawful compositions**, found by probing it against the
  shapes this toolkit itself builds — which matters more than usual, because a check that fires on
  lawful use is precisely the thing that teaches the waive reflex this batch is otherwise about.
  `backdrop_motif`'s texture was reported: a backdrop is faint by definition ("keep it near #EEE so
  it never fights body content" is its own docstring) and nobody is asked to read it, so texture is
  now separated by CONTRAST — anything under the 3:1 non-text floor belongs to `NON-TEXT CONTRAST`
  if it was meant to be read, and the two checks divide the space instead of both firing on a
  ground. And an isotype `unit_grid` was reported *while carrying its own caption*: dropping the
  pale cells from the group shrank its bounding box and pushed the label out of reach, so faint
  members now stay IN the group and only lose their vote on whether the group is texture.
- **A second, blunter icon rule was withdrawn the same day it was added.** "The waiver must name
  EVERY flagged slide" rejected a lawful `editorial-register` waiver that had named two of a dozen
  pages, and the defect this batch actually had — a category FALSE of the built file — is caught
  precisely by the category check. It reports the un-re-decided slides instead. A blunt rule that
  fires on lawful use is how a gate earns the reflex to waive it.
- **`smoke_deckkit.py` used the SHARED system temp directory** (`tempfile.gettempdir()`) for every
  fixture — the smoke image, the CSV, the scaffold assets, and the scaffolds' own `chdir` target —
  so two concurrent runs clobbered each other's files mid-read. Measured: three clean runs alone,
  then `picture(): image not found` while another run of the test tree was in flight. Now
  process-unique; four parallel runs pass. Nothing is more expensive to debug than a suite that
  fails only when something else is running.
- **`bento()` accepted `slide` and never read it** — caught by CI's `check_param_reach.py` after a
  green local run, because I had run the test suite without the rest of the CI steps. The parameter
  now does real work: it validates the grid rect against the canvas, so a grid placed past the edge
  is named once instead of surfacing as N off-canvas tiles the caller has already filled.
- **Audit of this batch — seven more, found by attacking it rather than re-reading it.**
  - **A mis-shaped `.deck-gates.json` crashed the whole gate run with a traceback.** Every gate
    read its record as `gates.get("x") or {}` and then called `.get()`, so `"a11y": "we don't need
    it"` — the shape a model writing the file by hand actually produces — raised AttributeError,
    which is not `_GateStop` and therefore escaped the section contract. Pre-existing and
    repo-wide; all 16 sites now route through one `_section()` that names the field.
  - **PROPORTION mislabelled every LABELLED GRAPHIC as prose**: a three-node flowchart scored 100%
    text and a results table 69%, so both were told to add figures they already were. Prose is what
    a reader has to READ — a run of six words or fewer is a label that rides with its graphic.
  - **The dark-ground finding over-reached.** The ink/drying/surcharge evidence is about
    wide-format poster printing, but the rule fired on A4 handouts too — a sixteenth of the ink,
    and a dark A4 leave-behind is a legitimate design. Scoped to >=300 sq in; below that it is a
    note.
  - **A light ground repeat on a printed board was unsatisfiable**: print advice leaves only pale
    stocks and every pale stock matches every other. Reported now, not held.
  - **`qr_panel`'s 5ft scan default was a poster assumption** — it demanded a 6in code on an A4
    page. The default now comes from the surface.
  - **The smoke suites failed on a legacy console** for a reason that was not their subject: they
    parse subprocess output, and the child's console-safe `?` substitution broke the parser. A
    Windows user checking their install would have been told the toolchain was broken. Machine-read
    subprocesses now force UTF-8, and 19 entry points that lacked the console guard have it —
    `smoke_deckkit.py`, `ingest.py` and `written_reason.py` were measured crashing outright.
  - `palette_audit.simulate()` is a public entry point, so a malformed colour now fails with a
    sentence rather than `invalid literal for int() with base 16`, and accepts `#RGB`.
  All 64 scripts now exit identically under UTF-8 and cp1252, asserted in the suite.
- **`qr_panel()` broke three of this repo's own floors, found by building a real A0 board with
  it** — every gate passed and the render showed the problems: it sized its caption from the CODE
  rather than the canvas (an 11pt URL under the 24pt printed body floor), it let a flush-to-the-
  margin placement run off the board (the caption sits BELOW the code; lint caught the overflow
  the gates could not), and it set the URL in `mute_for()` at 2.71:1 — under the 3:1 floor for text
  at any size, on the one line that exists as a fallback for people who photograph a poster instead
  of scanning it. All three now hold, and all three are regressions in the suite.
- 🔴 **A light ground repeat on a PRINTED board is reported, not blocked.** Print advice forbids a
  dark canvas, which leaves only pale stocks, and every pale stock is within tolerance of every
  other — so `GROUND REPEAT` was asking a board for something the medium cannot give. On a printed
  surface the repeat is noted and the freshness load moves to the accent and the type register,
  which is where a board can actually vary. Projected decks are unchanged.
- 🔴 **The freshness rule was steering printed posters DARK — a defect this session introduced two
  commits earlier.** `GROUND REPEAT` told a real A0 board its canvas repeated a recent deck and
  advised "move the VALUE (dark for a light run)", so the board was rebuilt dark. For a printed
  board that is the one direction print shops uniformly advise against: it burns ink, dries slowly
  and streaks, several university shops surcharge it, and light hairlines thin out because print
  resolution does not match the screen it was designed on. `check_register_pixels.py` had no notion
  of `chrome == "print"`. On a printed surface the repeat is still reported but the advice becomes
  paper warmth and accent hue, and a dark canvas is now its own finding
  (`DARK GROUND ON A PRINTED BOARD`). A projected deck is untouched — 8 of the 18 registers are
  dark.
- **An unreadable plan file silently switched the colour check off.** `.deck-gates.json` was read
  under `except ValueError`, so a `PermissionError` — which is what macOS's privacy layer over
  `~/Downloads` actually raises, hit live in this session — escaped past it and, because both
  callers wrap the module in try/except, became a silent "NOT CHECKED" for the whole deck. Same
  class as the corrupt-PNG bug fixed in the previous commit, different file.
- **Audit of the two gates above, against inputs they were not built on.** Six real defects, all
  found by attacking them rather than by re-reading them:
  - `DECK CHROME` was measuring GEOMETRY — a wide strip low on the card — and got both directions
    wrong: it fired on the `payoff/handle bottom` line `canvas-formats.md` PRESCRIBES for a rednote
    card, and it MISSED a real `deckkit.footer()`, whose tag and page number are two narrow shapes
    at opposite ends. Furniture is now identified by what it says (a page marker, slide count or
    date).
  - `COLUMNS` fired on a two-up stat pair. The documented pitfall is running copy split too narrow
    to read, so both blocks must now be tall and wide enough to BE columns.
  - **Landscape A0/A1 were unregistered**, and an unregistered canvas reports NOT CHECKED — which
    would have switched the whole contract off for half the posters printed. `poster_a0_land` /
    `poster_a1_land` carry the same floors, fill range and required sections.
  - A deck rendered in **greyscale** under a plan declaring a hue passed: with two declared colours
    and the near-black ground still matching, it scored 1 of 2 and cleared "fewer than half".
    `DECLARED HUES ABSENT` is now a separate rule — a ground and an ink are shared by half the
    world's decks, so the hues are the register.
  - **One unreadable PNG aborted the whole colour check.** Both callers wrap the module in
    try/except, so anything raised became "NOT CHECKED" for every page. It is now reported as
    `UNREADABLE RENDER` and the readable pages are still measured.
  - `FILL` claimed more than it measured. It counts the area COMMITTED to content blocks, which is
    all a PPTX can answer — measured on a real A0 board, 82% committed and **17% inked**. The
    wording is corrected, and where renders exist the inked share is now REPORTED beside it (with a
    wide gap named), deliberately without a threshold: two poster renders is not a calibration set,
    and `lint_deck.py`'s calibrated HOLLOW FILL is switched off in `--surface` mode, so on a board
    nobody was reporting either number.
  Also verified: the numpy-free fallback reaches the same verdict as the numpy path; L/P/RGBA
  renders all read correctly; a deck with no slides reports NOT CHECKED; and the codex-path
  functions were exercised on real decks rather than only wired.
- The new surface gate caught the repo's own portrait test fixture: `build_samey(portrait=True)` in
  `tests/test_critic_waiver_gate.py` laid a 3-up card grid on the 7.5×10 canvas that `formats.py`
  registers `columns_ok=False`. It now stacks — equally samey, and no longer a fixture that breaks
  a real rule and so trips whichever gate is added next, hiding the case it was written for.
- `references/user-taste.md` now requires the LOOK HISTORY row to carry the canvas **and accent
  hexes**, not prose. `check_register_pixels.py` can only score what the row records, and the real
  registry had 8 of 10 rows carrying a single hex.

## [5.1.0] — 2026-08-24

Everything in this release was found by RUNNING the skill, not by reading it: a full build —
15 slides, a direction gate, an invented register, sourced and generated imagery — produced the
image-provenance work, the loud motif tier, and then, on its own author, most of the fixes below.

> ### 🔴 ACTION REQUIRED — two gate fields became MANDATORY
> A deck whose `.deck-gates.json` predates this release will FAIL `render_deck.py --gate-check`
> (and `codex_delivery_gate.py`) until it records two new `design_plan` fields. Both take a named
> escape, so the fix is one line each:
>
> ```json
> "image_sources": ["slide <n> | <subject> | sourced — <origin> (<licence>)"]   or "n/a — <why>"
> "direction_gate": {"candidates": "directions.json", "picked": "<the one>"}    or "n/a — <carve>"
> ```
>
> They are required rather than optional for the reason this repo keeps re-learning: an optional
> field is not a detector. `scripts/deck_gates.py check <deck-dir>` reports both — and every other
> shape problem — in one pass, without opening the .pptx.

### Added

- **The sourced-photo pipeline became tools with a record.** `scripts/fetch_images.py`
  (Wikimedia Commons + Openverse, keyless, licence-filtered — `search` · `fetch` · `adopt` ·
  `ledger --tokens|--credits`) writes an `assets/**/sources.json` provenance ledger holding every
  QUERY and its outcome alongside every file's licence, author, attribution string and sha256.
  `scripts/image_qc.py` measures what a program can measure before a photo is placed — DPI at the
  PLANNED box, crop loss, softness, flat plates, letterbox bars, near-duplicates, a
  possible-watermark heuristic, set-level `MIXED TREATMENT`, and **EXIF rotation**, which this
  skill's own render loop ignores (measured) so a Commons photo lands sideways in a box sized for
  the wrong aspect with every gate green; `--contact-sheet` writes ONE labelled PNG + sha256 so
  looking costs a single Read. `scripts/check_image_provenance.py` holds each evidence token
  against that ledger and against the BUILT deck, and runs on BOTH gate paths.
- **`design_plan.image_sources`** — the per-image evidence tokens are now a required field on both
  runtimes, with the `n/a — <why>` escape the logo token already had. Two claims become checkable
  for the first time: a `searched, none found` rung must be backed by a RECORDED search (an
  `unreachable` network is refused as one — a blocked host is not evidence that no photo exists),
  and an attribution-required photo must be CREDITED ON A SLIDE.
- **Visual research for generated plates.** `image_prompts.py --facts` folds observed subject
  attributes — written after LOOKING at real reference photos — into each prompt as binding
  attributes. `generate_images_codex.py --ref-dir` stages matching references beside the
  generation and REQUIRES `--ref-intent` (`generic-concrete` · `stylized-illustration` ·
  `fallback-rung`), because a reference makes a fake accurate: measured, a staged photo of a real
  building produced a convincing fake photograph of it. For the two illustration intents a
  non-photographic RENDER MODE is injected INSIDE the verbatim image prompt, where the image tool
  can actually read it.
- **The LOUD motif tier.** `deckkit.motif_page(slide, kind, legend=…)` builds the page whose
  GEOMETRY is the motif from eight generative relations (`seam` · `conduit` · `strata` · `radial`
  · `lattice` · `orbit` · `aperture` · `terrace`), tagged loud so it spends exactly one budgeted
  appearance. `deckkit.motif_legend()` draws the key, and `MOTIF_UNEXPLAINED` reports a loud motif
  with no key anywhere — the STRANGER TEST, countable at last. `register_mark` gains six
  subject-world kinds (`seal` · `stitch` · `trace` · `contour` · `caliper` · `hatch`) beside the
  graphic-neutral five.
- **`scripts/deck_gates.py` — an emitter for the record every gate reads.** `init` writes a fully
  SHAPED skeleton, `set` edits one field by dotted path, `check` reports EVERY shape problem at
  once. The delivery gate deliberately stops at the first problem in a section (its later checks
  read what the earlier one validated), so a hand-typed record cost one round-trip per wrong
  SHAPE — measured at six on one real build (`boldness` written as `bold — because …`, then
  `signature_proof`, `material_probe`, `concept` as a string instead of `{chosen, rejected[]}`,
  `type_scale.body` under the legibility floor). Five of those six now collapse into one pass. It
  is a shape pre-flight and never the gate: it never opens the .pptx.
- **The DIRECTION competition is re-scored at hand-off**, the way the arc competition already was.
  `design_plan.direction_gate` carries the candidates and both gate paths run
  `directions_diversity.check()` over them. `directions_diversity.py` was a real detector nothing
  required anyone to run: on one build's first direction set it reports `TOO SIMILAR Brutalist vs
  Swiss (palette 37.9)` — caught by eye — and `NO BESPOKE DIRECTION`, which was not caught at all,
  because the "bespoke" candidate carried a palette, a cover and a skeleton but no `cover_motif`.
- **`deckkit.bleed_intent(shape, reason)`** — the per-shape, written-reason escape for a device
  that leaves the canvas ON PURPOSE. Three of `motif_page`'s eight kinds could not be saved by the
  standard build path at all, and the only previous escape was `lint_layout(strict=False)`, which
  switches `OFF_CANVAS` off for the whole deck. Undeclared still fails.
- **`deckkit.declare_delivery(..., builds="static")`** records the builds choice beside the
  delivery mode, so `NO BUILDS` stops firing on a deck that is static because the user chose that.
- **`scripts/_console.py`** — output that survives a console which cannot encode it.

### Fixed
- **A motif GROUND is no longer read as an object.** A painted colour field (a `motif_page`'s
  half-page register) is a canvas text is MEANT to sit on; only line-and-ring DEVICES can be
  crossed. Without the carve, `TEXT_OVER_MOTIF`, `OVERLAP`, `ESCAPES_CARD`, `FOOTER-ZONE` and
  `CROWDED` all fired on a correctly-composed loud motif page — six to eleven findings on a page
  holding two headlines and a key.
- `motif_legend` measures its text, places itself against `content_band`, fits the field it sits
  on, and takes its ink from the ground under it; `_is_motif` no longer counts the legend as
  another appearance of the device.

- **The whole toolchain died mid-report on a legacy code page** — the cmd/PowerShell default on the
  Python versions this repo pins, on a platform SKILL.md explicitly tells people to use. Measured
  with `PYTHONIOENCODING=cp1252`: `lint_deck.py` and `render_deck.py --gate-check` both exit 1 with
  a `UnicodeEncodeError` after printing part of their output, and `deck_gates.py check` dies on a
  🔴 *after* printing `shape clean`. A partial report plus a traceback reads as a broken deck when
  the deck was fine and the console could not print a tick. 30 CLI entry points now degrade an
  unencodable glyph to `?` and finish; a UTF-8 console is untouched.
- **Two paths were quietly Latin-only.** `fetch_images._safe_name` stripped everything outside
  `[A-Za-z0-9._-]`, so a Chinese campus name and a Japanese landmark name both became the bare fallback; and the credit
  check gated on `len(author) >= 4`, so a two-character Chinese personal name — complete as written — could not satisfy it and
  a correctly credited Chinese deck reported MISSING CREDIT. Weighting is now script-aware.
- **`motif_page` rendered an EMPTY page on a 9:16 canvas.** A shape rotates about its own CENTRE,
  not the point you place its left edge on, so every `radial` ray pivoted around its own midpoint
  and swung off the page — on 16:9 it still looked like a fan, which hid it. Rays are placed from
  their midpoint now, and every kind is tested on 16:9 · 4:3 · 1:1 · 9:16.
- **`presets.apply()` set a face it never checked exists** — `terminal` declares Consolas, absent
  on macOS, so every measurement in a FIXED-WIDTH register would have been taken in a proportional
  substitute. It warns now, once per face.
- **`RULE_THROUGH_TEXT` had no declaration** while both its siblings do, so a STRIKE-THROUGH — a
  rule crossing its own text, which is what the mark means — could not be built. `overlap_intent`
  waives the geometry there; the pixel checks still run and an undeclared crossing still fails.
- **The motif legend** measures its text, places itself against `content_band`, fits the field it
  sits on, and takes its ink from the ground under it.
- **`references/codex-runtime.md` documents the fields its own gate blocks on** — the image
  evidence tokens (step 3c), the direction competition (3b2) and the shape emitter (3a). Twice in
  this release a gate was taught to refuse something the Codex runbook never mentioned, which
  gives a non-Claude run a hard failure with no instruction anywhere.

## [5.0.0] — 2026-08-19

A design-intelligence milestone: the look is now chosen for the SUBJECT, the design plan is
built from rendered evidence rather than prose, and a deck can be held for being measurably
*safe*, not only measurably *same*. Several checkpoints and floors that were advisory prose
became gate artifacts, and every new contract is mirrored on the Codex delivery path.

### Added
- **Topic-adapted look selection.** `references/design-by-topic.md` — a topic-DOMAIN → apt-preset →
  **ANTI-PICK** map (adapted from `slides-to-video`'s style contest to the 18 presets), the guardrail
  vetoes, and a **CLICHÉ GUARD** (never reflex `dark_tech`/`synthwave` for "AI/tech", `terminal` for
  every dev deck). A required **`design_plan.style_pick`** field records the pick + the rival it beat +
  the domain cliché avoided, enforced on BOTH gate paths (`render_deck.py --gate-check` and
  `codex_delivery_gate.py`). `references/bespoke-registers.md` — a growing, open-ended library of
  verified invented registers to ADAPT, with a hand-off write-back. The whole contest — anti-pick,
  cliché guard, `style_pick` — extends to the **generate-a-template (image) branch** and governs the
  generated HERO's art-direction (no neon/HUD-for-AI hero), so preset, bespoke, and generated plates
  obey one topic-domain choice.
- **Direction-gate STRUCTURE gate** (`directions_diversity.py`): at most ONE motif-less colourway —
  the branch is 3 real styles (preset DNA and/or a bespoke register) + 1 colour-scheme option, closing
  the "the options were just different colours" set that passed every pairwise divergence test.
- **The Step-2 MATERIAL PROBE.** Step 2 opens by BUILDING one real signature slide in the invented
  register, rendering it, and looking — before any of the design plan is written; recorded as
  `design_plan.material_probe`.
- **Timidity counterweight.** A `TEMPLATE-BOUND` lint and a hand-off TIMIDITY gate — a deck can now be
  held for being measurably SAFE at a `bold`/`experimental` dial (the mirror of the sameness gates),
  measured on DRAWN AREA, with the same counterweight on the Codex path.
- **Icons are the DEFAULT on categorical content** — a HIGH-bar, classified waiver to skip, wired into
  the design gate and the Codex evidence record.
- `deckkit.loop_between` — an edge-docked U-loop between two blocks.

### Changed
- **The post-build REVIEW question moved to AFTER the first clean render** — an informed cost decision
  with the deck visible, not a blind one at Step 0; the actor-critic loop gained a LOOP BREAKER that
  binds (a numbers-only re-edit of a stuck slide is refused, not scolded).
- **Checkpoints and floors became gate ARTIFACTS, not prose.** Step 1's content checkpoint + arc
  competition, the **Step-2 design checkpoint on EVERY branch**, and the no-source web-research floors
  (`coverage:` / `lifecycle:` / `provenance:`) now land in `.deck-gates.json` / the Codex evidence file
  and are re-scored at hand-off; the render self-check and a tamper-proof critic record are artifacts too.
- **Step 0.0b ensures the toolchain up front** so a missing dependency surfaces before the build, not
  mid-critic; the hand-off gate reports every failure in one run; the fan-out (build-shape) decision is
  recorded.

### Fixed
- `CONNECTOR_IN_BOX` now catches centre-docked axis-aligned & elbow connectors.
- Portability pass so the release's contracts hold on Codex / Kimi / any host.

## [4.9.0] — 2026-08-15

### Added
- **The arc COMPETITION** — `scripts/arc_divergence.py`. The design side has rendered alternatives
  for years (the direction gate) while content DERIVED its arc from the primary goal and then
  recorded "which arc I chose and why": a reason written after the fact, against no alternative.
  The planner now returns 2–3 candidate arcs over one ledger and the script scores them on four
  axes, with an EFFORT check beside the divergence one — arcs collapse into one real candidate and
  two sketches, which a divergence check alone scores as a healthy set. The content checkpoint
  carries a required `arc gate:` line.
- **`HEADLINE_CROWDED`** (CRITICAL <0.06in / WARN <0.18in) — the gap between a slide's headline and
  the block under it. A title box sized for ONE line, with content placed below at a picked `y`,
  collides the moment the title wraps to TWO. Three existing checks each miss it for a specific
  reason: `TEXT_OVERLAP` needs the inks to CROSS and these graze, `RULE_THROUGH_TEXT` needs a rule
  to be crossed rather than approached, and `SLIVER_GAP` measures panel against panel. Measured on
  a delivered 12-slide deck: gaps of 0.01in, 0.05in and −0.12in, and `lint_layout` reported zero
  criticals. Scoped to the headline, and it honours `overlap_intent` — a declared composed overlap
  is a composition, not a collision.
- **`lint_deck.categorical_slides()`** — the peer-group detector (3+ short peers sharing a baseline
  across half the canvas: the shape of a category row) extracted from `render_deck` and now imported
  by both gate paths. One definition, copied by neither.
- **`DATUM SCALE` and `ASSET NOT USABLE` see inside groups**, via `_deep_shapes()` carrying a
  container id — a mis-scaled bar pair and a flat placeholder picture each became invisible the
  moment they were grouped, and composing related marks into one group is ordinary practice.
- **Chart geometry as a correctness requirement** (from an analysis of `hugohe3/ppt-master`): bar
  heights and sweep angles are neither structural nor caught by any validity rule.
- **The ANCHOR PROOF is three pages, not one** — `signature` · `complex` (the densest planned page)
  · `data` (the key data/conclusion page). One page only ever proved the aesthetic risk survived;
  the design that looks right on it can still fail to hold the deck's densest page, and the charts
  can still obey none of the palette and type decisions that were made against text.
- **The motif contract**: a derivation LADDER (`topic → core concepts → visual language → motif`,
  where skipping the middle rung is what produces industry stereotype), a GENERATIVITY triple
  (`motif generates:` — background · markers · one page whose geometry IS the motif), and a fourth
  STRANGER TEST tell — **one form, one meaning, deck-wide**. That last one is the failure a user hit
  twice: a device meaning one thing on the cover and another inside passes every per-page check and
  still leaves the reader asking what it means.
- **Speed tools that cut round-trips without cutting what a build looks at**: `deck_cycle.py`
  (build → lint, `--render` for the full loop), `dispatch_brief.py` (write the brief once, generate
  each dispatch), `slide_index.py` (slide → file:line on a fanned-out deck) and
  `roundtrip_budget.py` (measure a run's cost from the transcript rather than recalling it).
  Measured motivation: on one 12-page deck the deterministic pipeline is 9.1s and the session was
  88 minutes — computation was 0.2% of the cost.
- Three evals for blind spots the suite could not see, and `run_eval`'s `reference_reached`
  assertion, which is the only way to answer *was that reference actually read during the run*.

### Changed
- **Both gate paths now require the same evidence.** A field-by-field diff (rather than another
  read-through) found the Codex record missing `concept`, `palette` and any record of the CONTENT
  competition, while it bound the DESIGN one to a hashed `directions.html` — strict about the
  cheaper decision, silent about the costlier one. `content.arc`, `design.concept`,
  `design.palette`, `design.motif_generates` and `interview.length` are required on both.
  Four differences were NOT drift and are documented as deliberate: `form_ledger` and `icon_family`
  are covered by richer per-slide structures on the Codex side, its component-cluster check is the
  `form_reach` equivalent, and it has no critic-skip waiver at all.
- **The sameness composite reaches the Codex gate** — imported from `lint_deck.SAMENESS_CODES`, and
  ported as a COMPOSITE (≥4 distinct signals, ≥1 structural) rather than as more per-warning rows.
  Per-warning entries would have refused decks the shared path correctly ships.
- **The icon guard blocks instead of printing.** It exists because a deck once shipped with zero
  icons through every automated gate, and it answered that incident with a printed line and exit 0
  — the same outcome the incident had. Declared-but-absent is now fatal; the `icon_family: none`
  arm stays a print, because its detector over-counts by design.
- **The Codex icon check reads the FILE, not the run's own claim.** It keyed on
  `design.slides[].categorical`, so marking nothing categorical switched every icon check off.
  Measured on a delivered 12-slide Codex deck: 0 pictures, gate silent.
- **The interview asks the same questions without a choice UI.** The direct-question fallback had
  five numbered lines and none was deck LENGTH, while `interview-protocol.md` had carried "deck
  length is ALWAYS the user's choice" the whole time — a layer-2 rule with no layer-1 trigger fires
  only on the hosts that were already going to follow it. A choice UI carries the axes for you;
  plain text carries nothing, so the axes with no downstream artifact are the ones that vanish.
  `codex-runtime.md` gained a step 0 (it began at step 2, implying the interview is the compressible
  part), and `interview.length` is now a required field.
- The Codex evidence template shows **several slide rows** in `content.slides` and `design.slides`.
  `slide_count: 10` sat above a list containing exactly ONE row, and a template's example teaches
  louder than its numbers — observed result: decks arriving at one page when no length was given.
- `TEXT_GRAZES_SHAPE` names the AXIS. It fired on exactly the three bad slides of a delivered deck
  and then gave horizontal advice for a vertical fault, which is worse than silence.

### Fixed
- `arc_divergence` raised on any beat role outside a closed 12-entry list, while the file the
  planner reads while writing those roles calls that list "a vocabulary, not a straitjacket" — a
  planner following its own instructions could be hard-blocked.
- Five further defects from a self-audit of the same commit, and three silent degradations in the
  speed tools where each kept working and stopped being right — most notably a stage that RAN and
  found things being labelled identically to one that BROKE.

## [4.8.0] — 2026-08-11

### Added
- **`slide_background(slide, color)` — the page backdrop as a real `<p:bg>`** instead of a
  full-canvas rectangle, so the user cannot select, drag or delete it while editing the deck.
  The linter synthesises the same background record from `<p:bg>`, which is the load-bearing
  half: `_backing_fill`'s contract is "slide bg unknown → None" and every caller treats None as
  *skip*, so a naive version would have switched off contrast checking on every deck rather
  than reporting anything. Verified equivalent to the rect it replaces — build-time findings
  identical, render-time lint output byte-identical, rendered pixels equal at every sampled
  point (max channel delta 5/255, rasterizer dithering).
- `OOXML_SHAPE` now models `<p:cSld>` (`bg?, spTree, …`) as well as `CT_Slide`, so a `<p:bg>`
  appended after `<p:spTree>` or duplicated fails CRITICAL rather than reaching the user as
  PowerPoint's "needs repair".
- **`ICON CONTRAST`** — WCAG 1.4.11's 3:1 floor for recolored monochrome icons. The existing
  non-text check skips `pic`, and this skill's icons ARE pictures, so icon contrast had never
  been checked on any deck built here while icons are default-on for category-rich content. An
  icon is told from a photo without guessing: it must carry alpha (read from the header, so a
  photo costs no decode), and a recolored icon is one colour — measured, the dominant colour is
  99–100% of its opaque pixels against 0.0–0.1% for a photograph. Multicolour art is skipped
  rather than assigned an ink it does not have. Watermarks and motifs are exempt by their tag.
- **`RAGGED LEFT EDGE`** — two vertically stacked blocks starting 4–12px apart: too small to read
  as an indent, too large to look aligned. `REGISTRATION DRIFT`'s horizontal sibling, and both are
  now documented in the troubleshooting FAQ. Five guards keep it quiet on correct decks (nested
  labels, value labels trailing their own bars, unrelated elements, sub-perceptual slips, and any
  offset that recurs across slides — a repeated offset is a design decision).
- Codex: **`STRICT_WARNINGS`**, a remediate-or-waive tier for accessibility floors on the
  per-slide warning stream. The gate blocked on `error` findings and could waive `stats`
  warnings with nothing in between, so an objective floor on a per-slide warning could not be
  held to any bar. Waive with `{"kind": "a11y", "warning": "<CODE>", "reason": "…"}`.

### Fixed
- **Backgrounds resolve slide → layout → master**, the way OOXML does. Reading only the slide meant
  a deck built on the user's TEMPLATE — which states its canvas once on the master, not per page —
  resolved every run's backing colour to `None`, and `None` tells all 62 contrast callers to skip.
  Contrast checking was silently off for the whole template branch. An *inherited* background that
  cannot be resolved (python-pptx's default master carries a theme reference) deliberately stays
  unknown rather than becoming an "unknowable plate" record on every deck.
- `<p:bg>`'s colour is read from inside `<a:solidFill>`, not the first `<a:srgbClr>` anywhere under
  it — a legal `<a:effectLst>` declared first made a wheat-white canvas resolve as `#FF0000`.
- `RAGGED LEFT EDGE` no longer compares elements inside a group: a child's absolute x follows where
  its group was dropped, so it is not a decision about that child (`OVERLAP` already reasons this
  way).
- Codex: two of the seven `STRICT_STATS` names (`cjk_risk`, `color_envelope`) matched no output the
  linter can produce, so the gate believed it enforced them and could never fire. Corrected to
  `cjk_tight_leading` / `envelope_monoculture`, and the suite now asserts every name against the
  codes `lint_deck.py` really emits.

## [4.7.0] — 2026-08-09

Everything here was found the same way: by building a real 12-page Chinese deck end to end and
looking at what no gate caught, then by reading what other slide skills do that this one does
not. **Five of the seven fixes are for defects that passed every existing check** — which is the
only kind worth shipping a release for.

### The ruler was wrong on Chinese decks

- **CJK widths were short by ~46%.** `_ink_rect` took a run's face from `run.font.name`, which
  python-pptx reads out of `<a:latin>` — but a Chinese glyph renders from `<a:ea>`. So every
  geometry check on a Chinese deck (`TEXT_OVERLAP`, `OFF_CANVAS`, `ESCAPES_CARD`, `vstack`'s block
  heights) was scored in a Latin face: 27 full-width characters at 13pt measured **2.6181in
  against a true 4.8750in**. Its signature in practice is the worst kind — a page collides after
  a generous-looking margin was left, so the operator blames their own arithmetic. Resolved
  through the `_inherited_ea` chain `retrofit_ea` already walks, so all three agree by
  construction. A precision fix, not a loosened threshold: the delivered deck re-measures with no
  new findings.

### The rules the skill states are now followable

- **`content_band()` was unsafe against the deck's own chrome.** It returned a constant 1.15in —
  which is `title_bar()`'s bottom plus a gap, and only for a title with NO kicker. Add a kicker
  and the first content block landed 0.09in *inside* the title rule. That was shipping in this
  skill's own worked example, in the helper SKILL.md offers as the cure for hand-picked
  coordinates. It now measures tagged chrome; the no-kicker case still returns exactly 1.15, so
  decks that were correct are byte-identical.
- **New `chrome_band()`** for chrome this library did not draw — a deck with its own `style.py`,
  or `archetypes.py`, which builds direction-gate previews for style modules whose title geometry
  is unknown *by construction*. It opened content at a hand-picked y=1.55 for every direction;
  measured on a 34pt-title direction, chrome ends at 1.830, so the preview collided with its own
  title **on the slide a user approves a whole deck from**.
- **"Measure or anchor, never hand-pick a y" was unfollowable for every component that grows** —
  173 public callables, 4 `measure_*` helpers. Added `measure_table` · `measure_timeline` ·
  `measure_takeaway_rail` · `measure_chip` · `measure_modbox` · `measure_node`, and the last four
  are **enforced by their own component** (`h = max(h, measure_…)`, as `callout` has always
  enforced `measure_callout`), so one formula has two callers and cannot drift. Two live defects
  fell out: `takeaway_rail` had no height parameter and no return value and reserved a fixed
  2.0in, putting a long body's ink at y=5.45 — inside the footer band — with the lint clean; and
  `node`, the builder every hand-made diagram uses, sits under the 0.5in² threshold at ordinary
  flowchart sizes, so its label escaped by 0.55in above AND below with every gate green.

### Four checks for defect classes nothing could see

- **`OOXML_SHAPE`** (CRITICAL) — the slide part violates its own schema. **The only defect class
  where the file does not open at all**, and every other check here is structurally blind to it:
  they are geometric, pixel-based or semantic, and none asks whether the part is well-formed.
  Measured: two `Build(s)` on one slide left TWO `<p:timing>` elements — `save()` silent,
  LibreOffice happy, `lint_layout` clean, and `preflight_check.py` read the *duplicate* as **more**
  compliant. `anim.apply()` now refuses a second call outright and inserts in schema order.
  Deliberately not a full XSD validator: it asserts the cardinality and order of the elements this
  toolkit writes by hand, which is where its own bugs land.
- **`TEXT_GRAZES_SHAPE`** — a label's ink running into the bar/chip/node beside it. `TEXT_OVERLAP`
  measures text against **text**, so this was invisible, exactly as a motif was before
  `TEXT_OVER_MOTIF` — the difference being that nobody tags a bar. The discriminator is
  *containment*, not overlap, so a value printed inside its own bar stays silent. The message names
  the repair that actually works: move the label column's **edge**, derived from how far the mark
  can reach — shortening the string only moves the collision.
- **`WEIGHT MONOCULTURE`** `[stats]` — the deck puts its visual weight on the same side page after
  page. Ported from a published per-slide "visual imbalance" metric as a **deck-level share**
  instead, deliberately: an asymmetric page is what the taste protocol asks for, so a per-slide
  tolerance would fire on every deliberate composition. Not added to `SAMENESS_CODES` — that
  composite is calibrated, and a new code earns its place after being seen on real decks.
- **`overlap_intent` now means the same thing at both gates.** It always worked at build time and
  the render-time lint never read it, so a declared composition passed one gate and was refused by
  the other — a declaration one tool honours and another ignores teaches authors that declaring is
  pointless.

### Something that says whether the SKILL got better

- **`scripts/run_eval.py` + `evals/evals.json`.** All 20 suites asked whether the *code* works;
  nothing asked whether 2109 lines of SKILL.md, 35 references and 5 agents make the *deck* better,
  so every claim of improvement was an impression. `--score` reads an already-built deck and
  decides in ~1s with no model and no network (CI-able); producing the deck is the other half and
  is developer/nightly-only. Assertions are only what a program can be wrong about in one
  direction — including `no_unsourced_numbers` (the fidelity floor, mechanised) and
  `reference_reached`, which needs a transcript and is the only way to answer *was that reference
  actually read*. 🔴 A **skipped** assertion is never a pass. No taste scoring: reference-similarity
  rewards imitation and closed-form beauty composites fight this skill's own diversity gates, so
  both were examined and rejected.

### Also

- **`declare_delivery(OUT, mode)`** records the delivery mode in `.deck-gates.json`, which both
  `lint_deck.py` and `render_deck.py --gate-check` read. Measured on a delivered self-read deck:
  20 `[stats]` lines with no flag, 10 with `--selfread` — the ten were the ~40-word *presented*
  budget applied to a deck nobody speaks. A mode carried only in flags is a fact carried by memory.
- **The worked example is checked like a contract.** Whatever `build_example_generic.py`
  demonstrates is what gets written; it used `vstack` 0 times, `content_band` 0 times, `tag_motif`
  0 times and hand-picked 6 coordinates. `tests/test_scaffold_teaches.py` now parses it.
- `_chrome_bottom` reads the XML rather than building 11 shape proxies (886µs → 44µs).
- Cost of everything above, measured with a noise floor: **+52ms on a build+lint cycle = 1.7% of a
  build round** once the ~2.8s render is counted, and invisible against model round-trips.

## [4.6.0] — 2026-08-08

Everything below was found by building one real 14-page deck end to end and looking at the
pixels. Each item names what it measured, because the pattern that produced them is the point:
every one of these had already passed the build-time lint AND the render-time lint.

### Added
- **The signature motif now has a machine-readable existence, so its two contracts are
  checkable.** The skill has long asked for a named device with a stated meaning, a budget of ≤3
  LOUD appearances, a quiet register signature that MAY repeat on every page, and a `carried_by`
  clause. All of it was prose. Measured: a hand-rolled register signature offset each ring in x
  but **not in y**, drew three *interlocking* circles — a Venn diagram — and reached twelve pages
  before a human opened a PNG; a subtitle laid across the cover motif produced **zero** findings,
  because `TEXT_OVERLAP` measures text against TEXT and a motif is geometry; and nothing could say
  whether a deck's motif appeared 3 times or 11. **`deckkit.tag_motif(shape, loud=…)`** gives the
  device an identity (in the shape name, the idiom this file already uses for watermarks and
  declared overlaps), and **`register_mark(slide, kind, corner=…)`** draws the five common shapes
  correct-by-construction — `arcs` (concentric rings sharing ONE centre, so that bug is
  unrepresentable) · `rule` · `ticks` · `ordinal` · `grid`. Invention stays open: draw anything and
  tag it. Two new warns follow and could not exist without the tag — **`TEXT_OVER_MOTIF`** (declare
  a deliberate one with `overlap_intent`) and **`MOTIF_BUDGET`** (the quiet signature is excluded
  by design). An untagged deck is never punished for not using the vocabulary.
- **A run tuple's SEVENTH slot is the East-Asian face.** `text()` forwards it to `set_font(ea=)`;
  omitting it keeps the old behaviour exactly, which matters more than the feature — every
  component in the library builds 5- and 6-element tuples, and the suite asserts both shapes
  unchanged.
- **`ink_content`** — the occupancy union with hollow decoration removed — beside `ink_cov` rather
  than replacing it, because the existing bands were calibrated against the old number.

### Fixed
- 🔴 **On a Chinese deck the declared display face reached ZERO glyphs, and the documented call shape
  was the reason.** A run tuple carries one font slot, in position 6, and it writes `<a:latin>`;
  CJK glyphs render from `<a:ea>`, which takes `EAFONT`. So `(title, 40, INK, True, False,
  "Songti SC")` set the Latin face of a run whose Latin content is a stray acronym. This is the
  dangerous shape — the rule was **wrong**, not missing: the author follows the documentation and
  gets a silent no-op. Measured on a real build: 11 runs across 6 of 14 slides carried a face that
  reached not one of the characters it was chosen for, for the whole build, and the deck looked
  plausible only because `EADISPLAY` happened to hold the same face for the components that read
  it. Decided by pixels rather than by reading XML — swapping `EAFONT` moved 25,570 px of a
  rendered title while swapping the run tuple's font moved none of the CJK glyphs. Fixing the deck
  changed **150,901 px** across those six renders. **`CJK_FACE_UNREACHED`** makes the mistake
  audible.
- **A drawn container counted as content, so a page carrying one word read as half full.**
  Occupancy is a bounding-box union: one empty outlined rect with four characters inside measured
  **49% ink** — "full" by every density check here, and therefore exempt from `UNDERFILLED` too.
  **`HOLLOW FILL`** reports it, and its message is deliberately about the FORM, because every
  other warning in the file points at geometry.
- **Two faults a per-slide check structurally cannot see.** **`DUPLICATE_TEXT`** — the same string
  rendered by two separate shapes on one slide; measured causes were an ORPHANED copy of an
  earlier layout left by repeated patching (the tell: four consecutive coordinate edits appear to
  do nothing, because two layouts are running at once), a component's auto-label printed beside a
  hand-written one (one quantity, two roundings, on a deck whose whole proposition was
  traceability), and a name repeated in both a list and the diagram beneath it. And
  **`CHROME_SLOT_DRIFT`** — 11 source lines, 8 pinned to one slot and 3 placed wherever their
  page's last block ended, one of them rendering `as of <date>` *inside* a diagram box. The fix
  documented for the latter is never to nudge the strays: a slot each page applies by hand is not
  a contract.
- **Eight audit defects (D1–D8) closed, each wired to a gate.** The critic gate accepted
  `plan_audit: {}` with `contract_card_seen: true` and no probes while `agents/critic.md` told the
  critic that shape is rejected; a fifth waiver category existed in code and in no message, so two
  paths steered a loop that RAN toward `user-waived`; `rounds` was documented as machine-counted
  and is not; the redesign path was told the build-time geometry gate did not apply to it;
  `--mode=static` was documented and silently swallowed; and five render benchmarks were stale by
  ~4× with one inverted. Re-measured: a full 18-slide render is ~2.8 s, `--fast` on one changed
  slide ~2.3 s, a no-op round 0.07 s, and `--slides N` ~2.9 s — **`--slides` is not a speed flag**;
  a fixed ~2.5 s LibreOffice start dominates.
- **`CJK_NO_EA` had an unreachable remedy** ("set `EAFONT`"), since the lint runs at the END of a
  build and `EAFONT` is read only by `set_font()`. **`deckkit.retrofit_ea(prs, face)`** fixes the
  deck in hand — reaching groups, table cells, fields and chart text the check itself cannot see —
  and both the finding and the fix now resolve inheritance through the same `_inherited_ea`, so a
  supplied CJK template's own face is neither falsely flagged nor silently overwritten.

### Changed
- **The LibreOffice worker pool is gated on page WEIGHT, not page count.** A pool saves decode
  work, and decode cost tracks page weight: a text deck at 2.5–5.5 KB/page rasterises in 0.06 s
  while an image deck at 84.5 KB/page takes 0.47 s. Gating on count alone sent every text deck
  into the pool to save ~60 ms at a cost of ~70 ms in process starts — an optimization that ran
  and made the render **slower** (+2.1% measured). Its equivalence suite needed the same
  correction for a worse reason: with a text fixture its "parallel" render took the serial path
  and every byte-identity assertion compared serial to serial.
- **CI gains `workflow_dispatch:`.** A push that changed `ci.yml` produced no run at all, and with
  only event triggers an absent run is indistinguishable from a passing one — the same silent
  class these steps keep legislating against.


## [4.5.0] — 2026-08-04

### Added
- **The logo rule generalised from "is this deck ABOUT one org" to "does this deck NAME real
  entities".** A Codex-built deck on Australian higher education put all eight Go8 universities
  around a hub on one slide, each behind an identical generic blue square. The LOGO PRINCIPLE was
  not wrong — its multi-entity row already said a logo wall is right "when a slide's chosen form IS
  an ecosystem map" — but the `logo plan:` line was required only on a single-entity deck, so on a
  deck about a whole system the field was never written and nothing ever asked. A new **ROSTER row**
  scores per SLIDE rather than per deck, roster slides carry
  `entity marks: <N of M sourced | none — reason>`, and a generic placeholder glyph in a mark's slot
  is named unacceptable: it is decoration impersonating information, and plain type beats a shape
  that looks like it means something. Reconciled across all nine files that consume the field —
  including `check_design_contracts.py`, which now gates `entity marks:` as a 10th checkpoint field,
  and `review-rubrics.md`, whose finding definition previously made the defect unraiseable on any
  multi-org deck.
- **The version notice became a question.** yes / no / other, asked in a new `Step 0.0 — INITIALIZE`
  before the capability ledger and before the four interview questions, so the deck is built by the
  version the user chose rather than by whichever one happened to be installed. `other` is for a user
  with local changes: the skill shows what is theirs and what is incoming and resolves nothing.

### Fixed
- **`check_version.py` cached `dirty` for 24 hours** — so "your working tree is clean" could be a
  day-old reading, feeding the one decision that overwrites files. Only the remote fact is cached
  now; local git state is re-read every run.
- **One cache file served every install on the machine.** A symlinked dev checkout and an npx copy
  answered for each other, and the wrong answer is the dangerous one. Keyed per install path.
- **A Claude Code plugin install was classified `copy`** and told to run `npx skills add`, which
  installs a second competing copy beside it. It now reports `shape: plugin`.
- **A git checkout whose remote is not ours was classified `copy`** and told to overwrite itself.
  It now returns `foreign-git` and stays silent — not our remote, no standing to advise.

- **slide-maker now tells you when it is out of date.** `scripts/check_version.py` runs once at
  Step 0, prints ONE line if a newer version exists and nothing when current, and never pulls,
  blocks, or fails — every error path (offline, 404, corrupt cache, missing marker) exits 0,
  because a version notice that can break someone's deck is worse than no notice. Cached 24h, so
  the cost is one network call a day and ~5ms otherwise; opt out with
  `SLIDE_MAKER_NO_VERSION_CHECK=1`.
  - The blocker this had to clear first: `npx skills add` copies only `skills/slide-maker/`, so
    `plugin.json`, `marketplace.json` and `CHANGELOG.md` — every version marker the repo had —
    stay behind in the root. A copied install had **nothing on disk** saying which version it
    was, which made "tell the user an update exists" impossible for most users rather than
    merely hard. **`skills/slide-maker/VERSION`** is that marker; it ships with the skill.
  - Two install shapes, two questions: a git checkout gets `fetch` + `rev-list` and hears how
    many commits it is behind; a copy gets one GET of the raw `VERSION` and a semver compare.
  - **The CI version gate grew from two markers to four** (`scripts/check_versions.py`). This is
    not tidiness. The notice is SILENT when current, so a stale `VERSION` would tell every copied
    install it is up to date *forever*, with nothing anywhere reporting it — a failure that is
    invisible by construction is exactly the class that needs a gate rather than a line in a
    release checklist. **Bump `VERSION` with the other three or CI goes red.**
- README: a **"Keeping it up to date"** section, because the notice shipped pointing at a command
  the README had never explained. The npx and clone paths had no documented update route at all —
  only the plugin path did.

### Changed
- **The Codex adapter caught up with two gates that landed after it was written.**
  `codex-runtime.md` was last touched 2026-07-28 and contained the string `PRE-FLIGHT` **zero
  times** — while `SKILL.md` says "Codex only: after PRE-FLIGHT 12, follow
  `references/codex-runtime.md`", handing Codex off to a document that did not cover the thing it
  was handing off about. New runbook step 6 covers both mechanised checks the adapter had left to
  prose: **`palette_audit.py`** (the two-token rule is per-PAIR and a build touches dozens; one
  deck declared it in its design plan and then broke it four separate times) and
  **`preflight_check.py`** (including the Latin→full-width adjacency FAIL, which shipped on 5 of
  12 slides of a real deck and was caught only by a human at 5× zoom). The step states plainly
  that `codex_delivery_gate.py` does **not** check contrast today — naming a gap is not closing
  it, and pretending otherwise would be worse than the gap.
- **README corrected on two claims that 74 commits had overtaken.** Click builds were described as
  unconditional ("bullets are native PowerPoint click builds") when they are the user's opt-in
  choice and a static deck is a correct outcome; and the four rendered style directions were
  described as something you ask for ("Show me a few style directions first") when the direction
  gate runs BY DEFAULT on the design-from-scratch branch and now guarantees a bespoke register
  among the options — the README was underselling a shipped feature.
- **The direction gate now requires at least one BESPOKE register**, invented for the topic
  rather than picked from the 18 presets. `directions_diversity.py` exits 2 when no candidate
  carries its own `cover_motif`/`ambient_motif` — the only machine-visible difference between a
  register invented for this content and a preset with the serial number filed off. The
  requirement is to *offer* one, not to make it win, and it ships with a named escape recorded on
  the `direction gate:` line. Every passage stating the slot composition ("3 best-fit presets + 1
  colour scheme") was reconciled; the Q1(d) image-tool style gate is a different gate and is
  unchanged.
- **When the user provides material, the interview now asks whether to supplement it from the
  web**, pre-filled with the gaps you can already name. A provided source is where the gap is
  least visible: it is complete for its own purpose, not the deck's. Three answers (source only /
  named gaps only / free within a cap); a source-only deck may not be grounded from recall. The
  answer is a checked sub-field of the dispatch brief, so it cannot go missing silently.
- **`TEXT_OVERLAP` now names the mixed-size cause.** A paragraph's ink is measured at its largest
  run size, so a 38pt number inline with 10.5pt CJK scores as multi-line 38pt text and collides
  with whatever is below. The finding now says so and prescribes the fix (one type size per
  block). The conservative measurement is deliberately KEPT: suppressing it was tried and measured
  unsafe — a box sized to the exact per-run sum still wrapped in a real render, and an
  11-boundary CJK/Latin line still wrapped at +20% width, because neither width model here
  accounts for the renderer's boundary spacing.
- `sigs.py` gains seven call-shape contracts observed failing on a real build: one type size per
  paragraph · a component owns its axis (a hand-derived overlay put a parity line on the wrong
  side of its own data) · `highlight` selects a series, `emphasize` selects a bar · bar charts
  plot the first category at the bottom · `source_note` lifts into content on a full page ·
  colour tokens are scoped to their ground · hand-made shapes keep the theme shadow.

### Fixed
- `scripts/smoke_directions.py` is now **in CI**. It was not wired in, and its divergence
  assertions were coupled to a process exit code that a second gate redefined — they now assert
  on the `flagged` field directly, and the bespoke gate is asserted on its own terms.

## [4.4.0] — 2026-08-03

**Two behaviour changes to know about before upgrading.** (1) **Section fan-out now starts at ~9
slides, not 15+.** A 9–14 slide deck that used to be written by one author is now authored by
parallel section agents against a locked design plan and shared `style.py`. The old threshold was
reasoned on TOKEN cost, where one author genuinely wins because nothing is duplicated; wall clock
was never on the scale, and the build step measured 40–71% of all model-active minutes. Fanning out
the BUILD deliberately does **not** escalate the REVIEW shape — the sectioned critic panel still
belongs to a genuinely large deck (~15+), because coupling them would add critics to every
mid-sized deck. (2) **`render_deck.py` now rejects an unrecognised flag** instead of resolving it to
the output directory. `render_deck.py deck.pptx --gate-check --briefing` used to run the hand-off
gate at the wrong legibility floor and print nothing either way.

### Fixed — three measurements that could not see what they were measuring
- **`deckkit.measure_text` gained `font=`.** It never passed a face to the metric, so it always
  measured in the deck default: the same command string is 4.04in in Helvetica and 5.44in in
  Courier New, so a monospace line came back **26% narrow** — enough to report a 9.2in line as
  fitting an 8.25in box. Nothing downstream can catch that, because the box is then BUILT to the
  wrong size and every later geometry check agrees with the box. `fit_text_size` had always taken
  `font=`; the asymmetry was the bug.
- **`lint_deck` had two definitions of "the title".** `_find_title` looks for ≥14.5pt in the top
  28%; the deck-stats scan ran its own search over the top 20% with no size floor at all. A title
  between the two bands was invisible to the stats scan, so the margin chrome above it won. That
  fed the **title spine** — the titles-only test the coordinator and both critic lenses read as the
  deck's argument — and one measured deck presented its argument as three pieces of chrome. It also
  fed INVERTED TYPE HIERARCHY, which then advised that a correct 30pt title was too small.
- **`lint_deck` measured text in a face it refused to look at.** It imported deckkit, then dropped
  face and weight on the very line that reads `r.font`, after which every Latin character was
  charged a flat 0.52 em. Measured on Helvetica Neue at 26pt: uppercase runs +33% over the estimate
  and narrow glyphs/spaces −44%, so it both **missed real collisions and invented others**. The
  invented ones are the expensive half — an author rewrote two correct titles to satisfy a wrong
  measurement, which is rework the gate itself caused.
- **`code_block` now says when a line will clip.** It sets `word_wrap=False` so indentation
  survives, and its own comment nominated the docstring's "keep snippets short" as the enforcement.
  A clip is invisible to every gate: the height model stays right and the shape stays on canvas
  while the end of the line is simply not on the slide.
- **`preflight_check`'s mono-wrap check stopped crying wolf.** It charged the whole paragraph the
  monospace advance if any run was monospace (~20% over on a `label: <command>` line), and
  announced "word_wrap is off, so they run off it silently" without looking at `word_wrap`.

### Added — the cost of a build is now measurable, and the repetition is gone
- **`scripts/roundtrip_budget.py`** measures a build from its session transcript: round-trips, the
  batching ratio, median context re-sent, and whether the render self-check read the slide PNGs in
  one message or one at a time. Step 6 fills the hand-off `cost:` line from it. It refuses to guess
  when it cannot find the right transcript — it used to fall back to the newest one anywhere on the
  machine, and reported a stranger's session as yours.
- **`scripts/dispatch_brief.py`** writes the deck brief once and prints a pointer prompt for every
  dispatch. Measured: nine dispatches cost 41,203 output tokens at ~4,600 each, almost all of it the
  same interview answers, paths, cap and CONTRACT CARD retyped nine times; the generated prompt is
  ~220 tokens. It also makes the contract card one artifact instead of nine reconstructions.
- **`scripts/slide_index.py`** prints `slide N -> file:line function` plus each slide's plan row.
  Section fan-out means the coordinator did not write the code, so a finding on slide 7 otherwise
  begins by grepping modules it has never read.
- **Icons render ~300× faster.** `rasterize()` had no output cache, and cairocffi cannot find a
  Homebrew libcairo, so every icon fell through to headless Chrome: **5.05s → 0.021s cold, 0.003s
  warm**, output equivalent. That also exposed a latent quality bug — only the Chrome backend
  supersampled, so on any machine where cairosvg loaded, icons silently shipped at ⅓ resolution.
- **Codex image concurrency scales with the machine** (`cores//3`, clamped 2–4) instead of a flat 2,
  against work that spends its time waiting on a hosted model rather than on a local core.

## [4.3.0] — 2026-07-31

**One behaviour change to know about before upgrading.** `render_deck.py --gate-check` /
`--deliverables` now require two more `design_plan` fields: **`type_scale`** (`{display, title,
body}` as numbers, tiers that actually rank, body at or above the delivery floor) and
**`signature_proof`** (`{"slide": N, "png": "<rendered png>"}`, the key may also be spelled `path`
as the Codex delivery gate does). Both were gated on the Codex path only, so on the shared path
typography was the one pillar of the visual language nobody had to resolve, and the signature move
was accepted as a sentence with nothing showing it survived the build. Existing `.deck-gates.json`
files will fail until both are filled.

### Added
- **New forms.** `sankey` (flow ribbons, width strictly proportional to value on one deck-wide
  scale), `venn` (2–3 sets; zone labels placed and sized from each region's own geometry),
  `designed_charts.distribution` (box plot at n≥5, mean ± error at n=3–4, every observation
  overlaid, the interval named on the figure — the form for sample data, where a bar of means
  hides n, shape and outliers), `designed_charts.marimekko` (width = segment size, height = its
  split, so cell area is the absolute quantity) and `designed_charts.radar` (3–8 axes, ≤3 series,
  zero-anchored spokes; raises outside those limits).
- **`source_note`** — the per-slide provenance line. `sources_page` defends the deck; this defends
  the slide, which is the unit that actually travels.
- **`scripts/sigs.py`** — one lookup for many helpers: signature, docstring head, and the two
  call-shape contracts that have actually gone wrong. `--example` returns a RUNNABLE call for every
  form component; the smoke suite executes all of them.
- **`design_intent(weight="left"|"right"|"asymmetric")`** — declare a deliberately one-sided
  editorial composition. `LOPSIDED`'s comment had promised this exemption for a long time while its
  code never read intent at all.
- **`--briefing`** density register, for a deck read without a speaker.

### Fixed
- **Grouped decks were never examined.** `lint_deck` walked top-level shapes only, so on a deck
  whose content lives in groups — every designer-tool export, and every deck handed over for
  redesign — it saw one shape per slide: measured, 11 shapes seen ungrouped versus 1 grouped, an
  opaque overlap reported in one and not the other, and every stat derived from the box list
  reading empty while the report printed "✓ clean". The walker now applies the real
  off/ext/chOff/chExt transform through nested groups; a rotated group is refused *out loud*
  rather than guessed. `preflight_check` was blind the same way and worse — a grouped deck escaped
  the whole mechanical subset, including two hard-FAIL checks.
- **Shipped tofu.** `radar`'s own range note used a glyph Helvetica Neue lacks, printing a hollow
  box on every chart with a shared axis range. matplotlib only warns; that warning is now an error
  across all ten recipes, including caller-supplied labels.
- Several first-draft defect classes now fail before the render loop rather than after it:
  non-positive text boxes, literal stride constants in placement loops, mono/full-width residue,
  a bar of sample means, and unsourced numbers.

### Changed
- `check_env.py` probes each candidate save location by actually creating a file — macOS TCC is
  not expressible in permission bits, and `os.access()` reports a directory writable that `open()`
  then refuses.
- `SCALE DRIFT` compares the declared type scale against the type the deck actually sets, and
  refuses to judge from a thin sample of explicitly-sized text.

## [4.2.0] — 2026-07-28

**One behaviour change to know about before upgrading.** `render_deck.py --gate-check` /
`--deliverables` now require a critic waiver to be CLASSIFIED, not merely written. A
`.deck-gates.json` carrying `{"critic": {"waived": "<any string>"}}` used to print one line and
pass; it now needs `waived_category` from a fixed set (`no-dispatch-on-host` /
`already-reviewed-minor-edit` / `user-waived` / `external-deck`), a reason of real substance, and
— for `no-dispatch-on-host` — an explicit `inline_ran` boolean. Existing scripts that waive the
critic will start failing until they say which kind of skip it is. The `verdict: consent` path is
untouched. Why: the Codex delivery gate had required a distinct schema-valid review artifact per
lens for a while, and the shared path accepted any sentence — measured, a hand-typed waiver
carried a whole 10-slide deck through `all hand-off gates pass` with no independent critic ever
involved.

### Added — the checklist now has something that reads it
- **`scripts/preflight_check.py`** decides the mechanical half of PRE-FLIGHT and prints the other
  half as explicitly NOT covered. Eleven of the twelve ticks were self-attested: the model wrote
  twelve checkmarks and nothing anywhere read them, which is the exact silent-skip class the
  checklist exists to prevent. It decides items 1 (speaker-notes coverage), 2 (build timing vs
  `--static`), 3b (every `build:` docstring having matching `Build.step` calls, by AST), 4 (native
  charts + `equation_native`), 7 (an as-of date), 8 (**meta-annotations and unfilled
  `<slot>`/`{slot}` text leaked onto a slide**) and 10 (fonts that may not resolve elsewhere) —
  and prints 5 / 6 / 6b / 9 / 11 as judgment calls that are still yours, so a tick never *looks*
  covered. **Items 2, 7 and 10 are advisory rather than failures by construction**: whether builds
  were opted in, whether any claim is time-bound, and whether a font exists on the *presenter's*
  machine are all facts absent from the file, and a checker that fails on what it cannot know is
  one people learn to ignore. (Item 10 learned this the hard way — it shipped as a failure, and CI
  on Ubuntu promptly declared every macOS-authored deck "not ready to render". `item10_fonts` can
  now return PASS / ADVISORY / NOT CHECKABLE and never FAIL, verified by AST over its own return
  statements and by stubbing the installed-font list empty.)
- **`scripts/check_reference_code.py`** resolves every `deckkit.*` call taught in the skill's own
  prose against the real module — unknown helper, bad keyword, dead `references/*.md` pointer, and
  the silent `.fore_color.alpha = ...` no-op. Prose that teaches an API is still an API contract,
  and nothing used to check it.
- CI now runs both, plus the Codex gate's own 437 lines of tests, which shipped wired to nothing
  (`grep -c codex ci.yml` was 0). Every new step asserts the suite RAN rather than merely exited 0.
- `tests/test_critic_waiver_gate.py` (7 cases) and `tests/test_preflight_check.py` (11 cases). The
  latter asserts both halves: that mechanical defects are caught, and that a clean run still says
  the five judgment items are unticked.

### Fixed — four wrong API facts were shipping in the shared references
- **A scrim recipe that erased the image it was protecting.** Two unfenced shared references taught
  `scrim.fill.fore_color.alpha = int(0.6 * 255)`. python-pptx's `ColorFormat` has no `alpha` setter
  and no `__slots__`, so the assignment raises nothing, writes nothing, and yields a **100% opaque**
  rectangle. Measured on a real deck: the full-bleed cover plate rendered pure black (brightest
  pixel 0/765) and **every lint passed green** — text is painted last so `TEXT NOT VISIBLE` /
  `OCCLUSION` cannot fire, and white-on-pure-black scores ~21:1 so `TEXT-ON-IMAGE CONTRAST` reported
  the best number in the deck. Now `deckkit.scrim_overlay()`, whose gradient carries a real
  `<a:alpha>` on DrawingML's 0–100000 scale (not 0–255, the other half of the original bug).
- `dk.card(...)` — no such helper, and it was the checkmarked "Do" example while the crossed-out
  "Don't" example was the one that actually worked. `icon_tile(tile_color=...)` — the parameter is
  `fill=`. `references/deckkit-component-guide.md` — no such file. `role=content-critic` dispatch —
  appears nowhere in the skill; the real contract is lens-based via `agents/critic.md` +
  `validate_review.py`.
- **`image-generation.md`'s "Planning workflow" list was split in half.** A 90-line section had been
  inserted between steps 2 and 3, orphaning steps 3–6 — including the emphatic "Do NOT pass
  `--count`" rule — under an unrelated heading. Moved verbatim; the list reads 1–6 again.
- `codex-runtime.md` never named `review_effort` / `fast_opt_in` / `thorough_panel` / `arbiters`,
  the keys its own delivery gate enforces — zero matches across every `.md` in the skill. Scoped
  honestly: `review_effort` defaults to `standard`, so a standard-tier run was never blocked, and
  `--init` already emitted most of them. The one real deadlock was `fast`, whose required
  `fast_opt_in` appeared in no doc **and** was missing from the `--init` skeleton. Both closed.
- `build_example_generic.py` promised a spot-check that each `build:` docstring has matching
  `Build.step` calls, while its own `slide_pipeline` docstring declared `build:` and implemented
  none — the example was teaching a docstring that lies.
- `file-inventory.md` was missing three scripts and every test suite. An inventory that omits a
  script is a navigation failure: the model cannot reach for a tool it cannot see.

### Changed
- The Codex / OpenAI adapter now lives on `main` rather than a side branch. One tree serves both
  runtimes, separated by `Codex only:` fences and the `references/runtime-routing.md` profiles
  (`shared` = Claude Code / Kimi; `codex` + `openai-gpt-bridged` = OpenAI). Routing is
  capabilities-first, not provider-inferred. The pre-merge tree is preserved on the `cc_4.1.0`
  branch.
- Local install artifacts (`.agents/`, `.claude/`, `skills-lock.json`, `OPTIMIZATION_SUMMARY.md`)
  are now ignored; a copy of the skill that drifts from `skills/` should not ship in the repo.

## [4.1.0] — 2026-07-27

**One behaviour change to know about before upgrading.** `render_deck.py --deliverables` now also
refuses on DENSITY — more than a third of slides over the text budget stops the hand-off unless
`.deck-gates.json` carries a written `"density": {"waived": "<reason>"}`. Scripts that call
`--deliverables` on text-heavy decks will start failing. Two escapes, both intended: pass the
delivery mode (`--selfread` / `--textheavy` / `--surface`, the same flags `lint_deck.py` takes) so
the deck is held to its own budget, or record the waiver. Everything else below is additive.

### Added — the render decides, not a list of shape types
- **`TEXT NOT VISIBLE`** asks the one question with a bounded answer — does this line render any
  glyphs at all? — straight from the pixels. Every previous occlusion rule enumerated *causes* (this
  shape type, painted then, covering that much), and causes are unbounded: pictures were skipped
  because alpha is unknowable from the file, groups and gradients for their own reasons, and anything
  assembled from many small parts slipped a per-shape threshold. Three real decks shipped through
  those holes with the gate reporting clean.
- **`OCCLUSION` / `RULE THROUGH TEXT` now measure the UNION** of everything painted over a text
  block, so a 150-tile field erasing a caption and a rule assembled from 40 dashes are caught like
  the single shapes they look like.
- **`CAPTION NOT ALIGNED`** — a label must sit on the thing it labels. The panels of a composite
  figure have no shape geometry, so captions get laid out on the text grid while the panels sit
  where the plotting library put them, at widths that differ whenever the panels keep their own
  aspect ratios. Read out of the pixels, so it works whether the panels are one composite or a row
  of separate pictures. Ground is estimated per figure crop, not from the page, because a 4% grey
  step between a figure's own paper and the page was enough to make the check disqualify itself.
- **A skipped check is audible.** With no renders beside the deck the pixel-backed families disable
  themselves and the run says so (`[skipped] … NOT checked: …`, plus `pixel_checks` in `--json`).
  `0 findings` with that line present is a different sentence from `0 findings` without it.
- **A CRASHED check is audible too.** The per-slide statistics were wrapped in
  `except Exception: pass`; one refactor took TEXT WALL, LAYOUT SAMENESS, UNDERFILLED, FLAT RHYTHM
  and the body-size floor off every deck while the report still printed `✓ clean`. It now prints
  `[BROKEN] … NOT checked: …` and the suite asserts that line is absent on every fixture deck.

### Added — hand-off gates that do not depend on what the user feels like accepting
- **DENSITY** (above). Calibrated against the skill's own reference deck, which runs at a median of
  **27 words a slide** — the budget was never the problem. It exists because the per-slide `TEXT
  WALL` warning was correct and ignored on two consecutive decks (8/12, then 12/12 over budget).
- **`render_deck.py <deck>.pptx --gate-check`** runs every hand-off gate, renders nothing, finishes
  in under a second. The gates used to be reachable only through `--deliverables`, which Step 6
  deliberately makes a *decline-able offer* — so on every deck where the user said "no PDF", the
  strongest gate in the skill never ran, and nothing showed that it hadn't.
- The design checkpoint now carries a **`density:` line as two numbers** the gate can be compared
  against (planned median load, planned count over 70), so density is decided at plan time instead
  of discovered at lint time.

### Fixed — the measurement everything else is built on
- **Bold text in font COLLECTIONS (.ttc/.otc) measured at regular width**, 3.9% short. Every guard
  built on `measure_text` silently passed while the text wrapped anyway: a caption sized for one
  line put its second on top of a footer, and the lint agreed with the build because both were
  computed from the same wrong number. Fixed by selecting the right face index inside the
  collection — and CI now **renders real strings and compares the ink against the prediction**,
  one-sided: the measurement may be conservative, never optimistic.

### Changed
- **The critic's second round is scoped, and the cost is published.** Round 2 was a full fresh
  whole-deck re-review; the measured A/B is in `references/critic-panel.md` — including a claim from
  an earlier draft that the measurement did not support and that was removed rather than softened.
- **A third-party assessment does not wear its subject's livery.** The LOGO PRINCIPLE situation
  table gained the row for decks that evaluate an entity rather than speak for one.
- **SEARCH BUDGET.** Web search is capped per SESSION and shared with every subagent; one research
  fan-out (12 agents + 7 verifiers, none told a cap existed) spent all 200, and the bill arrived
  hours later when a single lookup for a company's official logo could not run. Small NAMED lookups
  go first, each dispatch states a per-agent cap, the round stays under half of what REMAINS (not
  half the cap — the budget does not reset between decks), and `searches: planned/spent` reaches the
  hand-off `cost:` line. Stated where the fan-out is DISPATCHED, not 1000 lines later.

### CI / repository
- The credential scanner was excluded from the repo by the very pattern it scans for (`*_secret*`);
  `check_repo_integrity.py` now fails the build on any ignored source file or untracked CI path.
- The regression suite ran ABOVE `pip install`, so every run died on a bare `ModuleNotFoundError`
  that reads exactly like a lint regression. Moved after the installs, with an audible-skip backstop
  so a silently skipped suite cannot pass.
- Both READMEs realigned with the shipped skill.

### Verification
22 regression assertions (from 18), two-sided: a PASS corpus that must stay clean, a FAIL corpus
where every defect must be caught, and the skill's own reference deck held at baseline. The lint
changes in this release were then attacked by an adversarial audit that required a runnable repro
for every claim — 20 raised, 5 confirmed, all 5 fixed here, including two claims in earlier commit
messages that the audit proved false.

## [4.0.0] — 2026-07-26

**Why a major bump.** `render_deck.py --deliverables` now REFUSES to run until the deck carries a
`.deck-gates.json` recording that its quality gates actually ran. Anything scripting `--deliverables`
breaks until it writes that file (or a written waiver). That is the breaking change; everything else
below is additive.

### Added — review effort is a tier the user picks, not one the skill infers
- The rule that scales the loop ("scale the critic to stakes") always existed but was never offered.
  Measured on one low-stakes deck: **~32 subagents and ~2M tokens** across research + build + two
  review rounds, with the user given no visibility and no choice. Step 0 now collects a one-word
  **`review:` tier** — `fast` | `standard` | `thorough` — sizing BOTH cost centres, the research
  fan-out and the review panel (they measured comparable: ~1.02M tokens of research against ~0.95M
  of review).
- **`standard` and `thorough` are pure ALIASES** for the low-stakes and high-stakes behaviour that
  already existed — every cell of the tier table either restates the stakes section or defers to it.
  **A deck whose user says nothing behaves exactly as before.** `fast` is the one genuinely new band
  and is **opt-in only, never derived**: one generalist critic and one round is a real recall drop,
  so it has to be asked for. Purpose decides the tier; SIZE never lowers it.
- Floors no tier may move: the build-time geometry gate, the render lint, PRE-FLIGHT 12, at least one
  independent critic, the EXISTENCE of the primary-source gate, and `.deck-gates.json`. Per-section
  panels on large decks and corroborated consent on high-stakes decks are shapes, not weight, and are
  unaffected by the tier. `fast` may not silently ship over a `revise` — it returns to the user.
- The hand-off now carries `review:` and `cost:` lines. A dial whose bill is never shown builds no
  intuition, so the next deck's choice is as blind as the last one's.
- **Pass the approved claim ledger to critics WHOLE, never a summary retyped for the dispatch.** The
  largest measured saving here: 7 of 8 "unsourced" findings in one round-2 review were briefing
  artifacts, and the round they consumed was pure waste.
- An earlier draft was rejected by a six-dimension adversarial audit (9 blockers, 27 majors) and
  largely rewritten. Two invented optimisations were **dropped rather than patched** — "triggered
  arbitration" at `standard` (it contradicted four surviving statements that low-stakes dispatches no
  arbiter, including `agents/arbiter.md`'s own brief) and narrowing round 2 to the changed slides (the
  review-validation gate's scope buckets are whole-deck and per-section only, so a scoped round 2
  bounces and costs an extra round). Both are recorded in `critic-panel.md` as deliberate reversions
  with their reasons.

### Added — the hand-off gate, and a consent record that is evidence rather than a claim
- `--deliverables` refuses without `.deck-gates.json`: a critic verdict, the design plan's
  `boldness` / `signature_move` / `carried_by` / `form_ledger`, and the provenance pass's **per-claim**
  `claims` list (a summary tally is rejected on purpose — a tally is written by the same pass that
  would have skipped the refutation). Any gate deliberately skipped is **waived in writing**, and the
  tool prints the reason, so a skip is visible instead of invisible.
- `validate_review.py --record <deck-dir>` writes the `critic` block **from the validated review
  itself** — verdict, blocker/major counts, the review file's path and sha256 — and `--deliverables`
  re-reads that artifact. A record the model types at hand-off is self-certification: the model that
  skipped the loop writes the same JSON as the model that ran it. Verified by execution across five
  adversarial paths (review edited after recording → sha256 mismatch; file moved; record says consent
  while the review says revise → "the artifact wins"; a review consenting with a blocker still open;
  hand-written record with no source → still passes, labelled `SELF-REPORTED`). Backward compatible by
  design: the old shape is not broken, it is made distinguishable.

### Security — credentials are scanned by SHAPE, and the recurring `sk-*` false positive is documented
- A third-party multi-engine scan reported a possible hardcoded `sk-` API key. Audited the full tree
  and the **full history (1,645 blobs, all refs)**: **no credential exposure and nothing to revoke.**
  Every hit is a CSS class name — the direction-gate preview names its classes after slide skeletons
  (`sk-body`, `sk-split`, `sk-island`, `sk-band`, `sk-rail`, `sk-statement`), and `sk-` is short for
  *skeleton*. A real key is `sk-` + ~48 high-entropy characters; these are `sk-` + four to nine
  lowercase letters.
- This was the second time that report had been filed and dismissed by hand (v3.9.0 was the first).
  The false positive is not the expensive part — **a report that is always wrong teaches everyone to
  ignore the scanner, and then the one true positive is ignored too.** So the dismissal is now a
  command: `scripts/scan_secrets.py` discriminates by minimum length AND a Shannon-entropy floor
  rather than by prefix, covering OpenAI, Anthropic, GitHub classic + fine-grained, AWS, GCP, Slack,
  private-key blocks and generic `secret = "..."` assignments. It never prints a matched value —
  only its location and a masked head — because a scanner that echoes what it found has published it
  into your CI logs.
- It **self-tests both directions before it scans** (real shapes must be caught, this repo's own
  strings must not be), so a rule that silently stops matching fails the build instead of reporting
  clean. Wired into CI on every push and PR: selftest → working tree → every blob in every commit
  (a key deleted in a later commit is still leaked, so the tree alone is not an answer).
- `.gitignore` now covers `.env*`, `*.key`, `*.pem`, `*.p12`, `id_rsa*`, `*_secret*` and
  `credentials.json` — staying out of version control becomes a mechanism rather than a habit.
  `image-generation.md` no longer shows any literal after `OPENAI_API_KEY=`; the documented pattern
  reads from a local key file, because a scanner cannot tell a placeholder from a credential and
  neither can a reader skimming a diff. New `SECURITY.md` records the audit and the ten-second check.

### Added — a CI guard that a SKILL.md slimming layers content instead of deleting it
- `scripts/check_skill_lossless.py` + a CI step prove every substantive line of a baseline SKILL.md is
  still findable somewhere in the skill tree after a refactor. Deliberate deletions go in an allowlist
  keyed on a hash of the normalised line, so editing a line revokes its waiver.

### Changed — SKILL.md layered into step-scoped references (228KB → 134KB), losslessly
- Working detail moved into eight new step-scoped reference files, each with a live trigger at the
  pipeline moment that needs it. **Two files were deliberately pulled BACK inline** — the deckkit
  component catalogue and the render self-check — because their absence makes no noise: no lint fires
  when you hand-roll a form the library already has or skip the scan entirely, so a rule whose omission
  is silent cannot live behind a read. Verified 2298/2298 lines accounted for.

### Fixed — `native_chart(value_fmt=...)` now rejects the wrong format dialect
- `value_fmt` is written straight into the chart's EXCEL number-format code, while `iso_bars` takes the
  Python dialect, and neither docstring said so — a `{:,.0f}` handed to `native_chart` was printed raw
  onto a shipped slide. It now raises a named `ValueError`. Pre-existing, unrelated to the refactor.

### Added — `TITLE-RULE MONOCULTURE` lint (the title-chrome rotation rule is now GATED, not prose-only)
- The render self-check has long said "the title CHROME is not one fixed template repeated on every
  slide — rotate 2-3 treatments", but it lived only in prose and got missed (a `head()`-style build
  helper that stamps one eyebrow+rule on all 12 content slides is exactly how it regresses; a critic
  pass didn't catch it either). `scripts/lint_deck.py` now detects it deterministically: a per-slide
  `title_rule_y` feature + a deck-level check that fires **`TITLE-RULE MONOCULTURE`** when the same thin
  rule sits under the title at the same height on >60% of content slides (rules must CLUSTER at one
  height, so a deck that rotates rule/tab/rail/ordinal never trips it; filled eyebrow tabs and vertical
  accent rails are excluded by geometry). Mirrors the existing `BOTTOM-STRIP MONOCULTURE` gate. SKILL.md
  render self-check "Titles" now references the backstop. Verified: fires 10/10 on an all-rule deck,
  clean on a rotated one.

## [3.9.0] — 2026-07-22

### Security — hardened a docs API-key placeholder (no real key was ever present)
- A multi-engine scan flagged a hardcoded `sk-` API key. Investigation confirmed **no credential
  exposure**: the scripts read the key from an env var (`os.environ.get(...)`), no `.env`/secret files
  are tracked, and git history carries no real key (nothing to revoke). The single hit was a docs
  placeholder — `export OPENAI_API_KEY="sk-..."` in `references/image-generation.md` — which a scanner
  can misread as a truncated key. Replaced it with the safer file/secret-manager pattern the FAQ already
  recommends (`$(cat ~/.openai_key)`) plus an obvious `DUMMY_KEY_replace_at_runtime` fallback and a
  never-hard-code comment. Re-scan clean (the only remaining `sk-` strings are CSS skeleton class names).

### Fixed — bold BESPOKE design is first-class again (the preset gate was a launchpad, not a menu)
- A strict two-front audit (integration + bold-design) of the preset-driven gate found the gate
  *framing* had quietly demoted agent-invented styles: bespoke was licensed "only for a topic no
  preset fits" (an escape hatch), the phrase "REAL STYLES, not synthesised colour schemes" falsely
  equated *synthesised* with *colours-only*, and nothing at the gate said a picked preset is a **floor
  to beat, not a destination**. The downstream boldness/signature-move machinery was fully intact
  (structurally the skill couldn't ship a template-with-extra-steps deck) — but the gate pointed the
  wrong way. Reframed across `SKILL.md` + `references/collaborative-mode.md`: presets are the FLOOR you
  beat; a bespoke register invented for THIS content (its own motif + palette + type + guard + all-pages
  carry) is a **first-class peer**, *preferred* when the content has a visual world of its own; and the
  gate now reconnects to the signature-move gate — "picked a preset → rendered the preset" does NOT
  discharge the design step.
- **Bespoke registers now render their OWN real DNA in the preview**, so the claim above is true rather
  than aspirational: a direction dict may carry `cover_motif` + `ambient_motif` HTML (its loud hero
  motif + quiet interior echo), which `_dna_cover`/`_dna_ambient` render verbatim — a first-class peer
  of a named preset, not a motif-less colourway. Verified end-to-end (a bespoke "Sonar" register: ping
  rings on the cover, a quiet ring echo on every interior slide). New `smoke_directions` regression.

### Fixed — self-verify (q) is now actually ENFORCED (it pointed at hooks that didn't exist)
- The integration audit found new item (q) ("style runs through every slide") named a critic check and
  a plan field that were both fictional, so the "only the first and last page" failure could still ship uncaught. Wired it
  for real: a **`interior register:` contract-card field** (`agents/critic.md`), a **`register_interiors`
  Lens-B check** (`critic.md` schema + `references/review-rubrics.md`), and a **PRE-FLIGHT tick (6b)**
  (`SKILL.md`). A style dressed only on the bookends, with no `none — <reason>` carve, is now a finding.
- **Resolved (q)'s conflict with the motif-dosing gates.** (q) prescribes a per-slide corner mark / edge
  rule / grid — the exact devices the chrome-budget rule, PRE-FLIGHT 6, and the critic's stamping check
  flag as findings. Added the governing distinction everywhere: a **quiet register signature** (faint,
  meaning-free, chrome-level) is part of the *repeating design SYSTEM* and is welcome on every slide;
  "never per-slide stamping" bites only the **loud signature motif** (the dosed 2–3-appearance daring
  device). Propagated to `slide-design.md`, `SKILL.md` PRE-FLIGHT 6, `critic.md`, `review-rubrics.md`.
- **Comprehensive integration verification** (a 12-agent workflow — 5 dimension finders → adversarial
  refute-each-finding → synthesis) returned **pass**: runtime, design-capability, and cross-references
  all verified clean after four low-severity seams were fixed — the `midcentury`/`synthwave` preset
  guards were carved to sanction the quiet every-slide register (they read "not per slide"), the
  contract-card assembly list now echoes the `interior register:` field the critic reads, and two stale
  doc/comment references were corrected.

### Added — the chosen style now runs through EVERY slide, not just the cover
- A user reported a style that lived "only on the first and last page" (translated from their
  Chinese). Root cause: the
  direction-gate preview rendered each preset's DNA on the **cover only**; interior archetype slides
  carried palette+type but no motif. **`archetypes_html._dna_ambient()`** now renders a quiet
  **ambient register signature** (a corner mark, edge rule, faint grid/scanline, recurring numeral/
  seal — the dialed-down echo of the cover's hero motif) on **every** interior preview slide, at
  z-index:0 behind the content (interior blocks lifted to z-index:1 so nothing is covered). Verified
  legible across all 18 presets, light and dark.
- **`agents/slide-design.md` self-verify gains item (q)** — the built deck's motif register must have
  a quiet, legible home on interior slides too (stronger than "palette/type repeat"): a deck whose
  style lives only on the bookends FAILS the design checkpoint. Restraint, not repetition-of-the-hero
  (a loud motif stamped on every slide fails the block-sameness gate). Wires the fix into a gate, per
  the enforcement invariant.

### Changed — direction-gate count is now branch-aware (no image tool → 4; with image tool → 3)
- On the **no-image-tool / "design a clean one"** branch the gate now offers **4** rendered
  directions: the 3 best-fit DNA presets **+ 1 pure colour-scheme direction** (a tasteful palette+type
  combo with no motif — the classic clean look, itself a legitimate style the user asked to keep on
  the menu). The **with-image-tool** branch (generated-template style gate) stays at **3**.
- **`preset_directions()`** now accepts a **dict** in its list (passed through verbatim as a no-`dna`
  colour direction), so all four build in one call: `preset_directions(["p1","p2","p3", {colour}])`.
- **`build_directions_html()`** auto-letters the "describe your own" slot to the position AFTER the
  rendered directions — **D** on a 3-up gate, **E** on the 4-up gate — fixing a latent collision where
  a 4th rendered direction and the hardcoded describe-your-own were both "D". SKILL.md gate-line
  grammar updated to `picked A/B/C/D/E of 4`; collaborative-mode Gate A "how many" rule rewritten.

### Changed — generated imagery must FUSE the style AND stay topical (both, not either)
- New 🔴 **FUSION gate** in `references/generated-template.md`: every generated hero/divider/plate must
  be BOTH unmistakably on-style (the register named at the style gate) AND depict THIS deck's subject
  (a stranger could name the topic from the picture) — a beautifully on-style but topically generic
  image (abstract mesh, stock swoosh) now explicitly **fails** and is regenerated with the deck's own
  subject motifs folded in (the REFERENT RULE).

### Changed — the direction gate is now PRESET-DRIVEN (real styles, not colour schemes)
- The 3 directions shown at Gate A are now the **3 best-fit named presets** rendered with their own
  **DNA**, not three synthesised palette/font combos. A user reported the old gate was "just different colour pairings"
  (translated from their Chinese) — true: it varied palette + fonts + composition but carried no
  register motif, so Swiss and Bauhaus looked like the same slide in two colourways.
- **`archetypes_html.preset_directions([names])`** — new bridge that converts preset names into
  direction tokens carrying a `dna` marker; **`_dna_cover()`** renders each preset's signature motif
  as an HTML overlay on the cover preview (Swiss ghost-numeral `01`, Ink-wash seal stamp, Memphis
  scattered dots, Blueprint grid/nodes, Bauhaus primitive triad, Midcentury starburst/atom, Terminal
  scanlines + `> _` prompt, Synthwave perspective-grid horizon + banded sunset). The gate now proves
  the style, so a pick is a pick between *languages*, not hues.
- **SKILL.md** direction-gate section + **collaborative-mode.md** Gate A rewritten to preset-driven
  default: recommend the best-fit real presets, build tokens with `preset_directions`, render one HTML
  preview, let the user pick A/B/C/D. `smoke_directions` gains a regression asserting the tokens carry
  DNA (motif renders; a plain non-preset direction stays empty).

### Added — 4 new native style presets (18 total; all code-only, no generated image)
- **`bauhaus`** — modernist geometric: primary red/yellow/blue on off-white, ONE oversized primitive
  (circle/square/triangle) as the hero shape, lowercase geometric sans. Guarded to the primary triad.
- **`midcentury`** — warm retro (Eames-era): harvest palette (mustard/avocado/burnt-orange/teal on
  cream), atomic/starburst/boomerang motifs, geometric-humanist type.
- **`terminal`** — CLI / phosphor CRT: monospace throughout, phosphor-green (or amber) on near-black,
  scanlines, `>`/`$` prompt bullets. For developer-tool / infra / hacker-CTF / release-notes decks.
- **`synthwave`** — retro-future neon: neon magenta/cyan on indigo-black, a receding perspective-grid
  horizon + banded sunset, glow chrome. For launch / gaming / music-culture registers.
- Each carries full schema parity with the mature presets (`guard` register-floor, `when` selection
  hint, `image_prompt`), so they are wired for the whole pipeline — designer selection, builder guard
  enforcement, critic register check, and the direction gate — not just the preview. Added to the
  `design-gallery.md` catalogue with when-to-use. Preset set chosen from a web-research sweep of design
  movements; neubrutalism / Art-Deco / De-Stijl / vaporwave were rejected as re-skins of existing
  presets or house-taste conflicts.

## [3.8.0] — 2026-07-22

### Added — native 2.5D isometric components (no generated image)
- **`deckkit.iso_bars`** — a **faithful** 2.5D bar chart: extrusion height is linear in the value and
  zero-based, so the depth never distorts the data (this is why the projection is parallel, not
  perspective — a perspective chart would foreshorten the far bars and lie). Rejects negatives and
  >9 bars with an actionable message; `highlight=` pops one bar in `hi_color=` (default the deck's
  emphasis hue).
- **`deckkit.iso_stack`** — a layered architecture / disclosure ladder / decision hierarchy: floating
  isometric slabs with a label aligned beside each. Caps at ~6 layers (raises, like `org_tree`).
- **`deckkit.iso_prism`** — one extruded isometric block as a hero; returns a **cleared apex** anchor
  above the whole top face so a caller can seat a label without landing it on the rhombus.
- Fixed projection (true 30° isometric) and one-light-source face shading (top = base, right ×0.80,
  left ×0.55) so every 2.5D element in a deck reads as one system. Text sits **beside** the geometry —
  python-pptx cannot shear text onto a tilted face. **Scenario gates** live in `form-selection.md`:
  2.5D trades **precision for presence** (the constant top-face pedestal compresses ratios, an 8×
  reads ~4.8×), so it is a pitch/launch/keynote move, never a research/defense results comparison, and
  the more the room rewards rigor the worse the trade. Dose like generated imagery — one 2.5D moment
  per deck. Complementary to the generated-image branch: native = crisp, editable, data-bearing;
  generated = soft, organic, atmospheric.

### Added — `component_audit.py`: did this deck hand-roll a form the library implements?
- Reads the build script (which components were called, via `dk.x()`, an alias, or
  `from deckkit import x`) + the finished pptx (geometry signatures: bar row · abutting 100% band ·
  tile row · marker row) and names the component whose geometry a hand-roll matches. **Advisory,
  never a blocker** — a bespoke composition is the *signature move*; what the tool states as fact is
  the usage ratio and the specific match. **Motivation, measured:** across three delivered decks the
  build scripts called 3 of 59 form components; everything else was raw box+text, re-inheriting the
  geometry bugs the components fix. Run at PRE-FLIGHT 12.
- Suppression is **derived from deckkit's source** (which functions draw rects) intersected with the
  form catalogue — a hand-kept list was wrong twice in two edits (`columns()` returns rects and draws
  nothing; `table()` emits a GraphicFrame), each time silencing real detections deck-wide. A
  deck that was never opened now prints `NOT CHECKED` and exits 1 rather than reporting clean.

### Added — deck-level gates: RULE_THROUGH_TEXT · composition axis · signature proof
- **`RULE_THROUGH_TEXT`** (build-time lint CRITICAL) — a decorative rule/divider drawn *through* a
  text block's ink, always caused by a hand-picked `y` the text later grew into. Neither existing
  lint caught it (a thin box over text is not text-on-text, not overflow, not invisible text); it
  shipped twice in one delivered deck and was caught by the user. Derive the rule from the block's
  measured end, never a coordinate.
- **The direction gate diverges on COMPOSITION, not just palette** — the token set gained `cover`
  and `skeleton` (rendered faithfully to the canonical skeleton vocabulary), divergence is now a
  pairwise `≥2 of {palette · type · density · composition}` rule with lock-and-redirect, and a new
  `directions_diversity.py` measures it (never auto-kills — rediverge or justify on the gate line).
  The picked composition is **carried into the built deck** (the `cover` token becomes the cover's
  layout, `skeleton` becomes the rhythm map's plurality), not discarded at `style.py`.
- **The SIGNATURE PROOF opens Step 4** — author the signature slide first and render just that page
  (`render_deck.py --slides N`) before authoring the rest, so the pixels that honour or sand the
  `boldness:`/`signature move:` contract arrive when the decision is cheap to change, not after the
  whole deck is built. `signature move:` now carries a `carried_by:` clause (2–3 slides where the
  idea does structural work), verified through to the critic.

### Changed — blandness can block, at the user's own dial
- The critic's distinctiveness axis was MAJOR-at-most (a deck asked to be **bold** could ship
  forgettable with a footnote while a 4pt overflow blocked). At `boldness: bold`/`experimental` a
  surviving *timid*/*sanded* verdict is now blocking-until-**the user** waives it — the waiver moves
  from the agent to the person who set the dial. `conservative`/`balanced+` unchanged.

### Fixed
- **`render_deck.py --slides N[,M]`** renders only the named pages (the signature-proof path);
  byte-identical to those pages from a full render, leaves no cache, mutually exclusive with `--fast`
  and `--deliverables`.
- **`lint_deck.py` is iso-aware** — two textless freeform polygons that overlap are the faces of one
  vector drawing (an iso solid, any freeform illustration), not a card collision; a pure-2.5D slide
  no longer drowns the linter in self-overlap noise. A text card on a prism still flags.
- A long chain of self-inflicted defects found by adversarial review across these features — an
  over-suppressing audit list, a green pre-flight for an unopened deck, a composition axis that
  stopped at the preview, an iso_prism return that produced invisible labels, iso_stack labels
  drifting into the trough beside the next slab — each fixed and locked with a regression.
- **Whole-skill maturity audit (six lenses, adversarially verified)** closed the last integration
  gaps from the recent gate additions: a composition `skeleton` token that could **crash the
  direction gate** (a 5-value hard-error set feeding an 8-value rhythm-map vocabulary — now accepts
  all eight); a **dead rule** where the composition tokens were produced and routed to the design
  lens but the critic brief never consumed them (now wired producer→consumer→arbiter with a verdict
  slot); and reference drift behind the code (small_multiples told the agent to hand-compose what its
  own index forbids; the design-gallery catalogue omitted four real components; `modbox` had no
  when-to-use trigger). Plus disambiguation tie-breakers (`hub_spoke`/`hub_spokes`, `scorecard`/
  `kpi_card`) and every emitted lint code now documented.

## [3.7.0] — 2026-07-21

### Added — design components the form catalogue kept prescribing and could not draw
- **`deckkit.small_multiples`** — a grid of identical mini native charts on ONE SHARED value axis,
  with an optional hero panel. The cheapest correctness win in the set: `data-viz.md` and
  `form-selection.md` both prescribe shared scales, but composing `native_chart` per panel by hand
  let PowerPoint auto-scale each one, so **a small bump and a huge bump rendered identically** — a
  silent misreading no geometry lint could see. The regression asserts the axis contract itself.
- **`deckkit.position_map`** — N labelled items on two continuous axes, with greedy label
  anti-collision and a `ValueError` naming any pair it cannot separate. `quadrant()` returns four
  cells and discards the within-cell position that is usually the whole argument; `native_bubble`
  drops the labels.
- **`deckkit.annotated_figure`** — a real figure + numbered fractional-coordinate markers + a
  numbered caption rail + an optional magnified inset (via `Picture.crop_*`, no image processing).
  The inset picks the first corner that covers no marker. This is the form the skill's own
  integral-figure philosophy most insists on and least supported.
- **`deckkit.org_tree`** — tidy hierarchy layout: post-order centroid placement (the part that stops
  being hand-placeable at depth 3), horizontal bus connectors, and a hard `ValueError` when it cannot
  fit legibly rather than silently squeezing.
- **`image_fx.quiet_region(path)`** — grid luminance-variance scan returning the image's calmest
  **single-ink** region plus its mean luminance, so title placement and ink colour are measured
  rather than eyeballed. Two fixes found by running it on real photographs: the growth threshold
  anchors on the image's own variance distribution (one flat cell otherwise made every gradient
  neighbour look "busy"), and growth requires luminance coherence — a full-height column spanning
  dark sky and light ground averages to a mid-luminance where *neither* ink is safe.
- **`deckkit.design_intent(slide, envelope=, rhyme=, reason=)`** — the declared-register channel that
  three lint messages already promised ("record the quiet-register exception") with nowhere to record
  it. Stored as an invisible zero-ink tag shape, so intent travels **inside the .pptx** to the
  render-time lint with no side-channel file. Abuse is audited (`INTENT INFLATION`).
- **`deckkit.pic_alpha(picture, pct)`** — native picture opacity via `a:alphaModFix`. Against the
  scrim-overlay approach the A/B is unambiguous: the image keeps its own hues instead of being tinted
  toward the scrim colour, and there is no second full-bleed shape.

### Added — `--fast` incremental render
- **`render_deck.py --fast` re-renders only the slides that changed.** Profiling an 18-slide deck:
  build 1.8s, LibreOffice→PDF 9.1s, rasterize 24.4s cold. Rasterization, not the PDF export, is the
  larger cost. Measured: **12.3s → 4.7s** for a one-slide change, **0.07s** when nothing changed;
  outputs byte-identical to a full render.
- Each slide is fingerprinted (its XML + rels + the bytes of the media it references) and mixed with
  a **deck-global digest** (presentation.xml, theme, masters, layouts). That digest closes a hole
  found by testing: flipping the canvas 16:9→4:3 changes no slide XML, so `--fast` previously
  reported "no slide changed" and left every PNG at the wrong aspect ratio.
- **Correctness over speed throughout** — a stale PNG is worse than a slow render, because the lint
  and the visual critic both trust `render/*.png` to BE the deck. Full-render fallbacks (each with a
  printed reason) for: changed slide count, hidden slides, auto slide-number fields, or no cache.
  Cache writes are atomic and **delete the cache on failure**.
- Hardened against an adversarial audit (27 candidates → 5 must-fix, all reproduced): hidden slides
  broke the page↔slide mapping on the pre-existing full path too; an unresolvable part hashed to a
  constant so real edits stopped registering; the subset PDF collided between concurrent runs;
  `--fast --deliverables` exited 0 having produced no PDF (now rejected at parse time); and media
  owned by a layout/master/theme was invisible to the digest.

### Added — deck-level design gates (the second design-capability tranche)
- **`ENVELOPE MONOCULTURE`** — fires when >60% of interior slides end their content at the same
  height. A deck can vary every form and still read as one template because every page fills the
  same rectangle; this is judged as a *distribution*, not per slide.
- **`REGISTRATION DRIFT`** — consecutive title tops drifting 0.02–0.12in. Identical is calm and a
  deliberate jump is a decision; a sub-visible wobble is neither, and reads as a twitch when
  advancing.
- **`INHERITED_EFFECT`** — warns when a shape bypasses the theme-shadow strip (below).
- **`DEAD BOTTOM`**'s per-slide floor drops 0.62 → 0.45, so only the genuine accident fires; the
  0.45–0.62 band is a legitimate upper envelope and is now judged by the distribution check instead.

### Changed — `OLDSTYLE_FIGURES` is a WARN; the defect is prevented in the components
- **v3.6.0 shipped this as a hard build blocker. It is now a WARN**, and the defect is prevented at
  the source instead: `numeral_run_face()` resolves a lining face inside every component that emits a
  figure, so correct output is the default rather than a rule authors must satisfy.
- **Why the architecture changed rather than the threshold:** a fourth audit round found *more*
  defects than the third (12 non-minor vs 5), three self-inflicted by the previous fix round. As a
  blocker the rule has an unbounded false-positive surface — every component × every font × every
  string shape — while being structurally blind to where numbers most often live: tables and native
  charts report `has_text_frame=False`, so their numeric cells and tick labels were never checked at
  all. `"7"` (a single digit, which cannot bob), `"10x"` and `"H1 2026"` were blocked; a cover whose
  title IS a year had no fix available to its author.
- A project that wants it fatal asserts over its own finished file — which is what a build script can
  now do in three lines.

### Changed — numeral faces resolve from the deck's design (visible change)
- **`big_numeral`'s default face changed.** It was hard-coded `serif="Georgia"`; it now resolves
  through `deckkit.numeral_face()`, which keeps a lining SERIF (Times New Roman) by default. The
  register is preserved — an oversized italic serif figure, as before — but the digits no longer
  sit at mixed heights. **A deck rebuilt from an older build script will render its marker numerals
  in a different face.** `serif=` still overrides, except that an old-style face is substituted
  (lint_layout would reject it).
- `stat_row`, `scorecard`, `kpi_card` and `change_stat` route their FIGURE runs through the same
  resolver, keeping each component's own default (body font) while guaranteeing lining digits.
  Previously these inherited a body/display face and could hard-fail their own output on a deck
  whose font is Georgia.
- Which faces count as old-style is **measured from the installed font** rather than read off a
  list; the curated set is only a fallback for fonts the machine does not have.

### Changed — the PDF and viewer.html are reserved hand-off deliverables
- They were produced on **every** render and parked at the deck root. A deck is rebuilt each critic
  round and then usually hand-edited in PowerPoint, so both went stale the moment the .pptx changed —
  and **a stale PDF is worse than an absent one**, because someone opens it and reviews the wrong deck.
- `render_deck.py` now takes **`--deliverables`** (alias `--final`), off by default. The PDF still
  exists as a render intermediate inside `render/`; the flag is what promotes it to the deck root and
  writes the viewer. The default run prints a one-line reminder of how to produce them at hand-off.
  `--fast` and `--deliverables` are mutually exclusive, enforced at flag-parse time.

### Security — the metered image rung asks before it bills
- The generated-template branch had three rungs (native imagegen → codex CLI → `OPENAI_API_KEY`)
  governed by one rule: *never block on a choice when a working path is present*. Right for the two
  subscription rungs, **wrong for the third** — it treats a present API key as authorisation. On a
  machine with no codex CLI but an exported key, the skill would have started billing per image
  without asking.
- **BILLING GATE:** rung 3 is metered, an available key is NOT consent, ask before the first paid
  call — a red stop **explicitly not waived** by a per-deck auto directive (delegation covers
  preferences, never the user's money) — and on a decline fall back to a native look rather than
  spending. `agents/asset-prep.md` (a subagent brief, which could have spent money with no way to
  ask) and `generate_images_codex.py`'s own failure message are corrected to match.
- **Claude Code's real cost is now documented:** CC has no native image tool, so the codex CLI IS the
  path there — free on the subscription, one `codex login`. Q1 probes for a free path *before*
  offering the branch, so a user cannot pick a look nothing can generate.

### Fixed — the inherited theme shadow under every generated shape
- python-pptx stamps `<p:style><a:effectRef idx="2">` on every autoshape, connector and freeform,
  resolving to the theme's soft drop shadow. `shadow.inherit = False` writes an empty `<a:effectLst/>`
  into `spPr` — **PowerPoint honours that, LibreOffice does not**, and LibreOffice is what the render
  loop and the visual critic look at.
- Measured under a plain box: a ~10px grey gradient (185,185,185 → white) under every card, chip,
  callout, tile, node and device frame **in every deck this skill has ever produced**. It is the
  single artifact that most separates "2010 SmartArt" from flat editorial, and no author could have
  seen it — the XML says there is no shadow. (It also explains an earlier round spent warming a
  frosted tint because panels "read cool grey": the grey was largely this.)
- `_flat()` removes the element at all 20 shape-creation sites. Deliberate shadows are unaffected
  (`offset_shadow`, `glass_card`).

### Fixed — a failed render reported as SUCCESS, and four lint false positives
- **CRITICAL:** `_render_pdf` returned the *expected* path and `main` only checked
  `os.path.isfile()`, never `returncode`. With `out` == the deck folder (where a `--deliverables` PDF
  legitimately lives) a **stale file satisfied that check**: the run printed "rendered N slides",
  exited 0, left the old PNGs, and wrote fresh fingerprints — so the next `--fast` said "no slide
  changed" and the stale render became permanent. Conversion now always targets a private empty temp
  dir, a non-zero exit is fatal, and the out-dir cleanup runs only after the PDF is verified readable.
- **The old-style font blacklist was factually wrong.** Measured from the installed fonts: Palatino
  digit top-spread 2/100pt, Baskerville 2 — both *lining*, both wrongly blocked. Replaced the list
  with measurement. (The list had been copied from the skill's own prose without checking it.)
- **The gate inverted on CJK:** `_digit_share` divided by raw character count, so `"2026 Roadmap"`
  scored 0.36 (warn) while its Chinese equivalent scored 0.50 (build failure) — Chinese decks did not get
  the carve-out SKILL.md promises. Now weighted by visual width, with the threshold re-measured into
  the empty gap between word-bearing headings (≤0.40) and real display numerals (≥0.67).
- **`_font_file` shadowing:** the numeral resolver was overridden by matplotlib's same-named helper
  later in the module, so "measured" detection actually measured DejaVu for every uninstalled face —
  on a host without Georgia the rule was silently dead.
- Four lint checks were firing on correct design, all reproduced before and after: `FOOTER-ZONE`
  judged the declared frame instead of the rendered ink; `CROWDED` counted a hero photograph's area
  as reading density; `INVERTED TYPE` fired on every interior statement slide (a ≤12-word largest run
  is the hero line, not a broken hierarchy); and `OVERLAP` flagged small textless markers riding a
  line or ring — composition, not collision, and 13 of one deck's 24 standing findings.
- **`position_map` hero labels are bound to their dot** — the hero claims its slot before the greedy
  anti-collision pass, and its label takes the dot's own hue. Found by building a real deck: the hero
  point's label had been nudged next to a *different* dot and read as that dot's subtitle. Bold alone
  says "important"; it does not say "belongs to THAT one".
- `_slide_fingerprints` re-hashed shared media once per referencing slide (40-slide deck sharing one
  plate: **318ms → 35ms** via part memoization); the subset temp dir leaked on every failure path.

## [3.6.0] — 2026-07-20

### Added — `OLDSTYLE_FIGURES`: a documented rule becomes a deterministic gate
- **`deckkit.lint_layout` now hard-fails on display numerals set in an OLD-STYLE (text) figure
  face** — Georgia, Palatino, Baskerville, Book Antiqua, Constantia, Hoefler Text, Calluna, Candara.
  Those faces set 0/1/2 at x-height, push 6/8 up and drop 3/4/5/7/9 below the baseline, so a hero
  number visibly bobs and misaligns with adjacent CJK/Latin. The check names the face, the offending
  run and its size, and points at the lining-figure fix.
- **Threshold-aware, so it is right rather than merely strict:** fires at **≥20pt** only. Old-style
  figures inside running prose are a legitimate typographic choice and stay quiet; the gate targets
  display numerals, where the wobble is a defect.
- **Why this shipped as code and not more prose:** the rule was already written in *five* places —
  `SKILL.md`, `design-principles.md`, `font-guidance.md`, `multilingual.md` and `critic.md` — and was
  still missed on a real deck, twice, across two skills. That is precisely the failure mode SKILL.md's
  own enforcement invariant warns about: *a MUST that lives only in reference prose is advisory in
  practice*. Geometry linters cannot see it (it is a font property, not a layout fault) and render
  thumbnails are too small to reveal it, so nothing downstream caught it either.
- Wired end-to-end: the CRITICAL in `lint_layout`, a plain-language row in `troubleshooting-faq.md` §4,
  the hard-fail list in `SKILL.md` updated from four items to five, and a **four-case regression test**
  in `smoke_deckkit.py` covering both directions (Georgia/Palatino display numerals fail; Georgia body
  prose and a lining-face numeral pass) — so the gate itself is verified to fire, not merely present.


### Added — composition / target / range components (native, editable)
- **`native_chart` stacked & area kinds** — `column_stacked` · `column_stacked_100` · `bar_stacked` ·
  `bar_stacked_100` · `area` · `area_stacked` · `area_stacked_100`: real editable PowerPoint charts for
  **composition over time** (a total AND its component mix — the most common exec chart the roster
  couldn't draw). Series-fill themed, `zero_base` extended to stacked column/bar, CJK `<a:ea>` labels
  intact; a printed notice fires on negative segments (a stack's height only reads as a sum for
  same-sign parts).
- **`deckkit.bullet_graph`** — Stephen Few's 'actual vs TARGET, in context' KPI bar (poor/ok/good bands +
  a target tick), one row per metric. Each row scales to its OWN max, so a **mixed-unit dashboard** reads
  right; `higher_better=False` reverses the bands for churn/latency. The dashboard bar `scorecard`/
  `meter_bar` can't give.
- **`deckkit.range_bars`** — a 'football field' (floating min–max ranges per row on a shared `axis_scale`
  + optional base-case tick); closes form-selection's recipe-only note.
- Wired end-to-end from a 4-lane self-check (integration · decision-taste · **agent-workflow cooperation**
  · correctness): a Composition + Range row in the Concept→Visualization dictionary (§3), a
  'stacked chart that misleads' anti-pattern (100%-hides-collapsing-total · negative segments · spaghetti)
  in `data-viz.md` + critic hooks in `review-rubrics.md`/`critic.md`, a single-highlight **carve-out** so a
  correct stacked chart isn't flagged, and roster/catalogue entries (`form-selection.md`, `data-viz.md`,
  `design-gallery.md`, `SKILL.md`). Correctness fixes: range_bars includes base-case points in its axis;
  bullet_graph sorts bands; smoke test added.

### Added — choropleth map (value per country / province)
- **`deckkit.choropleth(slide, x, y, w, h, data, mapname)`** + **`scripts/maps.py`** — the high-payoff
  form the skill was missing: shade a real map by a value per region. `mapname` = `europe` · `world` ·
  `china` (provinces). Built on **public-domain geometry** (Natural Earth 110m countries · DataV China
  provinces — nothing fabricated), rendered with matplotlib (no geopandas): Albers equal-area conic for a
  region, equirectangular for the world; light→`accent` ramp (or `scale='div'`); neutral no-data fill;
  thin borders. Key `data` by ISO-3166 alpha-2/alpha-3 or English name (countries), or province name/adcode
  (china); the Natural Earth `ISO_A2 = -99` quirk is patched (France/Norway…) and unmatched keys are
  reported, not dropped.
- The map PNG is **language-agnostic**; the title + gradient legend are **native deckkit text**, so units
  and titles render in any language (CJK included) instead of matplotlib tofu. Geometry is fetched once and
  cached like icons (network only on first use; `SLIDE_MAKER_CACHE` override).
- Hardened by a 3-lane self-check (code-alignment · decision-taste · adversarial correctness): `scale='div'`
  is **zero-centred** (neutral == 0, distinct poles via `accent2`) and the native legend now renders the
  diverging ramp with a 0 tick so **legend and map agree**; NaN/None values are treated as no-data (no
  crash); the unmatched-key notice reports the **actual** bad keys; China's **nine-dash line** renders as a
  visible dashed element. Decision-taste wired everywhere the model looks: a **Geography/"where"** row in the
  Concept→Visualization dictionary (`design-intelligence-addendum.md` §3 + `form-selection.md`), a
  **counts-not-rates** anti-pattern in `data-viz.md` + a named critic check in `review-rubrics.md`, and the
  "shade a rate, blank = no data" guidance in the docstring. Smoke covers projection, region matching
  (incl. the -99 patch), NaN, div, and a real render.

### Security — hardening pass (public-skill audit)
- **SVG icon rasterizer no longer executes untrusted content (was the one real vuln).** `icon_png()`
  accepts a local `.svg`, and when `cairosvg`/`rsvg-convert` are absent the headless-Chrome fallback
  used to render it with JS + `file://` access — an attacker-supplied icon could read local files
  (exfiltrated into the deck) or run JS/SSRF. Fixed with `sanitize_svg()` (a backend-agnostic control
  run before every rasterizer): strips `<script>`/`<foreignObject>`/`<iframe>`/`<image>`/`<audio>`/
  `<video>`/`<set>`/`<animate>` (incl. namespaced forms), `on*` handlers, any non-internal
  `href`/`xlink:href`/`src`, and external `url(...)` — while preserving paths, `<use href="#..">`, and
  the gradient refs recolor injects. Chrome also runs `--disable-remote-fonts`. Comments are stripped
  first (no comment-split reassembly), and the input is size/complexity-bounded (>100KB or >600 elements
  is refused in ~1ms) so the sanitizer itself can't be turned into a quadratic-time DoS. Verified across
  all 13 icon libraries: real icons (flat + gradient + duotone) still render; a 16-payload adversarial
  battery is fully neutralized; a ReDoS regression test guards the bound (`smoke_deckkit.py`).
- **Icon `name` is validated** (`fetch_svg`) as a strict slug (`[A-Za-z0-9._-]`, no `..`), closing a
  path-traversal into the icon cache and a CDN-URL traversal to arbitrary jsDelivr/npm packages.
- **LibreOffice render is now time-bounded** (`render_deck.py`, `timeout=300`) so a malformed/hostile
  `.pptx` can't hang the pipeline — matching the timeouts every other soffice/ffmpeg call already had.

## [3.5.0] - 2026-07-20

### Added — connectors dock on block edges (arrows never emerge from a block's centre)
- **`edge_point(rect, toward)`** — the point where a line aimed at `toward` crosses a block's
  boundary; the primitive behind edge-docked arrows (optional `inset` for a standoff).
- **`connect_boxes(a, b)` / `hub_spokes(hub, spokes)`** — connectors that dock on the facing EDGES
  of two block rects, so BOTH ends land on a boundary and nothing crosses a block's own label. The
  ergonomic replacement for hand-computing a centre point (the `hub_spokes` fan is exactly the
  "one Gateway, everything connects to it" topology shape).
- **`CONNECTOR_IN_BOX` build-time lint** — flags an arrow/line endpoint sitting in a block's central
  zone AND drawn above that block (so the stroke shows crossing the interior). Central-zone + z-order
  test keeps it false-positive-free: edge-docked ends, chart grid/axis lines, and the covered pattern
  (connector added before the node) never trip it. New `smoke_deckkit.py` case
  ("lint_layout CONNECTOR_IN_BOX") locks in the behaviour. Wired into `slide-design.md` (diagram
  self-verify), `design-gallery.md` (diagram crib), and `troubleshooting-faq.md` (§4).

### Added — overflow-proof components (by construction, not by lint)
- **`meter_bar`** measures the value label's real width, clamps the value box to it, and shortens
  the BAR when the footprint would leave the canvas (printed note; impossible fits raise) — the
  recurring right-edge `OFF_CANVAS` bug is now unrepresentable.
- **`scorecard`** measures the caption's wrapped height (instead of assuming 0.40in) and adapts —
  value shrinks first, then the caption steps down to an 8.5pt floor — so captions no longer run
  past the card bottom.
- **`insight_banner`** measures its body: a too-long body drops one size step, then the bar GROWS
  to hold it — text never escapes the shape.
- **`stat_row`** never wraps a figure mid-number (over-wide figures scale down, floor 15pt),
  measures caption heights, and returns the real bottom y.
- All four are **byte-identical on fitting calls** — only an overflowing call is adjusted; the four
  real-world failure shapes from this week's decks are now a permanent smoke-test case
  (`smoke_deckkit.py` "overflow-proof components"), verified clean at build-time AND render-time lint.

### Added — free-win deliverables & speed (multi-platform: identical on Claude Code / Codex / Windows)
- **PDF as a first-class deliverable** — the render pipeline already produces a PDF as its first
  step; `render_deck.py` now parks it beside the `.pptx` (`<deck>.pdf`) instead of burying it in
  `render/` — submission/email/print-ready at zero extra cost.
- **`viewer.html`** — a self-contained, zero-dependency flip-through preview generated on every
  render and **parked at the deck root beside the `.pptx`/`.pdf`** (not buried in `render/`; it
  references the PNGs through the `render/` subdir): one `file://` link, any browser, any OS (arrow
  keys / click / thumbnail rail / fullscreen). The fastest way to eyeball a deck without opening PowerPoint.
- **Persistent host-agnostic icon cache** — icon SVGs now cache in the platform cache dir
  (macOS `~/Library/Caches/slide-maker/icons` · Linux `$XDG_CACHE_HOME` · Windows `%LOCALAPPDATA%`,
  override `SLIDE_MAKER_CACHE`) instead of `/tmp` — shared across Claude Code AND Codex on the same
  machine, fetched once ever, and warm builds work offline. Hardened by an adversarial audit:
  atomic cache writes + self-healing torn entries, unwritable-cache fallback to tmp, and
  `check_env.py` now prints the active cache path.
- **`render_deck` out-dir safety** — the pre-existing `rmtree(out)` could wipe a user directory
  (passing `.` as out deleted the pptx itself); now the dir is only removed when it holds nothing
  but this deck's own render products (OS junk tolerated, `.git`/foreign PDFs route to a safe
  per-file clean). Special-character deck names (spaces / CJK characters / &) verified; viewer title HTML-escaped;
  preview link is a proper `file:///` URI via `Path.as_uri()`. Docs synced (handoff-and-iteration's
  stale "PDF on request", FAQ §5 pipeline products, large-deck section-PDF cleanup, icons.md cache note).

### Fixed — ZH/EN system consistency (from a 2-round bilingual audit incl. a live CJK build test)
- **`presets.py` KaiTi platform bug** — `ink_wash`/`eastern_traditional` hardcoded `"KaiTi"`, a family
  name that does not exist on macOS (it's `"Kaiti SC"`); the ink presets' calligraphic titles rode an
  uncontrolled font substitution. Now resolved per platform via `_KAITI`; `east-asian-aesthetic.md`
  corrected (it claimed the reverse of `multilingual.md`'s correct table) and its PingFang body
  recommendation now carries the render-loop-trap caveat. Also repaired a docstring line that had
  split `from presets import preset` in half.
- **`wordmark()` CJK tofu** — a Chinese entity name resolved to a Latin face with no CJK cmap and the
  deck's sanctioned logo stand-in shipped as tofu chrome (verified). Now CJK-aware:
  font → EADISPLAY → EAFONT → a CJK-capable system face; documented in `multilingual.md` +
  `image-generation.md`.
- **`native_chart` CJK labels uncontrolled** — python-pptx writes font names into `<a:latin>` only,
  so chart category/series labels (Chinese month and revenue labels) fell back to the theme's EA default. `_theme_chart` now
  writes `<a:ea>` into every chartSpace `defRPr` (verified in the XML).
- **New build-time gate `CJK_NO_EA`** — CJK runs with no `<a:ea>` font now fail `lint_layout`
  (CRITICAL) at build time instead of only after the render round-trip; `lint_deck` stays as the
  backstop. FAQ §4 row added; SKILL.md's lint classifications updated.
- **`extract_pdf._load` aligned byte-for-byte with `lint_deck._text_load`** — CJK punctuation
  handling, ASCII-punctuation splits and rounding had drifted (~19% heavier on Chinese prose), so
  Chinese PDFs crossed long-source thresholds earlier than equivalent English ones (verified equal
  on mixed samples now).
- Checkpoint-table headers: documented that they follow the conversation language (the Chinese column
  names in SKILL.md are not fixed for English decks). FAQ: added the `PINGFANG ON MACOS` row and
  named `CJK TIGHT LEADING` in its row. README EN/CN micro-drifts aligned (fraction/matrix fallback
  wording, the independent-review label, structured analysis, interview tab labels).

## [3.4.0] - 2026-07-19

### Added — multi-format source ingestion (Word · Excel · image · audio · video · cloud)
- The content-planner (`agents/content-planner.md` §1 "Input formats") now has an explicit ingest
  route + fidelity floor per source type: **Word `.docx`** (`ingest.py doctext` exact text+tables;
  long docs → `office`→PDF for long-source triage); **`.pptx`** → `extract_deck.py` (native);
  **Excel `.xlsx`** → `ingest.py sheet` (exact CSV rows; office→PDF drops data); **images** (place the
  pixels as a figure freely, but a number/quote *typed* off one is `verified? = N` until confirmed —
  no OCR); **video** (supplied transcript = precise spoken content; else `frames` samples the visual
  track and the narration is a flagged GAP — never invented); **audio-only** and **cloud docs
  (Google/Notion/URL)** get honest "supply a transcript / export the file" guidance.
- `scripts/ingest.py` — `probe` (detect + route), `doctext` (python-docx), `sheet` (openpyxl → CSV),
  `office` (LibreOffice → PDF; isolated temp profile, no litter), `frames` (ffmpeg keyframes, **capped
  at 60**, refuses audio-only files, honest "no STT" warning); clean errors + exit codes on every bad
  input; arg parsing hardened.
- **Fidelity mirror (both sides wired):** the planner routes pixel/audio-sourced claims through the
  claim ledger as `verified? = N` (with image/frame/transcript `source` tokens), AND the critic now
  enforces it — `references/review-rubrics.md` item 10 + `agents/critic.md` flag a number typed off an
  unverifiable image (blocker → show as a trend) and a video's reconstructed narration dressed as fact
  (major). Re-reading the same pixels is not confirmation.
- Wiring: Step-0 source question lists the formats + dedicated routes (uncrossed); nav-table + Files
  inventory list `ingest.py`.

### Changed / Fixed — holistic integration hardening (from a whole-delta 4-lens audit)
- **The CONTRACT CARD now carries the new artifacts** in all three enumerations (SKILL.md assembly ·
  critic.md · arbiter.md): the `source size:` line + the approved Source-coverage map on a long-source
  deck (critics judge completeness against its built-around/summarised set, never the whole book) and
  the transcript status on a video-sourced deck — closing the gap where the rubric told the critic to
  judge against an artifact it was never given.
- **Two-phase planner dispatch for over-threshold sources** — phase 1 (classify+map+triage) returns the
  draft coverage map, the coordinator posts the selection FYI and confirms the slice, phase 2 runs the
  verbatim deep-read; recorded as a `selection FYI:` plan line the checkpoint checks (a one-shot
  dispatch silently made the "early" FYI post-hoc).
- **`source size:` is now required for EVERY file-sourced deck** (not just self-declared long ones) —
  the bounded-vs-long classification is a recorded measurement; its absence blocks the plan (the gate
  was self-referential before: only sources already judged "long" ever got measured).
- **Arbiter wired into the fidelity mirror** — a pixel/audio-sourced ledger row cannot be confirmed by
  re-reading the pixels; absent an underlying-data/transcript locator the critic's finding is real
  (an arbiter following the old text could overturn a correct blocker).
- **Video gate** — a video-sourced plan must carry the transcript-status line (supplied locator or the
  visual-only GAP line), checked at the §1 self-verify + checkpoint + digest; supplied-transcript rows
  verify like text (they were wrongly pinned to `verified? = N`); pixel rows become shippable by
  appending the underlying-data locator and flipping to Y.
- **Stale re-key fixed** — the CONTENT-checkpoint precondition still gated "every `map` TOC chapter"
  (vacuous on a no-TOC book); now "every skeleton section" like everywhere else. CJK caveat on the
  `wc -w` fallback (undercounts ~6–30×); mixed-format multi-file sets convert non-PDF members to PDF;
  page-scoped figure locators on long sources (never whole-book `autofig`).
- **Tooling** — `ingest.py doctext` now extracts textboxes + headers/footers and warns on
  footnotes/endnotes (was silently dropping them while claiming "exact"); `sheet` warns when formula
  cells have no cached value (blank ≠ absent) and emits pure dates; `office` converts into a fresh
  temp dir + checks the exit code (a stale same-name PDF could masquerade as a fresh conversion);
  `extract_pdf.py headings` falls back to bold/ALL-CAPS candidates when a book has no font-size
  outliers; `map`'s no-TOC hint points at `headings`; EPUB no longer warned against (it's a
  documented route).
- **troubleshooting-faq.md §11** — symptom → cause → fix for every new ingestion/long-source error
  surface (the FAQ's "any failure" promise held again); `requirements.txt` lists the optional
  ingestion deps (python-docx · openpyxl · ffmpeg).

## [3.3.0] - 2026-07-18

### Added
- **Long-source mode** — the content-planner (`agents/content-planner.md` §1) now handles a **book
  or very long PDF** without faking a linear read (which either overflows context or, worse, fits
  and goes shallow, then fabricates plausible-but-absent points). The method: anchor on the deck's
  purpose first (importance is purpose-relative) → **map** the structure → read chapter-by-chapter
  into page-tagged notes (map-reduce; fan out the *reading*, synthesise as one mind) → **deep-read
  verbatim only the load-bearing ~20%** for slide-bound claims → trace every claim to a real page (a
  chapter note is corroboration, not a source). The plan gains a required **Source-coverage map**
  (each chapter → built-around / summarised / cut) so the SELECTION is explicit — the coverage gate
  at book scale — and it is confirmed at the CONTENT checkpoint (surfaced even under the auto-waiver,
  since the wrong-slice risk is the biggest one on a book). Honest limits are named: a scanned /
  image-only or DRM-locked PDF yields no text → ask for a text version / OCR / specific chapters.
- `scripts/extract_pdf.py` gains two long-source commands: **`map`** (structural skeleton — page/word/
  token estimate + the embedded TOC/bookmarks + a binned word-density strip, no body text) and
  **`text`** (dump a 1-indexed inclusive page range with PAGE markers, for chunked reading).
- SKILL.md wiring: a long-source case in Step 1, the Source-coverage/SELECTION gate on the CONTENT
  checkpoint, and nav-table + Files rows pointing at the mode and its tooling.

### Robustness — non-PDF · multi-file · no-TOC · CJK · graceful tooling (hardened from a 4-lens adversarial audit)
- **Non-PDF & multi-file sources** — the mode no longer assumes a single PDF. Step 0 classifies by
  type: PDF/EPUB via `extract_pdf.py map`; `.docx`/`.md`/Google-Doc/web → convert or a `wc`-style
  count; a code repo → size the file tree; **multi-file/multi-volume → sum pages/tokens across
  files**, with per-file coverage rows and `<file>:p.NNN` provenance cites.
- **No-TOC books genuinely gated** — the Source-coverage gate is re-keyed from "every `map` TOC
  chapter" to "every **skeleton** section (TOC *or* a recorded reconstructed skeleton)", so a no-TOC
  book can't pass vacuously; new `extract_pdf.py headings` reconstructs the skeleton by font-size
  outlier (no whole-book read).
- **CJK sizing fixed** — `map`/`text` used `.split()`, undercounting Chinese/Japanese/Korean 10-30×
  so a dense CJK book evaded the token trigger; now a CJK-aware load (`latin words + CJK chars / 2`).
- **Reading budgeted** — only `built-around`/`summarised` chapters are read; `cut` chapters are
  dispositioned from the skeleton unread; verbatim stays ~20% with a total ceiling; figures extracted
  per page from the plan's locators, never `autofig` over the whole book.
- **`extract_pdf.py` fails gracefully** — `_open` catches missing/corrupt/unopenable files (clean
  message + exit 1, no traceback) and flags a non-PDF; `map` warns on scanned PDFs; `text` counts
  body-only (excludes PAGE markers), rejects bad ranges, writes UTF-8; arg parsing prints usage, not
  tracebacks.
- **Critic rubric mirrors the planner** — `review-rubrics.md` item 10 widened: PROVENANCE covers
  book-page claims (a chapter-note-only "fact" = unverified), COVERAGE judged against the approved
  Source-coverage map's built-around/summarised set.

## [3.2.0] - 2026-07-18

### Added
- **Boldness dial + signature-move distinctiveness axis** — the design plan now carries a
  two-line aesthetic-risk contract. `boldness: <conservative | balanced+ | bold | experimental>`
  sets how many beats may carry risk and how far the deck's ONE required `signature move` pushes
  (precedence: explicit user request > `taste.md`'s promoted dial > purpose-derived default;
  `balanced+` = exactly one genuine signature move). A pre-commit web pass for 2–3 genuinely
  distinctive references raises the ceiling before the move is fixed. Wired through
  `agents/slide-design.md` (contract + reference pass), `agents/critic.md` and
  `references/review-rubrics.md` (a distinctiveness lens that flags template-competent-but-timid
  work), `agents/arbiter.md`, `references/user-taste.md` (the dial is a promotable taste
  dimension), `references/large-deck-orchestration.md`, and SKILL.md.
- `scripts/smoke_deckkit.py` — a stdlib-only smoke test covering gradient-stop normalization
  (both shorthand and full-stop forms; the RGBColor-is-tuple parse guard) and the icon_tile
  contrast guard.
- Install channels: **SkillHub** and **Coze** added to `README.md` / `README_CN.md` alongside
  the existing `npx skills add` / marketplace paths.

### Changed
- The 3:4 social format is named **rednote** (the English name of Xiaohongshu) across `scripts/formats.py`
  and `references/canvas-formats.md`.

### Fixed
- `deckkit.icon_tile` guarantees glyph↔tile contrast **by construction**: when the glyph's ink
  is known (declared, or inferred from the PNG via `_png_dominant_ink`), the tile fill is
  auto-nudged to keep the pair ≥3:1 — a low-contrast icon-on-tile is now impossible rather than
  merely flagged after render.
- `deckkit._norm_stops` parses `(c0, c1)` shorthand, `(pos, colour)` pairs, and full
  `(pos, colour, alpha)` stop-lists uniformly, closing an RGBColor-looks-like-a-tuple ambiguity
  in gradient fills.

## [3.1.0] - 2026-07-17

### Added
- **Canvas formats** — `scripts/formats.py`, a named canvas-format registry (16:9 default ·
  4:3 · square 1:1 · Xiaohongshu 3:4 · story 9:16 · A4 print) with per-format dimensions,
  platform-UI safe zones, chrome policy, density guidance, lint flags, and a `band()`
  safe-content-rect helper (safe zones + footer reserve). Opt-in: the 16:9 default path
  never touches it, and all deckkit components carry over unchanged.
- `references/canvas-formats.md` — per-surface layout DNA, the inch-normalization sizing
  principle, the repurpose/batch pattern (one content plan → several surfaces), and three
  **verified layout patterns** (band-driven pitch distribution · closing element anchored
  at the band bottom · MIDDLE-anchored clusters) proven by a 6-format visual-verification
  pass (2 judge rounds per format, all-pass).
- SKILL.md wiring: the interview confirms the canvas format only for non-talk deliverables
  (social card / print); Step 3 documents the `formats.py` build path.
- `CHANGELOG.md` (this file), backfilled from the GitHub releases.
- `scripts/validate_review.py` — stdlib-only validator for the critic/arbiter review-JSON
  contracts (`python3 validate_review.py critic|arbiter <file|->`), with a `--selftest`.
- CI: a step asserting `plugin.json` and `marketplace.json` versions match, and a
  `validate_review.py --selftest` step.

### Changed
- Hardened gates from live-deck feedback: sourced-photo **aesthetic vetting** (+ a
  `searched, found but low-quality → generated, flagged illustrative` rung), title-over-hero
  legibility (a scrim only dims a bright frame-line — cover linework with a near-opaque
  panel; clear title↔subtitle gap), semantic-colour **text vs fill** two-token contrast rule
  (text ≥4.5:1), block text centered by construction, and rotating title-chrome treatments
  (2–3 per deck) so the title band never reads as one fixed template.

### Fixed
- `deckkit.part_eyebrow` default width (6.0in) now clamps to the real canvas, so eyebrows
  never overflow narrow (story/portrait) decks — found by the canvas-format verification;
  byte-identical on standard 16:9 calls.
- `.claude-plugin/plugin.json` version aligned to the marketplace manifest (3.0.0 → 3.0.1).

## [3.0.1] - 2026-07-15

### Added
- `references/troubleshooting-faq.md` — ten sections, every entry the same shape: the
  exact message you see → plain-language cause → first fix (error surfaces, env/install,
  build-time exceptions, both lint code dictionaries, render failures, `[stats]`
  guidance, image generation/sourcing, CJK, FAQ one-liners).

### Changed
- Error messages carry their fix inline: `OFF_CANVAS` / `OVERLAP` / canvas-`OVERFLOW`
  gained "→ how to fix" tails; failing lint runs print a pointer to the FAQ's matching
  section. `--json` output and exit codes stay byte-compatible.
- SKILL.md wiring: consult the FAQ before improvising a fix; report findings to the user
  in plain language, never as raw lint codes; both READMEs link the page.

### Fixed
- Five blockers from a 3-auditor adversarial pass fixed pre-ship (FAQ render section
  rewritten against the real `render_deck.py` pipeline; canvas-size and CJK line-spacing
  corrections).
- `lint_deck.py` no longer crashes on a 0-slide deck with an empty auto-discovered
  render dir.

## [3.0.0] - 2026-07-12

### Added
- **Identity-propagation contract**: a generated visual identity now propagates through
  all three layers of the deck — a type register derived from the image's character
  (8-family mapping with install-safe fallbacks), component geometry read off the image
  (outline weight · corner language · shadow/depth · fill flatness), and a four-line
  contract (palette · type · geometry · surface) recorded in the plan, shown at the hero
  checkpoint, and enforced by a new "identity-propagation break" critic finding.
- **Provenance contract** (planner MUST): a web-sourced load-bearing claim needs a
  primary source in the claim ledger; spliced figures and quote-mark abuse are named and
  banned.
- **Primary-source gate** before hand-off: independent verifiers with live web access
  try to refute every headline claim; the hand-off carries a `provenance:` tally line.
- Critic/rubric wiring: primary-source provenance (blocker), spliced figures (major),
  quote-mark abuse (major).
- deckkit: `sources_page` gains a `rule` param to suppress the accent hairline.

## [2.8.0] - 2026-07-12

### Added
- Design intelligence mined from JimLiu/baoyu-skills: 60 candidates audited, 12 adopted
  and hardened by a 3-auditor verification round.
- **Preset guards** — 1–3 countable register rules per preset, enforced plan → contract
  card → critic "REGISTER BREAK" → PRE-FLIGHT; an explicit user request lifts them as a
  named deviation.
- Diagram craft: layer-first system-architecture and happy-path flowchart recipes,
  complexity-escalation thresholds, z-order assembly guidance.
- deckkit: `diamond`/`parallelogram`/`cylinder` node shapes + connector `head` styles
  (defaults byte-identical).
- Quantified mood dial (subtle/balanced/bold), metaphor→concept rule, CJK ~1.7–2× width
  contract + new CJK pairing rows, typed dense-modules for read-alone surfaces.

## [2.7.0] - 2026-07-12

### Added
- **REFERENT RULE**: a real-and-specific subject gets a license-clear sourced photo —
  generation claiming photographic reality of a real referent is a fidelity bug on every
  template branch; a declared stylized register is the sanctioned illustration escape.
- Sourced-photo pipeline: sanctioned origins → subject verification → license + credit →
  palette treatment → per-row evidence tokens; ownership chain wired through
  slide-design, the main loop, and asset-prep, gated at self-verify / PRE-FLIGHT /
  checkpoint / critic.
- **Watermark gate**: a watermarked file is rejected and replaced, never
  cropped/blurred/inpainted to hide the mark.

### Changed
- 21-finding alignment sweep bringing `critic.md` fully to v2.6/v2.7 terms.
- Design hardening from a real fix-pass: "mute the HUE, not the VALUE", measured numeral
  stacks, and a 7-rule surgical fix-pass protocol for copy-in-place edits on foreign
  decks.

## [2.6.0] - 2026-07-12

### Added
- **STRANGER TEST for motifs**: a signature device must be legible to a first-time
  viewer — labeled at first appearance, figurative, or paired with an on-canvas legend;
  the checkpoint motif line states device + meaning + legibility mode.
- **LOGO PRINCIPLE** as a situation table with mandatory evidence tokens on the
  `logo plan:` line (`official asset — <source>` / `searched, none found → wordmark
  (flagged)` / `n/a — <reason>`).
- Enforcement wiring for both: design self-verify (n)/(o), PRE-FLIGHT 3(c), and new
  "opaque motif" and "logo missing or unevidenced" critic findings.

## [2.5.0] - 2026-07-11

### Added
- Icons are no longer optional on category/entity-rich content — enforced at
  self-verify (g), PRE-FLIGHT 12(e), the critic rubric, and the generated-template
  checklist.
- **Architecture rotation**: repeat the SYSTEM (palette/type/chrome), vary the
  ARCHITECTURE (takeaway slot ≤ ~half the deck per slot; ≥1/3 of protagonists
  direct-on-canvas).
- New lints: `BOTTOM-STRIP MONOCULTURE`, `STRETCHED THIN`, `DEAD BOTTOM`,
  `ONE-OFF CANVAS FLIP`; per-slide JSON exports `n_pic_fg` / `content_bottom` /
  `col_void`.
- Content-planner DISTRIBUTE pass + a `units` column on the content checkpoint table.

### Fixed
- `UNDERFILLED` no longer disabled by a full-bleed background plate — only substantial
  foreground imagery earns whitespace.

## [2.4.0] - 2026-07-10

### Added
- **Anti-greedy design gates**: divergent form choice (each slide names a runner-up from
  a different form family), a literal PRE-FLIGHT form-family tally, new `CARD DOMINANCE`
  and `UNDERFILLED` lint warns, and a content-planner frame-fill/merge check.
- **Style-first generated-template gate**: three deliberately diverse visual languages
  shown as real generated candidate images in one HTML gallery; the winner's image is
  reused as the deck's hero.
- Style library broadened to ~40 styles across 8 families, grounded in a web sweep of
  current design taxonomies.
- Topical whole-deck backgrounds: every main-content slide's generated background must
  carry the deck's own subject motifs — never generic texture.

## [2.3.0] - 2026-07-10

### Fixed
- Robustness audit: 34 issues fixed from a two-arm audit (5 real decks built + a static
  audit), all render-verified. Headline fix: wrapping titles are no longer struck
  through by the accent rule (`title_bar`/`cover`/`colophon`/`editorial_header` measure
  the wrapped title).
- Theming propagation: `deckkit` fonts/palette now resolve at call time; new
  `deckkit.set_palette(...)` re-themes the whole component set in one call.
- Provable ≥4.5:1 contrast on seven components; auto-fit/overflow fixes on `scorecard`,
  `segmented_bar`, `pull_quote`, `table`.
- Data honesty & i18n: `_numlabel` kills scientific notation, `dumbbell_board(regress=)`
  recolours regressions to risk red, ASCII minus in `waterfall`, i18n label params on
  `eval_matrix`/`colophon`, `hub_spoke` collision guard.

### Added
- New lints: `META-ANNOTATION LEAK`, `INVERTED TYPE HIERARCHY`, `LOPSIDED`, and
  grey-on-white contrast.

## [2.2.1] - 2026-07-08

### Fixed
- Value-encoding fidelity patch — the geometry now matches the number:
  `native_chart`/`native_pareto` columns pin the value axis to 0 by default;
  `tier_stack`/`funnel` widths track `value/max` with only a hairline floor (side leader
  for too-thin bands); `heat_matrix(scale='div')` zero-centres its neutral.

### Changed
- The root cause generalized into `data-viz.md`, `design-principles.md`, a critic
  value-encoding spot-check, and the SKILL render self-check ("Geometry matches the
  number"); every other value-encoding component audited faithful.

## [2.2.0] - 2026-07-08

### Added
- Appear-builds are the user's opt-in, and once a slide animates the reveal is fully
  staged — nothing pre-shown but the title/frame (fixes the half-animated-slide bug).
- Six new components: `tier_stack`, `gantt`, `waterfall`, `eval_matrix` +
  `harvey_ball`, `heat_matrix`, `device_frame`; ten Tier-2 compose-from-primitives
  recipes.
- Background & cover taste rules: harmonised background zones, topical covers even on
  flat templates, varied canvas value dosed like the WOW.

### Changed
- Complete scenario → component routing audited against the full inventory.
- "You decide" derives, it doesn't default; README repositioned around the real moat.

## [2.1.0] - 2026-07-07

### Added
- **Contract card** handed to critic/arbiter (deck message, takeaway/role/question/beat
  table, claim ledger, carrying elements, declared design contracts); the critic emits a
  `plan_audit`.
- **Spoken thread**: the planner authors the per-slide talk track, piped verbatim into
  speaker notes; lint counts it (NO NOTES warn).
- Money slide, takeaway spine test, plan-time word-budget check, assertion-title
  binding, evidence manifest, recorded fresh-eyes probes, do-not-harm strengths ledger,
  and a one-line ceiling on every consent.
- **Portable taste profile** (`taste.md`): durable cross-deck preferences you own —
  seeds defaults, never overrides the current deck.
- deckkit `axis_scale` / `dot_strip` / `pangu()`; new advisory lints `SKELETON VARIETY`,
  `TIMID COVER`, `FLAT RHYTHM` + bookend thumbnails for the poster test.

## [2.0.0] - 2026-07-06

### Added
- **The taste layer**: TASTE PROTOCOL (judge like a person, then check like a machine),
  editor's stance + COVERAGE GATE in the content-planner, art director's stance
  (blank-canvas sketch first, catalogue second).
- New components: `kpi_card`, `flow_compare`, `cycle_diagram`, `dumbbell_board`,
  `icon_chip`, `conclusion_strip`, `tint()`.
- lint: `--json` structured output, `--surface`, `--textheavy`; critic findings ordered
  by leverage; arbiter escalation escape hatch.

### Changed
- Interview & pipeline hardening from a 5-slice adversarial audit (11 verified
  conflicts/gaps fixed); standard mode vs per-deck AUTO WAIVER separated; returning-user
  history rolls up to one option; checkpoints are compact in-chat tables.
- READMEs (EN+CN) realigned to the full agent roster and two-checkpoint flow.

## [1.0.0] - 2026-07-05

### Added
- Initial public release: a paper, repo, doc, or topic becomes a native, editable
  PowerPoint — real text boxes, native charts, editable formulas, speaker notes, and
  click-build reveals — planned, built, and independently reviewed by a team of agents
  (content-planner, critic, arbiter, asset-prep).
- One-line install straight from `main`: `npx skills add addsumtech/slides_maker`; the
  demo site + template gallery moved to `slides_maker-site` (slides.addsumtech.com).
- Deterministic layout lint catches invisible / low-contrast dark-on-dark text;
  bilingual README + 8-direction template gallery.

[Unreleased]: https://github.com/addsumtech/slides_maker/compare/v3.0.1...HEAD
[3.0.1]: https://github.com/addsumtech/slides_maker/compare/v3.0.0...v3.0.1
[3.0.0]: https://github.com/addsumtech/slides_maker/compare/v2.8.0...v3.0.0
[2.8.0]: https://github.com/addsumtech/slides_maker/compare/v2.7.0...v2.8.0
[2.7.0]: https://github.com/addsumtech/slides_maker/compare/v2.6.0...v2.7.0
[2.6.0]: https://github.com/addsumtech/slides_maker/compare/v2.5.0...v2.6.0
[2.5.0]: https://github.com/addsumtech/slides_maker/compare/v2.4.0...v2.5.0
[2.4.0]: https://github.com/addsumtech/slides_maker/compare/v2.3.0...v2.4.0
[2.3.0]: https://github.com/addsumtech/slides_maker/compare/v2.2.1...v2.3.0
[2.2.1]: https://github.com/addsumtech/slides_maker/compare/v2.2.0...v2.2.1
[2.2.0]: https://github.com/addsumtech/slides_maker/compare/v2.1.0...v2.2.0
[2.1.0]: https://github.com/addsumtech/slides_maker/compare/v2.0.0...v2.1.0
[2.0.0]: https://github.com/addsumtech/slides_maker/compare/v1.0.0...v2.0.0
[1.0.0]: https://github.com/addsumtech/slides_maker/releases/tag/v1.0.0
