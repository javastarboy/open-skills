#!/usr/bin/env python3
"""
笔记图示 HTML 生成器

为什么要有这个脚本：
  笔记里的图要成套——同样的字体、同样的圆角、同样的配色变量。
  每次手写 HTML 会漂移，读者翻三篇笔记会觉得是三个人画的。
  所以把外壳固定下来，只让内容变化。

支持四种图型（规范见 references/diagram-cookbook.md）：
  flow    流程 / 链路（纵向或横向）
  layers  分层架构
  compare 左右对比
  matrix  四象限

用法：
  python3 generate-diagram.py --spec spec.json --output diagram-1.html
  echo '{"type":"flow","title":"检索链路","nodes":[{"label":"提问"}]}' \
      | python3 generate-diagram.py --output diagram-1.html
"""

import argparse
import html
import json
import sys

FONT_STACK = ('"PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", '
              '"Noto Sans SC", "Source Han Sans SC", sans-serif')

PALETTES = {
    "light": {
        "bg": "#ffffff", "panel": "#f8fafc", "panel2": "#f1f5f9",
        "border": "#e2e8f0", "text": "#0f172a", "muted": "#64748b",
        "accent": "#2563eb", "accent_bg": "#eff6ff", "accent_border": "#bfdbfe",
        "accent_text": "#1d4ed8",
    },
    "tech": {
        "bg": "#f8faff", "panel": "#ffffff", "panel2": "#eef2ff",
        "border": "#dbeafe", "text": "#1e293b", "muted": "#64748b",
        "accent": "#6366f1", "accent_bg": "#eef2ff", "accent_border": "#c7d2fe",
        "accent_text": "#4338ca",
    },
    "ink": {
        "bg": "#0f172a", "panel": "#1e293b", "panel2": "#172033",
        "border": "#334155", "text": "#f1f5f9", "muted": "#94a3b8",
        "accent": "#38bdf8", "accent_bg": "#0c4a6e", "accent_border": "#075985",
        "accent_text": "#7dd3fc",
    },
    "warm": {
        "bg": "#fffbf5", "panel": "#ffffff", "panel2": "#fff7ed",
        "border": "#fde8d7", "text": "#3f2d20", "muted": "#8a7968",
        "accent": "#ea580c", "accent_bg": "#fff7ed", "accent_border": "#fed7aa",
        "accent_text": "#c2410c",
    },
}


def esc(s):
    return html.escape(str(s if s is not None else ""), quote=True)


def as_list(v):
    if v is None:
        return []
    return v if isinstance(v, list) else [v]


# ---------------------------------------------------------------- 各图型 body

def body_flow(spec):
    nodes = as_list(spec.get("nodes"))
    if not nodes:
        raise ValueError("flow 图型需要 nodes 数组")
    direction = spec.get("direction", "vertical")
    out = []
    if direction == "horizontal":
        out.append('<div class="row">')
        for i, n in enumerate(nodes):
            if i:
                out.append('<div class="arrow-r"></div>')
            cls = "node h accent" if n.get("accent") else "node h"
            out.append(
                f'<div class="{cls}"><div class="n-label">{esc(n.get("label"))}</div>'
                f'<div class="n-desc">{esc(n.get("desc"))}</div></div>')
        out.append('</div>')
    else:
        out.append('<div class="col">')
        for i, n in enumerate(nodes):
            if i:
                out.append('<div class="arrow-d"></div>')
            cls = "node accent" if n.get("accent") else "node"
            out.append(
                f'<div class="{cls}"><div class="n-label">{esc(n.get("label"))}</div>'
                f'<div class="n-desc">{esc(n.get("desc"))}</div></div>')
        out.append('</div>')
    return "\n".join(out)


def body_layers(spec):
    layers = as_list(spec.get("layers"))
    if not layers:
        raise ValueError("layers 图型需要 layers 数组")
    out = ['<div class="col layers">']
    for ly in layers:
        cls = "layer accent" if ly.get("accent") else "layer"
        pills = "".join(f'<span class="pill">{esc(i)}</span>' for i in as_list(ly.get("items")))
        desc = f'<div class="l-desc">{esc(ly.get("desc"))}</div>' if ly.get("desc") else ""
        out.append(
            f'<div class="{cls}"><div class="l-name">{esc(ly.get("name"))}</div>'
            f'<div class="l-items">{pills}{desc}</div></div>')
    out.append('</div>')
    return "\n".join(out)


def _cmp_col(col, default_tone):
    tone = col.get("tone", default_tone)
    items = "".join(f'<li>{esc(i)}</li>' for i in as_list(col.get("items")))
    sub = f'<div class="c-sub">{esc(col.get("subtitle"))}</div>' if col.get("subtitle") else ""
    return (f'<div class="cmp-col tone-{esc(tone)}">'
            f'<div class="c-title">{esc(col.get("title"))}</div>{sub}'
            f'<ul class="c-list">{items}</ul></div>')


def body_compare(spec):
    left, right = spec.get("left"), spec.get("right")
    if not left or not right:
        raise ValueError("compare 图型需要 left 和 right 两个对象")
    return ('<div class="compare">'
            + _cmp_col(left, "neutral") + _cmp_col(right, "accent")
            + '</div>')


def body_matrix(spec):
    quads = as_list(spec.get("quadrants"))
    if len(quads) != 4:
        raise ValueError(f"matrix 图型需要恰好 4 个 quadrants（当前 {len(quads)} 个）")
    cells = []
    for q in quads:
        items = "".join(f'<span class="pill">{esc(i)}</span>' for i in as_list(q.get("items")))
        cells.append(f'<div class="quad"><div class="q-title">{esc(q.get("title"))}</div>'
                     f'<div class="q-items">{items}</div></div>')
    x = f'<div class="axis-x">{esc(spec.get("x_axis"))}</div>' if spec.get("x_axis") else ""
    y = f'<div class="axis-y">{esc(spec.get("y_axis"))}</div>' if spec.get("y_axis") else ""
    return f'{y}<div class="matrix">{"".join(cells)}</div>{x}'


BUILDERS = {
    "flow": body_flow,
    "layers": body_layers,
    "compare": body_compare,
    "matrix": body_matrix,
}


# ---------------------------------------------------------------- 外壳

def render(spec):
    dtype = spec.get("type", "").strip()
    if dtype not in BUILDERS:
        raise ValueError(f"未知图型 '{dtype}'，可选：{', '.join(BUILDERS)}")
    if not spec.get("title"):
        raise ValueError("缺少 title")

    p = PALETTES.get(spec.get("palette", "light"), PALETTES["light"])
    width = int(spec.get("width", 1200))
    body = BUILDERS[dtype](spec)

    subtitle = f'<div class="subtitle">{esc(spec.get("subtitle"))}</div>' if spec.get("subtitle") else ""
    caption = f'<div class="caption">{esc(spec.get("caption"))}</div>' if spec.get("caption") else ""

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>{esc(spec.get("title"))}</title>
<style>
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  /* 页面底色跟画布一致，这样即使截图范围略大于画布也不会有灰色边框。
     要精确边界就用 DevTools 的 Capture node screenshot。 */
  html, body {{ background:{p["bg"]}; }}
  body {{ padding:0; }}
  .canvas {{
    width:{width}px; background:{p["bg"]}; font-family:{FONT_STACK};
    color:{p["text"]}; padding:34px 40px 26px; -webkit-font-smoothing:antialiased;
    --panel:{p["panel"]}; --panel2:{p["panel2"]}; --border:{p["border"]};
    --text:{p["text"]}; --muted:{p["muted"]}; --accent:{p["accent"]};
    --accent-bg:{p["accent_bg"]}; --accent-border:{p["accent_border"]};
    --accent-text:{p["accent_text"]};
  }}
  .head {{ border-bottom:2px solid var(--border); padding-bottom:16px; margin-bottom:26px; }}
  .title {{ font-size:26px; font-weight:800; letter-spacing:.01em; }}
  .subtitle {{ margin-top:7px; font-size:14px; color:var(--muted); letter-spacing:.03em; }}
  .caption {{
    margin-top:24px; padding-top:14px; border-top:1px dashed var(--border);
    font-size:13px; color:var(--muted); letter-spacing:.03em;
  }}

  .col {{ display:flex; flex-direction:column; }}
  .row {{ display:flex; align-items:stretch; gap:0; }}

  /* flow · 纵向 */
  .node {{
    background:var(--panel); border:1.5px solid var(--border); border-radius:12px;
    padding:16px 24px; max-width:660px; width:100%; margin:0 auto;
  }}
  .node.accent {{ background:var(--accent-bg); border-color:var(--accent-border); }}
  .n-label {{ font-size:17px; font-weight:700; }}
  .node.accent .n-label {{ color:var(--accent-text); }}
  .n-desc {{ margin-top:5px; font-size:13.5px; color:var(--muted); line-height:1.5; }}
  .arrow-d {{ width:2px; height:26px; background:var(--border); margin:0 auto; position:relative; }}
  .arrow-d::after {{
    content:''; position:absolute; bottom:-1px; left:50%; transform:translateX(-50%);
    border-left:5px solid transparent; border-right:5px solid transparent;
    border-top:7px solid var(--border);
  }}

  /* flow · 横向 */
  .node.h {{ flex:1; min-width:0; margin:0; text-align:center; padding:16px 12px; }}
  .arrow-r {{ width:34px; flex-shrink:0; position:relative; align-self:center; }}
  .arrow-r::before {{
    content:''; position:absolute; top:50%; left:0; right:8px; height:2px; background:var(--border);
  }}
  .arrow-r::after {{
    content:''; position:absolute; top:50%; right:3px; transform:translateY(-50%);
    border-top:5px solid transparent; border-bottom:5px solid transparent;
    border-left:7px solid var(--border);
  }}

  /* layers */
  .layers {{ gap:12px; }}
  .layer {{
    display:flex; align-items:center; gap:18px;
    background:var(--panel); border:1.5px solid var(--border);
    border-radius:12px; padding:14px 20px;
  }}
  .layer.accent {{ background:var(--accent-bg); border-color:var(--accent-border); }}
  .l-name {{
    flex-shrink:0; width:104px; font-size:15.5px; font-weight:700;
  }}
  .layer.accent .l-name {{ color:var(--accent-text); }}
  .l-items {{ display:flex; flex-wrap:wrap; gap:8px; align-items:center; }}
  .l-desc {{ font-size:13px; color:var(--muted); margin-left:4px; }}
  .pill {{
    background:var(--panel2); border:1px solid var(--border); border-radius:999px;
    padding:5px 14px; font-size:13.5px; white-space:nowrap;
  }}
  .layer.accent .pill {{ background:rgba(255,255,255,.55); }}

  /* compare */
  .compare {{ display:grid; grid-template-columns:1fr 1fr; gap:22px; }}
  .cmp-col {{
    background:var(--panel); border:1.5px solid var(--border);
    border-radius:14px; padding:22px 24px;
  }}
  .cmp-col.tone-accent {{ background:var(--accent-bg); border-color:var(--accent-border); }}
  .cmp-col.tone-warn {{ background:#fff7ed; border-color:#fed7aa; }}
  .c-title {{ font-size:18px; font-weight:800; }}
  .cmp-col.tone-accent .c-title {{ color:var(--accent-text); }}
  .c-sub {{ margin-top:6px; font-size:13px; color:var(--muted); font-style:italic; }}
  .c-list {{ margin-top:16px; padding-left:0; list-style:none; }}
  .c-list li {{
    font-size:14.5px; line-height:1.55; padding:9px 0 9px 22px; position:relative;
    border-top:1px solid var(--border);
  }}
  .c-list li:first-child {{ border-top:none; }}
  .c-list li::before {{
    content:''; position:absolute; left:4px; top:16px;
    width:7px; height:7px; border-radius:50%; background:var(--accent);
  }}

  /* matrix */
  .matrix {{ display:grid; grid-template-columns:1fr 1fr; gap:12px; }}
  .quad {{
    background:var(--panel); border:1.5px solid var(--border);
    border-radius:12px; padding:18px 20px; min-height:120px;
  }}
  .quad:nth-child(2) {{ background:var(--accent-bg); border-color:var(--accent-border); }}
  .q-title {{ font-size:15px; font-weight:700; margin-bottom:11px; }}
  .quad:nth-child(2) .q-title {{ color:var(--accent-text); }}
  .q-items {{ display:flex; flex-wrap:wrap; gap:7px; }}
  /* 轴标签横排放在网格上方/下方。之前用 writing-mode 竖排，
     中文在两字宽里会被压得几乎读不出来，横排反而更清楚。 */
  .axis-y {{ font-size:13px; color:var(--muted); letter-spacing:.08em; margin-bottom:10px; }}
  .axis-x {{ margin-top:12px; text-align:center; font-size:13px; color:var(--muted); letter-spacing:.08em; }}
</style>
</head>
<body>
  <div class="canvas">
    <div class="head">
      <div class="title">{esc(spec.get("title"))}</div>
      {subtitle}
    </div>
    {body}
    {caption}
  </div>
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser(
        description="生成笔记图示 HTML（flow / layers / compare / matrix）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python3 generate-diagram.py --spec diagram.json --output diagram-1.html
  echo '{"type":"flow","title":"检索链路","nodes":[{"label":"提问","desc":"用户输入"}]}' \\
      | python3 generate-diagram.py --output diagram-1.html

图型规范见 references/diagram-cookbook.md
""")
    ap.add_argument("--spec", "-i", help="JSON 规格文件路径；省略则从 stdin 读")
    ap.add_argument("--output", "-o", default="diagram.html", help="输出 HTML 路径")
    args = ap.parse_args()

    raw = open(args.spec, encoding="utf-8").read() if args.spec else sys.stdin.read()
    try:
        spec = json.loads(raw)
    except json.JSONDecodeError as e:
        print(f"❌ JSON 解析失败：{e}", file=sys.stderr)
        return 2

    try:
        out = render(spec)
    except ValueError as e:
        print(f"❌ 规格错误：{e}", file=sys.stderr)
        return 2

    with open(args.output, "w", encoding="utf-8") as f:
        f.write(out)
    print(f"✅ 已生成图示: {args.output}")
    print(f"   图型: {spec.get('type')}   宽度: {spec.get('width', 1200)}px（高度自适应）")
    print(f"   配色: {spec.get('palette', 'light')}")
    print("   截图: Chrome 打开 → F12 → 右键 .canvas → Capture node screenshot")
    return 0


if __name__ == "__main__":
    sys.exit(main())
