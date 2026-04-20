#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
微信公众号专用格式（富文本）生成脚本。

用法:
    python3 md2wechat.py <输入文件.md> [输出文件.html]
示例:
    python3 md2wechat.py article.md output.html
"""

from __future__ import annotations

import argparse
import html as html_lib
import os
import re
import sys
from pathlib import Path
from typing import Optional, Tuple

import markdown

CODE_BLOCK_TOKEN = "__WECHAT_CODE_BLOCK_{index}__"
INLINE_CODE_TOKEN = "__WECHAT_INLINE_CODE_{index}__"
READ_ENCODINGS = ("utf-8", "utf-8-sig", "gb18030", "gbk")
FIRST_LINE_INDENT = os.getenv("MD2WECHAT_FIRST_LINE_INDENT", "0").lower() in {"1", "true", "yes", "on"}
BODY_FONT_SIZE = os.getenv("MD2WECHAT_BODY_FONT_SIZE", "15px")
BODY_LINE_HEIGHT = os.getenv("MD2WECHAT_LINE_HEIGHT", "1.9")


WRAPPER_STYLE = (
    "text-align: justify;"
    f" line-height: {BODY_LINE_HEIGHT};"
    " letter-spacing: 0.04em;"
    f" font-size: {BODY_FONT_SIZE};"
    " color: #2f3437;"
    " font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', 'Helvetica Neue', Arial, sans-serif;"
    " padding: 6px 0 28px;"
)

PARAGRAPH_STYLE = (
    "margin: 0 0 18px;"
    " padding: 0;"
    f" line-height: {BODY_LINE_HEIGHT};"
    f" font-size: {BODY_FONT_SIZE};"
    " color: #2f3437;"
    " text-align: justify;"
    " word-break: break-word;"
    " letter-spacing: 0.04em;"
)


def read_text_with_fallback(file_path: Path) -> str:
    """按常见中文编码顺序读取文本。"""
    last_error: Optional[Exception] = None
    for encoding in READ_ENCODINGS:
        try:
            return file_path.read_text(encoding=encoding)
        except UnicodeDecodeError as exc:
            last_error = exc
            continue
    raise RuntimeError(f"无法使用支持的编码读取文件: {file_path}") from last_error


def extract_title_and_body(content: str) -> Tuple[Optional[str], str]:
    """提取首个一级标题作为 title，并从正文中移除该标题行。"""
    lines = content.splitlines()
    title: Optional[str] = None
    body_lines = []
    title_removed = False

    for raw_line in lines:
        stripped_line = raw_line.strip()
        if not title_removed and stripped_line.startswith("# "):
            title = stripped_line[2:].strip()
            title_removed = True
            continue
        body_lines.append(raw_line)

    return title, "\n".join(body_lines)


def process_markdown_to_wechat(md_content: str) -> str:
    """将 Markdown 内容转换为微信公众号专用富文本格式。"""
    md = markdown.Markdown(extensions=["tables", "fenced_code", "nl2br"])
    html_body = md.convert(md_content)
    return process_elements(html_body)


def make_heading_anchor(level: str, title: str, index: int) -> str:
    cleaned = re.sub(r"<[^>]+>", "", html_lib.unescape(title)).strip().lower()
    slug = re.sub(r"[^\w\u4e00-\u9fff-]+", "-", cleaned).strip("-") or f"section-{level}-{index}"
    return f"wx-{level}-{index}-{slug}"


def apply_first_line_indent(paragraph_html: str) -> str:
    if not FIRST_LINE_INDENT:
        return paragraph_html
    plain_text = re.sub(r"<[^>]+>", "", paragraph_html)
    if re.search(r"[\u4e00-\u9fff]", plain_text):
        return paragraph_html.replace(PARAGRAPH_STYLE, PARAGRAPH_STYLE + " text-indent: 2em;", 1)
    return paragraph_html


def render_code_block(code: str, language_class: str = "") -> str:
    language = "text"
    language_match = re.search(r"language-([a-zA-Z0-9_+\-]+)", language_class)
    if language_match:
        language = language_match.group(1)

    code = html_lib.unescape(code).replace("\r\n", "\n").replace("\r", "\n")
    escaped_lines = [
        html_lib.escape(line if line else " ")
        for line in code.split("\n")
    ]
    if escaped_lines and escaped_lines[-1] == " ":
        escaped_lines = escaped_lines[:-1]

    line_items = []
    for line_no, line in enumerate(escaped_lines, start=1):
        line_items.append(
            "<tr>"
            f"<td style='width: 42px; min-width: 42px; padding: 0 12px 0 0; color: #697386; text-align: right; vertical-align: top; user-select: none; border: none; font-size: 12px;'>{line_no}</td>"
            f"<td style='padding: 0; color: #e6edf3; vertical-align: top; border: none; white-space: pre;'>{line}</td>"
            "</tr>"
        )

    line_table = (
        "<table style='border-collapse: collapse; width: max-content; min-width: 100%; border: none;'>"
        f"{''.join(line_items)}"
        "</table>"
    )

    return (
        "<section style='margin: 22px 0; border-radius: 12px; overflow: hidden; box-shadow: 0 10px 28px rgba(15, 23, 42, 0.12); border: 1px solid #202632;'>"
        "<section style='display: flex; align-items: center; justify-content: space-between; padding: 10px 14px; background: linear-gradient(135deg, #1f2937, #111827); color: #cbd5e1;'>"
        "<section style='display: flex; align-items: center;'>"
        "<span style='display: inline-block; width: 9px; height: 9px; border-radius: 50%; background: #ff5f56; margin-right: 6px;'></span>"
        "<span style='display: inline-block; width: 9px; height: 9px; border-radius: 50%; background: #ffbd2e; margin-right: 6px;'></span>"
        "<span style='display: inline-block; width: 9px; height: 9px; border-radius: 50%; background: #27c93f; margin-right: 10px;'></span>"
        f"<span style='font-size: 12px; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase;'>{html_lib.escape(language)}</span>"
        "</section>"
        "<span style='font-size: 12px; color: #94a3b8; padding: 4px 10px; border: 1px solid #334155; border-radius: 999px; background: rgba(148, 163, 184, 0.08);'>复制代码</span>"
        "</section>"
        "<section style='background: #0f172a; padding: 16px 14px; overflow-x: auto;'>"
        f"<code style=\"display: block; font-family: 'Fira Code', Consolas, Monaco, 'Courier New', monospace; font-size: 13px; line-height: 1.75; color: #e6edf3;\">{line_table}</code>"
        "</section>"
        "</section>"
    )


def process_elements(html: str) -> str:
    """处理 HTML 元素，添加微信兼容的内联样式。"""
    code_blocks = []
    inline_codes = []
    heading_counters = {"h2": 0, "h3": 0}

    def stash_code_block(code: str, language_class: str = "") -> str:
        rendered = render_code_block(code, language_class)
        code_blocks.append(rendered)
        return CODE_BLOCK_TOKEN.format(index=len(code_blocks) - 1)

    def replace_code_block(match: re.Match[str]) -> str:
        language_class = match.group(1) or ""
        code = match.group(2)
        return stash_code_block(code, language_class)

    def stash_inline_code(match: re.Match[str]) -> str:
        inline_code = html_lib.escape(html_lib.unescape(match.group(1)))
        inline_codes.append(
            "<code style='display: inline-block; background: linear-gradient(180deg, #fff5f5, #ffe9e9); padding: 2px 7px; margin: 0 2px; border-radius: 6px; border: 1px solid #ffd6d6; font-family: Consolas, monospace; font-size: 0.92em; color: #c2410c;'>"
            f"{inline_code}</code>"
        )
        return INLINE_CODE_TOKEN.format(index=len(inline_codes) - 1)

    def replace_heading(match: re.Match[str], level: str) -> str:
        heading_counters[level] += 1
        text = match.group(1).strip()
        anchor = make_heading_anchor(level, text, heading_counters[level])
        if level == "h2":
            return (
                f"<a id='{anchor}'></a>"
                "<section style='margin: 34px 0 18px; text-align: center;'>"
                "<section style='display: inline-block; padding: 0 14px 10px; border-bottom: 3px solid #2c5f9e;'>"
                f"<span style='font-size: 22px; font-weight: 700; color: #1f4e8c; letter-spacing: 0.03em;'>{text}</span>"
                "</section>"
                "</section>"
            )
        return (
            f"<a id='{anchor}'></a>"
            "<section style='margin: 28px 0 14px; padding: 12px 16px; background: linear-gradient(135deg, #f6fbff, #eef5ff); border: 1px solid #d9e8ff; border-left: 5px solid #4f86c6; border-radius: 10px;'>"
            f"<span style='font-size: 18px; font-weight: 700; color: #245c97; letter-spacing: 0.02em;'>{text}</span>"
            "</section>"
        )

    html = re.sub(
        r"<pre><code(?: class=\"([^\"]*)\")?>(.*?)</code></pre>",
        replace_code_block,
        html,
        flags=re.DOTALL,
    )
    html = re.sub(r"<code>(.*?)</code>", stash_inline_code, html, flags=re.DOTALL)

    html = re.sub(
        r"<p>(.*?)</p>",
        lambda m: apply_first_line_indent(f"<p style=\"{PARAGRAPH_STYLE}\">{m.group(1)}</p>"),
        html,
        flags=re.DOTALL,
    )
    html = re.sub(
        r"<h1>(.*?)</h1>",
        lambda m: (
            "<section style='text-align: center; margin: 18px 0 34px;'>"
            "<section style='display: inline-block; max-width: 90%; padding: 0 10px 12px; border-bottom: 4px solid #2c5f9e;'>"
            f"<span style='font-size: 28px; line-height: 1.45; font-weight: 700; color: #163b66; letter-spacing: 0.03em;'>{m.group(1).strip()}</span>"
            "</section>"
            "</section>"
        ),
        html,
        flags=re.DOTALL,
    )
    html = re.sub(r"<h2>(.*?)</h2>", lambda m: replace_heading(m, "h2"), html, flags=re.DOTALL)
    html = re.sub(r"<h3>(.*?)</h3>", lambda m: replace_heading(m, "h3"), html, flags=re.DOTALL)
    html = re.sub(
        r"<strong>(.*?)</strong>",
        r"<strong style='color: #b42318; background: linear-gradient(180deg, rgba(255, 244, 205, 0.95), rgba(255, 233, 158, 0.75)); padding: 1px 6px; border-radius: 6px; font-weight: 700; border: 1px solid #ffe3a3;'>\1</strong>",
        html,
        flags=re.DOTALL,
    )
    html = re.sub(
        r"<blockquote>(.*?)</blockquote>",
        r"<section style='margin: 20px 0; padding: 14px 16px 14px 18px; border-left: 5px solid #4f86c6; background: linear-gradient(135deg, #f6fbff, #eef6ff); border-radius: 0 12px 12px 0; box-shadow: inset 0 0 0 1px #d9e8ff;'><section style='color: #4b5563; font-size: 14px; line-height: 1.9;'>\1</section></section>",
        html,
        flags=re.DOTALL,
    )
    html = re.sub(
        r"<img([^>]*?)src=\"([^\"]+)\"([^>]*?)>",
        r'<img\1src="\2"\3 style="display: block; max-width: 100%; width: auto; height: auto; margin: 22px auto; border-radius: 10px; box-shadow: 0 6px 18px rgba(15, 23, 42, 0.10);" />',
        html,
        flags=re.DOTALL,
    )
    html = process_lists(html)
    html = re.sub(
        r"<hr\s*/?>",
        "<section style='text-align: center; margin: 30px 0 32px;'><section style='display: inline-flex; align-items: center; width: 100%; max-width: 240px; color: #94a3b8;'><span style='flex: 1; height: 1px; background: linear-gradient(90deg, rgba(148,163,184,0), rgba(148,163,184,0.9));'></span><span style='padding: 0 12px; font-size: 12px; letter-spacing: 0.18em;'>◆</span><span style='flex: 1; height: 1px; background: linear-gradient(90deg, rgba(148,163,184,0.9), rgba(148,163,184,0));'></span></section></section>",
        html,
    )
    html = process_tables(html)

    html = re.sub(r"<section>(.*?)</section>", r"<section style='margin: 0; padding: 0;'>\1</section>", html, flags=re.DOTALL)
    html = re.sub(r"<div>(.*?)</div>", r"<div style='margin: 0; padding: 0;'>\1</div>", html, flags=re.DOTALL)

    for index, rendered in enumerate(inline_codes):
        html = html.replace(INLINE_CODE_TOKEN.format(index=index), rendered)
    for index, rendered in enumerate(code_blocks):
        html = html.replace(CODE_BLOCK_TOKEN.format(index=index), rendered)

    return html


def process_lists(html: str) -> str:
    """处理无序列表和有序列表。"""

    def replace_list(match: re.Match[str], ordered: bool = False) -> str:
        items = re.findall(r"<li>(.*?)</li>", match.group(1), re.DOTALL)
        result = ["<section style='margin: 16px 0 22px; padding: 0 0 0 6px;'>"]
        for index, item in enumerate(items, start=1):
            item = item.strip()
            item = re.sub(r"</?p[^>]*>", "", item, flags=re.DOTALL).strip()
            marker = f"{index}." if ordered else "●"
            result.append(
                "<section style='display: flex; align-items: flex-start; margin-bottom: 12px;'>"
                f"<span style='display: inline-block; min-width: 26px; margin-right: 8px; color: #2c5f9e; font-weight: 700; line-height: 1.9;'>{marker}</span>"
                f"<section style='flex: 1; margin: 0; padding: 0;'><p style='{PARAGRAPH_STYLE} margin: 0;'>{item}</p></section>"
                "</section>"
            )
        result.append("</section>")
        return "".join(result)

    html = re.sub(r"<ol>(.*?)</ol>", lambda match: replace_list(match, ordered=True), html, flags=re.DOTALL)
    html = re.sub(r"<ul>(.*?)</ul>", replace_list, html, flags=re.DOTALL)
    return html


def process_tables(html: str) -> str:
    """处理表格样式。"""

    def replace_table(match: re.Match[str]) -> str:
        content = match.group(1)
        content = re.sub(
            r"<th>(.*?)</th>",
            r"<th style='background: linear-gradient(180deg, #f4f9ff, #e9f2ff); padding: 11px 10px; border: 1px solid #d6e4f5; font-weight: 700; color: #1f4e8c; text-align: center; font-size: 14px;'>\1</th>",
            content,
        )
        content = re.sub(
            r"<td>(.*?)</td>",
            r"<td style='padding: 10px; border: 1px solid #d6e4f5; font-size: 14px; line-height: 1.8; color: #334155; background: #fff;'>\1</td>",
            content,
        )
        return (
            "<section style='margin: 22px 0; overflow-x: auto; border-radius: 10px; border: 1px solid #dbe7f5;'>"
            "<table style='border-collapse: collapse; width: 100%; min-width: 420px; margin: 0; font-size: 14px; background: #fff;'>"
            f"{content}"
            "</table>"
            "</section>"
        )

    return re.sub(r"<table>(.*?)</table>", replace_table, html, flags=re.DOTALL)


def wrap_content(content: str, title: Optional[str] = None) -> str:
    """包装为完整 HTML 文档。"""
    content = re.sub(r"<body.*?>", "", content)
    content = re.sub(r"</body>", "", content)
    content = re.sub(r"<html.*?>", "", content)
    content = re.sub(r"</html>", "", content)
    content = re.sub(r"<head>.*?</head>", "", content, flags=re.DOTALL)
    safe_title = html_lib.escape(title) if title else ""
    title_tag = f"<title>{safe_title}</title>" if safe_title else ""

    return f'''<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    {title_tag}
</head>
<body>
<section style="{WRAPPER_STYLE}">
{content}
</section>
</body>
</html>'''


def convert_file(input_file: Path, output_file: Path) -> Tuple[Optional[str], Path]:
    """执行文件转换并写入目标 HTML。"""
    if not input_file.exists():
        raise FileNotFoundError(f"输入文件不存在: {input_file}")

    content = read_text_with_fallback(input_file)
    title, body = extract_title_and_body(content)
    html_content = process_markdown_to_wechat(body)
    final_content = wrap_content(html_content, title=title)

    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(final_content, encoding="utf-8")
    return title, output_file


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Markdown 转微信公众号 HTML 排版")
    parser.add_argument("input_file", help="输入 Markdown 文件")
    parser.add_argument("output_file", nargs="?", default="wechat_output.html", help="输出 HTML 文件")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    input_file = Path(args.input_file).expanduser().resolve()
    output_file = Path(args.output_file).expanduser().resolve()

    try:
        title, rendered_path = convert_file(input_file, output_file)
        print("✅ 转换成功！")
        if title:
            print(f"📝 标题：{title}")
        print(f"📄 输出文件：{rendered_path}")
        print("\n--- 操作指南 ---")
        print("1. 用浏览器打开生成的 HTML 文件")
        print("2. 全选 (Ctrl+A) 并复制 (Ctrl+C) 渲染后的内容")
        print("3. 打开微信公众号后台编辑器，直接粘贴 (Ctrl+V)")
        if FIRST_LINE_INDENT:
            print("4. 当前已启用中文段落首行缩进（MD2WECHAT_FIRST_LINE_INDENT=1）")
        print("----------------")
        return 0
    except Exception as exc:
        print(f"❌ 处理失败：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
