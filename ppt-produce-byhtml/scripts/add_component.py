#!/usr/bin/env python3
"""把一个页面沉淀为历史组件模板，并自动更新 SKILL.md 组件索引。

用法:
  python3 add_component.py --slug arch-layered --name "分层架构图" \
      --when "技术/业务总体架构、平台分层" --keywords "架构图,总体架构,分层" \
      --slide-file component-slide.html --note "复用要点"

  python3 add_component.py ... --slides slides.html --page 6     # 直接从本次 slides 取第 N 页
  python3 add_component.py ... --update                          # 更新已有组件

产物:
  components/<slug>/slide.html    单页片段（含头部复用说明）
  components/<slug>/preview.html  由该片段构建出的可预览成品
  components/<slug>/meta.json     名称 / 适用场景 / 关键词 / 备注
  SKILL.md                        重写 <!-- components:start --> 与 <!-- components:end --> 之间的索引表
"""
import argparse
import datetime
import json
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
SKILL_DIR = HERE.parent
COMP_DIR = SKILL_DIR / "components"
SKILL_MD = SKILL_DIR / "SKILL.md"
START = "<!-- components:start -->"
END = "<!-- components:end -->"

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
TOKEN_RE = re.compile(r"<section\b[^>]*>|</section>", re.IGNORECASE)
CLASS_RE = re.compile(r'class\s*=\s*"([^"]*)"', re.IGNORECASE)


def fail(msg):
    print(f"[add_component] 错误: {msg}", file=sys.stderr)
    sys.exit(1)


def split_sections(text):
    """按顶层 <section> 切分，返回 [(start, end, open_tag)]。"""
    spans, depth, start, tag = [], 0, None, ""
    for m in TOKEN_RE.finditer(text):
        token = m.group(0)
        if token.lower().startswith("</"):
            if depth > 0:
                depth -= 1
                if depth == 0 and start is not None:
                    spans.append((start, m.end(), tag))
                    start, tag = None, ""
        else:
            if depth == 0:
                start, tag = m.start(), token
            depth += 1
    return spans


def is_slide(open_tag):
    m = CLASS_RE.search(open_tag)
    return bool(m and "slide" in m.group(1).split())


def extract_slide(args):
    if args.slide_file:
        path = pathlib.Path(args.slide_file)
        if not path.is_file():
            fail(f"找不到组件片段文件: {path}")
        text = path.read_text(encoding="utf-8")
        spans = split_sections(text)
        if len(spans) != 1:
            fail(f"--slide-file 应只包含 1 个 <section class=\"slide\">，实际找到 {len(spans)} 个 <section>。")
        if not is_slide(spans[0][2]):
            fail("该 <section> 缺少 class=\"slide\"。")
        return text[spans[0][0]:spans[0][1]].strip()
    if not args.slides:
        fail("必须提供 --slide-file，或 --slides 加 --page。")
    path = pathlib.Path(args.slides)
    if not path.is_file():
        fail(f"找不到 slides 文件: {path}")
    text = path.read_text(encoding="utf-8")
    slides = [s for s in split_sections(text) if is_slide(s[2])]
    if not slides:
        fail("slides 文件里没有 <section class=\"slide\"> 页面。")
    if not args.page or args.page < 1 or args.page > len(slides):
        fail(f"--page 超出范围：共 {len(slides)} 页。")
    s = slides[args.page - 1]
    return text[s[0]:s[1]].strip()


def update_registry():
    metas = []
    for p in sorted(COMP_DIR.glob("*/meta.json")):
        try:
            metas.append(json.loads(p.read_text(encoding="utf-8")))
        except (OSError, ValueError) as e:
            print(f"[add_component] 警告: 跳过无法解析的 {p}: {e}", file=sys.stderr)
    rows = [
        "| 组件 | 适用场景 | 触发关键词 | 模板 |",
        "|---|---|---|---|",
    ]
    for m in metas:
        slug = m.get("slug", "")
        name = str(m.get("name", "")).replace("|", "\\|")
        when = str(m.get("when", "")).replace("|", "\\|")
        kws = "、".join(m.get("keywords", [])).replace("|", "\\|")
        rows.append(
            f"| {name} `{slug}` | {when} | {kws} | "
            f"[slide.html](components/{slug}/slide.html) · [预览](components/{slug}/preview.html) |"
        )
    block = "\n".join([
        START,
        f"当前共 {len(metas)} 个历史组件。",
        "",
        *rows,
        END,
    ])
    text = SKILL_MD.read_text(encoding="utf-8")
    if START not in text or END not in text:
        fail(f"SKILL.md 缺少组件索引标记 {START} / {END}，请先补上标记。")
    text = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _: block, text, flags=re.S)
    SKILL_MD.write_text(text, encoding="utf-8")
    return len(metas)


def main():
    ap = argparse.ArgumentParser(description="沉淀幻灯片组件模板并更新 SKILL.md 索引")
    ap.add_argument("--slug", required=True, help="组件标识，小写字母/数字/连字符，例如 arch-layered-flow")
    ap.add_argument("--name", required=True, help="组件中文名，例如 分层架构图")
    ap.add_argument("--when", required=True, help="适用场景（用户什么诉求时该用）")
    ap.add_argument("--keywords", required=True, help="触发关键词，用逗号或顿号分隔")
    ap.add_argument("--slide-file", default="", help="只含一个 slide 的片段文件")
    ap.add_argument("--slides", default="", help="本次 slides 片段文件（配合 --page）")
    ap.add_argument("--page", type=int, default=0, help="从 --slides 中取第几页（从 1 开始）")
    ap.add_argument("--theme", default="blue", choices=["blue", "gold"], help="预览主题")
    ap.add_argument("--note", default="", help="复用要点 / 结构说明")
    ap.add_argument("--source", default="", help="来源说明，例如某次汇报")
    ap.add_argument("--update", action="store_true", help="覆盖已有组件")
    args = ap.parse_args()

    if not SLUG_RE.match(args.slug):
        fail("slug 只能由小写字母、数字和连字符组成，例如 arch-layered-flow。")
    keywords = [k.strip() for k in re.split(r"[,，、]", args.keywords) if k.strip()]
    if not keywords:
        fail("--keywords 不能为空。")

    cdir = COMP_DIR / args.slug
    if cdir.exists() and not args.update:
        fail(f"组件已存在: {cdir}（需要更新请加 --update）")

    slide_html = extract_slide(args)
    # 重复登记（--update）时片段里可能已带上次写入的头注释，先去掉再重新生成
    slide_html = re.sub(r"^\s*<!--\s*组件：.*?-->\s*", "", slide_html, count=1, flags=re.S)
    if re.search(r'(?<![\w-])id\s*=\s*"[^"]*"', slide_html, re.IGNORECASE):
        fail("组件页面里出现 id=\"...\"：缩略图克隆会重复 id，请先改为 class。")

    cdir.mkdir(parents=True, exist_ok=True)
    header = (
        "<!-- 组件：" + args.name + "（" + args.slug + "）\n"
        "     适用：" + args.when + "\n"
        "     关键词：" + "、".join(keywords) + "\n"
        + ("     要点：" + args.note + "\n" if args.note else "")
        + "     用法：整段复制到 slides 片段，只替换文案与数据；结构、坐标、类名保持不变。 -->\n"
    )
    slide_path = cdir / "slide.html"
    slide_path.write_text(header + slide_html + "\n", encoding="utf-8")

    preview_path = cdir / "preview.html"
    proc = subprocess.run(
        [sys.executable, str(HERE / "build_deck.py"), "--slides", str(slide_path), "--out",
         str(preview_path), "--title", f"组件预览 · {args.name}", "--theme", args.theme],
        capture_output=True, text=True,
    )
    if proc.returncode != 0:
        print(proc.stdout, end="")
        print(proc.stderr, end="", file=sys.stderr)
        fail("预览构建失败，请先修正页面片段。")

    meta_path = cdir / "meta.json"
    created = datetime.date.today().isoformat()
    if args.update and meta_path.is_file():
        try:
            created = json.loads(meta_path.read_text(encoding="utf-8")).get("created", created)
        except ValueError:
            pass
    meta = {
        "slug": args.slug,
        "name": args.name,
        "when": args.when,
        "keywords": keywords,
        "note": args.note,
        "theme": args.theme,
        "source": args.source,
        "created": created,
        "files": {
            "slide": f"components/{args.slug}/slide.html",
            "preview": f"components/{args.slug}/preview.html",
        },
    }
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    total = update_registry()
    print(f"[add_component] 已登记组件: {args.name} ({args.slug})")
    print(f"[add_component] 模板: {slide_path}")
    print(f"[add_component] 预览: {preview_path}")
    print(f"[add_component] 索引: SKILL.md（当前共 {total} 个组件）")


if __name__ == "__main__":
    main()
