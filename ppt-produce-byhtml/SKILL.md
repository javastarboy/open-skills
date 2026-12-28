---
name: ppt-produce-byhtml
description: 用单文件 HTML 制作可直接全屏演示的 16:9 PPT（而非 .pptx）：固定 1280×720 版式、左侧幻灯片缩略图、顶栏「首页 / 播放 / 目录 / PAGE X/XX」、全屏播放模式、蓝白与紫金两套正式配色、流程图/架构图/关系图/矩阵图带流动箭头动效、可交互泳道流程图点击高亮关联元素。当用户需要做汇报 PPT、工作汇报、方案汇报、宣讲材料、领导汇报、项目汇报、HTML 版 PPT、网页版幻灯片，或要求“用 HTML 做 PPT”“做一个可以直接放映的演示文稿”时使用本技能；即使没有明确提到 HTML，只要是面向领导/客户正式汇报的演示文稿且未要求 .pptx 文件，也优先使用本技能。
---

# PPT Produce by HTML

把汇报内容做成**一个可直接双击打开、可全屏放映的单文件 HTML 演示文稿**。

## 为什么用这个技能

自由生成 HTML 幻灯片时，每次的布局、配色、导航都会漂移，还要反复调提示词。本技能把「运行时外壳」固定下来：1280×720 画布、缩略图栏、顶栏控件、目录弹层、播放模式、两套主题和全部组件样式都在外壳里；每次任务只写**页面内容片段**，再由脚本组装成单文件。这样不同天、不同模型产出的 PPT，结构、视觉和交互都保持一致，只需要把精力花在内容与版式选择上。

外壳是固定资产，**不要修改 `assets/shell.html`**，也不要往页面里加 `<style>`、`<script>`、`id`、外链资源或自定义色值。需要新效果时，优先用 `references/` 里已有的组件组合出来。

## 技能目录（下称 `<skill>`）

```
<skill>/
├── SKILL.md                        ← 本文件（含历史组件索引表，由脚本自动维护）
├── assets/
│   ├── shell.html                  运行时外壳（构建时注入，勿改）
│   └── demo-slides.html            18 页全组件演示片段（技能介绍主题，最好的写法参考）
├── scripts/
│   ├── build_deck.py               组装 + 基础校验脚本
│   └── add_component.py            沉淀新组件 + 生成预览 + 自动更新 SKILL.md 索引
├── references/
│   ├── layouts.md                  版式与组件速查（HTML 片段可直接复制）
│   ├── diagrams.md                 动态图示规范（流程图/架构图/关系图/矩阵）
│   └── quality-checklist.md        成片自检清单
├── components/                     历史组件库（每页一个可复用模板）
│   └── <slug>/
│       ├── slide.html              单页片段（复制后只换文案与数据）
│       ├── preview.html            该组件的可预览成品
│       └── meta.json               名称 / 适用场景 / 关键词 / 备注
├── evals/
│   └── evals.json                  典型使用场景提示词
└── examples/
    └── demo-deck.html              演示成品（浏览器打开即可看交互与效果）
```

动手前先看 `examples/demo-deck.html` 的实际效果（或读 `assets/demo-slides.html` 对照写法）；做页级规划时先查下面的**历史组件库**；写页面时对照 `references/layouts.md`；写图示时读 `references/diagrams.md`；收尾按 `references/quality-checklist.md` 自查；出现新效果时按「组件沉淀」提醒用户。

## 默认约定

| 项 | 默认值 |
|---|---|
| 画布 | 16:9，`1280×720`，内容区 `1168×574`（目录页等保留副标题行的页面为 `1168×548`） |
| 主题 | `blue`（蓝白，默认）；可选 `gold`（紫金） |
| 页结构 | 封面 → 目录（议程）→ 章节过渡页 → 内容页 → 结束页 |
| 每页信息量 | 1 个结论式标题 + 3–5 个支撑点；最多 1 条结论横幅 |
| 输出 | 单文件 HTML，放在用户当前工作目录；命名 `<主题简称>-ppt.html` |

**主题怎么选**（拿不准就默认蓝白，并在交付时说明可切换）：

- `blue` 蓝白：经营管理、项目方案、运营分析、金融、科技、政务 —— 冷静、专业、可信赖。
- `gold` 紫金：年度工作会、战略规划、企业文化/党建、品牌发布、表彰总结 —— 庄重、典雅。

## 历史组件库（先查再用）

`components/` 里是过去做过、效果被认可的**整页模板**（某种架构图布局、某种流程/矩阵/对比页的组合方式等）。它们比 `references/` 里的基础版式更接近成品，优先级更高：**匹配到就复用整页结构，只替换文案与数据**，不要重新发明。

每次做 PPT，在第 1 步做页级规划时先读下面的索引：把用户的诉求（页面主题、图示类型、版式感觉）逐行对照「适用场景」和「触发关键词」。命中时打开 `components/<slug>/slide.html`，整段复制为草稿再改内容；若只能部分借鉴，就借鉴布局与坐标，其余按 `references/` 组合；没命中再按内置版式自建。

索引表由 `scripts/add_component.py` 自动维护，**不要手工改表内内容**；新增/更新组件走下文「组件沉淀」流程。

<!-- components:start -->
当前共 20 个历史组件。

| 组件 | 适用场景 | 触发关键词 | 模板 |
|---|---|---|---|
| 3D 全景架构图 `arch-3d-panorama` | 多层级平台/系统总体架构全景（等轴测立体堆叠 3–6 层、右侧能力面索引、底部算力泳道表，点击层级或能力面联动高亮） | 3D架构、全景架构、3D全景、立体架构、等轴测架构、能力栈、分层全景、六层架构、算力泳道、GPU路径、平台总体架构、可交互架构 | [slide.html](components/arch-3d-panorama/slide.html) · [预览](components/arch-3d-panorama/preview.html) |
| 分层架构图 `arch-layered-flow` | 技术/业务总体架构、平台分层、体系全景（3–5 层，重点层高亮，层间向上流动） | 架构图、总体架构、技术架构、平台架构、业务架构、分层、体系全景 | [slide.html](components/arch-layered-flow/slide.html) · [预览](components/arch-layered-flow/preview.html) |
| 诱因对策 + 核对步骤 `cause-fix-verify` | 原因→对策对照 + 补充说明卡 + 底部步骤核对与结论（风险、幻觉、问题归因类页面） | 诱因对策、原因分析、对照列表、核对步骤、风险防控、问题归因、对策、检查清单 | [slide.html](components/cause-fix-verify/slide.html) · [预览](components/cause-fix-verify/preview.html) |
| 现状与目标对比页 `compare-before-after` | 改造前后、现状与目标、传统与新型模式的左右对比（左虚线现状卡 + VS + 右强调目标卡 + 结论横幅） | 对比、对比页、前后对比、现状与目标、改造前、转型、VS、差异分析 | [slide.html](components/compare-before-after/slide.html) · [预览](components/compare-before-after/preview.html) |
| 四步闭环流程图 `flow-loop-4` | 四步/五个环节的横向流程、闭环工作机制、实施步骤（节点含步骤号、要点列表、底部运行要点横幅） | 流程图、闭环、工作机制、四步、步骤、流程、实施流程 | [slide.html](components/flow-loop-4/slide.html) · [预览](components/flow-loop-4/preview.html) |
| 重点卡 + 纵向演进列表 `focus-card-timeline` | 左侧一张深色重点卡（日期、指标、要点、意义）+ 右侧纵向时间线列表（版本 + 说明 + 标签） | 重点卡、纵向时间线、纵向列表、版本演进、时间线列表、重点事件、模型迭代、纵向演进 | [slide.html](components/focus-card-timeline/slide.html) · [预览](components/focus-card-timeline/preview.html) |
| 四层地基 + 语义层示例 `foundation-semantic` | 分层底座/数据地基建设页（步骤条 + 左四层堆叠条 + 右说明卡与代码示例 + 底部总结卡） | 四层地基、分层堆叠、语义层、数据地基、分层建设、语义模型、代码示例、数据治理、地基 | [slide.html](components/foundation-semantic/slide.html) · [预览](components/foundation-semantic/preview.html) |
| 可交互泳道流程图 `ix-swimlane-flow` | 跨角色/跨阶段的流程讲解（泳道 × 阶段 × 节点），需要逐点讲解时点击高亮关联元素 | 泳道图、泳道流程、跨部门流程、流程讲解、点击高亮、可交互流程、阶段流程 | [slide.html](components/ix-swimlane-flow/slide.html) · [预览](components/ix-swimlane-flow/preview.html) |
| KPI 指标 + 明细表 `kpi-table` | 先用 4 个关键指标定调、再用明细表展开差距或现状（现状评估、目标完成情况、指标对标、规格约束） | KPI、指标卡、数据表、表格、现状评估、指标对比、达标情况、基线评估、规格、约束 | [slide.html](components/kpi-table/slide.html) · [预览](components/kpi-table/preview.html) |
| 2×2 优先级矩阵 `matrix-2x2-priority` | 按两个维度给事项/任务/能力做优先级分类与推进节奏评估（四象限，左上象限星标高亮） | 矩阵、矩阵图、四象限、优先级、优先级评估、价值难度、任务排序、推进策略、选型矩阵 | [slide.html](components/matrix-2x2-priority/slide.html) · [预览](components/matrix-2x2-priority/preview.html) |
| 本体关系图 + 规则校验 `ontology-relation-flow` | 对象/实体与关系建模页（顶部 4 类要素卡 + 中部可交互关系网络 + 底部规则校验条 + 成果链） | 本体建模、关系图、对象关系、实体关系、业务建模、规则校验、关系网络、知识图谱、可交互关系图 | [slide.html](components/ontology-relation-flow/slide.html) · [预览](components/ontology-relation-flow/preview.html) |
| 三栏面板页 `panel-three-col` | 把一组并列清单分成三栏（输入/处理/输出、来源/能力/成果），每栏带渐变标题条与图标条目，栏间用流动箭头 | 面板、三栏、分栏、图标条目、清单、输入输出、能力清单、一览 | [slide.html](components/panel-three-col/slide.html) · [预览](components/panel-three-col/preview.html) |
| 阶段时间轴 + 三卡展开 `phase-timeline-cards` | 多个阶段/里程碑的时间轴 + 3 张重点卡展开（顶部 5 阶段时间轴、中部三卡要点列表、底部结论横幅与来源） | 阶段时间轴、时间轴、阶段演进、发展历程、三卡、重点卡片、里程碑、演进阶段、阶段对比 | [slide.html](components/phase-timeline-cards/slide.html) · [预览](components/phase-timeline-cards/preview.html) |
| 平台能力条 + 泳道流程 `platform-swimlane` | 应用平台/工具平台的完整案例页（顶部阶段时间轴 + 5 列平台能力条 + 可交互泳道流程图 + 底部持续改进闭环） | 平台能力、泳道流程、可交互流程、应用平台、业务流程、案例页、能力条、闭环改进 | [slide.html](components/platform-swimlane/slide.html) · [预览](components/platform-swimlane/preview.html) |
| 中心辐射关系图 `relation-hub` | 以一个核心对象为中心，展示它与周边要素的输入输出关系（中心→外围或外围→中心） | 关系图、中心辐射、辐射图、核心能力、生态、输入输出、枢纽 | [slide.html](components/relation-hub/slide.html) · [预览](components/relation-hub/preview.html) |
| 角色分工 + 责任矩阵 `role-responsibility-matrix` | 多角色分工与能力/任务责任矩阵（步骤条 + 角色卡 + 主责/配合/不参与矩阵表 + 底部说明条） | 角色分工、责任矩阵、责任分工、主责配合、团队分工、RACI、职责矩阵、多方协作、责任表 | [slide.html](components/role-responsibility-matrix/slide.html) · [预览](components/role-responsibility-matrix/preview.html) |
| 蛇形演进时间轴 `serpentine-timeline` | 技术/产品/模型的演进脉络（6 个里程碑沿 S 形流线交错排布，每张卡含小图示、机制与能力变化） | 蛇形时间轴、演进时间轴、技术演进、里程碑、路线、演进节点、S形时间轴、历程 | [slide.html](components/serpentine-timeline/slide.html) · [预览](components/serpentine-timeline/preview.html) |
| 交错节点足迹时间轴 `timeline-interleaved` | 较长周期（3–5 年）的多节点实践足迹/大事记总览（13 个节点沿波浪主线上下交错卡片 + 底部枢纽框 + 流线） | 足迹时间轴、交错时间轴、大事记、实践足迹、历程总览、多节点时间轴、波浪时间轴、里程碑总览 | [slide.html](components/timeline-interleaved/slide.html) · [预览](components/timeline-interleaved/preview.html) |
| 三阶段路线图 `timeline-roadmap-3` | 三年/三阶段实施路径、时间表、路线图（年度节点 + 每阶段卡片 + 顶部时间线 + 底部保障措施） | 时间轴、路线图、实施路径、时间表、三年行动、阶段规划、里程碑、roadmap、演进 | [slide.html](components/timeline-roadmap-3/slide.html) · [预览](components/timeline-roadmap-3/preview.html) |
| 验证卡 + 对照表 + 三种决策 `verify-decision-matrix` | 试点/推广前的验证与决策页（步骤条 + 顶部承接卡与四项验证卡 + 中部对照表与两张说明卡 + 底部三种决策卡） | 验证决策、对照表、推广决策、四项验证、三种决策、试点评估、验证表、决策矩阵、对照 | [slide.html](components/verify-decision-matrix/slide.html) · [预览](components/verify-decision-matrix/preview.html) |
<!-- components:end -->

## 工作流程

### 第 0 步：确认少量输入

能从材料和工作目录推断的就不要问；确实缺失时才一次性问清：

1. 汇报主题 / 主标题（以及汇报单位、日期、汇报人，用于封面）
2. 目标受众（默认：国央企/集团领导层）
3. 主题色偏好（蓝白 / 紫金）
4. 内容来源：用户给的文档、链接、要点，或让模型根据主题组织
5. 输出路径（默认当前目录 `<主题>-ppt.html`）

### 第 1 步：先做页级规划，再写代码

先把页面清单列出来（可简要写在回复里或草稿中），确认叙事完整后再写 HTML：

- 封面 1 页、目录 1 页、每章 1 个章节过渡页、结束页 1 页。
- 内容页按“一个观点一页”拆分，**典型 8–14 页**（小汇报 6–8 页，正式汇报 12–18 页）。
- 每页确定：`data-title`（简短页面名，进目录用）、`data-chapter`（章节名，与目录/章节页一致）、结论式标题（句末不加句号）、kicker 短主题、3–5 个支撑点、选用的版式/图示。
- **先匹配历史组件库**：按上面的索引表找命中项，命中就在规划里写明「第 N 页复用组件 `<slug>`」；架构图、流程图、关系图、矩阵图、对比页、时间轴尤其先查。
- 版式轮换：同一份 PPT 里连续两页不要用完全相同的版式；图示页（流程/架构/关系/矩阵）穿插在文字页之间，约每 3–4 页出现 1 页。

### 第 2 步：写 slides 片段文件

在工作目录新建片段文件（例如 `slides.html`）。它**只是片段**：只包含一连串 `<section class="slide">…</section>`，不写 `<!DOCTYPE>`、`<html>`、`<head>`、`<body>`。

命中历史组件时，直接从 `components/<slug>/slide.html` 复制起稿：保留结构、SVG 坐标、类名和动效路径，只换文案与数据；它的头部注释写了适用场景与复用要点。未命中再从 `references/layouts.md` 复制页面骨架与组件，把示例文案换成用户的真实内容。写完后自检：

- 每个 `<section>` 有 `class="slide"`（封面/章节/结束页再加 `slide--cover` / `slide--section` / `slide--end`）。
- 每页有 `data-title`；内容页有 `data-chapter`；封面、目录页与结束页加 `data-toc="hide"`；目录页用 `slide--agenda`（外壳自动注入右侧装饰插画）。
- 内容页结构固定：`header.s-head`（`s-kicker` / `h2.s-title`）+ `div.s-body`；标准内容页不写副标题行，页面主题写进 kicker。
- 页面里没有 `id` 属性（`data-id` 等 data-* 属性可以）、`<style>`、`<script>`、`<img>` 外链、emoji、手写色值。
- 标题是单行结论句（约 ≤ 24 个汉字），**句末不加句号**；超了就先改短文案，不要让它被截断。
- `s-kicker` 写成「章节名 · 短主题」，如 `02 制作流程 · 确认输入到构建自检的四步`：章节名与 `data-chapter` 一致；短主题 12–16 字，概括本页讲什么，不带括号、不写成结论句、不与 `data-title` 重复。
- `p.s-sub` 只用于标题不是结论句的页面（如目录页），最多一行；写了它，外壳会自动把标题区回到 90px、内容区回到 548px。
- 需要用金色强调标题里的关键词时写 `<span class="hl hl--gold">`，不要自己写颜色。

### 第 3 步：构建单文件

```bash
python3 <skill>/scripts/build_deck.py --slides slides.html --out <输出>-ppt.html --title "汇报主标题" --theme blue
```

- `--theme` 取 `blue` 或 `gold`。
- 脚本会校验 `<section>` 闭合、`data-title` 是否齐全、是否出现 `id`；有“需要关注”提示先处理再继续。
- 构建出的 HTML 自包含、无网络依赖，可直接双击打开。

### 第 4 步：验证（必做）

1. **溢出检查**：缩略图上不应出现红色“溢出”角标（控制台也会打印 `[ppt-byhtml] 第 N 页…`）。有溢出就精简文案或拆页。
2. **逐页目检**：用浏览器打开成品，点缩略图逐页看：标题完整、文字不挤、留白均衡、图示不重叠。
   - 若环境有 `agent-browser`，可这样批量截图：
     ```bash
     agent-browser open "file:///绝对路径/成品.html"
     agent-browser eval "[...document.querySelectorAll('.thumb.has-overflow')].map(t=>t.textContent)"
     agent-browser eval "window.__deck.show(3)" && agent-browser screenshot /tmp/p4.png
     ```
3. **交互**：目录弹层、缩略图翻页、上一页/下一页、首页、键盘 `← → / 空格 / Home / End`、`F` 进出播放、播放模式下点击翻页与 `Esc` 退出。
4. **双主题**：目录弹层底部切换「蓝白 / 紫金」，看封面、卡片页、图示页没有发灰或白字白底。
5. **打印**（可选）：浏览器打印为 PDF，页数等于幻灯片页数。

完整清单见 `references/quality-checklist.md`。

### 第 5 步：交付

回复用户时给出：成品绝对路径、页数、主题、打开方式（双击 → 点「播放」全屏；`←/→` 翻页；「目录」可跳转和预览配色）。如用户需要 PDF，提示点顶栏「导出」，在打印窗口里把打印机选为「另存为 PDF」即可：每页 16:9、保留背景与渐变、自带「中科软」水印。

如果本次出现了值得沉淀的新效果，在回复末尾按下一节「组件沉淀」提出询问（最多 1–2 条候选）。

## 组件沉淀（做完新效果时）

本技能会越用越厚：每次做出技能里没有的、效果又好的整页效果，都可以沉淀成组件，下次直接复用。

### 什么时候提醒

交付前扫一遍本次页面，同时满足以下 3 条才提醒，**在交付回复末尾用一句话问用户**（一次最多 1–2 条候选，只问一次）：

1. 页面用了技能里没有的布局、图示结构或组合方式（不是内置 `.card` / `.kpi` / `.matrix` 等基础组件的普通排列）；
2. 视觉与信息密度达到可交付水准，用户大概率会认可（用户已明确表示满意时更应提醒）；
3. 换一组文案就能复用到其他主题的汇报里。

提醒话术示例：

> 第 6 页的「四层架构 + 层间流动箭头」是技能里还没有的新版式，效果不错，要不要我把它沉淀为组件模板？以后做架构类页面可以直接复用。

普通内容页、只换了文案的已有组件、一次性的临时排版不要提醒。**用户没同意之前不要改动技能目录。**

### 用户同意后怎么做

1. **脱敏与通用化**：基于该页做一个去掉客户名称、真实数字和敏感表述的版本，换成通用示例文案；保留结构、SVG 坐标、类名、动效路径。
2. **主题无关**：只用主题变量和内置类（`var(--primary)`、`card--pri`、`f-flow` 等），不写死颜色、不带 `<style>` / `id` / `<script>`，保证蓝白、紫金两套主题都清晰。
3. **登记**：把这一页存成临时文件（只含一个 `<section class="slide">`），执行登记脚本；也可以直接从本次 slides 取页：
   ```bash
   # 从单页片段登记
   python3 <skill>/scripts/add_component.py --slug arch-layered-flow --name "分层架构图" \
     --when "技术/业务总体架构、平台分层（3–5 层，重点层高亮，层间向上流动）" \
     --keywords "架构图,总体架构,技术架构,平台架构,分层,体系全景" \
     --slide-file /tmp/component-slide.html --theme blue \
     --note "4 层固定坐标；第 3 层用 layer-bg--pri 高亮；箭头在模块中心线上"

   # 或从本次 slides 文件直接取第 6 页
   python3 <skill>/scripts/add_component.py --slug arch-layered-flow --name "分层架构图" \
     --when "..." --keywords "..." --slides slides.html --page 6
   ```
   - 已有同名组件加 `--update`。
   - 脚本会写入 `components/<slug>/slide.html`、生成 `preview.html`、写入 `meta.json`，并自动重写本文件上方的组件索引表。
4. **核对**：确认 `preview.html` 无溢出角标、控制台无 `[ppt-byhtml]` 告警，蓝白/紫金切换后文字与图形都清晰；「适用场景」「触发关键词」写得具体，尽量用用户可能说出口的词（如“架构图”“闭环流程”“优先级矩阵”），这是以后能被自动识别的关键。
5. **回复用户**：说明组件已登记的名称、slug、模板路径，以及下次会如何被匹配到。

`components/<slug>/` 下的 `slide.html`、`preview.html`、`meta.json` 保持三者一致；后续修正也优先改 `slide.html` 后加 `--update` 重跑脚本，不手工改索引表。

## 设计规范（防漂移红线）

这些规则决定了“像正式汇报而不是网页 demo”：

1. **只使用外壳里已有的组件类**（`.card`、`.kpi`、`.tbl`、`.flow-node`、`.mx-q`、`.timeline`、`.panel`、`.chip`、`.value-bar`、`.n-circle`…），不要自造视觉样式；颜色只通过主题变量与内置类体现，需要强调时用 `.hl`、`.banner`、`card--tint`、`card--accent`、`kpi--hl`。
2. **蓝白为主，点缀色点睛**：大面积保持白底 + 蓝灰文字，图标、序号、标签、卡片竖条这类小面积位置可以用金（`--gold`）、青（`--teal`）、紫（`--violet`）分类，例如并列卡片各用一种颜色区分。**一页最多 2 种点缀色**，不要给每个元素换色；正文、标题主色、大面积背景保持主题蓝。红/橙只留给风险警示（`.tag--bad` / `.tag--warn`）。完整类名对照表见 `references/layouts.md`「点缀色」。
3. **克制**：每页一个观点；`.banner` ≤ 1 条、`.value-bar` ≤ 1 条、`.kpi--hl` ≤ 1 个、`.card--pri` ≤ 1 张、`.mx-q--star` ≤ 1 个、`.hl` ≤ 2 处；一页至多 3 个纵向区块。
4. **密度上限**：卡片 ≤ 4 列、每卡列表 ≤ 3 条、每卡正文 ≤ 2 行；表格 ≤ 6 列 × 6 行；流程图 3–5 节点；架构图层数 3–5 层；矩阵四个象限各 ≤ 3 条。
5. **标题即结论**：`s-title` 写“当前数据管理面临三大核心挑战”而不是“现状分析”；`s-kicker` 写「章节名 · 短主题」（短主题 12–16 字，概括本页范围，不重复结论、不带括号）；标题句末不加句号。
6. **字体与字号不另设**：标题 31px、卡片正文 14px、表格 13.5px、KPI 42px（外壳已定）；不要给文字加 `style="font-size:…"`。标题左侧斜条、右上角点阵、顶部渐变线由外壳自动绘制，页面里不要重复做。
7. **图示必须动起来**：流程图、架构图、关系图使用 `f-glow` + `f-edge` + `f-flow` + `marker-end`（见 `references/diagrams.md`）；只有连线流动，节点保持静止。矩阵图用 HTML 的 `.matrix`。需要逐点讲解的流程用 `.ix-flow` 可交互泳道流程图，页面只写 `data-lane` / `data-stage` / `data-id` / `data-from` / `data-to`，点击高亮由外壳自动绑定；一份 PPT 里最多 1–2 张。
8. **官方口吻**：正式、准确、少形容词；中文全角标点；数字带单位；不用 emoji、不用感叹号、不用“赋能一切”式空话。
9. **一致性**：目录里的章节名与章节页标题、页眉 `s-kicker` 里「 · 」之前的章节名完全一致；同一层级信息在同一份 PPT 里用同一种组件与同一主题。

## 常用命令速查

```bash
# 构建（蓝白）
python3 <skill>/scripts/build_deck.py --slides slides.html --out report-ppt.html --title "年度工作汇报" --theme blue

# 构建（紫金）
python3 <skill>/scripts/build_deck.py --slides slides.html --out report-ppt.html --title "年度工作汇报" --theme gold

# 用演示片段重新生成示例成品
python3 <skill>/scripts/build_deck.py --slides <skill>/assets/demo-slides.html --out demo-deck.html --title "ppt-produce-byhtml 技能介绍" --theme blue

# 无界面环境批量导出 PDF（系统 Chrome，需去掉页眉页脚）
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --no-pdf-header-footer \
  --print-to-pdf=out.pdf "file:///绝对路径/成品.html"

# 沉淀新组件（写入 components/<slug>/ 并自动更新本文件组件索引）
python3 <skill>/scripts/add_component.py --slug <slug> --name "<组件名>" \
  --when "<适用场景>" --keywords "<关键词,关键词>" --slide-file <单页片段.html>
```

## 参考文件索引

| 文件 | 什么时候读 |
|---|---|
| `components/<slug>/slide.html` | 做页级规划、索引表命中时：整页复用该模板（连同头部注释一起看） |
| `references/layouts.md` | 写任何页面之前：内容页骨架、封面、目录、章节页、卡片、KPI+表格、对比、时间轴、进度条、横幅、图标、字号 |
| `references/diagrams.md` | 写流程图/架构图/关系图/矩阵图时：动态箭头写法、坐标网格、SVG 资源与约束 |
| `references/quality-checklist.md` | 构建完成后：自动检查、浏览器实测、质量项、故障排查表 |
| `assets/demo-slides.html` | 想对照“完整写法长什么样”时（18 页，覆盖全部版式与图示） |
| `examples/demo-deck.html` | 想先看成品效果时，浏览器直接打开 |

## 维护说明

- 技能编辑区固定为 `/Users/javastarboy/work/projects/lhagi/open-skills/ppt-produce-byhtml`；`~/.claude/skills/ppt-produce-byhtml` 与 `~/.agents/skills/ppt-produce-byhtml` 是指向这里的软链接。所有更新（新增组件、修订文档、调整外壳）都在编辑区进行，改完即对所有 agents 工具生效，不要另建副本。
- 组件沉淀只走 `scripts/add_component.py`，它会同步本文件的组件索引表；不要在表内手写条目。
- 导出水印文字写在外壳脚本的 `WATERMARK` 常量里（当前为「中科软」），改这一处即可全局生效；水印层 `.slide-wm` 由外壳自动注入每页，页面片段里不要写。
- 确需修改 `assets/shell.html` 时，同步检查蓝白/紫金两套主题与 `examples/demo-deck.html`，避免破坏既有组件与演示页。
