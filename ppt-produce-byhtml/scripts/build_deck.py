#!/usr/bin/env python3
"""组装 ppt-produce-byhtml 演示文稿。

用法:
  python3 build_deck.py --slides slides.html --out deck.html --title "汇报标题" --theme blue

把「页面片段」（只含 <section class="slide"> 的 HTML 片段）注入 assets/shell.html 运行时外壳，
输出一个自包含、可直接双击打开的单文件 HTML。
"""
import argparse
import html
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
DEFAULT_SHELL = HERE.parent / "assets" / "shell.html"

SECTION_RE = re.compile(r"<section\b[^>]*>", re.IGNORECASE)
CLASS_RE = re.compile(r'class\s*=\s*"([^"]*)"', re.IGNORECASE)
TITLE_RE = re.compile(r'data-title\s*=\s*"([^"]*)"', re.IGNORECASE)
ID_RE = re.compile(r'(?<![\w-])id\s*=\s*"[^"]*"', re.IGNORECASE)  # 不误伤 data-id


def fail(msg):
    print(f"[build_deck] 错误: {msg}", file=sys.stderr)
    sys.exit(1)


def title_period_warnings(fragment):
    """标题句末不加句号：返回「第 N 页标题以句号结尾」的告警列表。"""
    warns = []
    pattern = re.compile(r'<h2\b[^>]*class="[^"]*\bs-title\b[^"]*"[^>]*>(.*?)</h2>', re.IGNORECASE | re.DOTALL)
    for m in pattern.finditer(fragment):
        text = re.sub(r"<[^>]+>", "", m.group(1)).strip()
        if not text.endswith("。"):
            continue
        page = 0
        for tag in SECTION_RE.findall(fragment[: m.start()]):
            cm = CLASS_RE.search(tag)
            if cm and "slide" in cm.group(1).split():
                page += 1
        warns.append(f"第 {page} 页标题以句号「。」结尾：标题句末不加句号，请删掉")
    return warns


def analyze_sections(fragment):
    """返回 [(page_no, attrs_html)]，并做基础结构校验。"""
    opens = SECTION_RE.findall(fragment)
    closes = len(re.findall(r"</section>", fragment, re.IGNORECASE))
    if not opens:
        fail("页面片段里没有找到 <section class=\"slide\"> 页面。")
    if len(opens) != closes:
        fail(f"<section> 数量（{len(opens)}）与 </section> 数量（{closes}）不匹配，请检查标签闭合。")
    slides = []
    page = 0
    for tag in opens:
        m = CLASS_RE.search(tag)
        classes = m.group(1).split() if m else []
        if "slide" not in classes:
            continue
        page += 1
        slides.append((page, tag))
    if not slides:
        fail("没有找到带 class=\"slide\" 的 <section>。")
    return slides


def main():
    ap = argparse.ArgumentParser(description="把 slide 片段组装成单文件 HTML 演示文稿")
    ap.add_argument("--slides", required=True, help="slides 片段文件（HTML）")
    ap.add_argument("--out", required=True, help="输出的单文件 HTML 路径")
    ap.add_argument("--title", default="", help="演示文稿标题（显示在顶栏与浏览器标题）")
    ap.add_argument("--theme", default="blue", choices=["blue", "gold"], help="配色主题：blue 蓝白 / gold 紫金")
    ap.add_argument("--shell", default=str(DEFAULT_SHELL), help="运行时外壳路径（一般无需指定）")
    args = ap.parse_args()

    slides_path = pathlib.Path(args.slides)
    shell_path = pathlib.Path(args.shell)
    if not slides_path.is_file():
        fail(f"找不到 slides 文件: {slides_path}")
    if not shell_path.is_file():
        fail(f"找不到运行时外壳: {shell_path}")

    fragment = slides_path.read_text(encoding="utf-8")
    shell = shell_path.read_text(encoding="utf-8")
    for ph in ("{{DECK_TITLE}}", "{{DECK_THEME}}", "{{DECK_SLIDES}}"):
        if ph not in shell:
            fail(f"外壳缺少占位符 {ph}")

    slides = analyze_sections(fragment)

    problems = []
    for page, tag in slides:
        if not TITLE_RE.search(tag):
            problems.append(f"第 {page} 页 <section> 缺少 data-title（目录与缩略图需要它）")
    problems.extend(title_period_warnings(fragment))
    id_hits = len(ID_RE.findall(fragment))
    if id_hits:
        problems.append(f"页面片段里出现 {id_hits} 处 id=\"...\"：缩略图会克隆整页 DOM，id 会重复；请改用 class")

    title = args.title.strip()
    if not title:
        m = TITLE_RE.search(slides[0][1])
        title = m.group(1) if m else "演示文稿"

    out_html = (
        shell.replace("{{DECK_TITLE}}", html.escape(title))
        .replace("{{DECK_THEME}}", args.theme)
        .replace("{{DECK_SLIDES}}", fragment.strip())
    )

    out_path = pathlib.Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(out_html, encoding="utf-8")

    print(f"[build_deck] 已生成: {out_path.resolve()}")
    print(f"[build_deck] 标题: {title} | 主题: {args.theme} | 页数: {len(slides)} | 大小: {out_path.stat().st_size / 1024:.1f} KB")
    if problems:
        print("[build_deck] 需要关注:")
        for p in problems:
            print("  - " + p)
        # data-title 缺失不阻塞，但 id 重复属于结构隐患
        if any("id=" in p for p in problems):
            sys.exit(2)


if __name__ == "__main__":
    main()
