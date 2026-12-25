#!/usr/bin/env python3
"""
微信公众号封面 HTML 生成器

为什么要有这个脚本：
  公众号首图是 2.35:1（900×383），但它在历史消息列表和"分享到聊天/朋友圈"时
  会被裁成居中的 383×383 方块。手写 HTML 排版时，标题很容易压到两侧，
  发出去才发现被切掉一半。

  所以这里用固定三栏布局从结构上保证安全：
      [左装饰栏 258.5px][安全区 383px][右装饰栏 258.5px]
  标题和副标题只能落在中间那栏；标签和作者落款这类可丢信息才放两侧
  （裁剪时会消失，但那是有意的——它们只是装饰）。
  只要标题放得进去，就不可能在 1:1 裁剪时被切掉。

落款约定：
  右下角默认是作者署名 "@AGI舰长"，这是品牌标识，不要用日期替换它
  （封面会被反复转载，日期过几天就过期了；署名不会）。要用别的署名
  就显式传 --footer，想完全去掉就传 --footer ""。

用法：
  python3 generate-cover.py --title "AI 检索三件套" --subtitle "相似度 · 融合 · 归一化"
  python3 generate-cover.py -t "标题" -s "副标题" -p ink --tag "AI 基础常识" -o cover.html
  python3 generate-cover.py -t "标题" --png          # 有 Chrome 时直接导出 PNG
"""

import argparse
import html
import os
import shutil
import subprocess
import sys
import tempfile

# ---------------------------------------------------------------- 配色

PALETTES = {
    "tech": {
        "name": "科技蓝紫",
        "bg": "linear-gradient(135deg, #1e1b4b 0%, #312e81 45%, #4338ca 100%)",
        "glow": "radial-gradient(circle, rgba(129,140,248,0.45) 0%, rgba(129,140,248,0) 70%)",
        "fg": "#ffffff",
        "muted": "rgba(255,255,255,0.72)",
        "accent": "#a5b4fc",
        "rule": "rgba(165,180,252,0.55)",
        "pill_bg": "rgba(255,255,255,0.14)",
        "pill_fg": "#e0e7ff",
        "rail_fg": "rgba(255,255,255,0.45)",
    },
    "ink": {
        "name": "墨黑",
        "bg": "linear-gradient(135deg, #0b0f19 0%, #131a2b 60%, #1c2438 100%)",
        "glow": "radial-gradient(circle, rgba(250,204,21,0.22) 0%, rgba(250,204,21,0) 70%)",
        "fg": "#f8fafc",
        "muted": "rgba(248,250,252,0.62)",
        "accent": "#facc15",
        "rule": "rgba(250,204,21,0.6)",
        "pill_bg": "rgba(250,204,21,0.15)",
        "pill_fg": "#fde68a",
        "rail_fg": "rgba(248,250,252,0.4)",
    },
    "sunset": {
        "name": "暖橙",
        "bg": "linear-gradient(135deg, #7c2d12 0%, #b45309 50%, #ea580c 100%)",
        "glow": "radial-gradient(circle, rgba(253,186,116,0.4) 0%, rgba(253,186,116,0) 70%)",
        "fg": "#ffffff",
        "muted": "rgba(255,255,255,0.78)",
        "accent": "#fed7aa",
        "rule": "rgba(254,215,170,0.6)",
        "pill_bg": "rgba(255,255,255,0.16)",
        "pill_fg": "#ffedd5",
        "rail_fg": "rgba(255,255,255,0.5)",
    },
    "forest": {
        "name": "墨绿",
        "bg": "linear-gradient(135deg, #052e2b 0%, #064e3b 55%, #047857 100%)",
        "glow": "radial-gradient(circle, rgba(110,231,183,0.35) 0%, rgba(110,231,183,0) 70%)",
        "fg": "#ffffff",
        "muted": "rgba(255,255,255,0.72)",
        "accent": "#6ee7b7",
        "rule": "rgba(110,231,183,0.55)",
        "pill_bg": "rgba(255,255,255,0.14)",
        "pill_fg": "#d1fae5",
        "rail_fg": "rgba(255,255,255,0.45)",
    },
    "paper": {
        "name": "米白",
        "bg": "linear-gradient(135deg, #fdfcfb 0%, #f5f2ec 55%, #ece7dd 100%)",
        "glow": "radial-gradient(circle, rgba(120,113,108,0.16) 0%, rgba(120,113,108,0) 70%)",
        "fg": "#1c1917",
        "muted": "rgba(28,25,23,0.6)",
        "accent": "#b45309",
        "rule": "rgba(180,83,9,0.5)",
        "pill_bg": "rgba(28,25,23,0.07)",
        "pill_fg": "#57534e",
        "rail_fg": "rgba(28,25,23,0.35)",
    },
}

FONT_STACK = ('"PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", '
              '"Noto Sans SC", "Source Han Sans SC", sans-serif')

CANVAS_235 = (900, 383)          # 首图 2.35:1
CANVAS_11 = (383, 383)           # 次条 / 分享封面 1:1
SAFE_W = 383                     # 1:1 裁剪安全区宽度
RAIL_W = (CANVAS_235[0] - SAFE_W) / 2.0   # 258.5

# 右下角默认署名。封面是会被反复转载的物料，署名比日期耐用得多，
# 所以这里给一个真默认值，避免每次调用都靠人工填、填出日期来。
DEFAULT_FOOTER = "@AGI舰长"


# ---------------------------------------------------------------- 工具

def esc(s):
    return html.escape(str(s), quote=True)


def disp_len(s):
    """显示宽度：中日韩字符算 1，其它算 0.55。用来估算一行能放几个字。"""
    n = 0.0
    for ch in s:
        n += 1.0 if ord(ch) > 0x2E80 else 0.55
    return n


def title_font_size(title, narrow=False):
    """按标题长度自适应字号。narrow=True 用于 1:1 画布（可用宽度更小）。"""
    n = disp_len(title)
    if narrow:
        table = [(4, 46), (7, 38), (10, 32), (15, 26), (22, 22)]
        fallback = 19
    else:
        table = [(5, 58), (8, 48), (12, 40), (18, 33), (26, 27)]
        fallback = 23
    for limit, size in table:
        if n <= limit:
            return size
    return fallback


# ---------------------------------------------------------------- 渲染

def _deco(w, h):
    """背景装饰：渐变底 + 光晕 + 细网格。尺寸由调用方按画布给。"""
    return f"""
    <div class="deco" style="width:{w}px;height:{h}px">
      <div class="glow"></div>
      <div class="grid"></div>
    </div>"""


def render_235(title, subtitle, tag, footer, palette, guides):
    """首图 900×383。三栏布局：标题结构性锁在居中 383px 安全区内。"""
    p = PALETTES[palette]
    fs = title_font_size(title)
    sub_html = f'<div class="subtitle">{esc(subtitle)}</div>' if subtitle else ""
    tag_html = f'<div class="tag">{esc(tag)}</div>' if tag else ""
    footer_html = f'<div class="footer">{esc(footer)}</div>' if footer else ""
    guides_html = ""
    if guides:
        guides_html = f"""
    <div class="guide-box" style="left:{RAIL_W}px;width:{SAFE_W}px;height:{SAFE_W}px"></div>
    <div class="guide-label" style="left:{RAIL_W}px">1:1 安全区 {SAFE_W}×{SAFE_W}</div>"""

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>公众号首图 900x383 - {esc(title)}</title>
<style>
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  html, body {{ background:#8a8f98; }}
  body {{ display:flex; align-items:flex-start; justify-content:flex-start; }}
  .canvas {{
    position:relative; width:{CANVAS_235[0]}px; height:{CANVAS_235[1]}px;
    overflow:hidden; font-family:{FONT_STACK};
    -webkit-font-smoothing:antialiased; text-rendering:optimizeLegibility;
  }}
  .deco {{ position:absolute; inset:0; }}
  .glow {{
    position:absolute; width:760px; height:760px; border-radius:50%;
    background:{p["glow"]}; left:50%; top:50%; transform:translate(-50%,-50%);
  }}
  .grid {{
    position:absolute; inset:0; opacity:.16;
    background-image:linear-gradient(rgba(255,255,255,.5) 1px, transparent 1px),
                     linear-gradient(90deg, rgba(255,255,255,.5) 1px, transparent 1px);
    background-size:38px 38px;
  }}
  .band {{ position:absolute; inset:0; background:{p["bg"]}; }}
  .rail {{
    position:absolute; top:0; height:{CANVAS_235[1]}px;
    display:flex; flex-direction:column; justify-content:space-between;
    padding:30px 34px; color:{p["rail_fg"]};
  }}
  .rail-left  {{ left:0;   width:{RAIL_W}px; align-items:flex-start; }}
  .rail-right {{ left:{RAIL_W + SAFE_W}px; width:{RAIL_W}px; align-items:flex-end; justify-content:flex-end; }}
  .tag {{
    background:{p["pill_bg"]}; color:{p["pill_fg"]};
    padding:7px 15px; border-radius:999px;
    font-size:14px; font-weight:600; letter-spacing:.06em; white-space:nowrap;
    border:1px solid rgba(255,255,255,.14);
  }}
  .footer {{ font-size:14px; letter-spacing:.05em; text-align:right; line-height:1.7; }}

  /* ---- 安全区：标题只能落在这里 ---- */
  .safe {{
    position:absolute; left:{RAIL_W}px; top:0; width:{SAFE_W}px; height:{CANVAS_235[1]}px;
    display:flex; flex-direction:column; justify-content:center; align-items:center;
    padding:34px 24px; text-align:center;
  }}
  .rule {{ width:44px; height:3px; background:{p["rule"]}; border-radius:2px; margin-bottom:20px; flex-shrink:0; }}
  .title {{
    font-size:{fs}px; font-weight:800; color:{p["fg"]};
    line-height:1.32; letter-spacing:.005em;
    text-shadow:0 2px 18px rgba(0,0,0,.22);
    word-break:break-word; max-width:100%;
    /* 标题一旦换行，默认断点可能很难看（「答非所 / 问」这种）。
       balance 让浏览器把两行摊匀，断在更自然的位置；
       不支持的浏览器退化成普通换行，不影响可用性。 */
    text-wrap:balance;
  }}
  .subtitle {{
    margin-top:14px; font-size:16px; font-weight:500;
    color:{p["muted"]}; line-height:1.55; letter-spacing:.04em; max-width:100%;
    text-wrap:balance;
  }}

  /* ---- 安全区辅助线（导出/截图前请勿开启） ---- */
  .guide-box {{ position:absolute; top:0; border:2px dashed rgba(255,60,60,.95); pointer-events:none; }}
  .guide-label {{
    position:absolute; top:4px; font-size:11px; color:#fff; background:rgba(220,38,38,.95);
    padding:2px 7px; border-radius:3px; font-family:{FONT_STACK}; pointer-events:none;
  }}
</style>
</head>
<body>
  <div class="canvas">
    <div class="band"></div>
{_deco(CANVAS_235[0], CANVAS_235[1])}
    <div class="rail rail-left">{tag_html}</div>
    <div class="rail rail-right">{footer_html}</div>
    <div class="safe">
      <div class="rule"></div>
      <div class="title">{esc(title)}</div>
      {sub_html}
    </div>{guides_html}
  </div>
</body>
</html>
"""


def render_11(title, subtitle, tag, footer, palette):
    """次条 / 分享封面 383×383。整张画布就是安全区。"""
    p = PALETTES[palette]
    fs = title_font_size(title, narrow=True)
    sub_html = f'<div class="subtitle">{esc(subtitle)}</div>' if subtitle else ""
    tag_html = f'<div class="tag">{esc(tag)}</div>' if tag else ""
    footer_html = f'<div class="footer">{esc(footer)}</div>' if footer else ""

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>公众号次图 383x383 - {esc(title)}</title>
<style>
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  html, body {{ background:#8a8f98; }}
  body {{ display:flex; align-items:flex-start; justify-content:flex-start; }}
  .canvas {{
    position:relative; width:{CANVAS_11[0]}px; height:{CANVAS_11[1]}px;
    overflow:hidden; font-family:{FONT_STACK};
    -webkit-font-smoothing:antialiased;
  }}
  .deco {{ position:absolute; inset:0; }}
  .glow {{
    position:absolute; width:420px; height:420px; border-radius:50%;
    background:{p["glow"]}; left:50%; top:50%; transform:translate(-50%,-50%);
  }}
  .grid {{
    position:absolute; inset:0; opacity:.14;
    background-image:linear-gradient(rgba(255,255,255,.5) 1px, transparent 1px),
                     linear-gradient(90deg, rgba(255,255,255,.5) 1px, transparent 1px);
    background-size:30px 30px;
  }}
  .band {{ position:absolute; inset:0; background:{p["bg"]}; }}
  .wrap {{
    position:absolute; inset:0; display:flex; flex-direction:column;
    justify-content:center; align-items:center; text-align:center;
    padding:44px 30px; gap:0;
  }}
  .tag {{
    position:absolute; top:26px; left:50%; transform:translateX(-50%);
    background:{p["pill_bg"]}; color:{p["pill_fg"]};
    padding:6px 14px; border-radius:999px;
    font-size:12px; font-weight:600; letter-spacing:.06em; white-space:nowrap;
    border:1px solid rgba(255,255,255,.14);
  }}
  .rule {{ width:38px; height:3px; background:{p["rule"]}; border-radius:2px; margin-bottom:18px; }}
  .title {{
    font-size:{fs}px; font-weight:800; color:{p["fg"]};
    line-height:1.32; text-shadow:0 2px 16px rgba(0,0,0,.22);
    word-break:break-word; max-width:100%; text-wrap:balance;
  }}
  .subtitle {{
    margin-top:12px; font-size:14px; font-weight:500;
    color:{p["muted"]}; line-height:1.5; max-width:100%; text-wrap:balance;
  }}
  .footer {{
    position:absolute; bottom:24px; left:50%; transform:translateX(-50%);
    font-size:12px; color:{p["rail_fg"]}; letter-spacing:.05em; white-space:nowrap;
  }}
</style>
</head>
<body>
  <div class="canvas">
    <div class="band"></div>
{_deco(CANVAS_11[0], CANVAS_11[1])}
    {tag_html}
    <div class="wrap">
      <div class="rule"></div>
      <div class="title">{esc(title)}</div>
      {sub_html}
    </div>
    {footer_html}
  </div>
</body>
</html>
"""


# ---------------------------------------------------------------- PNG 导出

def find_chrome():
    candidates = [
        os.environ.get("CHROME_PATH", ""),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        "/usr/bin/google-chrome",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
    ]
    for c in candidates:
        if c and os.path.exists(c):
            return c
    for name in ("google-chrome", "chromium", "chromium-browser", "chrome"):
        found = shutil.which(name)
        if found:
            return found
    return None


def export_png(chrome, html_path, png_path, width, height, scale=1, no_sandbox=False):
    url = "file://" + os.path.abspath(html_path)
    # Chrome 无头模式需要一个可写的独立 profile 目录，否则会报
    # "Failed to create a unique user data directory for headless" 而静默失败。
    # 崩溃转储目录也要一起指过来，否则 Chrome 会去写 ~/Library 被权限挡住。
    profile = tempfile.mkdtemp(prefix="cover-chrome-")
    cmd = [
        chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
        "--no-first-run", "--no-default-browser-check", "--disable-extensions",
        "--disable-crash-reporter", f"--crash-dumps-dir={profile}/crash",
        "--default-background-color=00000000",
        f"--user-data-dir={profile}",
        f"--force-device-scale-factor={scale}",
        f"--window-size={width},{height}",
        f"--screenshot={os.path.abspath(png_path)}",
        url,
    ]
    if no_sandbox:
        # 仅在容器/受限沙箱里需要。正常环境不要开——它会关掉 Chrome 自身的
        # 进程隔离，属于安全降级，所以做成显式开关而不是默认行为。
        cmd.insert(1, "--no-sandbox")
    try:
        subprocess.run(cmd, check=True, capture_output=True, timeout=90)
        return True, ""
    except subprocess.CalledProcessError as e:
        # 保留完整 stderr 供调用方判断失败原因（沙箱失败的信息往往在靠前的位置，
        # 后面还会跟一堆 crashpad 噪声，只留尾部会漏掉根因）。
        return False, (e.stderr or b"").decode("utf-8", "ignore")
    except Exception as e:  # noqa: BLE001
        return False, str(e)
    finally:
        shutil.rmtree(profile, ignore_errors=True)


# ---------------------------------------------------------------- 主流程

def main():
    ap = argparse.ArgumentParser(
        description="生成微信公众号封面 HTML（首图 900×383 + 次图 383×383）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python3 generate-cover.py -t "AI 检索三件套" -s "相似度 · 融合 · 归一化"
  python3 generate-cover.py -t "RRF 是什么" -p ink --tag "AI 基础常识" --png

安全区说明:
  首图 900×383 在公众号历史列表和分享卡片里会被裁成居中的 383×383 方块。
  本脚本用三栏布局把标题锁在中间 383px 内，结构上保证不会被裁到。
  加 --guides 可以看到那条裁剪线（截图前务必关掉）。

署名:
  右下角默认 "@AGI舰长"。不要用日期替换它——封面会被反复转载，署名不会过期。
  换署名: --footer "@别的名字"    去掉署名: --footer ""
""")
    ap.add_argument("--title", "-t", required=True, help="主标题（必填，控制在 24 字内）")
    ap.add_argument("--subtitle", "-s", default="", help="副标题")
    ap.add_argument("--tag", default="", help="左上角标签，如「AI 基础常识」")
    ap.add_argument("--footer", default=DEFAULT_FOOTER,
                    help=f'右下角署名（默认 "{DEFAULT_FOOTER}"，传空字符串可去掉）')
    ap.add_argument("--palette", "-p", default="tech", choices=sorted(PALETTES),
                    help="配色（默认 tech）")
    ap.add_argument("--output", "-o", default="cover.html",
                    help="输出文件名，会派生出 -235.html 和 -11.html")
    ap.add_argument("--guides", action="store_true", help="在首图上显示 1:1 安全区辅助线")
    ap.add_argument("--png", action="store_true", help="尝试用无头 Chrome 直接导出 PNG")
    ap.add_argument("--no-sandbox", action="store_true",
                    help="给无头 Chrome 加 --no-sandbox（仅在容器/受限沙箱里需要，属安全降级）")
    ap.add_argument("--scale", type=int, default=1, help="PNG 缩放倍数（默认 1，可给 2 出高清图）")
    args = ap.parse_args()

    base = args.output
    if base.endswith(".html"):
        base = base[:-5]
    out_235 = f"{base}-235.html"
    out_11 = f"{base}-11.html"

    with open(out_235, "w", encoding="utf-8") as f:
        f.write(render_235(args.title, args.subtitle, args.tag, args.footer,
                           args.palette, args.guides))
    with open(out_11, "w", encoding="utf-8") as f:
        f.write(render_11(args.title, args.subtitle, args.tag, args.footer,
                          args.palette))

    p = PALETTES[args.palette]
    print(f"✅ 已生成公众号封面")
    print(f"   首图（2.35:1）: {os.path.abspath(out_235)}   {CANVAS_235[0]}×{CANVAS_235[1]}px")
    print(f"   次图（1:1）   : {os.path.abspath(out_11)}   {CANVAS_11[0]}×{CANVAS_11[1]}px")
    print(f"   配色: {p['name']}    标题字号: {title_font_size(args.title)}px"
          f"（1:1 用 {title_font_size(args.title, narrow=True)}px）")

    if args.guides:
        print("   ⚠️  当前开启了安全区辅助线，截图前请去掉 --guides 重新生成")

    if args.png:
        chrome = find_chrome()
        if not chrome:
            print("\n⚠️  未找到 Chrome/Chromium，跳过 PNG 导出。")
            print("   可手动截图，或用 CHROME_PATH 指定浏览器路径后加 --png 重试。")
        else:
            scale = max(1, args.scale)
            jobs = [
                (out_235, f"{base}-235.png", CANVAS_235[0], CANVAS_235[1]),
                (out_11, f"{base}-11.png", CANVAS_11[0], CANVAS_11[1]),
            ]
            print(f"\n📸 使用 {os.path.basename(chrome)} 导出 PNG（{scale}x）…")
            sandbox_hint = False
            for src, dst, w, h in jobs:
                ok, err = export_png(chrome, src, dst, w, h, scale, args.no_sandbox)
                if ok:
                    print(f"   ✅ {os.path.abspath(dst)}  {w * scale}×{h * scale}px")
                else:
                    # crashpad 的报错行是噪声，过滤掉只留有信息量的
                    lines = [ln for ln in err.splitlines()
                             if ln.strip() and "crashpad" not in ln]
                    brief = (lines[0] if lines else err.strip())[-200:]
                    print(f"   ❌ {dst} 导出失败：{brief}")
                    if "sandbox" in err.lower():
                        sandbox_hint = True
            if sandbox_hint and not args.no_sandbox:
                print("\n💡 检测到 Chrome 沙箱初始化失败（常见于容器或受限沙箱环境）。")
                print("   可以加 --no-sandbox 重试，但请注意它会关掉 Chrome 的进程隔离：")
                print("     python3 generate-cover.py ... --png --no-sandbox")
                print("   更稳妥的做法还是手动截图，HTML 已经生成好了。")
            elif sandbox_hint:
                print("\n   （HTML 已生成，可手动截图）")
    else:
        print("\n📋 截图方法（二选一）:")
        print("   方式 1（推荐，像素精确）：用 Chrome 打开 HTML → F12 → 元素面板")
        print("           右键 .canvas 节点 → Capture node screenshot")
        print("   方式 2：把文件拖进浏览器，窗口缩放到 100%，截取画布区域")
        print("   或者直接加 --png 参数，本脚本会调用无头 Chrome 自动导出")


if __name__ == "__main__":
    sys.exit(main())
