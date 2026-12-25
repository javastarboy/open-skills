# 图示手册

> 💡 按需加载：进入「阶段二 · 出图示」时读。

## 什么时候该画图

判断标准很简单：**当文字描述需要读者在脑中同时维持三个以上对象的关系时，就该画图。**

典型场景：

| 场景 | 图型 | 例 |
|---|---|---|
| 一串有先后顺序的环节 | `flow` | RAG 检索链路、一次推理的完整旅程 |
| 分层结构，每层含多个组件 | `layers` | 推理框架分层、Agent 架构 |
| 两个方案逐项对照 | `compare` | 双塔 vs 交叉编码器、稀疏 vs 稠密检索 |
| 按两个维度做的选型 | `matrix` | 成本 × 准度的技术选型 |

不该画的情况：只有两个对象、一句话能说清的关系；或者图画出来只是把一段文字塞进方框里（那叫「文字排版」，不叫「图」）。

## 生成命令

```bash
python3 scripts/generate-diagram.py --spec spec.json --output diagram-1-pipeline.html
```

也可以直接从 stdin 读：

```bash
echo '{"type":"flow","title":"...","nodes":[...]}' | python3 scripts/generate-diagram.py --output out.html
```

## JSON 规范

公共字段：

| 字段 | 必填 | 说明 |
|---|---|---|
| `type` | ✅ | `flow` / `layers` / `compare` / `matrix` |
| `title` | ✅ | 图标题，画在顶部 |
| `subtitle` | | 副标题，标题下方小字 |
| `caption` | | 图注，画在底部（建议写「图 1 · xxx」，方便在笔记里索引用） |
| `palette` | | `light`（默认）/ `ink` / `tech` / `warm` |
| `width` | | 画布宽度，默认 1200 |

### flow —— 流程 / 链路

```json
{
  "type": "flow",
  "title": "RAG 检索链路",
  "subtitle": "从提问到生成答案",
  "direction": "vertical",
  "nodes": [
    {"label": "用户提问", "desc": "自然语言输入"},
    {"label": "多路召回", "desc": "BM25 + 向量，各取 top 100", "accent": true},
    {"label": "RRF 融合", "desc": "只比名次，k=60"},
    {"label": "Rerank 精排", "desc": "交叉编码器读一遍", "accent": true},
    {"label": "生成答案", "desc": "top-k 送进大模型"}
  ],
  "caption": "图 1 · 检索链路"
}
```

- `direction`：`vertical`（默认，节点多时更好）、`horizontal`（≤5 个节点时更紧凑）
- `accent: true` 给节点上强调色，**用来标注关键环节，别超过 2 个**，否则强调就失效了
- `desc` 建议写具体数字（「各取 top 100」比「取出候选」有信息量）

### layers —— 分层架构

```json
{
  "type": "layers",
  "title": "推理服务分层",
  "layers": [
    {"name": "接入层", "items": ["网关", "限流", "鉴权"]},
    {"name": "调度层", "items": ["请求队列", "批处理", "动态批"], "accent": true},
    {"name": "推理层", "items": ["模型 A", "模型 B", "KV Cache"]},
    {"name": "资源层", "items": ["GPU 池", "显存管理"]}
  ]
}
```

- 每层一个横条：左侧是层名，右侧是组件胶囊
- 从上到下按调用顺序排列（上层依赖下层）

### compare —— 左右对比

```json
{
  "type": "compare",
  "title": "双塔 vs 交叉编码器",
  "left": {
    "title": "Embedding（双塔）",
    "subtitle": "分区员扫目录",
    "items": ["问题和文档分别编码", "向量可离线预计算", "毫秒级，百万级语料", "追求 Recall：别漏"],
    "tone": "neutral"
  },
  "right": {
    "title": "Rerank（交叉编码器）",
    "subtitle": "管理员读正文",
    "items": ["拼成一个序列同一次前向", "无法预计算", "百毫秒级，几十候选", "追求 Precision：排对"],
    "tone": "accent"
  }
}
```

- `tone`：`neutral` / `accent` / `warn`，用来给一侧上色
- 两侧的 `items` **数量保持一致**，逐条对应，读者才能横向比

### matrix —— 四象限

```json
{
  "type": "matrix",
  "title": "检索方案选型",
  "x_axis": "准度 →",
  "y_axis": "↑ 成本",
  "quadrants": [
    {"title": "低成本 · 低准度", "items": ["纯 BM25"]},
    {"title": "低成本 · 高准度", "items": ["混合检索 + RRF"]},
    {"title": "高成本 · 低准度", "items": ["多路大模型重排"]},
    {"title": "高成本 · 高准度", "items": ["全量 Rerank"]}
  ]
}
```

`quadrants` 按「左上、右上、左下、右下」顺序给 4 个。

两个轴标签都**横排**：`y_axis` 显示在网格上方，`x_axis` 显示在网格下方。方向箭头要写进文本里（`↑ 成本`、`准度 →`）——脚本不会自动画坐标轴，因为轴箭头在短标签里反而更容易读歪。

## 配色约定

| palette | 用途 |
|---|---|
| `light` | **默认**。浅底深字，放笔记里最易读，截图后压在白底页面上没有色块感 |
| `ink` | 深底浅字，适合做章节封面图 |
| `tech` | 蓝紫调，适合技术链路图 |
| `warm` | 暖橙调，适合结论/选型类图 |

**笔记正文里的图统一用 `light`**，保证视觉一致性。多张图用不同 palette 会让笔记看起来像拼贴。

## Mermaid 等价源码

HTML 图负责「好看、可控、可截图」，Mermaid 负责「在语雀/飞书/GitHub 上直接渲染」。**两者都要给**，存成 `.mmd` 文件。

对应关系：

| 图型 | Mermaid 图种 | 语法要点 |
|---|---|---|
| `flow` | `flowchart TD` / `LR` | 用 `-->` 连边，节点内用 `<br/>` 换行写 desc |
| `layers` | `flowchart TB` + `subgraph` | 每个 layer 一个 subgraph |
| `compare` | 两个 `subgraph` 并列 | 或直接用 Markdown 表格更清晰 |
| `matrix` | 无直接对应 | 用 `quadrantChart`（Mermaid 10+），或省略 |

写 `.mmd` 时不要加样式指令（`style`/`classDef`），保持平台默认主题，避免在深色主题下看不清。

**flow 的 Mermaid 范例：**

```mermaid
flowchart TD
    A["用户提问<br/>自然语言输入"] --> B["多路召回<br/>各取 top 100"]
    B --> C["RRF 融合<br/>只比名次，k=60"]
    C --> D["Rerank 精排<br/>交叉编码器读一遍"]
    D --> E["生成答案<br/>top-k 送进大模型"]
```

## 在笔记里引用图示

截图保存为 PNG 后，用标准 Markdown 引用，并**在图下方写明图注**：

```markdown
![检索链路](diagram-1-pipeline.png)

*图 1 · 从提问到生成答案的完整链路。第 3 步 RRF 是本文重点。*
```

图注里点出「这张图该看哪里」，比单纯重复标题有用。

## 需要自定义图型时

四种图型覆盖不了的情况（网络拓扑、时序图、树形分类），直接手写 HTML——读 `assets/diagram-shell.html` 拿到统一的画布外壳（同样的字体、配色变量、内边距、图注样式），只替换中间的内容区。**外壳要保持一致**，否则自定义图会和其它图看起来不像一套。
