<p align="center">
  <a href="https://slides.addsumtech.com/?lang=en"><img src="docs/readme/banner-en.webp" alt="slide-maker: your material in, editable PowerPoint out. Behind it, the covers of thirty finished decks it made." width="100%"></a>
</p>

<p align="center">
  <strong>English</strong> · <a href="README_CN.md"><strong>简体中文</strong></a>
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-yellow.svg"></a>
  <img alt="Claude Code" src="https://img.shields.io/badge/Claude_Code-supported-5b5bd6">
  <img alt="Codex" src="https://img.shields.io/badge/Codex-supported-111827">
  <a href="https://skillhub.cloud.tencent.com/skills/slides-maker"><img alt="Tencent SkillHub" src="https://img.shields.io/badge/Tencent_SkillHub-get_it-2f6feb"></a>
  <a href="https://clawhub.ai/dong845/skills/slide-maker"><img alt="ClawHub" src="docs/badges/clawhub.svg"></a>
  <!-- vl:vl-badge --><a href="https://slides.addsumtech.com/?lang=en#languages"><img alt="38 reusable PowerPoint designs" src="https://img.shields.io/badge/PPT%20designs-38-c2410c"></a><!-- /vl -->
</p>

slide-maker is an open-source skill for the AI assistant you already use. Give it a paper, a repository, a document or only a topic. It plans the content, designs the slides and builds a `.pptx` whose text, shapes and charts you can edit in PowerPoint.

## News

**December 2026**

- **[<!-- vl:design-count -->38<!-- /vl --> reusable PowerPoint designs](https://slides.addsumtech.com/?lang=en#languages)**. Play any deck online or download the `.pptx`. To reuse a design, copy its prompt and send it to your AI assistant along with your material.
- **Preview slides before choosing a style.** If you have no template of your own, slide-maker lays out your content in three designs, and you pick one for the full deck. For a live event such as a gala or a launch, you get three different looks. For a report or a lesson, you get two looks and one structured layout.

See the [changelog](CHANGELOG.md) for other updates.

## Video demo

https://github.com/user-attachments/assets/8b194041-f5d5-4cfe-8bec-c6b79d216999

<p align="center"><sub>Made with <a href="https://github.com/addsumtech/topic-to-video"><strong>topic-to-video</strong></a>, our open-source skill that turns any topic or deck into a narrated video</sub></p>

## Quick start

Run this command in a terminal, then choose your AI assistant and where to install the skill.

```bash
npx skills add addsumtech/slides_maker
```

Tell your assistant what you want to present. In Claude Code, you can also start with `/slide-maker`.

```text
Use slide-maker to turn paper.pdf into a lab talk.
I'll present in English to my advisor and labmates.
I have 12 minutes. Aim for about 15 slides.
Use more figures than text.
Show me the outline and a few sample slides first.
```

Your assistant may ask how long you’ll speak, how many slides you need or what style you prefer. A short answer is enough. You can also say “You decide.” On the first run, it checks your computer and helps you install any missing tools.

<details>
<summary>More examples and prompts</summary>

#### Start with your own material

You can use papers, Word documents, Excel spreadsheets, CSV files, images, audio or video. Your assistant organises the material and tracks the sources. If you give it just a topic, it starts by researching it online.

#### Introduce a codebase to new teammates

```text
Use slide-maker to introduce this codebase to new hires.
Give them an overview of the architecture.
Walk them through the main workflows.
```

#### Use an existing presentation as a reference

```text
Use the fonts, colours and layouts in /path/ref.pptx.
Build a new presentation in English from paper.pdf.
```

You can also share brand guidelines or a logo. Your assistant asks you to confirm the fonts and colours before saving them. You can override those choices for any presentation.

#### Describe the page structure and colours

```text
Use slide-maker to turn this quarterly summary into a report.
Put the title at the top of each page and a one-line conclusion at the bottom.
Use dark blue on a white background.
```

#### Choose a slide size

Tell your assistant where you’ll show the slides. It adapts the layout for 16:9 or 4:3 slides, square posts (1:1), RedNote posts (3:4), vertical slides (9:16), A4 handouts and academic posters.

</details>

<a name="example-decks-and-templates"></a>

<!-- vl:vl-heading -->

## 38 reusable PowerPoint designs

<!-- /vl -->

Click an image to preview the full deck. Choose “Use this design” and then “Copy prompt”. Send the prompt to your AI assistant along with your own material. You can also download the PPTX and edit it in PowerPoint.

<!-- vl:vl-gallery -->
<table>
  <tr>
    <td align="center" width="33%" valign="top">
      <a href="https://slides.addsumtech.com/deck.html?deck=comic&amp;lang=en"><img src="docs/readme/decks/comic.webp" alt="Four pages of a finished deck in the Comic panels template"></a><br/>
      <sub><strong>Comic panels</strong><br/>A true story to open a post-mortem<br/>
      <a href="https://slides.addsumtech.com/deck.html?deck=comic&amp;lang=en#look">Use this design</a> · <a href="https://slides.addsumtech.com/showcase/comic/comic.pptx">Download PPTX</a></sub>
    </td>
    <td align="center" width="33%" valign="top">
      <a href="https://slides.addsumtech.com/deck.html?deck=stainedglass&amp;lang=en"><img src="docs/readme/decks/stainedglass.webp" alt="Four pages of a finished deck in the Stained glass template"></a><br/>
      <sub><strong>Stained glass</strong><br/>An evening lecture<br/>
      <a href="https://slides.addsumtech.com/deck.html?deck=stainedglass&amp;lang=en#look">Use this design</a> · <a href="https://slides.addsumtech.com/showcase/stainedglass/stainedglass.pptx">Download PPTX</a></sub>
    </td>
    <td align="center" width="33%" valign="top">
      <a href="https://slides.addsumtech.com/deck.html?deck=recipe&amp;lang=en"><img src="docs/readme/decks/recipe.webp" alt="Four pages of a finished deck in the Recipe card template"></a><br/>
      <sub><strong>Recipe card</strong><br/>A cooking class<br/>
      <a href="https://slides.addsumtech.com/deck.html?deck=recipe&amp;lang=en#look">Use this design</a> · <a href="https://slides.addsumtech.com/showcase/recipe/recipe.pptx">Download PPTX</a></sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="33%" valign="top">
      <a href="https://slides.addsumtech.com/deck.html?deck=ink&amp;lang=en"><img src="docs/readme/decks/ink.webp" alt="Four pages of a finished deck in the Ink wash template"></a><br/>
      <sub><strong>Ink wash</strong><br/>A museum talk, in Chinese<br/>
      <a href="https://slides.addsumtech.com/deck.html?deck=ink&amp;lang=en#look">Use this design</a> · <a href="https://slides.addsumtech.com/showcase/ink/ink.pptx">Download PPTX</a></sub>
    </td>
    <td align="center" width="33%" valign="top">
      <a href="https://slides.addsumtech.com/deck.html?deck=wayfinding&amp;lang=en"><img src="docs/readme/decks/wayfinding.webp" alt="Four pages of a finished deck in the Wayfinding template"></a><br/>
      <sub><strong>Wayfinding</strong><br/>A design talk<br/>
      <a href="https://slides.addsumtech.com/deck.html?deck=wayfinding&amp;lang=en#look">Use this design</a> · <a href="https://slides.addsumtech.com/showcase/wayfinding/wayfinding.pptx">Download PPTX</a></sub>
    </td>
    <td align="center" width="33%" valign="top">
      <a href="https://slides.addsumtech.com/deck.html?deck=poster&amp;lang=en"><img src="docs/readme/decks/poster.webp" alt="Four pages of a finished deck in the Type poster template"></a><br/>
      <sub><strong>Type poster</strong><br/>Eight minutes before a town council<br/>
      <a href="https://slides.addsumtech.com/deck.html?deck=poster&amp;lang=en#look">Use this design</a> · <a href="https://slides.addsumtech.com/showcase/poster/poster.pptx">Download PPTX</a></sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="33%" valign="top">
      <a href="https://slides.addsumtech.com/deck.html?deck=drafting&amp;lang=en"><img src="docs/readme/decks/drafting.webp" alt="Four pages of a finished deck in the Drafting sheet template"></a><br/>
      <sub><strong>Drafting sheet</strong><br/>An engineering design review<br/>
      <a href="https://slides.addsumtech.com/deck.html?deck=drafting&amp;lang=en#look">Use this design</a> · <a href="https://slides.addsumtech.com/showcase/drafting/drafting.pptx">Download PPTX</a></sub>
    </td>
    <td align="center" width="33%" valign="top">
      <a href="https://slides.addsumtech.com/deck.html?deck=bricks&amp;lang=en"><img src="docs/readme/decks/bricks.webp" alt="Four pages of a finished deck in the Toy bricks template"></a><br/>
      <sub><strong>Toy bricks</strong><br/>A maths club lesson<br/>
      <a href="https://slides.addsumtech.com/deck.html?deck=bricks&amp;lang=en#look">Use this design</a> · <a href="https://slides.addsumtech.com/showcase/bricks/bricks.pptx">Download PPTX</a></sub>
    </td>
    <td align="center" width="33%" valign="top">
      <a href="https://slides.addsumtech.com/deck.html?deck=broadsheet&amp;lang=en"><img src="docs/readme/decks/broadsheet.webp" alt="Four pages of a finished deck in the Broadsheet front page template"></a><br/>
      <sub><strong>Broadsheet front page</strong><br/>An annual report to the public<br/>
      <a href="https://slides.addsumtech.com/deck.html?deck=broadsheet&amp;lang=en#look">Use this design</a> · <a href="https://slides.addsumtech.com/showcase/broadsheet/broadsheet.pptx">Download PPTX</a></sub>
    </td>
  </tr>
</table>
<!-- /vl -->

<p align="center"><a href="https://slides.addsumtech.com/?lang=en#languages"><strong>Browse all <!-- vl:design-count -->38<!-- /vl --> designs</strong></a></p>

<details>
<summary>How do I use my own material?</summary>
<br>

Add your audience, slide count and key points to the prompt you copied.

```text
Turn this proposal into 8 slides for an engineering review.
Explain the architecture and the implementation steps.
Highlight the risks we should investigate first.
```

To try editing a deck in PowerPoint, download [Inside the Transformer](https://slides.addsumtech.com/templates/decks/en/transformer-talk/template.pptx). Change the table on slide 4 or the chart data on slide 11.

</details>

## How it works

<p align="center"><img src="docs/readme/how-it-works-en.webp" alt="Six steps shown with one real deck. 1, your material: a paper, data, a repository or only a topic. 2, an outline, which you approve. 3, three designs shown as real slides, one made for the topic, one ready-made template and one structured layout, of which you pick one. 4, every page is built in that design. 5, checks measure the finished file and independent reviewers look at every page; what they find goes back to step 4. 6, you get the PowerPoint file, a PDF, a browser preview and speaker notes." width="880"></p>

- **Check each slide.** slide-maker scans the finished `.pptx` and slide previews for overflowing text, overlapping elements, font issues and poor contrast. It also checks key figures against your sources. Before presenting, review the numbers and conclusions yourself.
- **Choose a review level.** Once you’ve seen the slides, you decide how thorough the review should be. If your assistant supports multiple agents, independent AI reviewers check the content and design and send feedback to the agent that built the slides.
- **Ask for changes in your own words.** Try “Turn slide 7 into a chart”, “Cut it to 10 slides” or “Shorten the speaker notes”. Your assistant updates the script and rebuilds the presentation.
- **Save your preferences.** Your assistant records your requests and feedback on your computer. When it delivers the slides, it tells you which preferences it saved. You can delete them at any time. It asks before saving details about your background or applying a new rule to future presentations.

The skill is free and open source. Making a presentation uses your AI subscription or API credits. Usage depends on the length of your material, the number of slides, image generation and the review level you choose.

<details>
<summary>How much review do I need?</summary>
<br>

| Review level | What gets checked |
| --- | --- |
| `fast` (default) | One reviewer checks content and design in a single round and verifies about five key claims against your sources. |
| `standard` | Two reviewers split the work between content and design. They check about ten key claims in up to two rounds. |
| `thorough` | A panel checks all key claims and cross-checks sources as needed, with up to three rounds of review. Useful for thesis defences, pitches and other high-stakes talks. |
| `none` | After seeing the preview, you can explicitly skip independent review, including the source checks at this stage. |

For longer presentations, reviewers check each section and then the presentation as a whole. If you let your assistant choose, it always runs at least one round of review.

</details>

<details>
<summary>Under the hood</summary>
<br>

- **Plan the presentation.** A content planner proposes two or three ways to tell the story. `arc_divergence.py` checks that they differ in substance. Your assistant picks the approach that best fits your goal. Once you approve the outline, a designer plans the layout and other agents prepare the visuals. A single assistant can handle all these steps if needed.
- **Preview the designs.** `option_pages.py` lays out the same content in three designs and generates a `.pptx` file and preview images for each. A ready-made template is one of them only when it fits your topic and audience. The slides you choose form the starting point for the full presentation.
- **Build editable slides.** Your assistant can design slides for your topic, use a built-in template or follow one you provide. There are also 13 structured layouts, such as cards, tables, section tabs and stairs, and your assistant can build a new one from your description. DeckKit creates text boxes, shapes and charts you can edit in PowerPoint.
- **Check the finished file.** Scripts inspect the `.pptx` and slide previews to see whether key slides stand out and light and dark backgrounds follow the design plan. They also trace key figures back to your sources.
- **Review and revise.** Your assistant revises the slides based on feedback and records which review led to each approval. If important issues remain after the last review round, your assistant lists them.
- **Check what comes across.** A reviewer who hasn’t seen the outline looks at the slides and answers questions such as “What’s the main point?” and “What’s hard to read?” The assistant compares the answers with the plan to spot possible misunderstandings.
- **Verify the final version.** Claude Code, Codex and other assistants run the same scripts. Codex also checks that the review records match the file you receive.

**Manage your preferences.** Use `memory.py recall --step design` to see your preferences, what to avoid and the rules you’ve set. To delete an entry, ask your assistant to forget it or run `memory.py forget` followed by the entry’s identifier. If a rule goes unused several times, your assistant asks whether you want to keep it.

These records stay in your home folder. The skill rejects entries containing personal identifiers such as email addresses, phone numbers or ID numbers. If you’re a returning user, the first time you use memory you’ll be asked whether slide-maker can learn your preferences from previous project records. It won’t open your old presentations.

</details>

<a name="what-you-get"></a>

## When your slides are ready

By default, slide-maker creates a folder in `Downloads` with the same name as your presentation. It contains the `.pptx` file and the script that created it.

- **Edit in PowerPoint.** Change the text, shapes and chart data directly. Photos, illustrations and figures clipped from papers stay as images. Equations remain editable where possible, though fractions, matrices and other complex expressions may appear as images.
- **Present with speaker notes.** For a live talk, your assistant puts the script for each slide in the Notes pane. You can also ask it to reveal one point at a time as you click.
- **Share the presentation.** Your assistant generates a PDF and a browser preview when you approve the slides, or sooner if you ask. Send the PDF for easy reading. To share the preview, zip `viewer.html` and the `render/` folder together. Recipients can unzip the archive and open `viewer.html`.
- **Restore a previous version.** Ask your assistant to compare two versions, restore the whole deck or bring back individual slides. For example, “Restore slide 5 from the previous version and leave the rest alone.”

## Installation and setup

The command in [Quick start](#quick-start) is all most people need. Choose a global installation to use the skill in every project. If `npx` is not found or your Node.js is too old, install [Node.js](https://nodejs.org/en/download) 22.20 or later, reopen the terminal and try again.

<details>
<summary>Common installation options</summary>
<br>

- Add `-g` to install the skill globally.
- Use `-a claude-code` or `-a codex` to select your assistant in advance.
- Add `-y` to skip the confirmation prompt.

See the [npx skills documentation](https://github.com/vercel-labs/skills) for all options.

</details>

<details>
<summary>Claude Code plugin and skill marketplaces</summary>
<br>

For plugin installation, enter these commands in Claude Code:

```text
/plugin marketplace add addsumtech/slides_maker
/plugin install slide-maker@slides-maker
```

Other distribution options: [Tencent SkillHub](https://skillhub.cloud.tencent.com/skills/slides-maker) and [ClawHub](https://clawhub.ai/dong845/skills/slide-maker). OpenClaw users can follow the ClawHub installation instructions.

</details>

<details>
<summary>Manual installation from source</summary>
<br>

With Git and Python installed, run these commands in order:

```bash
git clone --depth 1 https://github.com/addsumtech/slides_maker.git
cd slides_maker
python3 -m pip install -r skills/slide-maker/requirements.txt
python3 skills/slide-maker/scripts/install_skill.py --target all
```

`all` copies the skill into the assistant skill directories found on your machine. If none are found, it uses the host-neutral `~/.agents/skills/` directory. To select one, replace `all` with `agents`, `codex` or `claude`.

</details>

<details>
<summary>What software do I need?</summary>
<br>

The first presentation request checks this and attempts to install missing Python packages. For system tools it shows you the command.

You need **Python 3.9+**, **LibreOffice** to render page previews, and librsvg, cairosvg or a Chrome-family browser to rasterize SVG icons.

| OS | LibreOffice | SVG icons |
| --- | --- | --- |
| macOS | `brew install --cask libreoffice` | `brew install librsvg` |
| Linux (Ubuntu / Debian) | `sudo apt install libreoffice` | `sudo apt install librsvg2-bin` |
| Windows | `winget install TheDocumentFoundation.LibreOffice` | Install Chrome or Edge |

Windows has less test coverage. If your terminal only provides the `python` command, replace `python3` in the examples with `python`.

</details>

<details>
<summary>Updates and generated images</summary>
<br>

When a newer version is available, slide-maker asks before updating. It stays quiet when current or offline. Remote version information is cached for 24 hours; local changes are checked each time. To disable version notifications, set `export SLIDE_MAKER_NO_VERSION_CHECK=1`.

Ask for image generation when you need a cover or illustrations. It uses the image tool of your AI assistant, or an OpenAI API key you configure. For a live event, if your assistant has a free image tool, one of the three designs is built around a generated picture. Image generation is optional: native text, shapes and charts do not depend on it.

</details>

## Troubleshooting

If generation or rendering fails, ask your assistant to run the skill's `scripts/check_env.py`. It lists what is missing and how to fix it. For a global installation you can run it yourself:

```bash
python3 ~/.agents/skills/slide-maker/scripts/check_env.py   # host-neutral
python3 ~/.codex/skills/slide-maker/scripts/check_env.py    # Codex
python3 ~/.claude/skills/slide-maker/scripts/check_env.py   # Claude Code
```

For build errors, fonts, rendering and image sourcing, see [Troubleshooting & FAQ](skills/slide-maker/references/troubleshooting-faq.md). If the problem persists, open an [issue](https://github.com/addsumtech/slides_maker/issues) with the error output.

## Security and license

See [SECURITY.md](SECURITY.md) for reporting security issues. The project uses the [MIT license](LICENSE). Free and open source, built by [Addsum](https://addsumtech.com/).

## Sponsor

[![Infistar.cc](docs/sponsors/infistar-en.png)](https://www.infistar.cc/register?aff=7EYG68N9&ref_source=link)

slides_maker × Infistar.cc | Claude, GPT, Gemini, Grok, DeepSeek & more, one key, a fraction of official prices

💥 Up to 99% off: from 0.1x official pricing

✅ Official upstreams, 100% genuine models: no downgrades, no dilution, every model verifiable

⚡ 1,000+ redundant routes with automatic failover: one route stumbles, the next takes over

🧩 200+ models from 16 brands: text, image and video with one key

🏆 Recommended by 100+ top open-source projects, the largest with 100k+ stars

🎯 Run multi-agent analysis and AI illustration with multiple models through one key, at a fraction of official prices

🎁 slides_maker users: sign up through the exclusive link and get CNY 5 free

https://www.infistar.cc/register?aff=7EYG68N9&ref_source=link
