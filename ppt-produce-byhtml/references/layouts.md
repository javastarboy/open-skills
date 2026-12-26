# 版式与组件速查（layouts）

所有页面都是 **1280×720** 画布中的 `<section class="slide">`。内容页尺寸已固定：

| 区域 | 规格 | 说明 |
|---|---|---|
| `.s-head` | 高 64px + 下边距 14px | kicker(20+6) + 标题(38)；页面保留 `.s-sub` 说明行时自动为 90px |
| `.s-body` | **高 574px，宽 1168px**（保留 `.s-sub` 的页面为 548px） | 所有内容都放在这里，超出会被裁切并触发“溢出”标记 |
| 页面内边距 | 上 38 / 左右 56 / 下 30 | — |

高度预算经验值：一行 4 个 KPI ≈ 118px；一张表格表头 42px、每行 46–70px；底部 `.banner` ≈ 52px；`.grid`/`.row` 间距 16px。**每页最多 3 个纵向区块**（例如 KPI 行 + 表格；卡片网格 + 结论横幅）。不确定就用 `.fill` 让主区块占满剩余高度；每页至少让一个主区块这样撑到底，内容区增高后底部才不会留死空白。

> 页面里**不要写 `id` 属性**（缩略图会克隆整页 DOM），也不要写 `<style>`、`<script>`、外链字体/图片。颜色只用主题变量，不要写死色值。

---

## 0. 内容页骨架（最常用）

```html
<section class="slide" data-title="页面标题" data-chapter="02 总体思路">
  <header class="s-head">
    <div class="s-kicker">02 总体思路 · 现状、差距与总体思路的梳理</div>
    <h2 class="s-title">这是一句<span class="hl">结论式标题</span></h2>
  </header>
  <div class="s-body">
    <!-- 主体：卡片网格 / 表格 / 图示 ... -->
    <div class="banner"><span class="b-tag">核心判断</span><span>结论文字，可用 <b>加粗</b> 与 <span class="hl">重点高亮</span>。</span></div>
  </div>
</section>
```

约定：

- `data-title`：必填，目录与缩略图显示用；简短（≤ 18 字）。
- `data-chapter`：同章页面写完全相同的值（如 `"02 总体思路"`），目录自动按它分组。
- `data-toc="hide"`：封面、结束页使用，不进入目录。
- `.s-kicker`：写成「章节名 · 短主题」，如 `02 总体思路 · 现状、差距与总体思路的梳理`；「 · 」之前的章节名与 `data-chapter` 一致；短主题 12–16 字，概括本页讲什么，不带括号、不写成结论句、不与 `data-title` 重复。
- `.s-title`：**单行结论式标题**，15–24 字为宜，句末不加句号；用 `<span class="hl">` 标出关键短语（每页最多 1–2 处）。标题过长会被截断并标红。
- `.s-sub`：标准内容页不写；只用于标题不是结论句的页面（如目录页）放一行说明，写了它标题区回到 90px、内容区回到 548px。
- `.hl` 在深色 banner 内是浅色高亮，在标题里是主题色渐变文字。
- 内容页标题左侧的**斜向双条装饰**、右上角的**点阵装饰**、顶部渐变细线都由外壳自动绘制，不要在页面里重复做；封面/章节页/结束页不使用这套装饰。

---

## 点缀色：蓝白为主，金 / 青 / 紫 点睛

蓝白主题不等于全篇只有蓝色。参考图的做法是：**大面积保持白底 + 蓝灰文字，用少量金、青、紫给图标、序号、标签、卡片竖条做分类**，页面立刻有层次但依然庄重。

可用的点缀类（两套主题都定义了对应色值，切到紫金同样协调）：

| 位置 | 主色 | 金 | 青 | 紫 |
|---|---|---|---|---|
| 标题高亮 | `.hl` | `.hl.hl--gold` | `.hl.hl--teal` | — |
| 图标块 | `.c-icon` | `.c-icon--gold` | `.c-icon--teal` | `.c-icon--violet` |
| 实心图标块 | `.c-icon--solid` | `.c-icon--solid.c-icon--gold` | `.c-icon--solid.c-icon--teal` | `.c-icon--solid.c-icon--violet` |
| 序号方块 | `.c-idx` | `.c-idx--gold` | `.c-idx--teal` | `.c-idx--violet` |
| 序号圆点 | `.n-circle` | `.n-circle--gold` | `.n-circle--teal` | `.n-circle--violet` |
| 卡片底色 / 竖条 | `.card--accent` / `.card--tint` | `.card--gold` | `.card--teal` | `.card--violet` |
| 标签 | `.tag` | `.tag--gold` | `.tag--teal` | `.tag--violet` |
| 价值条文字 | `.vb-item` | `.vb-item--gold` | `.vb-item--teal` | `.vb-item--violet` |

使用原则：

- **一页最多 2 种点缀色**，且同一组并列的卡片/图标各用一种颜色区分即可（如 3 张卡片 = 蓝 + 金 + 青），不要给每个元素都换色。
- 点缀色只用在**图标、序号、标签、竖条、渐变底**这类小面积位置；正文、标题主色、大面积背景保持主题蓝。
- 金色适合“价值、成果、核心指标”，青色适合“质量、协同、流程”，紫色适合“组织、机制、平台”，红色/橙色只留给风险与警示（`.tag--bad` / `.tag--warn`）。
- 仍然**不要写死色值**，只用上表的类名。

---

## 1. 封面

```html
<section class="slide slide--cover" data-title="封面" data-toc="hide">
  <div class="cv-inner">
    <div class="cv-brand"><span class="cv-mark"></span><span>单位或部门名称</span></div>
    <div class="cv-main">
      <div class="cv-kicker">2026 年度工作汇报</div>
      <h1 class="cv-title">主标题第一行<br>主标题<span class="cv-em">第二行</span></h1>
      <div class="cv-rule"></div>
      <p class="cv-sub">副标题：一句话讲清汇报主题</p>
    </div>
    <div class="cv-meta"><span>汇报单位：XXX</span><span>2026年12月</span></div>
  </div>
</section>
```

- 主标题 2 行、共 ≤ 20 字；`.cv-em` 用主题强调色（蓝白主题为暖金，紫金主题为金色）。
- 副标题 ≤ 30 字，用「·」分隔三个词组效果最好。

## 2. 目录 / 议程页

左侧章节清单，右侧装饰插画。页面要加 `slide--agenda`（外壳自动在右下角注入装饰插画），并加 `data-toc="hide"`（目录页本身不进目录弹层）。

```html
<section class="slide slide--agenda" data-title="汇报目录" data-toc="hide">
  <header class="s-head">
    <div class="s-kicker">CONTENTS</div>
    <h2 class="s-title">汇报<span class="hl">目录</span></h2>
    <p class="s-sub">四章依次回答：是什么、怎么做、有哪些组件、怎么交付</p>
  </header>
  <div class="s-body">
    <div class="agenda">
      <div class="ag-item">
        <span class="ag-badge"><span class="ag-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5" fill="currentColor"/></svg></span><span class="ag-label">第一章</span></span>
        <div class="ag-body"><h3>技能定位</h3><p>解决什么问题、与自由生成的区别</p></div>
      </div>
      <!-- 其余 .ag-item 同构；换色加 .ag-badge--acc / --soft / --gold / --violet -->
    </div>
  </div>
</section>
```

- **3–6 章**，整列垂直居中，行间自动加分隔线；超过 6 章就合并章节或拆两页。
- 每行：`.ag-badge`（288×65 斜切色带 = 浅色块 + 主色块 + 右侧细条）→ `.ag-body`（`h3` 章节名 21px、`p` 一句话说明 14px）。
- `.ag-label` 写“第一章 / 第二章…”或“PART 01”，白字居中；`.ag-ico` 放一个 24×24 线性图标（见文末图标集）。
- 色带配色：默认主色渐变；`.ag-badge--acc` 强调色、`.ag-badge--soft` 浅主色、`.ag-badge--gold` 金、`.ag-badge--violet` 紫。相邻两行用不同色，整页最多 2 种点缀色。
- 章节名 ≤ 16 字、说明 ≤ 26 字，超出会被截断并在缩略图标红。
- 装饰插画由外壳注入，页面里不要自己画；它不参与溢出检查，也不会挡住左侧清单。

## 3. 章节过渡页

```html
<section class="slide slide--section" data-title="现状与形势" data-chapter="01 现状与形势">
  <div class="sec-wrap">
    <div class="sec-kicker">PART 01</div>
    <h2 class="sec-title">现状与形势</h2>
    <p class="sec-sub">一句话概括本章要解决的问题。</p>
  </div>
  <div class="sec-num">01</div>
</section>
```

## 4. 卡片网格

容器：`<div class="grid cols-3 fill">`（可选 `cols-2 / cols-3 / cols-4 / cols-5`；需要竖向铺满时加 `fill`，固定高度时去掉了 `fill` 并给容器行高或内容自然撑开）。

卡片变体：

| 类名 | 效果 |
|---|---|
| `.card` | 白底圆角卡片（基础） |
| `.card.card--accent` | 左侧主题渐变竖条 |
| `.card.card--tint` | 主题淡色渐变底 |
| `.card.card--pri` | 主题深色渐变底，白字（每页最多 1 张，用于强调） |
| `.card.card--outline` | 虚线描边框（用于“现状/不足”一侧） |
| `.card--gold` / `.card--teal` / `.card--violet` | 点缀色淡渐变底 + 同色竖条（与 `card--accent` 搭配使用） |

```html
<div class="grid cols-3 fill">
  <div class="card card--accent">
    <h3><span class="c-idx">01</span>标准不一</h3>
    <p>描述一句话，说明问题或做法。</p>
    <ul>
      <li>要点一</li>
      <li>要点二</li>
      <li>要点三</li>
    </ul>
    <div class="c-metric"><b>6<span class="u">个</span></b><span>指标口径说明文字</span></div>
    <div class="c-top"><span class="tag tag--warn">亟需统一</span><span>标准管理</span></div>
  </div>
  <!-- 并列卡片可换点缀色：<div class="card card--accent card--gold"> + <span class="c-idx c-idx--gold"> -->
</div>
```

- 卡片内元素顺序：`h3`（或用 `.c-icon` 的图标卡片）→ `p` → `ul` → `.c-metric`（可选）→ `.c-top`（会被推到卡片底部）。
- 每卡正文 ≤ 2 行，列表 ≤ 3 条，每条 ≤ 22 字。
- 图标卡片写法：`<h3><span class="c-icon"><svg ...>…</svg></span>标题</h3>`（图标见文末）。
- 标签：`.tag`（主题色）/ `.tag--accent` / `.tag--solid` / `.tag--ok` / `.tag--warn` / `.tag--bad` / `.tag--gold` / `.tag--teal` / `.tag--violet`。

## 5. KPI 指标条 + 表格

```html
<div class="grid cols-4">
  <div class="kpi kpi--hl"><div class="kpi-num">12<span class="u">个</span></div><div class="kpi-lbl">业务数据域</div><div class="kpi-note">说明文字</div></div>
  <div class="kpi"><div class="kpi-num">62<span class="u">%</span></div><div class="kpi-lbl">指标名称</div><div class="kpi-note">目标 95%</div></div>
  <!-- 2 个同构 -->
</div>
<div class="tbl-wrap fill">
  <table class="tbl">
    <thead><tr><th style="width:22%">维度</th><th style="width:14%" class="num">现状</th><th style="width:14%" class="num">目标</th><th>说明</th></tr></thead>
    <tbody>
      <tr><td>维度一</td><td class="num">62%</td><td class="num">95%</td><td>说明文字</td></tr>
      <!-- 4~6 行 -->
    </tbody>
  </table>
</div>
```

- KPI 条一行 3–4 个；整个页面最多 1 个 `kpi--hl`。
- `.tbl-wrap.fill` 会占满剩余高度、行自动均分；不铺满时去掉 `fill`。
- 表格 4–6 列、≤ 6 行；数字列加 `class="num"` 右对齐；单元格内可用 `.tag` 表示状态。

## 6. 对比布局（现状 vs 目标）

```html
<div class="compare">
  <div class="card card--outline">
    <h3><span class="tag tag--bad">现状</span>分散治理</h3>
    <ul><li>……</li><li>……</li><li>……</li><li>……</li></ul>
    <div class="c-metric"><b>6<span class="u">套</span></b><span>说明</span></div>
    <div class="c-top"><span class="note">被动响应 · 成本高</span></div>
  </div>
  <div class="vs"><span>VS</span></div>
  <div class="card card--accent card--tint">
    <h3><span class="tag tag--solid">目标</span>体系治理</h3>
    <ul><li>……</li><li>……</li><li>……</li><li>……</li></ul>
    <div class="c-metric"><b>1<span class="u">套</span></b><span>说明</span></div>
    <div class="c-top"><span class="note">主动运营 · 可复用</span></div>
  </div>
</div>
```

两侧各 4 条要点、结构镜像对齐（左边写问题，右边写对应目标）。

## 7. 时间轴

横向（3–4 个节点，铺满宽度）：

```html
<div class="timeline">
  <div class="tl-item">
    <div class="tl-dot"></div>
    <div class="tl-year">2027 · 阶段一</div>
    <div class="card card--tint">
      <h4>阶段主题</h4>
      <ul><li>事项一</li><li>事项二</li><li>事项三</li></ul>
      <div class="c-metric"><b>2<span class="u">个</span></b><span>阶段目标说明</span></div>
      <div class="c-top"><span class="tag">试点先行</span></div>
    </div>
  </div>
  <!-- 其余 .tl-item -->
</div>
```

纵向（4–5 项，适合左文右图/单列说明）：

```html
<div class="timeline-v">
  <div class="tv-item"><div class="tv-year">阶段一</div><div class="tv-body"><div class="card"><h4>阶段主题</h4><p>说明文字。</p></div></div></div>
  <!-- 其余 .tv-item -->
</div>
```

## 8. 结论横幅

```html
<div class="banner"><span class="b-tag">核心判断</span><span>一句话结论，用 <b>加粗</b> 或 <span class="hl">高亮</span> 标重点。</span></div>
```

- 每页**最多一条**，放在 `.s-body` 最后，紧贴底部；宽度自动撑满。
- 适合“所以呢”的结论句，不要写成长段落（≤ 60 字）。

## 8.1 价值条（图标 + 关键词，3–5 项）

参考图底部常见的「更准 / 更快 / 更稳 / 更优」这类收口条：一条白底圆角栏，实心渐变图标块 + 2–4 字关键词，用竖线等分。适合放在卡片页或图示页底部，总结本页带来的价值。

```html
<div class="value-bar">
  <div class="vb-item"><span class="c-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M4 5h16M4 12h16M4 19h16"/></svg></span><b>标准</b></div>
  <div class="vb-item vb-item--teal"><span class="c-icon c-icon--teal"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l7 3v5c0 4.5-3 8-7 10-4-2-7-5.5-7-10V6z"/><path d="M9 12l2 2 4-4"/></svg></span><b>质量</b></div>
  <div class="vb-item vb-item--gold"><span class="c-icon c-icon--gold"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v7c0 1.66 3.58 3 8 3s8-1.34 8-3V5"/><path d="M4 12v7c0 1.66 3.58 3 8 3s8-1.34 8-3v-7"/></svg></span><b>共享</b></div>
  <div class="vb-item vb-item--violet"><span class="c-icon c-icon--violet"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="9" cy="8" r="3.2"/><path d="M3 20c0-3.3 2.7-5.5 6-5.5s6 2.2 6 5.5"/><circle cx="17" cy="9" r="2.6"/><path d="M16.5 14.6c2.6.3 4.5 2.2 4.5 5.4"/></svg></span><b>组织</b></div>
</div>
```

- 每页最多 1 条，3–5 项；关键词 2–4 字，实心图标块颜色随文字色（`vb-item--gold` 等）。
- 高度约 70px。和 `.banner` 同时使用时，价值条在上、横幅在下，中间自动留 16px 间距。
- 只有确实能归纳出“价值词”才用，不要为了填版面硬凑。

## 8.2 面板 + 图标条目（分栏页）

参考图里“左栏数据源 / 中栏平台 / 右栏应用”这种分栏：每栏是一个带渐变标题条的面板，内部是一串图标条目。适合把一组并列的清单（数据来源、能力清单、输出成果）放在一起。

```html
<div class="row fill">
  <div class="panel" style="flex:0 0 280px">
    <div class="panel-head">数据来源<span class="ph-note">5 类</span></div>
    <div class="panel-body">
      <div class="chips">
        <div class="chip"><span class="c-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v7c0 1.66 3.58 3 8 3s8-1.34 8-3V5"/><path d="M4 12v7c0 1.66 3.58 3 8 3s8-1.34 8-3v-7"/></svg></span><b>业务系统数据</b></div>
        <div class="chip"><span class="c-icon c-icon--teal"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg></span><b>物联采集数据</b></div>
      </div>
    </div>
  </div>
  <div class="panel grow">
    <div class="panel-head">平台能力</div>
    <div class="panel-body center"><!-- 中间放图示 SVG 或卡片 --></div>
  </div>
</div>
```

- `.panel`：标题条 `.panel-head`（可带右侧 `.ph-note` 小字）+ 内容区 `.panel-body`（加 `center` 垂直居中）。
- `.chip`：白底圆角条 = 彩色图标块 + 名称，右侧可加 `<span>` 备注；`.chips--row` 改为横向等分。
- 栏间箭头用 `.flow-conn` + `flow-svg`（见 `diagrams.md`），面板本身不自带箭头。

## 8.3 序号圆点

步骤号、层级号用圆形渐变徽标，比方块更轻：`<span class="n-circle">1</span>`，点缀色加 `--gold` / `--teal` / `--violet`。放在 `.card h3`、`.panel-head` 或 `.chip` 里都可以。

## 8.4 可交互泳道流程图（逐点讲解）

需要边讲边点亮的流程（跨角色、跨阶段）用 `.ix-flow`：页面只写泳道、阶段、节点与连线的 `data-*` 属性，点击高亮由外壳自动绑定。完整写法与坐标见 `references/diagrams.md` 第 8 节；示例见 `assets/demo-slides.html` 的“一次生成：四阶段泳道流程”页。`data-*` 属性是允许的，只有 `id` 属性不能用。

## 9. 进度条

```html
<div class="bars">
  <div class="bar-row"><span>指标一</span><div class="bar-track"><div class="bar-fill" style="width:62%"></div></div><span class="bar-val">62%</span></div>
  <div class="bar-row"><span>指标二</span><div class="bar-track"><div class="bar-fill" style="width:64%"></div></div><span class="bar-val">64%</span></div>
</div>
```

## 10. 结束页

```html
<section class="slide slide--end" data-title="结束页" data-toc="hide">
  <div class="end-inner">
    <div class="end-kicker">THANKS</div>
    <h2 class="end-title">感谢聆听</h2>
    <div class="end-rule"></div>
    <p class="end-sub">一句回扣主题的话</p>
    <div class="end-meta">汇报单位 · 日期</div>
  </div>
</section>
```

---

## 图标集（内联 SVG，放进 `.c-icon` 内）

统一写法：`stroke="currentColor" stroke-width="1.8" fill="none" stroke-linecap="round" stroke-linejoin="round"`，`viewBox="0 0 24 24"`。

```html
<!-- 目标 -->
<span class="c-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5" fill="currentColor"/></svg></span>
<!-- 数据 -->
<span class="c-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v7c0 1.66 3.58 3 8 3s8-1.34 8-3V5"/><path d="M4 12v7c0 1.66 3.58 3 8 3s8-1.34 8-3v-7"/></svg></span>
<!-- 安全 -->
<span class="c-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l7 3v5c0 4.5-3 8-7 10-4-2-7-5.5-7-10V6z"/><path d="M9 12l2 2 4-4"/></svg></span>
<!-- 增长 -->
<span class="c-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/></svg></span>
<!-- 时钟 -->
<span class="c-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg></span>
<!-- 文档 -->
<span class="c-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M6 2h8l4 4v16H6z"/><path d="M14 2v4h4M9 12h6M9 16h6"/></svg></span>
<!-- 协同 -->
<span class="c-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="9" cy="8" r="3.2"/><path d="M3 20c0-3.3 2.7-5.5 6-5.5s6 2.2 6 5.5"/><circle cx="17" cy="9" r="2.6"/><path d="M16.5 14.6c2.6.3 4.5 2.2 4.5 5.4"/></svg></span>
<!-- 齿轮/机制 -->
<span class="c-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M4 6h16M4 12h16M4 18h16"/><circle cx="9" cy="6" r="2.2" fill="#fff"/><circle cx="15" cy="12" r="2.2" fill="#fff"/><circle cx="7" cy="18" r="2.2" fill="#fff"/></svg></span>
```

> 图标只作点缀：一张卡片最多 1 个，不要给每段文字都配图标；不要使用 emoji。图标块默认淡色底 + 彩色线条图标；需要更醒目时（价值条、面板标题旁）加 `.c-icon--solid` 变成渐变实心底 + 白色图标。

---

## 字号与密度速查

- 内容页标题 31px / 页眉标签（章节名 · 短主题）12.5px
- 卡片标题 17px（`h4` 15px）/ 正文 14px / 列表 13.5px / 注释 12.5px
- KPI 数字 42px / 标签 13.5px / 注释 12px
- 表格 13.5px，表头 13px
- 标签 12px，横幅 15px，价值条关键词 20px，面板标题 16px
- 一页信息量：1 个核心观点 + 3–5 个支撑点；宁可拆成两页，也不要塞满。

## 顶栏（外壳自动生成，页面不用管）

顶栏左侧是「首页」「播放」按钮和演示文稿标题（20px 加粗，带渐变竖条），右侧依次是联系方式胶囊（刘明星 · liumingxing@sinosoft.com.cn）、翻页控件「‹ PAGE X/N ›」、「目录」、「导出」。这些由外壳固定渲染，页面片段里不要重复写；窗口较窄时联系方式会自动收起邮箱或整体隐藏。

「导出」= 打开浏览器打印窗口，把打印机选为「另存为 PDF」即可导出：每页 16:9、保留背景与渐变、每页带斜向「中科软」水印。水印层 `.slide-wm` 由外壳自动注入，屏幕上不显示，只在打印/导出时出现。
