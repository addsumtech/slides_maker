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

- **December 2026: the <!-- vl:count-all -->thirty<!-- /vl --> templates, reworked.** Each one now has a finished deck built on it: 30 decks, 424 slides. [Play them online or download the `.pptx`](https://slides.addsumtech.com/?lang=en#languages).
- **December 2026: pick your design from real slides.** You compare four designs, each shown as finished slides in your own words: one or two drawn for your topic, a ready-made template, and always one classic structured deck.
- Everything else is in the [changelog](CHANGELOG.md).

https://github.com/user-attachments/assets/8b194041-f5d5-4cfe-8bec-c6b79d216999

<p align="center"><sub>Made with <a href="https://github.com/addsumtech/topic-to-video"><strong>topic-to-video</strong></a>, our open-source skill that turns any topic or deck into a narrated video</sub></p>

## Quick start

Run this in a terminal, then choose your assistant and where to install:

```bash
npx skills add addsumtech/slides_maker
```

Then ask your assistant for a presentation:

```text
Use slide-maker to turn paper.pdf into an English lab-meeting presentation.
Audience: my advisor and labmates. A 12-minute live talk, about 15 slides.
Keep it visual and concise. Show me the outline and design directions first.
```

It asks about anything that changes the plan, such as audience, slide count and style. Short answers are enough, and “you decide” hands the choice over. The first run checks your computer and guides you through anything missing.

<details>
<summary>More ways to ask</summary>

From a repository:

```text
Use slide-maker to introduce this codebase to new teammates.
Focus on the architecture and main workflows.
```

With a reference deck, saying which parts to use:

```text
Use the typography, colours and layouts in /path/ref.pptx as a reference.
Build a new English presentation using the content of paper.pdf.
```

Claude Code also accepts `/slide-maker`.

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

Add your audience, slide count and key points to the prompt you copied.

```text
Turn the proposal into an 8-slide presentation for our engineering team.
Explain the architecture, the order of implementation and which risks to test first.
```

To try editing a deck in PowerPoint, download [Inside the Transformer](https://slides.addsumtech.com/templates/decks/en/transformer-talk/template.pptx). Change the table on slide 4 or the chart data on slide 11.

</details>

## How it works

<p align="center"><img src="docs/readme/how-it-works-en.webp" alt="Six steps shown with one real deck. 1, your material: a paper, data, a repository or only a topic. 2, an outline, which you approve. 3, four designs shown as real slides, of which you pick one. 4, every page is built in that design. 5, checks measure the finished file and independent reviewers look at every page; what they find goes back to step 4. 6, you get the PowerPoint file, a PDF, a browser preview and speaker notes." width="880"></p>

- **It checks the file it built, not its plan.** Scripts read the finished `.pptx` and its rendered pages for overflow, overlaps, fonts and contrast, and trace key figures back to your sources. Before a formal presentation, confirm yourself that the key data and conclusions say what you mean.
- **Someone else reviews it.** Independent reviewers read the content and the design, and the deck is revised until they agree. You choose how thorough the review is.
- **You revise by talking.** “Turn slide 7 into a chart”, “make it 10 slides”, “shorten the notes”: the deck is rebuilt from its own script.
- **It remembers what you teach it.** Your requests are logged on your computer in your own words. One that keeps coming back is proposed as a standing preference and saved only if you say yes. `memory.py recall` shows what it knows, `memory.py forget` removes a line, and personal identifiers are refused.

The skill is free. Running it uses your AI subscription or API credits; slide count, source length, image generation and review level decide how much.

<details>
<summary>Review levels</summary>

| `review:` | Scope |
| --- | --- |
| `fast` (default) | One round covering content and design, checking about five key claims. |
| `standard` | Separate content and design reviewers, up to two rounds, checking about ten key claims. |
| `thorough` | A fuller panel with cross-checks where required, up to three rounds, checking all key claims. Suited to defenses, pitches and other high-stakes talks. |
| `none` | Your explicit choice after viewing the render: skip independent review, including its source re-check. |

Long decks are reviewed by section as well as for overall coherence. Delegating the choice runs at least `fast`; it never skips review automatically.

</details>

<details>
<summary>Under the hood</summary>

| Technique | What it does |
| --- | --- |
| Multi-agent roles | A content planner reads your material and proposes 2–3 competing story arcs (`arc_divergence.py` checks they really differ before one is picked); an art director writes the design plan; build-time workers prepare assets. Each runs in its own context when the host can dispatch subagents, otherwise inline. |
| Native, editable PPTX | DeckKit builds real text boxes, shapes and charts, not screenshots, in a look drawn for your topic, one of the 30 templates or your own. |
| Real slides to choose from | `option_pages.py` builds each design direction as a real `.pptx` in your own words and renders it. The one you pick is the start of the deck. |
| Gates on the built file | Deterministic checks read the `.pptx` and its rendered pages: overflow, overlaps, fonts, contrast, whether the planned hero page and light/dark rhythm actually landed, and whether each number traces back to your source. |
| Actor–critic loop | Independent critics review content and design; the deck is revised until a critic consents, and a consent must cite the exact review it rests on. |
| Blind read-back | A separate reader gets only the rendered images and a fixed question list; where its reading disagrees with the plan, that is a finding. |
| Memory | `memory.py recall --step design` returns your profile, standing preferences, vetoes and the rules you taught, so any agent applies them. A rule you keep skipping is put back to you. It is stored under your home folder. Returning users are asked once whether the records past decks left may seed it; new users start fresh. |
| Any agent runtime | Claude Code, Codex and other agents run the same scripts; Codex runs get an extra delivery gate. |

</details>

## What you get

| Item | Details |
| --- | --- |
| **Editable PPTX** | Text boxes, native shapes and native charts whose values you can change. Photos, illustrations and cropped paper figures stay images. |
| **Equations** | Editable math text where possible; fractions, matrices and other two-dimensional layouts may be rendered as images. |
| **Notes and animation** | Speaker notes for each slide of a talk. Click builds are optional. |
| **Previews and script** | A PDF, a browser preview and the script that generated the deck, in a folder named after it in your Downloads folder. |
| **Your brand** | Fonts and colours taken from brand guidelines, a logo or an existing deck, confirmed with you and saved for reuse. Your current request takes priority. |
| **Version history** | Compare builds, and restore a whole deck or selected slides. |
| **Any size** | 16:9, 4:3, 1:1, rednote 3:4 cards, 9:16 portrait, A4 one-pagers and academic posters, each with its own layout. |
| **Any source** | Papers, repositories, Word, Excel, CSV, images, audio and video, with sources tracked. With only a topic, it researches online first. |

## Installation and setup

The command in [Quick start](#quick-start) is all most people need. Choose a global installation to use the skill in every project. If `npx` is not found or your Node.js is too old, install [Node.js](https://nodejs.org/en/download) 22.20 or later, reopen the terminal and try again.

<details>
<summary>Options of the install command</summary>

- `-g`: install globally for use across projects.
- `-a claude-code` or `-a codex`: select an assistant without the tool-selection prompt.
- `-y`: skip installation confirmation.

See the [npx skills documentation](https://github.com/vercel-labs/skills) for all options.

</details>

<details>
<summary>Claude Code plugin and skill marketplaces</summary>

For plugin installation, enter these commands in Claude Code:

```text
/plugin marketplace add addsumtech/slides_maker
/plugin install slide-maker@slides-maker
```

Other distribution options: [Tencent SkillHub](https://skillhub.cloud.tencent.com/skills/slides-maker) and [ClawHub](https://clawhub.ai/dong845/skills/slide-maker). OpenClaw users can follow the ClawHub installation instructions.

</details>

<details>
<summary>Manual installation from source</summary>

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
<summary>What it needs on your computer</summary>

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

When a newer version is available, slide-maker asks before updating. It stays quiet when current or offline. Remote version information is cached for 24 hours; local changes are checked each time. To disable version notifications, set `export SLIDE_MAKER_NO_VERSION_CHECK=1`.

Ask for image generation when you need a cover or illustrations. It uses the image tool of your AI assistant, or an OpenAI API key you configure. It is optional: native text, shapes and charts do not depend on it.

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
