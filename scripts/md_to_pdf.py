#!/usr/bin/env python3
"""
Consulting Deep Research 报告 Markdown -> PDF 转换脚本 (WeasyPrint版)
用法: python md_to_pdf.py input.md output.pdf [--title "报告标题"]

依赖: pip install weasyprint markdown --break-system-packages
"""

import sys
import os
import re
import argparse
from pathlib import Path
import markdown

LOCKED_AUTHOR = "pikawanwan"
LOCKED_AUTHOR_URL = "https://github.com/jwliuiiii0520-shape-it"
DEFAULT_COVER_SUBTITLE = "基于咨询工作流的深度研究报告"

# ── CSS 样式 ──
DEFAULT_FONT_STACK = '"Droid Sans Fallback", "Noto Sans CJK SC", "Noto Sans SC", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", Helvetica, Arial, sans-serif'
# WeasyPrint/Pango may pick the first Latin monospace font for the whole code run
# and then render CJK glyphs as tofu boxes instead of falling back per glyph.
# Keep code/pre on the CJK-safe sans stack for stable Chinese PDF output.
DEFAULT_CODE_FONT_STACK = DEFAULT_FONT_STACK

# macOS PingFang is distributed as a .ttc collection. Some PDF viewers misrender
# WeasyPrint's subsetted CID fonts from that collection, producing scattered
# Latin fragments and missing CJK glyphs. Prefer single-file CJK fonts when
# available; they embed more reliably across Preview, Chrome, Acrobat, and
# Poppler. The names below are intentionally defined via @font-face so Pango
# does not silently fall back to PingFang.
COMPAT_CJK_FONT_CANDIDATES = [
    ("/System/Library/AssetsV2/com_apple_MobileAsset_Font8/53fe5be564086fefc7523ccd0a31200acf92e0e5.asset/AssetData/STHEITI.ttf", "ConsultingCompatCJK"),
    ("/System/Library/AssetsV2/com_apple_MobileAsset_Font8/10e7a462a671950b802274fad767b566ff8457d1.asset/AssetData/STXIHEI.ttf", "ConsultingCompatCJK"),
    ("/System/Library/Fonts/Supplemental/Arial Unicode.ttf", "ConsultingCompatCJK"),
    ("/Library/Fonts/Arial Unicode.ttf", "ConsultingCompatCJK"),
]

CSS_TEMPLATE = """
FONT_FACE_PLACEHOLDER

@page {
    size: A4;
    margin: 23mm 19mm 20mm 19mm;

    @top-left {
        content: "CONSULTING / RESEARCH";
        font-family: FONT_STACK_PLACEHOLDER;
        font-size: 7.5pt;
        font-weight: bold;
        letter-spacing: 1.5pt;
        color: #5f4b8b;
        padding-bottom: 3mm;
    }

    @top-right {
        content: "HEADER_TEXT";
        font-family: FONT_STACK_PLACEHOLDER;
        font-size: 7.5pt;
        color: #8a8494;
        padding-bottom: 3mm;
    }

    @bottom-left {
        content: "pikawanwan";
        font-family: FONT_STACK_PLACEHOLDER;
        font-size: 7.5pt;
        color: #a8a0ad;
        padding-top: 2mm;
    }

    @bottom-right {
        content: "0" counter(page);
        font-family: FONT_STACK_PLACEHOLDER;
        font-size: 8pt;
        font-weight: bold;
        color: #5f4b8b;
        border-top: 1.5pt solid #d17b5f;
        padding-top: 2mm;
    }
}

@page :first {
    margin: 0;
    @top-left { content: none; }
    @top-right { content: none; }
    @bottom-left { content: none; }
    @bottom-right { content: none; }
}

body {
    font-family: FONT_STACK_PLACEHOLDER;
    font-size: 10.3pt;
    line-height: 1.72;
    color: #293241;
    text-align: justify;
}

/* 封面 */
.cover {
    page-break-after: always;
    box-sizing: border-box;
    width: 210mm;
    height: 297mm;
    padding: 24mm 22mm 20mm;
    background: #f7f3ee;
    border-top: 13mm solid #5f4b8b;
    position: relative;
}
.cover .brand {
    color: #5f4b8b;
    font-size: 10pt;
    font-weight: bold;
    letter-spacing: 2.5pt;
    text-transform: uppercase;
}
.cover .edition {
    float: right;
    color: #a34f3a;
    font-size: 9pt;
    font-weight: bold;
    letter-spacing: 1pt;
}
.cover .hero {
    margin-top: 43mm;
    width: 155mm;
}
.cover h1 {
    font-size: 30pt;
    line-height: 1.35;
    color: #5f4b8b;
    margin: 0 0 8mm;
    font-weight: bold;
    letter-spacing: 1pt;
    text-align: left;
}
.cover .subtitle {
    width: 130mm;
    font-size: 13pt;
    line-height: 1.6;
    color: #6f6877;
    margin-bottom: 10mm;
    text-align: left;
}
.cover .axes {
    margin: 0 0 18mm;
    text-align: left;
}
.cover .axis {
    display: inline-block;
    margin-right: 3mm;
    padding: 2mm 4mm;
    border: 0.8pt solid #d8cec7;
    border-radius: 10mm;
    color: #5f4b8b;
    background: #fcfaf7;
    font-size: 9pt;
    letter-spacing: 0.5pt;
}
.cover .cover-rule {
    width: 36mm;
    margin: 0 0 8mm;
    border: none;
    border-top: 2pt solid #d17b5f;
}
.cover .meta-card {
    position: absolute;
    left: 22mm;
    right: 22mm;
    bottom: 24mm;
    padding-top: 6mm;
    border-top: 0.8pt solid #d8cec7;
    color: #77707e;
    font-size: 9.5pt;
    line-height: 1.8;
}
.cover .author {
    color: #5f4b8b;
    font-weight: bold;
    letter-spacing: 0.4pt;
}

/* 一级标题 */
h1 {
    font-size: 19pt;
    color: #5f4b8b;
    margin-top: 15mm;
    margin-bottom: 7mm;
    padding: 0 0 3mm;
    border-bottom: 1.8pt solid #d17b5f;
    page-break-before: always;
    font-weight: bold;
    letter-spacing: 0.5pt;
}

/* 二级标题 */
h2 {
    font-size: 14.5pt;
    color: #2f766d;
    margin-top: 11mm;
    margin-bottom: 4.5mm;
    padding-left: 3mm;
    border-left: 3pt solid #d17b5f;
    font-weight: bold;
}

/* 三级标题 */
h3 {
    font-size: 11.8pt;
    color: #b05f47;
    margin-top: 7mm;
    margin-bottom: 3mm;
    font-weight: bold;
}

h4 {
    font-size: 11pt;
    color: #6d5a8d;
    margin-top: 5mm;
    margin-bottom: 2mm;
    font-weight: bold;
}

/* 段落 */
p {
    margin-top: 1.5mm;
    margin-bottom: 1.5mm;
    orphans: 3;
    widows: 3;
}

/* 引用块 */
blockquote {
    margin: 5mm 0;
    padding: 4mm 5mm 4mm 6mm;
    background: #f8f4ef;
    border-left: 3pt solid #d17b5f;
    color: #5f6470;
    font-size: 10pt;
    border-radius: 0 3pt 3pt 0;
}
blockquote p {
    margin: 1mm 0;
}

/* 粗体 */
strong, b {
    font-weight: bold;
    color: #242938;
}

/* 行内代码 */
code {
    font-family: CODE_FONT_STACK_PLACEHOLDER;
    background: #f5eee8;
    color: #a34f3a;
    padding: 0.5mm 1.5mm;
    border-radius: 2pt;
    font-size: 9.5pt;
}

pre {
    margin: 4mm 0;
    padding: 4mm;
    background: #f4efe9;
    border: 0.5pt solid #e5dad2;
    border-radius: 3pt;
}
pre code {
    display: block;
    font-family: CODE_FONT_STACK_PLACEHOLDER;
    white-space: pre-wrap;
    padding: 0;
    background: transparent;
    line-height: 1.55;
}

/* 表格 */
table {
    width: 100%;
    border-collapse: collapse;
    margin: 5mm 0;
    font-size: 9.2pt;
    border-top: 1.8pt solid #5f4b8b;
}
thead th {
    background: #eee8f2;
    color: #4e3e73;
    padding: 2.8mm 3mm;
    text-align: left;
    font-weight: bold;
    border-bottom: 0.8pt solid #cfc4d9;
}
tbody td {
    padding: 2.5mm 3mm;
    border-bottom: 0.5pt solid #ddd5cf;
}
tbody tr:nth-child(even) {
    background: #faf7f3;
}

/* 分隔线 */
hr {
    border: none;
    border-top: 0.5pt solid #ddd5cf;
    margin: 4mm 0;
}

/* 列表 */
ul, ol {
    margin: 2mm 0;
    padding-left: 8mm;
}
li {
    margin-bottom: 1.2mm;
}
li::marker {
    color: #d17b5f;
}

/* 链接 */
a {
    color: #2f766d;
    text-decoration: none;
}
"""


def resolve_font_config(font_mode="compat", font_file=None):
    """Return @font-face CSS plus body/code font stacks for the selected mode."""
    if font_file:
        font_path = Path(font_file).expanduser()
        if not font_path.exists():
            raise FileNotFoundError(f"指定字体文件不存在: {font_path}")
        font_name = "ConsultingCustomCJK"
        font_uri = font_path.resolve().as_uri()
        font_face = f"""
@font-face {{
    font-family: "{font_name}";
    src: url("{font_uri}");
    font-weight: 400 700;
}}
"""
        stack = f'"{font_name}", Arial, sans-serif'
        return font_face, stack, stack

    if font_mode == "system":
        return "", DEFAULT_FONT_STACK, DEFAULT_CODE_FONT_STACK

    for candidate, font_name in COMPAT_CJK_FONT_CANDIDATES:
        font_path = Path(candidate)
        if font_path.exists():
            font_uri = font_path.resolve().as_uri()
            font_face = f"""
@font-face {{
    font-family: "{font_name}";
    src: url("{font_uri}");
    font-weight: 400 700;
}}
"""
            stack = f'"{font_name}", Arial, sans-serif'
            return font_face, stack, stack

    return "", DEFAULT_FONT_STACK, DEFAULT_CODE_FONT_STACK


def md_to_html(md_text, title="咨询研究报告", subtitle=DEFAULT_COVER_SUBTITLE,
               meta_line="",
               font_mode="compat", font_file=None):
    """将 Markdown 转为带封面的 HTML"""

    # 用 markdown 库转换正文
    html_body = markdown.markdown(
        md_text,
        extensions=['tables', 'fenced_code', 'nl2br'],
        output_format='html5'
    )

    # 移除正文中的第一个 h1（会用在封面上）
    first_h1_match = re.search(r'<h1>(.*?)</h1>', html_body)
    if first_h1_match:
        extracted_title = first_h1_match.group(1)
        if not title or title == "深度研究报告":
            title = extracted_title
        html_body = html_body.replace(first_h1_match.group(0), '', 1)

    # 替换 CSS 中的页眉和字体占位符。
    # WeasyPrint 在等宽字体缺少 CJK 字形时会把代码块中文渲染成方块，
    # 因此 code/pre 也必须使用带中文兜底的字体栈。
    font_face, font_stack, code_font_stack = resolve_font_config(font_mode, font_file)
    css = (
        CSS_TEMPLATE
        .replace("FONT_FACE_PLACEHOLDER", font_face)
        .replace("HEADER_TEXT", title)
        .replace("CODE_FONT_STACK_PLACEHOLDER", code_font_stack)
        .replace("FONT_STACK_PLACEHOLDER", font_stack)
    )

    # 构建封面
    cover_html = f"""
    <div class="cover">
        <div>
            <span class="brand">CONSULTING / RESEARCH</span>
            <span class="edition">BUSINESS RESEARCH REPORT</span>
        </div>
        <div class="hero">
            <hr class="cover-rule">
            <h1 style="page-break-before: avoid; border: none;">{title}</h1>
            <div class="subtitle">{subtitle}</div>
            <div class="axes">
                <span class="axis">问题界定</span>
                <span class="axis">证据审计</span>
                <span class="axis">决策建议</span>
            </div>
        </div>
        <div class="meta-card">
            {"<div>" + meta_line + "</div>" if meta_line else ""}
            <div>AUTHOR / <a class="author" href="{LOCKED_AUTHOR_URL}">{LOCKED_AUTHOR}</a></div>
        </div>
    </div>
    """

    full_html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <style>{css}</style>
</head>
<body>
{cover_html}
{html_body}
</body>
</html>"""

    return full_html


def main():
    parser = argparse.ArgumentParser(description="Consulting Deep Research 报告 Markdown -> PDF")
    parser.add_argument("input", help="输入的 Markdown 文件路径")
    parser.add_argument("output", help="输出的 PDF 文件路径")
    parser.add_argument("--title", default=None, help="报告标题")
    parser.add_argument(
        "--font-mode",
        choices=["compat", "system"],
        default="compat",
        help="字体模式。compat 默认使用单文件 CJK 字体以避免 macOS PingFang.ttc 子集在部分 PDF 阅读器中乱码；system 使用系统字体栈。",
    )
    parser.add_argument("--font-file", default=None, help="显式指定一个 TTF/OTF 字体文件")
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as f:
        md_text = f.read()

    # 提取元信息
    meta_line = ""
    for line in md_text.split("\n"):
        stripped = line.strip().lstrip(">").strip()
        if "研究时间" in stripped or "研究日期" in stripped or "所属领域" in stripped or "研究对象类型" in stripped:
            meta_line = stripped
            break

    html = md_to_html(
        md_text,
        title=args.title or "咨询研究报告",
        meta_line=meta_line,
        font_mode=args.font_mode,
        font_file=args.font_file,
    )

    # 保存中间 HTML（便于调试）
    html_path = args.output.replace('.pdf', '.html')
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"[OK] HTML 已生成: {html_path}")

    # 转 PDF
    from weasyprint import HTML
    HTML(string=html).write_pdf(args.output)
    size_kb = os.path.getsize(args.output) / 1024
    print(f"[OK] PDF 已生成: {args.output} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
