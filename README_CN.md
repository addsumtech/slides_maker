<p align="center">
  <a href="https://slides.addsumtech.com/cn/"><img src="docs/readme/banner-zh.webp" alt="slide-maker 可以把你的材料做成可编辑的 PPT。背景展示了 30 份 PPT 的封面。" width="100%"></a>
</p>

<p align="center">
  <a href="README.md"><strong>English</strong></a> · <strong>简体中文</strong>
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-yellow.svg"></a>
  <img alt="Claude Code" src="https://img.shields.io/badge/Claude_Code-supported-5b5bd6">
  <img alt="Codex" src="https://img.shields.io/badge/Codex-supported-111827">
  <a href="https://skillhub.cloud.tencent.com/skills/slides-maker"><img alt="腾讯 SkillHub" src="https://img.shields.io/badge/%E8%85%BE%E8%AE%AF_SkillHub-%E7%AB%8B%E5%8D%B3%E8%8E%B7%E5%8F%96-2f6feb"></a>
  <a href="https://clawhub.ai/dong845/skills/slide-maker"><img alt="ClawHub" src="docs/badges/clawhub_cn.svg"></a>
  <!-- vl:vl-badge-zh --><a href="https://slides.addsumtech.com/cn/#languages"><img alt="38 套可复用的 PPT 设计" src="https://img.shields.io/badge/PPT%20%E8%AE%BE%E8%AE%A1-38-c2410c"></a><!-- /vl -->
</p>

slide-maker 是一款开源的 PPT 制作技能。装好后，把论文、文档或代码仓库发给你常用的 AI 助手，它就能帮你梳理内容、设计版式，生成一份 `.pptx` 文件。手头没有材料，也可以只给一个主题。生成的文字、形状和图表都能在 PowerPoint 里继续修改。

## 最新动态

**2026 年 12 月**

- **[<!-- vl:design-count -->38<!-- /vl --> 套可复用的 PPT 设计](https://slides.addsumtech.com/cn/#languages)**。每套都有完整的 PPT，可以在线播放，也可以下载 `.pptx`。看中哪套，就复制提示词，和自己的材料一起发给 AI 助手。
- **先看样张，再选风格。** 没有指定模板时，slide-maker 会用你的内容做出三套样张，选好后再做完整的 PPT。年会、发布会这类现场展示，给三套不同的设计；汇报、讲课这类以内容为主的，给两套设计和一套结构化版式。

其他更新见[更新日志](CHANGELOG.md)。

## 视频演示

https://github.com/user-attachments/assets/025e5e32-bfbb-4f68-960f-56849f3e44c5

<p align="center"><sub>这段视频是我们用开源工具 <a href="https://github.com/addsumtech/topic-to-video"><strong>topic-to-video</strong></a> 制作的。给它一个主题或一份 PPT，就能生成带旁白的讲解视频。</sub></p>

## 快速开始

在终端运行下面的命令，按提示选择 AI 助手和安装范围。

```bash
npx skills add addsumtech/slides_maker
```

装好后，直接告诉 AI 助手你要做什么。如果用的是 Claude Code，也可以先输入 `/slide-maker`。

```text
请用 slide-maker 读一下 paper.pdf，
帮我做一份中文组会 PPT。
我要讲给导师和同学听，时间是 12 分钟。
做 15 页左右，多放图，少放文字。
先给我看大纲和几页样张。
```

如果你没说要讲多久、做多少页或用什么风格，助手会接着问。简单回答就行，也可以直接说「你来定」。首次使用时，助手会检查电脑上还缺哪些工具，并告诉你怎么安装。

<details>
<summary>更多用法和提示词示例</summary>

#### 用手头的材料做 PPT

除了论文，你还可以提供 Word 文档、Excel 表格、CSV 文件、图片、音频或视频。助手会整理内容，标明出处。如果只有一个主题，它会先上网查资料。

#### 给新同事介绍代码仓库

```text
请用 slide-maker 介绍这个代码仓库。
PPT 是给新同事看的，
重点讲清楚系统架构和主要流程。
```

#### 参考已有 PPT 的设计

```text
沿用 /path/ref.pptx 的字体、配色和版式，
把 paper.pdf 做成一份中文汇报。
```

如果有品牌手册或 Logo，也可以一起发给助手。它会提取字体和配色，等你确认后再保存，方便下次沿用或调整。

#### 指定页面结构和颜色

```text
请用 slide-maker 把这份季度总结做成汇报 PPT。
每页顶部放标题，底部用一句话写结论。
主色用深蓝，背景用白色。
```

#### 指定页面尺寸

告诉助手你要在什么地方展示。除了常用的 16:9、4:3，还支持 1:1、小红书 3:4 图文、9:16 竖版、A4 单页和学术海报。助手会按实际尺寸重新排版。

</details>

<a name="ppt-示例与模板"></a>

<!-- vl:vl-heading-zh -->

## 38 套可复用的 PPT 设计

<!-- /vl -->

点开图片就能逐页查看整份 PPT。想用同样的设计，点「沿用设计」→「复制提示词」，再把提示词和自己的材料一起发给 AI 助手。也可以直接下载 PPTX，在 PowerPoint 里修改。

<!-- vl:vl-gallery-zh -->
<table>
  <tr>
    <td align="center" width="33%" valign="top">
      <a href="https://slides.addsumtech.com/deck.html?deck=comic&amp;lang=zh"><img src="docs/readme/decks/comic.webp" alt="用漫画分镜模板做的一整套 PPT，其中四页"></a><br/>
      <sub><strong>漫画分镜</strong><br/>复盘会的开场故事<br/>
      <a href="https://slides.addsumtech.com/deck.html?deck=comic&amp;lang=zh#look">沿用设计</a> · <a href="https://slides.addsumtech.com/showcase/comic/comic.pptx">下载 PPTX</a></sub>
    </td>
    <td align="center" width="33%" valign="top">
      <a href="https://slides.addsumtech.com/deck.html?deck=stainedglass&amp;lang=zh"><img src="docs/readme/decks/stainedglass.webp" alt="用彩绘玻璃模板做的一整套 PPT，其中四页"></a><br/>
      <sub><strong>彩绘玻璃</strong><br/>一场晚间讲座<br/>
      <a href="https://slides.addsumtech.com/deck.html?deck=stainedglass&amp;lang=zh#look">沿用设计</a> · <a href="https://slides.addsumtech.com/showcase/stainedglass/stainedglass.pptx">下载 PPTX</a></sub>
    </td>
    <td align="center" width="33%" valign="top">
      <a href="https://slides.addsumtech.com/deck.html?deck=recipe&amp;lang=zh"><img src="docs/readme/decks/recipe.webp" alt="用食谱卡模板做的一整套 PPT，其中四页"></a><br/>
      <sub><strong>食谱卡</strong><br/>一堂烹饪课<br/>
      <a href="https://slides.addsumtech.com/deck.html?deck=recipe&amp;lang=zh#look">沿用设计</a> · <a href="https://slides.addsumtech.com/showcase/recipe/recipe.pptx">下载 PPTX</a></sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="33%" valign="top">
      <a href="https://slides.addsumtech.com/deck.html?deck=ink&amp;lang=zh"><img src="docs/readme/decks/ink.webp" alt="用水墨模板做的一整套 PPT，其中四页"></a><br/>
      <sub><strong>水墨</strong><br/>博物馆公开讲座<br/>
      <a href="https://slides.addsumtech.com/deck.html?deck=ink&amp;lang=zh#look">沿用设计</a> · <a href="https://slides.addsumtech.com/showcase/ink/ink.pptx">下载 PPTX</a></sub>
    </td>
    <td align="center" width="33%" valign="top">
      <a href="https://slides.addsumtech.com/deck.html?deck=wayfinding&amp;lang=zh"><img src="docs/readme/decks/wayfinding.webp" alt="用导视线路模板做的一整套 PPT，其中四页"></a><br/>
      <sub><strong>导视线路</strong><br/>一场设计分享<br/>
      <a href="https://slides.addsumtech.com/deck.html?deck=wayfinding&amp;lang=zh#look">沿用设计</a> · <a href="https://slides.addsumtech.com/showcase/wayfinding/wayfinding.pptx">下载 PPTX</a></sub>
    </td>
    <td align="center" width="33%" valign="top">
      <a href="https://slides.addsumtech.com/deck.html?deck=poster&amp;lang=zh"><img src="docs/readme/decks/poster.webp" alt="用海报大字模板做的一整套 PPT，其中四页"></a><br/>
      <sub><strong>海报大字</strong><br/>议会上的八分钟发言<br/>
      <a href="https://slides.addsumtech.com/deck.html?deck=poster&amp;lang=zh#look">沿用设计</a> · <a href="https://slides.addsumtech.com/showcase/poster/poster.pptx">下载 PPTX</a></sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="33%" valign="top">
      <a href="https://slides.addsumtech.com/deck.html?deck=drafting&amp;lang=zh"><img src="docs/readme/decks/drafting.webp" alt="用蓝图技术线稿模板做的一整套 PPT，其中四页"></a><br/>
      <sub><strong>蓝图技术线稿</strong><br/>工程方案评审<br/>
      <a href="https://slides.addsumtech.com/deck.html?deck=drafting&amp;lang=zh#look">沿用设计</a> · <a href="https://slides.addsumtech.com/showcase/drafting/drafting.pptx">下载 PPTX</a></sub>
    </td>
    <td align="center" width="33%" valign="top">
      <a href="https://slides.addsumtech.com/deck.html?deck=bricks&amp;lang=zh"><img src="docs/readme/decks/bricks.webp" alt="用积木模板做的一整套 PPT，其中四页"></a><br/>
      <sub><strong>积木</strong><br/>一堂数学社团课<br/>
      <a href="https://slides.addsumtech.com/deck.html?deck=bricks&amp;lang=zh#look">沿用设计</a> · <a href="https://slides.addsumtech.com/showcase/bricks/bricks.pptx">下载 PPTX</a></sub>
    </td>
    <td align="center" width="33%" valign="top">
      <a href="https://slides.addsumtech.com/deck.html?deck=broadsheet&amp;lang=zh"><img src="docs/readme/decks/broadsheet.webp" alt="用报纸头版模板做的一整套 PPT，其中四页"></a><br/>
      <sub><strong>报纸头版</strong><br/>面向公众的年度汇报<br/>
      <a href="https://slides.addsumtech.com/deck.html?deck=broadsheet&amp;lang=zh#look">沿用设计</a> · <a href="https://slides.addsumtech.com/showcase/broadsheet/broadsheet.pptx">下载 PPTX</a></sub>
    </td>
  </tr>
</table>
<!-- /vl -->

<p align="center"><a href="https://slides.addsumtech.com/cn/#languages"><strong>查看全部 <!-- vl:design-count -->38<!-- /vl --> 套设计</strong></a></p>

<details>
<summary>怎么用自己的材料做 PPT？</summary>
<br>

复制提示词后，再补上你要讲给谁听、做多少页、重点讲什么。

```text
把这份方案做成 8 页 PPT，
给工程团队开评审会用。
讲清楚系统架构、实施步骤和要优先排查的风险。
```

想试试编辑效果？下载[《Transformer 架构精读》](https://slides.addsumtech.com/templates/decks/zh/transformer-talk/template.pptx)，在 PowerPoint 里改一改第 4 页的表格和第 11 页的图表数据。

</details>

## 工作流程

<p align="center"><img src="docs/readme/how-it-works-zh.webp" alt="以一份 PPT 为例，展示从材料到成品的六个步骤。先提供材料或主题，确认大纲，再从三组样张中选一种风格，分别是为主题设计、现成模板和结构化版式。助手按选定的风格逐页制作，检查并修改后，交付 PPT、演讲备注、PDF 和网页预览。" width="880"></p>

- **检查每一页。** slide-maker 会检查成品和预览图，找出文字溢出、图文重叠、字体不清晰或对比度不足的地方，并核对关键数字的出处。正式汇报前，建议你再确认一遍数据和结论。
- **选择评审方式。** 看过预览后，你可以决定要检查得多细。如果助手支持多智能体协作，就由没参与制作的 AI 独立评审内容和设计，再把修改意见交给负责制作的 AI。
- **直接说你想怎么改。** 比如「把第 7 页改成图表」「精简到 10 页」或「讲稿再短一点」。助手会修改原来的生成脚本，重新制作 PPT。
- **记住你的偏好。** 助手会把你的要求和反馈记在本机，交付时告诉你保存了哪些设计偏好。你随时可以删除这些记录。要保存个人背景或增加长期规则，助手会先征得你的同意。

slide-maker 免费开源。制作 PPT 会用到你的 AI 订阅或 API 额度，具体用量取决于材料长度、页数、是否生成图片，以及你选择的评审方式。

<details>
<summary>怎么选评审方式？</summary>
<br>

| 评审方式 | 检查范围 |
| --- | --- |
| `fast`（快速，默认） | 一名 AI 评审同时检查内容和设计，通常只评一轮，抽查约 5 条关键结论的出处。 |
| `standard`（标准） | 两名 AI 评审分别检查内容和设计，最多两轮，抽查约 10 条关键结论的出处。 |
| `thorough`（深入） | 多名 AI 评审分工检查，最多三轮。核对所有关键结论的出处，必要时交叉验证。适合答辩、路演等重要场合。 |
| `none`（跳过） | 看过预览后，你可以明确要求跳过独立评审，同时跳过这一阶段对原始资料的复核。 |

较长的 PPT 会分章节评审，最后再检查全文是否连贯。如果你让助手代选，它至少会做一轮快速评审。

</details>

<details>
<summary>技术原理</summary>
<br>

- **分工协作。** 内容策划根据材料提出两三种讲法，`arc_divergence.py` 会检查这些思路是否有实质差别。选定思路后，设计师确定视觉风格，制作助手准备素材。不支持多智能体协作时，由同一个助手分步完成。
- **样张预览。** `option_pages.py` 用同一份内容试排出三种风格，分别生成 `.pptx` 文件和预览图。现成模板只有适合你的主题和观众时，才会作为其中一种。你选好风格后，助手就从这几页开始制作整份 PPT。
- **页面制作。** 助手可以针对你的主题单独设计，也可以沿用内置模板或你提供的模板。另外还有 13 种结构化版式，比如卡片、表格、章节标签和阶梯，助手也能按你的描述新做一种。DeckKit 生成的文本框、形状和图表都能在 PowerPoint 里继续编辑。
- **成品检查。** 程序会读取 `.pptx` 和预览图，检查重点页是否突出、深浅背景的搭配是否符合设计方案，还会回到原始材料中核对关键数字。
- **独立评审与修改。** 负责制作的 AI 根据评审意见修改 PPT。每次评审通过都要有相应的记录。如果达到评审次数上限后仍有重要问题，助手会逐项说明。
- **从观众的角度检查。** 让没看过大纲的 AI 只看幻灯片，回答「这页主要讲什么」「哪里看不清」等问题。程序再对照原定要点，标出可能引起误解的地方。
- **交付前核对。** Claude Code、Codex 等都能运行同一套脚本。Codex 还会在交付前确认检查记录与最终的 PPT 一致。

**管理偏好。** 用 `memory.py recall --step design` 查看设计偏好、要避开的做法和你定下的规则。用 `memory.py forget` 可以删除指定记录。如果一条规则连续几次没用上，助手会问你是否还要保留。

偏好记录放在你的用户目录下。助手会拒绝保存含有邮箱、电话号码、证件号等个人信息的记录。以前用过 slide-maker 的用户首次启用记忆功能时，可以选择是否从过往的制作记录中整理偏好。这个过程不会打开旧 PPT。

</details>

## PPT 做好后

`.pptx` 文件和生成脚本默认保存在电脑的「下载」目录下，文件夹与 PPT 同名。

- **在 PowerPoint 里修改。** 文字、形状和图表数据都能直接改。照片、插画和论文截图仍是图片。公式会尽量保留为可编辑的文本，分式、矩阵等复杂公式有时会转成图片。
- **演讲时看备注。** 如果是上台用的 PPT，助手会把每页的讲稿写在「备注」栏里。需要分步讲解时，还可以设置成每点击一次就显示一部分内容。
- **分享给别人。** 确认定稿后，助手会生成 PDF 和网页预览，也可以按你的要求提前生成。只想让对方看内容，发 PDF 就行。分享网页预览时，把 `viewer.html` 和 `render/` 文件夹一起打包，对方解压后打开 `viewer.html` 就能看。
- **恢复旧版本。** 你可以让助手对比两个版本，恢复整份 PPT，或只改回其中几页。比如「把第 5 页换回上一版，其他页别动」。

## 安装与环境

通常按[快速开始](#快速开始)里的方法安装就够了。想在所有项目里使用 slide-maker，安装时选择「全局」。如果终端提示找不到 `npx`，或 Node.js 版本过旧，请安装 [Node.js](https://nodejs.org/en/download) 22.20 或更高版本，重新打开终端后再试。

<details>
<summary>常用安装选项</summary>
<br>

- 加上 `-g` 即可全局安装。
- 用 `-a claude-code` 或 `-a codex` 指定 AI 助手，安装时就不用再选一次。
- 加上 `-y` 可以跳过安装确认。

完整选项见 [npx skills 安装说明](https://github.com/vercel-labs/skills)。

</details>

<details>
<summary>通过 Claude Code 插件或技能市场安装</summary>
<br>

如果想以插件的方式安装，请在 Claude Code 中依次输入以下两条命令。

```text
/plugin marketplace add addsumtech/slides_maker
/plugin install slide-maker@slides-maker
```

你也可以从[腾讯 SkillHub](https://skillhub.cloud.tencent.com/skills/slides-maker) 或 [ClawHub](https://clawhub.ai/dong845/skills/slide-maker) 安装。如果你用的是 OpenClaw，请按 ClawHub 页面上的说明操作。

</details>

<details>
<summary>从源码手动安装</summary>
<br>

先确认电脑上装有 Git 和 Python，再在终端中依次运行以下命令。

```bash
git clone --depth 1 https://github.com/addsumtech/slides_maker.git
cd slides_maker
python3 -m pip install -r skills/slide-maker/requirements.txt
python3 skills/slide-maker/scripts/install_skill.py --target all
```

`--target all` 会自动查找本机各个 AI 助手的技能目录，分别安装 slide-maker。找不到时，默认安装到 `~/.agents/skills/`。只想装到某个目录时，把 `all` 换成 `agents`、`codex` 或 `claude`。

</details>

<details>
<summary>需要安装哪些软件？</summary>
<br>

第一次制作 PPT 时，slide-maker 会检查运行环境，尝试自动安装缺少的 Python 包。如果还缺系统工具，它会给出相应的安装命令。

请准备好 **Python 3.9 或更高版本** 和 **LibreOffice**。LibreOffice 用来生成页面预览。处理 SVG 图标还需要 librsvg、CairoSVG 或 Chrome 系浏览器，任选其一即可。

| 系统 | LibreOffice | SVG 图标处理工具 |
| --- | --- | --- |
| macOS | `brew install --cask libreoffice` | `brew install librsvg` |
| Linux（Ubuntu / Debian） | `sudo apt install libreoffice` | `sudo apt install librsvg2-bin` |
| Windows | `winget install TheDocumentFoundation.LibreOffice` | 安装 Chrome 或 Edge |

目前在 Windows 上的测试还不够全面。如果终端只认 `python` 命令，可以把示例中的 `python3` 换成 `python`。

</details>

<details>
<summary>版本更新和图片生成</summary>
<br>

发现新版本时，slide-maker 会问你是否更新。已经是最新版或电脑未联网时，不会弹出提醒。线上版本信息会缓存 24 小时，本地改动则每次都会检查。要关闭版本提醒，可以在终端运行 `export SLIDE_MAKER_NO_VERSION_CHECK=1`。

需要封面或插画时，直接告诉助手。它可以调用自带的图片生成工具，也可以使用你配置的 OpenAI API 密钥。做年会、发布会这类现场展示时，如果助手自带免费的生图工具，三套样张里会有一套以生成的图片为主。即使没有图片生成工具，仍能正常制作可编辑的文字、形状和图表。

</details>

## 遇到问题

如果生成 PPT 或预览时报错，可以让 AI 助手运行 `scripts/check_env.py`，查看缺少哪些工具、怎么安装。全局安装的用户也可以根据安装位置，选择下面对应的一条命令自行检查。

```bash
python3 ~/.agents/skills/slide-maker/scripts/check_env.py   # 通用目录
python3 ~/.codex/skills/slide-maker/scripts/check_env.py    # Codex
python3 ~/.claude/skills/slide-maker/scripts/check_env.py   # Claude Code
```

遇到制作失败、字体显示异常、预览报错或图片来源不清等问题，可以先看[故障排查与常见问题](skills/slide-maker/references/troubleshooting-faq.md)。如果仍然无法解决，请到 [Issues](https://github.com/addsumtech/slides_maker/issues) 反馈，并附上报错信息。

## 安全与开源协议

如需报告安全问题，请按 [SECURITY.md](SECURITY.md) 中的说明操作。slide-maker 采用 [MIT 协议](LICENSE)，免费开源，由[增和科技 Addsum](https://addsumtech.com/cn/) 开发。

## 商业赞助

[![Infistar.cc](docs/sponsors/infistar-cn.png)](https://www.infistar.cc/register?aff=7EYG68N9&ref_source=link)

slides_maker × Infistar.cc 无限星河｜Claude、GPT、Gemini、Grok、DeepSeek 等全家桶，一个 Key，官方价的零头

💥 低至官方 0.1 折，省 99%：同样的模型，只花官方价的零头

✅ 官方渠道，100% 官方纯血模型：不降智、不掺水，每个模型都能验真

⚡ 上千线路安全冗余自动切换：一条线出问题马上换下一条，不再总是报错

🧩 200+ 个模型、16 个品牌：文本、图片、视频一个 Key 全搞定

🏆 100+ 顶级开源项目都在推荐，最高 10 万+ star

🎯 多智能体分析和 AI 配图，一个 Key 使用多家模型，只花官方价的零头

🎁 slides_maker 用户专属：通过专属链接注册直接送人民币 5 元

https://www.infistar.cc/register?aff=7EYG68N9&ref_source=link
