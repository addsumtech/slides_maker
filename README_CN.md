# slide-maker：从你的材料生成可编辑的 PPT

<p align="center">
  <a href="README.md"><strong>English</strong></a>
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-yellow.svg"></a>
  <img alt="Codex" src="https://img.shields.io/badge/Codex-supported-111827">
  <img alt="Claude Code" src="https://img.shields.io/badge/Claude_Code-supported-5b5bd6">
  <img alt="Output: editable PPTX" src="https://img.shields.io/badge/output-native_editable_PPTX-0f766e">
  <a href="https://skillhub.cloud.tencent.com/skills/slides-maker"><img alt="腾讯 SkillHub" src="https://img.shields.io/badge/%E8%85%BE%E8%AE%AF_SkillHub-%E7%AB%8B%E5%8D%B3%E8%8E%B7%E5%8F%96-2f6feb"></a>
</p>

<p align="center">
  <a href="https://clawhub.ai/dong845/skills/slide-maker"><img alt="ClawHub" src="docs/badges/clawhub_cn.svg"></a>
  <!-- vl:vl-badge-zh --><a href="https://slides.addsum.top/cn/#languages"><img alt="模板库: 30" src="https://img.shields.io/badge/%E6%A8%A1%E6%9D%BF%E5%BA%93-30-c2410c"></a><!-- /vl -->
</p>

<p align="center"><sub><a href="https://addsum.top/cn/"><strong>增和科技 Addsum</strong></a> 出品 · 免费开源</sub></p>

slide-maker 是一个生成可编辑 PPT 的开源 AI 技能，可在支持技能的 AI 助手中使用。提供论文、代码仓库、文档或一个主题，它会整理内容、设计页面，生成可在 PowerPoint 中继续编辑的 `.pptx`，并附上用于后续修改的生成脚本。

你可以先选模板，也可以提供参考 PPT。生成前确认内容结构和设计方向，生成后查看预览，再决定独立评审的力度。

https://github.com/user-attachments/assets/ec9d5cf3-c817-4ca3-bbe7-e307cacae8c7

<p align="center"><sub>▶ <a href="https://slides.addsum.top/cn/#intro">在 slides.addsum.top 观看高清版</a> · 由我们开源的视频技能 <a href="https://github.com/addsumtech/topic-to-video"><strong>topic-to-video</strong></a> 制作：把任何主题或 PPT 做成带解说的视频</sub></p>

<p align="center">
  <a href="https://slides.addsum.top/cn/#intro"><strong>视频介绍</strong></a> ·
  <a href="#模板库"><strong>模板库</strong></a> ·
  <a href="#完整示例"><strong>完整示例</strong></a> ·
  <a href="#功能与交付"><strong>功能与交付</strong></a> ·
  <a href="#工作流程"><strong>工作流程</strong></a> ·
  <a href="#技术原理"><strong>技术原理</strong></a> ·
  <a href="#快速开始"><strong>快速开始</strong></a> ·
  <a href="#遇到问题"><strong>遇到问题</strong></a>
</p>

## 快速开始

先把 slide-maker 安装到你使用的 AI 助手中。打开电脑的终端，复制并运行下面一行命令，再按提示选择 AI 助手和安装范围：

```bash
npx skills add addsumtech/slides_maker
```

安装后即可向 AI 助手提出制作需求。首次使用会自动检查运行环境，缺什么再按提示安装。以下示例中的 `paper.pdf` 换成你的文件名即可：

```text
用 slide-maker，根据 paper.pdf 做一份中文组会汇报。
观众是导师和同学，现场讲 12 分钟，约 15 页。
图多字少，先给我看内容结构和设计方向。
```

想指定画风，可以先在下方选模板，再复制对应提示词。

## 模板库

内置<!-- vl:count-all-zh -->三十<!-- /vl -->套模板，每套提供两种配色，以及封面、章节、图文、要点、引语、数据、结尾七类页面。字体、图表和页面版式使用同一套设计，实际生成时会按你的内容调整。

搭配图片使用的<!-- vl:count-image-zh -->四<!-- /vl -->套分别是：**杂志（editorial）、柔和（soft）、拼贴（collage）**，用于排版你的照片；**绘本（storybook）**，用于搭配一组插画。其余<!-- vl:count-drawn-zh -->二十六<!-- /vl -->套用可编辑的原生形状构成画面，无需准备配图。

下面是十二套精选模板。点击样张下方的“查看全部页面”，可查看该模板的全部页面和两种配色。

<!-- vl:vl-gallery-zh -->
<table>
  <tr>
    <td align="center" width="33%">
      <picture><img src="skills/slide-maker/assets/vl/samples/editorial.jpg" alt="editorial 模板示例页"></picture><br/>
      <sub><strong>杂志</strong><br/>照片排版<br/>
      <a href="https://slides.addsum.top/cn/#vl-editorial">查看全部页面</a></sub>
    </td>
    <td align="center" width="33%">
      <picture><img src="skills/slide-maker/assets/vl/samples/poster.jpg" alt="poster 模板示例页"></picture><br/>
      <sub><strong>海报大字</strong><br/>发布会、宣言、观点<br/>
      <a href="https://slides.addsum.top/cn/#vl-poster">查看全部页面</a></sub>
    </td>
    <td align="center" width="33%">
      <picture><img src="skills/slide-maker/assets/vl/samples/ink.jpg" alt="ink 模板示例页"></picture><br/>
      <sub><strong>水墨</strong><br/>文化、历史、器物<br/>
      <a href="https://slides.addsum.top/cn/#vl-ink">查看全部页面</a></sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="33%">
      <picture><img src="skills/slide-maker/assets/vl/samples/comic.jpg" alt="comic 模板示例页"></picture><br/>
      <sub><strong>漫画分镜</strong><br/>讲故事、用户旅程、科普讲解<br/>
      <a href="https://slides.addsum.top/cn/#vl-comic">查看全部页面</a></sub>
    </td>
    <td align="center" width="33%">
      <picture><img src="skills/slide-maker/assets/vl/samples/vinyl.jpg" alt="vinyl 模板示例页"></picture><br/>
      <sub><strong>黑胶唱片</strong><br/>音乐、播客、文化活动<br/>
      <a href="https://slides.addsum.top/cn/#vl-vinyl">查看全部页面</a></sub>
    </td>
    <td align="center" width="33%">
      <picture><img src="skills/slide-maker/assets/vl/samples/stainedglass.jpg" alt="stainedglass 模板示例页"></picture><br/>
      <sub><strong>彩绘玻璃</strong><br/>文化遗产、文化活动、庆典<br/>
      <a href="https://slides.addsum.top/cn/#vl-stainedglass">查看全部页面</a></sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="33%">
      <picture><img src="skills/slide-maker/assets/vl/samples/wayfinding.jpg" alt="wayfinding 模板示例页"></picture><br/>
      <sub><strong>导视线路</strong><br/>路线图、流程、新人上手<br/>
      <a href="https://slides.addsum.top/cn/#vl-wayfinding">查看全部页面</a></sub>
    </td>
    <td align="center" width="33%">
      <picture><img src="skills/slide-maker/assets/vl/samples/chalkboard.jpg" alt="chalkboard 模板示例页"></picture><br/>
      <sub><strong>黑板报</strong><br/>课程、课堂、培训<br/>
      <a href="https://slides.addsum.top/cn/#vl-chalkboard">查看全部页面</a></sub>
    </td>
    <td align="center" width="33%">
      <picture><img src="skills/slide-maker/assets/vl/samples/recipe.jpg" alt="recipe 模板示例页"></picture><br/>
      <sub><strong>食谱卡</strong><br/>美食、烹饪、食谱<br/>
      <a href="https://slides.addsum.top/cn/#vl-recipe">查看全部页面</a></sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="33%">
      <picture><img src="skills/slide-maker/assets/vl/samples/circuit.jpg" alt="circuit 模板示例页"></picture><br/>
      <sub><strong>电路板</strong><br/>硬件、物联网、嵌入式<br/>
      <a href="https://slides.addsum.top/cn/#vl-circuit">查看全部页面</a></sub>
    </td>
    <td align="center" width="33%">
      <picture><img src="skills/slide-maker/assets/vl/samples/storybook.jpg" alt="storybook 模板示例页"></picture><br/>
      <sub><strong>绘本</strong><br/>插画叙事<br/>
      <a href="https://slides.addsum.top/cn/#vl-storybook">查看全部页面</a></sub>
    </td>
    <td align="center" width="33%">
      <picture><img src="skills/slide-maker/assets/vl/samples/scoreboard.jpg" alt="scoreboard 模板示例页"></picture><br/>
      <sub><strong>体育记分牌</strong><br/>体育、比赛、团队战绩<br/>
      <a href="https://slides.addsum.top/cn/#vl-scoreboard">查看全部页面</a></sub>
    </td>
  </tr>
</table>
<!-- /vl -->

<p align="center"><a href="https://slides.addsum.top/cn/#languages"><strong>查看全部<!-- vl:count-all-zh -->三十<!-- /vl -->套模板</strong></a></p>

### 模板怎么用

在[在线模板库](https://slides.addsum.top/cn/#languages)选好画风，复制提示词，再粘贴到已安装 slide-maker 的 AI 助手中，并提供材料、观众和页数。例如：

```text
用 slide-maker，选择标本图鉴（herbarium）模板的浅色配色。
根据 notes.md，做一份给初中生讲解的 8 页生物课件。
```

不确定选哪套，可以让它按主题推荐。已有学校或公司的 PPTX，也可以提供文件，让它参考字体、配色和版式。

## 完整示例

十二份完整成品，每份用真实材料做一个常见场景，中英各一套。模板库决定画风；这里展示一份完整 deck 里有什么：指标网格、原生图表、表格、时间线、示意图、公式、备用页和来源页。可以在线翻页，也可以下载 `.pptx` 点开任意对象。想沿用某一份的设计，把它的 `.pptx` 作为参考 deck 交给 slide-maker。

<table>
  <tr>
    <td align="center" width="33%">
      <a href="https://slides.addsum.top/viewer.html?deck=zh/quarterly-review"><img src="https://slides.addsum.top/docs/assets/screenshots/preview_quarterly-review.png" alt="季度复盘 / 经营汇报示例预览"></a><br/>
      <sub><strong>季度复盘 / 经营汇报</strong><br/>季度复盘、经营汇报、数据看板、管理层沟通<br/>
      <a href="https://slides.addsum.top/viewer.html?deck=zh/quarterly-review">在线翻页</a> · <a href="https://slides.addsum.top/templates/decks/zh/quarterly-review/template.pptx">下载 .pptx</a></sub>
    </td>
    <td align="center" width="33%">
      <a href="https://slides.addsum.top/viewer.html?deck=zh/chengdu"><img src="https://slides.addsum.top/docs/assets/screenshots/preview_chengdu.png" alt="视觉叙事 / 文化介绍示例预览"></a><br/>
      <sub><strong>视觉叙事 / 文化介绍</strong><br/>城市、文化、活动、品牌故事<br/>
      <a href="https://slides.addsum.top/viewer.html?deck=zh/chengdu">在线翻页</a> · <a href="https://slides.addsum.top/templates/decks/zh/chengdu/template.pptx">下载 .pptx</a></sub>
    </td>
    <td align="center" width="33%">
      <a href="https://slides.addsum.top/viewer.html?deck=zh/transformer-talk"><img src="https://slides.addsum.top/docs/assets/screenshots/preview_transformer-talk.png" alt="组会 / 论文汇报示例预览"></a><br/>
      <sub><strong>组会 / 论文汇报</strong><br/>论文精读、组会、方法综述、实验结果汇报<br/>
      <a href="https://slides.addsum.top/viewer.html?deck=zh/transformer-talk">在线翻页</a> · <a href="https://slides.addsum.top/templates/decks/zh/transformer-talk/template.pptx">下载 .pptx</a></sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="33%">
      <a href="https://slides.addsum.top/viewer.html?deck=zh/product-launch"><img src="https://slides.addsum.top/docs/assets/screenshots/preview_product-launch.png" alt="新品发布 / 产品上线示例预览"></a><br/>
      <sub><strong>新品发布 / 产品上线</strong><br/>发布会、新品介绍、产品上线沟通<br/>
      <a href="https://slides.addsum.top/viewer.html?deck=zh/product-launch">在线翻页</a> · <a href="https://slides.addsum.top/templates/decks/zh/product-launch/template.pptx">下载 .pptx</a></sub>
    </td>
    <td align="center" width="33%">
      <a href="https://slides.addsum.top/viewer.html?deck=zh/biology-lesson"><img src="https://slides.addsum.top/docs/assets/screenshots/preview_biology-lesson.png" alt="课堂教学 / 课件示例预览"></a><br/>
      <sub><strong>课堂教学 / 课件</strong><br/>中小学课件、课堂讲解、随堂练习、黑板报风格<br/>
      <a href="https://slides.addsum.top/viewer.html?deck=zh/biology-lesson">在线翻页</a> · <a href="https://slides.addsum.top/templates/decks/zh/biology-lesson/template.pptx">下载 .pptx</a></sub>
    </td>
    <td align="center" width="33%">
      <a href="https://slides.addsum.top/viewer.html?deck=zh/pour-over-coffee"><img src="https://slides.addsum.top/docs/assets/screenshots/preview_pour-over-coffee.png" alt="小红书图文 / 3:4 竖版示例预览"></a><br/>
      <sub><strong>小红书图文 / 3:4 竖版</strong><br/>竖版轮播、教程笔记、参数清单<br/>
      <a href="https://slides.addsum.top/viewer.html?deck=zh/pour-over-coffee">在线翻页</a> · <a href="https://slides.addsum.top/templates/decks/zh/pour-over-coffee/template.pptx">下载 .pptx</a></sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="33%">
      <a href="https://slides.addsum.top/viewer.html?deck=zh/startup-pitch"><img src="https://slides.addsum.top/docs/assets/screenshots/preview_startup-pitch.png" alt="融资路演 / BP 示例预览"></a><br/>
      <sub><strong>融资路演 / BP</strong><br/>种子轮路演、投资人沟通、创业 BP<br/>
      <a href="https://slides.addsum.top/viewer.html?deck=zh/startup-pitch">在线翻页</a> · <a href="https://slides.addsum.top/templates/decks/zh/startup-pitch/template.pptx">下载 .pptx</a></sub>
    </td>
    <td align="center" width="33%">
      <a href="https://slides.addsum.top/viewer.html?deck=zh/michael-jackson-king-of-pop"><img src="https://slides.addsum.top/docs/assets/screenshots/preview_michael-jackson-king-of-pop.png" alt="人物 / 品牌故事示例预览"></a><br/>
      <sub><strong>人物 / 品牌故事</strong><br/>名人传记、品牌档案、文化回顾<br/>
      <a href="https://slides.addsum.top/viewer.html?deck=zh/michael-jackson-king-of-pop">在线翻页</a> · <a href="https://slides.addsum.top/templates/decks/zh/michael-jackson-king-of-pop/template.pptx">下载 .pptx</a></sub>
    </td>
    <td align="center" width="33%">
      <a href="https://slides.addsum.top/viewer.html?deck=zh/ev-market-report"><img src="https://slides.addsum.top/docs/assets/screenshots/preview_ev-market-report.png" alt="行业报告 / 定期简报示例预览"></a><br/>
      <sub><strong>行业报告 / 定期简报</strong><br/>行业报告、定期简报、数据解读、世界地图<br/>
      <a href="https://slides.addsum.top/viewer.html?deck=zh/ev-market-report">在线翻页</a> · <a href="https://slides.addsum.top/templates/decks/zh/ev-market-report/template.pptx">下载 .pptx</a></sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="33%">
      <a href="https://slides.addsum.top/viewer.html?deck=zh/corporate-training"><img src="https://slides.addsum.top/docs/assets/screenshots/preview_corporate-training.png" alt="企业内训 / 工作坊示例预览"></a><br/>
      <sub><strong>企业内训 / 工作坊</strong><br/>内训课件、工作坊、技能培训、练习引导<br/>
      <a href="https://slides.addsum.top/viewer.html?deck=zh/corporate-training">在线翻页</a> · <a href="https://slides.addsum.top/templates/decks/zh/corporate-training/template.pptx">下载 .pptx</a></sub>
    </td>
    <td align="center" width="33%">
      <a href="https://slides.addsum.top/viewer.html?deck=zh/thesis-defense"><img src="https://slides.addsum.top/docs/assets/screenshots/preview_thesis-defense.png" alt="毕业答辩 / 学术汇报示例预览"></a><br/>
      <sub><strong>毕业答辩 / 学术汇报</strong><br/>毕业答辩、开题报告、学术或工程汇报<br/>
      <a href="https://slides.addsum.top/viewer.html?deck=zh/thesis-defense">在线翻页</a> · <a href="https://slides.addsum.top/templates/decks/zh/thesis-defense/template.pptx">下载 .pptx</a></sub>
    </td>
    <td align="center" width="33%">
      <a href="https://slides.addsum.top/viewer.html?deck=zh/kids-ai-explainer"><img src="https://slides.addsum.top/docs/assets/screenshots/preview_kids-ai-explainer.png" alt="课程 / 知识分享示例预览"></a><br/>
      <sub><strong>课程 / 知识分享</strong><br/>课程讲解、读书分享、培训材料<br/>
      <a href="https://slides.addsum.top/viewer.html?deck=zh/kids-ai-explainer">在线翻页</a> · <a href="https://slides.addsum.top/templates/decks/zh/kids-ai-explainer/template.pptx">下载 .pptx</a></sub>
    </td>
  </tr>
</table>

<p align="center"><sub>英文版见 <a href="README.md#example-decks">English README</a>。</sub></p>

## 功能与交付

| 内容 | 你会拿到什么 |
| --- | --- |
| 可编辑的 PPTX | 文本框、原生形状和原生图表可在 PowerPoint 中修改。照片、插画和裁切的论文图仍以图片保留。 |
| 公式与数据 | 公式优先使用可编辑的数学文本；分式、矩阵等二维排版可能使用渲染图。数据图优先生成原生图表，方便修改数值。 |
| 讲稿与动效 | 演讲型 PPT 附逐页讲稿备注；点击渐显按需要添加，也可以交付静态页面。 |
| 预览与生成脚本 | 交付 PPTX、PDF、浏览器预览和生成脚本，默认保存在下载目录下以 PPT 名称命名的文件夹中。后续可继续用同一份脚本修改。 |
| 品牌与偏好 | 可从品牌手册、Logo 或旧 PPT 中提取字体和配色，确认后保存复用。常用设计偏好也可保存，当前要求优先。 |
| 版本管理 | 保留构建版本，便于比较差异、恢复整份 PPT 或指定页面。 |
| 多种画布 | 支持 16:9、4:3、1:1、小红书 3:4 图文、9:16 竖版和 A4，按画布重新排版。 |

材料中的关键数字会对照来源核验，论文图优先直接裁取原图。只有主题、没有材料时，会先联网调研，再整理内容。用于正式汇报前，仍需确认关键数据和结论符合你的原意。

## 工作流程

1. 明确需求：确定主题、材料、观众、时长、页数和风格。没想好的设计细节可以交给它决定，关键假设会在制作前说明。
2. 阅读材料：提取文字、图表、数据和公式，整理出处；支持论文、代码仓库、Word、Excel、CSV、图片，以及音视频材料。
3. 确认方案：先看逐页内容结构，再确认字体、配色、版式和动效。没有现成模板时，可以先比较设计方向。
4. 生成与检查：构建 PPTX，渲染页面，检查文件结构、文字溢出、遮挡和字体等问题。
5. 查看预览并评审：第一版预览出来后，选择评审档位。独立评审检查内容和设计，修订后复查，再交付文件。
6. 继续修改：直接说“第 7 页改成图表”“压到 10 页”或“备注短一点”，它会基于原生成脚本重出一版。

### 评审与用量

技能本身免费，运行时使用你的 AI 订阅或 API 额度。页数、材料长度、生图和评审力度都会影响耗时与用量。

| 评审档位 | 检查范围 |
| --- | --- |
| `fast`（快速，默认） | 一轮内容与设计评审，抽查约五项关键信息。 |
| `standard`（标准） | 内容、设计分别评审，最多两轮，抽查约十项关键信息。 |
| `thorough`（深入） | 更全面的内容、设计与来源检查，最多三轮，核验全部关键信息，适合答辩、路演等重要场合。 |
| `none`（跳过） | 看过预览后，由你明确选择跳过独立评审；同时跳过该环节对原始资料的复核。 |

长篇 PPT 会按章节分工评审，并检查整体连贯性。让它“自己决定”时，默认至少运行 `fast`，不会自动跳过评审。

## 技术原理

常见的 PPT 生成工具是一次性把提示词变成幻灯片。slide-maker 把工作拆给分工明确的多个 agent，检查真正生成出来的文件，并记住你教过它的东西。

<p align="center"><img src="docs/readme/how-it-works-zh.jpg" alt="流程：访谈、内容策划、美术指导、构建、渲染与闸门、交付；独立评审与构建循环直到通过；盲读者只看渲染后的页面；记忆贯穿访谈、设计与评审" width="860"></p>

| 技术 | 作用 |
| --- | --- |
| 多 agent 分工 | 内容策划读你的材料，提出 2–3 条相互竞争的故事线（`arc_divergence.py` 先确认它们真的不同再选）；美术指导写设计方案；构建阶段的执行者准备素材。宿主能派发子 agent 时各自独立上下文运行，否则在主线程内完成。 |
| 原生可编辑 PPTX | DeckKit 生成真实的文本框、形状和图表，而不是截图；可用 30 种视觉语言或你自己的模板。 |
| 针对成品的闸门 | 确定性检查直接读 `.pptx` 和渲染后的页面：溢出、重叠、字体、对比度、规划的主视觉页和明暗节奏是否真的落地，以及每个数字能否追溯到你的原始材料。 |
| 演员–评审循环 | 独立评审分别审内容和设计，改到评审通过为止；而「通过」必须指明它依据的那份评审记录。 |
| 盲读回看 | 另一个读者只拿到渲染图和固定问题清单；它读出来的意思和方案不一致，就记为问题。 |
| 任意 agent 运行时 | Claude Code、Codex 和其他 agent 运行同一套脚本；Codex 额外多一道交付闸门。 |

### 记忆

<p align="center"><img src="docs/readme/memory-zh.jpg" alt="Claude Code、Codex 或任意 agent 通过 memory.py recall 读取你的幻灯片记忆（画像、偏好、已教规则、外部资料）；记录、收尾、提议的循环让它越来越完整；本地存储；老用户从过往 deck 一次性播种" width="860"></p>

- **每一步一条命令。** `memory.py recall --step design` 返回你的画像、长期偏好、禁区和你教过的规则，任何 agent 不用读文档就能照做。
- **越用越懂你。** 你提的要求按原话记录；在多个 deck 里重复出现的要求会被提议为长期偏好，一直被跳过的规则会拿回来问你。
- **由你决定。** 会影响以后每份 deck 的内容，只在你同意后才写入；`memory.py forget` 可删除任意一行。数据存在你的用户目录下，个人身份信息一律拒收。
- **老用户**第一次使用时会被问一次：能否从过往 deck 留下的记录初始化记忆；新用户从零开始。

## 安装与环境

自动安装和手动安装任选一种即可。大多数用户选择自动安装。

### 自动安装（推荐）

在终端中运行：

```bash
npx skills add addsumtech/slides_maker
```

按提示选择你使用的 AI 助手和安装范围。希望在不同项目中使用时，可选择全局安装。安装完成后，直接向 AI 助手提出制作需求。

如果提示找不到 `npx`，或 Node.js 版本过旧，请先安装 [Node.js](https://nodejs.org/en/download) 22.20 或更高版本，重新打开终端后再运行命令。

<details>
<summary>更多自动安装选项</summary>

- `-g`：全局安装，可在不同项目中使用。
- `-a claude-code` 或 `-a codex`：直接指定 AI 助手，跳过工具选择。
- `-y`：跳过安装确认。

完整选项见 [npx skills 安装说明](https://github.com/vercel-labs/skills)。

</details>

### 手动安装

需要保留源码或自行维护安装时，可以使用下面的方式。电脑需已安装 Git 和 Python，在终端中依次运行：

```bash
git clone --depth 1 https://github.com/addsumtech/slides_maker.git
cd slides_maker
python3 -m pip install -r skills/slide-maker/requirements.txt
python3 skills/slide-maker/scripts/install_skill.py --target all
```

最后一条命令会把技能安装到本机已有的 AI 助手技能目录中。

<details>
<summary>指定手动安装目录</summary>

`all` 会识别本机已有的技能目录；没有可识别目录时，会使用通用的 `~/.agents/skills/`。需要指定目录时，可将 `all` 换成 `agents`、`codex` 或 `claude`。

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

### 运行环境

无论选择哪种安装方式，首次制作 PPT 时都会检查运行环境，并尝试自动安装缺少的 Python 依赖包。Python、LibreOffice 等系统工具如有缺失，按提示补齐即可；已安装的工具无需重复安装。

需要 **Python 3.9+**、用于生成页面预览的 **LibreOffice**，以及用于处理 SVG 图标的 librsvg、cairosvg 或 Chrome 系浏览器。需要自行安装系统工具时，可参考：

| 系统 | LibreOffice | SVG 图标处理工具 |
| --- | --- | --- |
| macOS | `brew install --cask libreoffice` | `brew install librsvg` |
| Linux（Ubuntu / Debian） | `sudo apt install libreoffice` | `sudo apt install librsvg2-bin` |
| Windows | `winget install TheDocumentFoundation.LibreOffice` | 安装 Chrome 或 Edge |

Windows 的测试覆盖较少。若终端只有 `python` 命令，可将示例中的 `python3` 换成 `python`。其他问题见[遇到问题](#遇到问题)。

### 开始制作

把材料交给已安装技能的 AI 助手，或提供它能读取的文件路径，然后直接说明需求。Claude Code 也可以输入 `/slide-maker`。

除了上方的论文汇报示例，也可以从代码仓库开始：

```text
用 slide-maker，按这个代码仓库做一份给新同事看的技术介绍。
重点讲架构和主要流程。
```

已有参考 PPT 时，说明要参考的部分：

```text
参考 /path/ref.pptx 的字体、配色和版式。
用 paper.pdf 的内容重新做一份中文汇报。
```

它会补问观众、页数、风格等影响方案的信息，短句回答即可。希望它代选时，可以说“你定”。

### 更新与可选生图

有新版本时，slide-maker 会先询问是否更新；已是最新或离线时不打扰。远端版本信息缓存 24 小时，本地改动会每次重新检查。需要关闭版本提醒时，设置 `export SLIDE_MAKER_NO_VERSION_CHECK=1`。

需要生成封面或插画时，在对话中说明即可。可使用当前 AI 助手提供的图片生成工具，或配置 OpenAI API key。生图是可选项，不影响原生文字、形状和图表的生成。

## 适合什么场景

| 你手里有 | 可以制作 |
| --- | --- |
| 论文、实验结果和图表 | 组会、论文精读、会议报告、开题、答辩、学术海报 |
| 代码仓库、README、技术文档 | 架构介绍、项目进展、代码讲解、工程复盘 |
| 课程材料、产品资料、市场数据 | 课件、产品介绍、市场分析、方案汇报 |
| 一个主题 | 联网调研后整理成演示文稿 |
| 参考 PPT | 参考已有设计，用新材料重新组织内容 |
| 需要其他尺寸的内容 | 小红书图文、竖版封面、方形卡片、A4 单页 |

## 遇到问题

生成或渲染报错时，可让助手找到技能内的 `scripts/check_env.py` 并运行。全局安装也可以按实际目录运行：

```bash
# 通用技能目录
python3 ~/.agents/skills/slide-maker/scripts/check_env.py

# Codex
python3 ~/.codex/skills/slide-maker/scripts/check_env.py

# Claude Code
python3 ~/.claude/skills/slide-maker/scripts/check_env.py
```

检查会列出缺失依赖及修复命令。

生成失败、字体显示异常、预览报错和图片来源等问题，可查阅[故障排查与常见问题](skills/slide-maker/references/troubleshooting-faq.md)。仍无法解决时，请在 [Issues](https://github.com/addsumtech/slides_maker/issues) 中附上报错输出。

## 安全与开源协议

安全问题的报告方式见 [SECURITY.md](SECURITY.md)。本项目采用 [MIT 协议](LICENSE)。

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
