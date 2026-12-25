<p align="center">
  <a href="https://slides.addsumtech.com/cn/"><img src="docs/readme/banner-zh.webp" alt="slide-maker：把你的材料做成可以编辑的 PPT。背景是它做的三十套完整 PPT 的封面。" width="100%"></a>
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
  <!-- vl:vl-badge-zh --><a href="https://slides.addsumtech.com/cn/#languages"><img alt="模板库: 30" src="https://img.shields.io/badge/%E6%A8%A1%E6%9D%BF%E5%BA%93-30-c2410c"></a><!-- /vl -->
</p>

slide-maker 是一个开源技能，装在你正在用的 AI 助手里。给它论文、代码仓库、文档，或者只给一个主题，它会整理内容、设计页面，生成一份 `.pptx`，里面的文字、形状和图表都能在 PowerPoint 里继续改。

## 最新动态

- **2026 年 12 月：<!-- vl:count-all-zh -->三十<!-- /vl -->套模板全部更新。** 每套都配了一份用它做的完整 PPT，一共 30 份、424 页，[可以在线播放，也可以下载 `.pptx`](https://slides.addsumtech.com/cn/#languages)。
- **2026 年 12 月：看着真实页面选设计。** 动手之前，你会看到四种设计，每种都是用你的内容做好的几页：一到两种专门为你的主题画，一种用现成模板，还有一种始终是常规的结构化 PPT。
- 其他更新见[更新日志](CHANGELOG.md)。

https://github.com/user-attachments/assets/025e5e32-bfbb-4f68-960f-56849f3e44c5

<p align="center"><sub>视频用我们开源的 <a href="https://github.com/addsumtech/topic-to-video"><strong>topic-to-video</strong></a> 制作，它能把任何主题或 PPT 做成讲解视频</sub></p>

## 快速开始

在终端运行下面这行命令，再按提示选择 AI 助手和安装范围：

```bash
npx skills add addsumtech/slides_maker
```

然后直接向 AI 助手提需求：

```text
用 slide-maker，根据 paper.pdf 做一份中文组会汇报。
观众是导师和同学，现场讲 12 分钟，约 15 页。
图多字少，先给我看内容结构和设计方向。
```

观众、页数、风格这类影响方案的信息，它会来问你，短句回答就行；想让它代选，说“你定”。第一次使用会检查电脑环境，缺什么按提示装。

<details>
<summary>更多提需求的方式</summary>

从代码仓库开始：

```text
用 slide-maker，按这个代码仓库做一份给新同事看的技术介绍。
重点讲架构和主要流程。
```

有参考 PPT 时，说明要参考哪些部分：

```text
参考 /path/ref.pptx 的字体、配色和版式。
用 paper.pdf 的内容重新做一份中文汇报。
```

Claude Code 也可以输入 `/slide-maker`。

</details>

## 模板库

内置<!-- vl:count-all-zh -->三十<!-- /vl -->套模板，每套有两种配色和七类页面：封面、章节、图文、要点、引语、数据、结尾。下面是其中九套，每套都用一份做好的 PPT 来展示，点图片就能播放。

<!-- vl:vl-gallery-zh -->
<table>
  <tr>
    <td align="center" width="33%">
      <a href="https://slides.addsumtech.com/deck.html?deck=comic&amp;lang=zh"><img src="docs/readme/decks/comic.webp" alt="用漫画分镜模板做的一整套 PPT，其中四页"></a><br/>
      <sub><strong>漫画分镜</strong><br/>复盘会的开场故事<br/>
      <a href="https://slides.addsumtech.com/deck.html?deck=comic&amp;lang=zh">播放这套</a> · <a href="https://slides.addsumtech.com/cn/#vl-comic">看模板页面</a></sub>
    </td>
    <td align="center" width="33%">
      <a href="https://slides.addsumtech.com/deck.html?deck=stainedglass&amp;lang=zh"><img src="docs/readme/decks/stainedglass.webp" alt="用彩绘玻璃模板做的一整套 PPT，其中四页"></a><br/>
      <sub><strong>彩绘玻璃</strong><br/>一场晚间讲座<br/>
      <a href="https://slides.addsumtech.com/deck.html?deck=stainedglass&amp;lang=zh">播放这套</a> · <a href="https://slides.addsumtech.com/cn/#vl-stainedglass">看模板页面</a></sub>
    </td>
    <td align="center" width="33%">
      <a href="https://slides.addsumtech.com/deck.html?deck=recipe&amp;lang=zh"><img src="docs/readme/decks/recipe.webp" alt="用食谱卡模板做的一整套 PPT，其中四页"></a><br/>
      <sub><strong>食谱卡</strong><br/>一堂烹饪课<br/>
      <a href="https://slides.addsumtech.com/deck.html?deck=recipe&amp;lang=zh">播放这套</a> · <a href="https://slides.addsumtech.com/cn/#vl-recipe">看模板页面</a></sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="33%">
      <a href="https://slides.addsumtech.com/deck.html?deck=ink&amp;lang=zh"><img src="docs/readme/decks/ink.webp" alt="用水墨模板做的一整套 PPT，其中四页"></a><br/>
      <sub><strong>水墨</strong><br/>博物馆公开讲座<br/>
      <a href="https://slides.addsumtech.com/deck.html?deck=ink&amp;lang=zh">播放这套</a> · <a href="https://slides.addsumtech.com/cn/#vl-ink">看模板页面</a></sub>
    </td>
    <td align="center" width="33%">
      <a href="https://slides.addsumtech.com/deck.html?deck=wayfinding&amp;lang=zh"><img src="docs/readme/decks/wayfinding.webp" alt="用导视线路模板做的一整套 PPT，其中四页"></a><br/>
      <sub><strong>导视线路</strong><br/>一场设计分享<br/>
      <a href="https://slides.addsumtech.com/deck.html?deck=wayfinding&amp;lang=zh">播放这套</a> · <a href="https://slides.addsumtech.com/cn/#vl-wayfinding">看模板页面</a></sub>
    </td>
    <td align="center" width="33%">
      <a href="https://slides.addsumtech.com/deck.html?deck=poster&amp;lang=zh"><img src="docs/readme/decks/poster.webp" alt="用海报大字模板做的一整套 PPT，其中四页"></a><br/>
      <sub><strong>海报大字</strong><br/>议会上的八分钟发言<br/>
      <a href="https://slides.addsumtech.com/deck.html?deck=poster&amp;lang=zh">播放这套</a> · <a href="https://slides.addsumtech.com/cn/#vl-poster">看模板页面</a></sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="33%">
      <a href="https://slides.addsumtech.com/deck.html?deck=drafting&amp;lang=zh"><img src="docs/readme/decks/drafting.webp" alt="用蓝图技术线稿模板做的一整套 PPT，其中四页"></a><br/>
      <sub><strong>蓝图技术线稿</strong><br/>工程方案评审<br/>
      <a href="https://slides.addsumtech.com/deck.html?deck=drafting&amp;lang=zh">播放这套</a> · <a href="https://slides.addsumtech.com/cn/#vl-drafting">看模板页面</a></sub>
    </td>
    <td align="center" width="33%">
      <a href="https://slides.addsumtech.com/deck.html?deck=bricks&amp;lang=zh"><img src="docs/readme/decks/bricks.webp" alt="用积木模板做的一整套 PPT，其中四页"></a><br/>
      <sub><strong>积木</strong><br/>一堂数学社团课<br/>
      <a href="https://slides.addsumtech.com/deck.html?deck=bricks&amp;lang=zh">播放这套</a> · <a href="https://slides.addsumtech.com/cn/#vl-bricks">看模板页面</a></sub>
    </td>
    <td align="center" width="33%">
      <a href="https://slides.addsumtech.com/deck.html?deck=broadsheet&amp;lang=zh"><img src="docs/readme/decks/broadsheet.webp" alt="用报纸头版模板做的一整套 PPT，其中四页"></a><br/>
      <sub><strong>报纸头版</strong><br/>面向公众的年度汇报<br/>
      <a href="https://slides.addsumtech.com/deck.html?deck=broadsheet&amp;lang=zh">播放这套</a> · <a href="https://slides.addsumtech.com/cn/#vl-broadsheet">看模板页面</a></sub>
    </td>
  </tr>
</table>
<!-- /vl -->

<p align="center"><a href="https://slides.addsumtech.com/cn/#languages"><strong>查看全部<!-- vl:count-all-zh -->三十<!-- /vl -->套模板和对应的 PPT</strong></a></p>

### 模板怎么用

在[在线模板库](https://slides.addsumtech.com/cn/#languages)选好画风，复制提示词，连同材料、观众和页数一起发给 AI 助手：

```text
用 slide-maker，选择标本图鉴（herbarium）模板的浅色配色。
根据 notes.md，做一份给初中生讲解的 8 页生物课件。
```

不确定选哪套，可以让它按主题推荐。学校或公司自己的 PPTX 也可以当模板用。

有<!-- vl:count-image-zh -->四<!-- /vl -->套模板是用来排图片的：杂志、柔和、拼贴用你的照片，绘本用一组插画。其余<!-- vl:count-drawn-zh -->二十六<!-- /vl -->套用可编辑的原生形状画成，不需要配图。

## 完整示例

这一组画风克制，页面信息更满：图表旁边配表格，还有示意图、公式、来源和备用页，内容紧凑，依然好读。九份都用真实材料做成，中英各一套。想沿用某一份的设计，把它的 `.pptx` 交给 slide-maker 当参考就行。

<table>
  <tr>
    <td align="center" width="33%">
      <a href="https://slides.addsumtech.com/viewer.html?deck=zh/quarterly-review"><img src="docs/readme/examples/zh/quarterly-review.webp" alt="季度经营复盘示例的几页"></a><br/>
      <sub><strong>季度经营复盘</strong><br/>十二项指标一屏看完，利润率去了哪里也讲清楚<br/>
      <a href="https://slides.addsumtech.com/viewer.html?deck=zh/quarterly-review">在线翻页</a> · <a href="https://slides.addsumtech.com/templates/decks/zh/quarterly-review/template.pptx">下载 .pptx</a></sub>
    </td>
    <td align="center" width="33%">
      <a href="https://slides.addsumtech.com/viewer.html?deck=zh/ev-market-report"><img src="docs/readme/examples/zh/ev-market-report.webp" alt="行业报告示例的几页"></a><br/>
      <sub><strong>行业报告</strong><br/>世界地图、排名和国家表格，一套报纸版式<br/>
      <a href="https://slides.addsumtech.com/viewer.html?deck=zh/ev-market-report">在线翻页</a> · <a href="https://slides.addsumtech.com/templates/decks/zh/ev-market-report/template.pptx">下载 .pptx</a></sub>
    </td>
    <td align="center" width="33%">
      <a href="https://slides.addsumtech.com/viewer.html?deck=zh/thesis-defense"><img src="docs/readme/examples/zh/thesis-defense.webp" alt="毕业答辩示例的几页"></a><br/>
      <sub><strong>毕业答辩</strong><br/>电路图、推导过程，还有应对提问的备用页<br/>
      <a href="https://slides.addsumtech.com/viewer.html?deck=zh/thesis-defense">在线翻页</a> · <a href="https://slides.addsumtech.com/templates/decks/zh/thesis-defense/template.pptx">下载 .pptx</a></sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="33%">
      <a href="https://slides.addsumtech.com/viewer.html?deck=zh/transformer-talk"><img src="docs/readme/examples/zh/transformer-talk.webp" alt="论文精读示例的几页"></a><br/>
      <sub><strong>论文精读</strong><br/>一篇论文的结构图、公式和训练成本<br/>
      <a href="https://slides.addsumtech.com/viewer.html?deck=zh/transformer-talk">在线翻页</a> · <a href="https://slides.addsumtech.com/templates/decks/zh/transformer-talk/template.pptx">下载 .pptx</a></sub>
    </td>
    <td align="center" width="33%">
      <a href="https://slides.addsumtech.com/viewer.html?deck=zh/startup-pitch"><img src="docs/readme/examples/zh/startup-pitch.webp" alt="融资路演示例的几页"></a><br/>
      <sub><strong>融资路演</strong><br/>每个数字都标明出处，没有出处的也直说<br/>
      <a href="https://slides.addsumtech.com/viewer.html?deck=zh/startup-pitch">在线翻页</a> · <a href="https://slides.addsumtech.com/templates/decks/zh/startup-pitch/template.pptx">下载 .pptx</a></sub>
    </td>
    <td align="center" width="33%">
      <a href="https://slides.addsumtech.com/viewer.html?deck=zh/product-launch"><img src="docs/readme/examples/zh/product-launch.webp" alt="新品发布示例的几页"></a><br/>
      <sub><strong>新品发布</strong><br/>芯片框图、前后对比跑分、价格和时间<br/>
      <a href="https://slides.addsumtech.com/viewer.html?deck=zh/product-launch">在线翻页</a> · <a href="https://slides.addsumtech.com/templates/decks/zh/product-launch/template.pptx">下载 .pptx</a></sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="33%">
      <a href="https://slides.addsumtech.com/viewer.html?deck=zh/corporate-training"><img src="docs/readme/examples/zh/corporate-training.webp" alt="企业内训示例的几页"></a><br/>
      <sub><strong>企业内训</strong><br/>方法、改写示范、常见误区和限时练习<br/>
      <a href="https://slides.addsumtech.com/viewer.html?deck=zh/corporate-training">在线翻页</a> · <a href="https://slides.addsumtech.com/templates/decks/zh/corporate-training/template.pptx">下载 .pptx</a></sub>
    </td>
    <td align="center" width="33%">
      <a href="https://slides.addsumtech.com/viewer.html?deck=zh/biology-lesson"><img src="docs/readme/examples/zh/biology-lesson.webp" alt="课堂课件示例的几页"></a><br/>
      <sub><strong>课堂课件</strong><br/>一整堂粉笔课，每一步实验都写明为什么<br/>
      <a href="https://slides.addsumtech.com/viewer.html?deck=zh/biology-lesson">在线翻页</a> · <a href="https://slides.addsumtech.com/templates/decks/zh/biology-lesson/template.pptx">下载 .pptx</a></sub>
    </td>
    <td align="center" width="33%">
      <a href="https://slides.addsumtech.com/viewer.html?deck=zh/pour-over-coffee"><img src="docs/readme/examples/zh/pour-over-coffee.webp" alt="小红书图文，3:4 竖版示例的几页"></a><br/>
      <sub><strong>小红书图文，3:4 竖版</strong><br/>十张竖版卡片，讲清四个数字<br/>
      <a href="https://slides.addsumtech.com/viewer.html?deck=zh/pour-over-coffee">在线翻页</a> · <a href="https://slides.addsumtech.com/templates/decks/zh/pour-over-coffee/template.pptx">下载 .pptx</a></sub>
    </td>
  </tr>
</table>

<p align="center"><sub>英文版见 <a href="README.md#example-decks">English README</a>，网站上还有<a href="https://slides.addsumtech.com/cn/#examples">更多示例</a>。</sub></p>

## 工作流程

<p align="center"><img src="docs/readme/how-it-works-zh.webp" alt="用一份真实 PPT 展示的六个步骤。1，你的材料：论文、数据、代码仓库，或只有主题。2，一份大纲，由你确认。3，四种设计，都是真实页面，由你选一种。4，按选中的设计逐页做出来。5，程序检查成品，没参与制作的评审逐页看过，发现的问题退回第 4 步。6，你拿到 PPT 文件、PDF、网页预览和演讲备注。" width="880"></p>

- **检查的是做出来的文件，不是计划。** 脚本直接读成品 `.pptx` 和渲染后的页面，查溢出、重叠、字体和对比度，并把关键数字对回你的材料。正式汇报前，关键数据和结论是否符合你的原意，还请自己确认一遍。
- **由没参与制作的评审来看。** 独立评审分别读内容和设计，改到通过为止。评审做到多细，由你选。
- **修改靠说。** “第 7 页改成图表”“压到 10 页”“备注短一点”，它会用原来的脚本重新生成。
- **记得你教过它的。** 你提过的要求按原话记在自己电脑上，反复出现的会提议存成长期偏好，你同意才写入。`memory.py recall` 可以查看，`memory.py forget` 可以删掉任意一行，个人身份信息一律不收。

技能本身免费，运行时使用你的 AI 订阅或 API 额度。页数、材料长度、生图和评审力度决定用量。

<details>
<summary>评审档位</summary>

| 评审档位 | 检查范围 |
| --- | --- |
| `fast`（快速，默认） | 一轮内容与设计评审，抽查约五项关键信息。 |
| `standard`（标准） | 内容、设计分别评审，最多两轮，抽查约十项关键信息。 |
| `thorough`（深入） | 更全面的内容、设计与来源检查，最多三轮，核验全部关键信息，适合答辩、路演等重要场合。 |
| `none`（跳过） | 看过预览后，由你明确选择跳过独立评审；同时跳过该环节对原始资料的复核。 |

长篇 PPT 会按章节分工评审，并检查整体连贯性。让它“自己决定”时，默认至少运行 `fast`，不会自动跳过评审。

</details>

<details>
<summary>技术原理</summary>

| 技术 | 作用 |
| --- | --- |
| 多 agent 分工 | 内容策划读你的材料，提出 2–3 条相互竞争的故事线（`arc_divergence.py` 先确认它们真的不同再选）；美术指导写设计方案；构建阶段的执行者准备素材。宿主能派发子 agent 时各自独立上下文运行，否则在主线程内完成。 |
| 原生可编辑 PPTX | DeckKit 生成真实的文本框、形状和图表，而不是截图；画风可以专门为你的主题设计，也可以用 30 套模板之一或你自己的模板。 |
| 用真实页面选设计 | `option_pages.py` 把每个设计方向用你的内容做成真实的 `.pptx` 再渲染出来，你选中的那一份就是正式制作的起点。 |
| 针对成品的闸门 | 确定性检查直接读 `.pptx` 和渲染后的页面：溢出、重叠、字体、对比度、规划的主视觉页和明暗节奏是否真的落地，以及每个数字能否追溯到你的原始材料。 |
| 演员–评审循环 | 独立评审分别审内容和设计，改到评审通过为止；而「通过」必须指明它依据的那份评审记录。 |
| 盲读回看 | 另一个读者只拿到渲染图和固定问题清单；它读出来的意思和方案不一致，就记为问题。 |
| 记忆 | `memory.py recall --step design` 返回你的画像、长期偏好、禁区和你教过的规则，任何 agent 都能照做；一直被跳过的规则会拿回来问你。数据存在你的用户目录下。老用户第一次使用时会被问一次，能否从过往 deck 留下的记录初始化记忆；新用户从零开始。 |
| 任意 agent 运行时 | Claude Code、Codex 和其他 agent 运行同一套脚本；Codex 额外多一道交付闸门。 |

</details>

## 你会拿到什么

| 项目 | 说明 |
| --- | --- |
| **可编辑的 PPTX** | 文本框、原生形状和原生图表，数值可以直接改。照片、插画和裁切的论文图仍是图片。 |
| **公式** | 优先用可编辑的数学文本；分式、矩阵等二维排版可能使用渲染图。 |
| **讲稿与动效** | 演讲型 PPT 附逐页备注，点击渐显按需要添加。 |
| **预览与脚本** | PDF、浏览器预览和生成脚本，放在下载目录下以 PPT 名称命名的文件夹里。 |
| **你的品牌** | 从品牌手册、Logo 或旧 PPT 中提取字体和配色，和你确认后保存复用。当前要求优先。 |
| **版本管理** | 比较不同版本，恢复整份 PPT 或指定页面。 |
| **各种尺寸** | 16:9、4:3、1:1、小红书 3:4 图文、9:16 竖版、A4 单页和学术海报，按画布重新排版。 |
| **各种材料** | 论文、代码仓库、Word、Excel、CSV、图片和音视频，并整理出处。只有主题时，先联网调研。 |

## 安装与环境

大多数人用[快速开始](#快速开始)里的那行命令就够了。想在所有项目里都能用，安装时选择全局。如果提示找不到 `npx`，或 Node.js 版本过旧，请先安装 [Node.js](https://nodejs.org/en/download) 22.20 或更高版本，重新打开终端后再运行。

<details>
<summary>安装命令的选项</summary>

- `-g`：全局安装，可在不同项目中使用。
- `-a claude-code` 或 `-a codex`：直接指定 AI 助手，跳过工具选择。
- `-y`：跳过安装确认。

完整选项见 [npx skills 安装说明](https://github.com/vercel-labs/skills)。

</details>

<details>
<summary>Claude Code 插件和技能市场入口</summary>

Claude Code 支持插件安装，在 Claude Code 中输入：

```text
/plugin marketplace add addsumtech/slides_maker
/plugin install slide-maker@slides-maker
```

也可从[腾讯 SkillHub](https://skillhub.cloud.tencent.com/skills/slides-maker)或 [ClawHub](https://clawhub.ai/dong845/skills/slide-maker) 获取。OpenClaw 用户可按 ClawHub 页面的说明安装。

</details>

<details>
<summary>从源码手动安装</summary>

电脑需已安装 Git 和 Python，在终端中依次运行：

```bash
git clone --depth 1 https://github.com/addsumtech/slides_maker.git
cd slides_maker
python3 -m pip install -r skills/slide-maker/requirements.txt
python3 skills/slide-maker/scripts/install_skill.py --target all
```

`all` 会把技能装进本机已有的 AI 助手技能目录；没有可识别目录时，使用通用的 `~/.agents/skills/`。需要指定目录时，把 `all` 换成 `agents`、`codex` 或 `claude`。

</details>

<details>
<summary>电脑上需要有什么</summary>

首次制作 PPT 时会检查这些，并尝试自动安装缺少的 Python 依赖包；系统工具如有缺失，会给出安装命令。

需要 **Python 3.9+**、用于生成页面预览的 **LibreOffice**，以及用于处理 SVG 图标的 librsvg、cairosvg 或 Chrome 系浏览器。

| 系统 | LibreOffice | SVG 图标处理工具 |
| --- | --- | --- |
| macOS | `brew install --cask libreoffice` | `brew install librsvg` |
| Linux（Ubuntu / Debian） | `sudo apt install libreoffice` | `sudo apt install librsvg2-bin` |
| Windows | `winget install TheDocumentFoundation.LibreOffice` | 安装 Chrome 或 Edge |

Windows 的测试覆盖较少。若终端只有 `python` 命令，可将示例中的 `python3` 换成 `python`。

</details>

<details>
<summary>更新与生图</summary>

有新版本时，slide-maker 会先询问是否更新；已是最新或离线时不打扰。远端版本信息缓存 24 小时，本地改动会每次重新检查。需要关闭版本提醒时，设置 `export SLIDE_MAKER_NO_VERSION_CHECK=1`。

需要生成封面或插画时，在对话中说明即可。它会用当前 AI 助手自带的图片生成工具，或你配置的 OpenAI API key。生图是可选项，不影响原生文字、形状和图表的生成。

</details>

## 遇到问题

生成或渲染报错时，让助手运行技能里的 `scripts/check_env.py`，它会列出缺什么、怎么修。全局安装也可以自己运行：

```bash
python3 ~/.agents/skills/slide-maker/scripts/check_env.py   # 通用目录
python3 ~/.codex/skills/slide-maker/scripts/check_env.py    # Codex
python3 ~/.claude/skills/slide-maker/scripts/check_env.py   # Claude Code
```

生成失败、字体显示异常、预览报错和图片来源等问题，可查阅[故障排查与常见问题](skills/slide-maker/references/troubleshooting-faq.md)。仍无法解决时，请在 [Issues](https://github.com/addsumtech/slides_maker/issues) 中附上报错输出。

## 安全与开源协议

安全问题的报告方式见 [SECURITY.md](SECURITY.md)。本项目采用 [MIT 协议](LICENSE)，免费开源，由[增和科技 Addsum](https://addsumtech.com/cn/) 出品。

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
