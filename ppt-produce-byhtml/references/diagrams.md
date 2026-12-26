# 动态图示规范（diagrams）

本技能要求：**流程图、架构图、关系图、矩阵图一律带“流动箭头”动效**，让汇报时图示“活起来”，但动效只服务于连线，静态内容保持克制。需要逐点讲解的流程用第 8 节的可交互泳道流程图。

## 1. 全局可用的 SVG 资源（外壳已内置，页面里直接引用，不要重新定义）

| 资源 | 用法 | 颜色 |
|---|---|---|
| `url(#arr)` | 流动箭头的箭头头 | 主题强调色（蓝白=青蓝，紫金=金） |
| `url(#arr-pri)` | 箭头头 | 主题主色 |
| `url(#arr-ink)` | 箭头头 | 中性灰（少用） |
| `url(#g-pri)` | 渐变填充：`<rect fill="url(#g-pri)">` | 深主色 → 主色 |
| `url(#g-acc)` | 渐变填充 | 强调色 → 强调色 2 |

通用类：

- `.f-glow`：连线外层光晕（宽 6px、极淡），让连线在浅色背景上更柔和
- `.f-edge`：连线底轨（细实线，半透明主色）
- `.f-flow`：流动虚线（**核心动效**，`stroke-dashoffset` 自动循环，方向 = path 绘制方向）
  - `.f-flow--pri` 改为主色；`.f-flow--slow` 放慢；`.f-flow--rev` 反向；`.f-flow--pulse` 改为一小段光束沿路径滑行
- `.f-packet`：沿线移动的光点（需配合 `<animateMotion>`）
- `.dg`：放在图示 `<svg>` 上的通用文字/节点样式容器
- 节点：`.dg-node` + 变体 `.dg-node--tint / --pri / --acc / --soft / --dash`
- 文字：`.n-title`（13.5px 粗体）、`.n-sub`（11.5px）、`.n-w`（白色）、`.n-w-2`（半透明白）
- 图层容器（架构图）：`.layer-bg`、`.layer-bg--pri`（主色渐变）、`.layer-bg--acc`

**箭头头部**：三个 marker 都是开口小折线，尺寸固定为 9px（`markerUnits="userSpaceOnUse"`），不会随线宽放大；path 终点留 4–6px 给箭头即可。

一条连线的标准写法（**三层都要写**，顺序：光晕 → 底轨 → 流动虚线）：

```html
<path class="f-glow" d="M234 440 V408"/>
<path class="f-edge" d="M234 440 V408"/>
<path class="f-flow" d="M234 440 V408" marker-end="url(#arr)"/>
```

> 页面里**不要写 `id` 属性**（`data-*` 属性可以），不要自定义 marker / gradient。需要新颜色时先用现有三个 marker + 两个渐变。

## 2. 最常用的横向流程图（HTML 节点 + SVG 连接器）

```html
<div class="s-body">
  <div class="flow-row fill">
    <div class="flow-node">
      <div class="fn-step">STEP 01</div>
      <h4>第一步</h4>
      <p>一句话说明这一步做什么。</p>
      <ul><li>要点一</li><li>要点二</li></ul>
      <div class="c-top"><span class="tag">关键输出</span></div>
    </div>
    <div class="flow-conn">
      <svg class="flow-svg" viewBox="0 0 56 22" aria-hidden="true">
        <path class="f-glow" d="M4 11 H46"/>
        <path class="f-edge" d="M4 11 H46"/>
        <path class="f-flow" d="M4 11 H46" marker-end="url(#arr)"/>
      </svg>
    </div>
    <!-- 重复 .flow-node + .flow-conn，共 3–5 个节点 -->
  </div>
  <div class="banner"><span class="b-tag">运行要点</span><span>结论句。</span></div>
</div>
```

要点：

- 节点 3–5 个；每个节点：`fn-step` + `h4` + `p` + `ul`（≤ 2 条）+ 底部 `tag`。
- 连接器的 `viewBox="0 0 56 22"` 与 `.flow-conn` 尺寸一一对应，**照抄**即可；箭头会自动流动。
- 连接器方向始终是 path 从左到右（`M4 11 H46`）。

## 3. 纵向流程图

```html
<div class="col">
  <div class="flow-node"><div class="fn-step">STEP 01</div><h4>第一步</h4><p>说明。</p></div>
  <div class="flow-conn flow-conn--v">
    <svg class="flow-svg" viewBox="0 0 18 34" aria-hidden="true">
      <path class="f-glow" d="M9 3 V28"/>
      <path class="f-edge" d="M9 3 V28"/>
      <path class="f-flow" d="M9 3 V28" marker-end="url(#arr)"/>
    </svg>
  </div>
  <div class="flow-node"><div class="fn-step">STEP 02</div><h4>第二步</h4><p>说明。</p></div>
</div>
```

纵向流程通常与另一列说明/图表并排（`.row` 内左右两列）。

## 4. 分层架构图（SVG，铺满内容区）

标准内容区是 `1168 × 574`；图示沿用 `1168 × 548` 设计网格，用 `viewBox="0 0 1168 548"`（SVG 等比居中显示，上下各留约 13px），四层布局的坐标可直接复用：

| 层 | y | 层高 | 层内节点 y | 节点高 |
|---|---|---|---|---|
| 第 1 层（最上） | 0 | 104 | 26 | 52 |
| 第 2 层 | 148 | 104 | 174 | 52 |
| 第 3 层（高亮） | 296 | 104 | 322 | 52 |
| 第 4 层（最下） | 444 | 104 | 470 | 52 |

每层：背景 `<rect class="layer-bg" x="0" y="层y" width="1168" height="104" rx="14"/>`，左侧标签块 `x=14 y=层y+22 width=84 height=60 rx=10 fill="url(#g-pri)"` + `<text class="n-title n-w">`；右侧 4 个节点：`x = 112 / 372 / 632 / 892`，`width=244`，文字中心 `x = 234 / 494 / 754 / 1014`，`y = 层y+52`。

节点写法（统一 `text-anchor="middle" dominant-baseline="central"`）：

```html
<g class="dg-node dg-node--soft">
  <rect x="112" y="26" width="244" height="52" rx="10"/>
  <text class="n-title" x="234" y="52" text-anchor="middle" dominant-baseline="central">模块名称</text>
</g>
```

层间动态箭头（自下而上），每层之间 4 条，x 取节点中心：

```html
<path class="f-glow" d="M234 440 V408"/>
<path class="f-edge" d="M234 440 V408"/>
<path class="f-flow" d="M234 440 V408" marker-end="url(#arr)"/>
<!-- 其余 x=494 / 754 / 1014；三段间隙：440→408、292→260、144→112 -->
```

核心层用 `<rect class="layer-bg layer-bg--pri" .../>` + 标签块 `fill="url(#g-acc)"` 高亮。完整成品见 `assets/demo-slides.html` 的“技能分层架构”页，可直接对照改写。

> 整页图示的 `<svg class="dg flow-svg">` 直接作为 `.s-body` 的子元素时会自动按剩余高度自适应；同页还要放图例或横幅时不会溢出。

## 5. 中心辐射 / 关系图（SVG）

```html
<svg class="dg flow-svg" viewBox="0 0 1168 548" role="img" aria-label="关系图">
  <!-- 连线：从输入节点指向中心；从中心指向输出节点（先画线，后画节点） -->
  <path class="f-glow" d="M260 126 C 380 126, 400 274, 474 274"/>
  <path class="f-edge" d="M260 126 C 380 126, 400 274, 474 274"/>
  <path class="f-flow" d="M260 126 C 380 126, 400 274, 474 274" marker-end="url(#arr)"/>
  <path class="f-glow" d="M584 112 V236"/>
  <path class="f-edge" d="M584 112 V236"/>
  <path class="f-flow" d="M584 112 V236" marker-end="url(#arr)"/>
  <path class="f-glow" d="M474 274 C 400 274, 380 422, 260 422"/>
  <path class="f-edge" d="M474 274 C 400 274, 380 422, 260 422"/>
  <path class="f-flow" d="M474 274 C 400 274, 380 422, 260 422" marker-end="url(#arr)"/>

  <!-- 外围节点 -->
  <g class="dg-node dg-node--tint">
    <rect x="30" y="90" width="230" height="72" rx="12"/>
    <text class="n-title" x="145" y="116" text-anchor="middle" dominant-baseline="central">要素名称</text>
    <text class="n-sub" x="145" y="140" text-anchor="middle" dominant-baseline="central">一行补充说明</text>
  </g>
  <!-- 其余外围节点同构：左下 (30,386)、右上 (908,90)、右下 (908,386)、上 (474,40)、下 (474,444) -->

  <!-- 中心节点（主色渐变，白字） -->
  <g class="dg-node dg-node--pri">
    <rect x="474" y="236" width="220" height="76" rx="14"/>
    <text class="n-title n-w" x="584" y="264" text-anchor="middle" dominant-baseline="central">核心对象</text>
    <text class="n-sub n-w-2" x="584" y="288" text-anchor="middle" dominant-baseline="central">一行补充说明</text>
  </g>
</svg>
```

要点：

- 节点矩形圆角 `rx="10~14"`，最小高度 44、文字距边 ≥ 12px。
- 曲线用三次贝塞尔（`C`），从节点边缘中点出发、到节点边缘中点结束；**path 终点要留出 4–6px 给箭头**，不要压到节点边框上。
- 连线 4–8 条为宜；方向 = 数据/作用流向（写入 `d` 时先写起点）。
- 关系图若节点很多，优先改用“分栏卡片 + 箭头”的 HTML 组合，而不是堆 SVG。
- 完整成品见 `assets/demo-slides.html` 的“组件关系图”页。

## 6. 数据包光点

在 `f-flow` 之外再加一个沿同一路径运动的光点（注意 `path` 属性写同一条路径字符串）：

```html
<circle class="f-packet" r="3.5">
  <animateMotion dur="2.6s" repeatCount="indefinite" path="M474 274 C 400 274, 380 422, 260 422"/>
</circle>
```

每条链路最多 1 个光点。**中心辐射关系图（`relation-hub`）每条连线都配 1 个光点**，逐条对照 `f-flow` 的 `d` 不要漏线；其他图示只在需要强调的链路上加，一张图不超过 4 个。

## 7. 2×2 矩阵图（HTML）

```html
<div class="s-body">
  <div class="matrix-wrap">
    <div class="mx-axis-y"><span>维度一 ▲</span></div>
    <div class="matrix">
      <div class="mx-q mx-q--star">
        <div class="mx-k">高 · 低</div>
        <h4>优先推进</h4>
        <ul><li>事项一</li><li>事项二</li><li>事项三</li></ul>
      </div>
      <div class="mx-q">
        <div class="mx-k">高 · 高</div>
        <h4>重点攻坚</h4>
        <ul><li>事项一</li><li>事项二</li><li>事项三</li></ul>
      </div>
      <div class="mx-q">
        <div class="mx-k">低 · 低</div>
        <h4>稳步完善</h4>
        <ul><li>事项一</li><li>事项二</li><li>事项三</li></ul>
      </div>
      <div class="mx-q">
        <div class="mx-k">低 · 高</div>
        <h4>暂缓实施</h4>
        <ul><li>事项一</li><li>事项二</li><li>事项三</li></ul>
      </div>
    </div>
    <div class="mx-axis-x">维度二 ▶</div>
  </div>
  <div class="banner"><span class="b-tag">推进策略</span><span>结论句。</span></div>
</div>
```

- 四象限顺序固定：左上 → 右上 → 左下 → 右下（第一象限用 `mx-q--star` 高亮，每页最多 1 个）。
- 每象限 ≤ 3 条，每条 ≤ 12 字。

## 8. 可交互泳道流程图（`.ix-flow`）

适合**需要边讲边点亮**的流程：跨角色、跨阶段、有多条支线。页面只写结构和 `data-*` 属性，**点击高亮由外壳自动绑定**，不需要写脚本。

- 点击**节点**：高亮与它直接相连的节点和连线（上下游各一跳），其余弱化；
- 点击**阶段标题或阶段列**：高亮该阶段的全部节点；
- 点击**泳道**：高亮该泳道的全部节点；
- 再点一次同一个元素、点空白处、按 `Esc` 或翻页都会取消高亮。

结构：

```html
<div class="ix-flow">
  <div class="ix-top">
    <span class="ix-hint">点击节点 / 阶段 / 泳道高亮关联元素，Esc 或点空白处取消</span>
    <span class="ix-keys">
      <span class="ix-key"><i class="k-auto"></i>脚本处理</span>
      <span class="ix-key"><i class="k-store"></i>成品</span>
      <span class="ix-key"><i class="k-note"></i>提醒</span>
    </span>
  </div>
  <svg class="ix-svg dg flow-svg" viewBox="0 0 1168 548" role="img" aria-label="泳道流程图">
    <!-- 1) 泳道：data-lane 相同即同一泳道 -->
    <g class="ix-lane" data-lane="in">
      <rect class="ix-lane-bg" x="0" y="52" width="1168" height="144" rx="12"/>
      <rect class="ix-lane-tag" x="8" y="96" width="96" height="56" rx="10"/>
      <text class="ix-lane-txt" x="56" y="124">输入</text>
    </g>

    <!-- 2) 阶段列底 + 阶段标题：data-stage 相同即同一阶段 -->
    <g class="ix-col" data-stage="s1"><rect x="116" y="46" width="236" height="486"/></g>
    <g class="ix-stage" data-stage="s1">
      <circle class="ix-sh-dot" cx="128" cy="22" r="10"/>
      <text class="ix-sh-num" x="128" y="22">1</text>
      <text class="ix-sh-txt" x="146" y="22">阶段名称</text>
      <path class="ix-sh-line" d="M116 40 H352"/>
    </g>

    <!-- 3) 连线：data-from / data-to 指向节点 data-id（先画线，后画节点） -->
    <g class="ix-edge" data-from="a1" data-to="b1">
      <path class="f-glow" d="M234 154 V244"/>
      <path class="f-edge" d="M234 154 V244"/>
      <path class="f-flow" d="M234 154 V244" marker-end="url(#arr)"/>
      <circle class="ix-anchor" cx="234" cy="154" r="2.5"/>
    </g>

    <!-- 4) 节点：data-id 唯一；data-lane / data-stage 归属；data-kind 决定外观 -->
    <g class="ix-node" data-id="a1" data-lane="in" data-stage="s1">
      <rect class="ix-box" x="134" y="98" width="200" height="52" rx="10"/>
      <text class="ix-n" x="234" y="116">节点名称</text>
      <text class="ix-s" x="234" y="135">一行补充说明</text>
    </g>
  </svg>
</div>
```

坐标网格（`viewBox="0 0 1168 548"`，图示设计网格；放进 574px 内容区时等比居中）：

| 元素 | 位置 |
|---|---|
| 阶段标题 | 圆点 `cy=22 r=10`，标题文字 `y=22`，分隔线 `y=40` |
| 阶段列 | 4 列：`x=116 / 364 / 612 / 860`，宽 `236 / 236 / 236 / 296`，`y=46` 到 `532` |
| 泳道 | 3 条：`y=52 / 204 / 356`，高 `144 / 144 / 176`；左侧标签 `x=8 w=96 h=56` |
| 节点 | 宽 200 高 52，`rx=10`；文字中心 `x = 列x + 118 / 118 / 118 / 148` |
| 节点内文字 | 名称 `y = 节点y + 18`，说明 `y = 节点y + 37` |

节点 `data-kind`：

| 值 | 外观 | 用法 |
|---|---|---|
| 不写 | 白底描边 | 人工步骤、说明 |
| `auto` | 强调色淡底 | 系统/脚本自动处理 |
| `store` | 主色渐变实底、白字 | 关键产物、成品 |
| `note` | 金色虚线框 | 提醒、注意事项 |

约束：

- 节点 8–12 个、连线 8–12 条、泳道 2–3 条、阶段 3–4 个；节点 `data-id` 全图唯一。
- 节点只归属一条泳道和一个阶段；一条连线只连两个节点（要连多个就写多条）。
- 图例用 `.ix-keys` / `.ix-key`（`i.k-auto` / `i.k-store` / `i.k-note`），放在 `.ix-top` 右侧；`.ix-top` 整体不写也可以。
- 一份 PPT 里最多 1–2 张；同一页不要再放其他大图。
- 播放模式下点击图示只触发高亮，不会翻页。
- 完整成品见 `assets/demo-slides.html` 的“一次生成：四阶段泳道流程”页，可直接对照改写。

## 9. 硬性约束

1. 内容区固定 `1168 × 574`（保留 `.s-sub` 说明行的页面为 `1168 × 548`）；SVG 用 `viewBox="0 0 1168 548"` 设计网格、等比居中，HTML 用 `.s-body`，不要超出或出现滚动。
2. SVG 文字 ≥ 11.5px；节点标题 13.5px；节点高度 ≥ 44px。
3. 动效只做连线流动：不要给节点加旋转、闪烁、缩放；整页动画元素 ≤ 16 条连线。
4. 箭头颜色只用强调色（`#arr`）或主色（`#arr-pri`），一张图只用一种箭头色。
5. 图示里的文字要用真实业务词，不要写“节点1/节点2”。
6. 每张图必须有明确的阅读方向（上→下、左→右或中心→外围），并在标题/副标题里点明。
7. 连线必须三层齐全（`f-glow` + `f-edge` + `f-flow`）；折线拐角用直角（`H` / `V`）并在拐点留出 12px 以上的直线段，箭头才不会歪。
