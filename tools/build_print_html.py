# -*- coding: utf-8 -*-
"""把 Markdown 书稿生成用于打印的 A4 HTML（PDF 的中间产物）。

用法:
    .venv/Scripts/python tools/build_print_html.py            # 生成 pdf/book-print.html
    .venv/Scripts/python tools/build_print_html.py --pagemap pagemap.json   # 二次渲染时回填目录页码
"""
import base64
import html
import json
import os
import re
import sys

import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK = os.path.join(ROOT, "book")
OUT_DIR = os.path.join(ROOT, "pdf")
OUT_HTML = os.path.join(OUT_DIR, "book-print.html")

MD_EXT = ["extra", "tables", "fenced_code", "codehilite", "toc", "attr_list",
          "sane_lists", "md_in_html", "def_list", "footnotes"]
MD_CFG = {
    "codehilite": {"guess_lang": False, "linenums": False},
    "toc": {"permalink": False, "toc_depth": "2-3"},
}

BOOK_TITLE = "二进制程序分析与 Pwn 入门"
BOOK_SUB = "从机器码到漏洞利用的中文入门教程"

CSS = """
@page { size: A4 portrait; margin: 17mm 15mm 15mm; }
* { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
html { -webkit-text-size-adjust: 100%; }
body {
  margin: 0;
  font-family: "Microsoft YaHei", "PingFang SC", "Hiragino Sans GB", "Noto Sans CJK SC", "Segoe UI", sans-serif;
  font-size: 10.5pt;
  line-height: 1.62;
  color: #16181d;
  orphans: 3;
  widows: 3;
}
h1, h2, h3, h4 { color: #0f172a; page-break-after: avoid; break-after: avoid; }
p { margin: 0 0 0.62em; }
a { color: #1d4ed8; text-decoration: none; }
strong { color: #0f172a; }
code {
  font-family: "Cascadia Mono", Consolas, "DejaVu Sans Mono", monospace;
  font-size: 9.2pt;
  background: #eef2f7;
  border: 1px solid #dde3ec;
  border-radius: 3px;
  padding: 0 2px;
  color: #b02a37;
}
pre {
  font-family: "Cascadia Mono", Consolas, "DejaVu Sans Mono", monospace;
  font-size: 8.8pt;
  line-height: 1.5;
  background: #f7f9fc;
  border: 1px solid #dbe2ec;
  border-left: 3px solid #9bb4d8;
  border-radius: 4px;
  padding: 7px 9px;
  margin: 8px 0 10px;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
  word-break: break-word;
  break-inside: avoid;
  page-break-inside: avoid;
}
pre code { background: none; border: 0; padding: 0; color: #1f2937; font-size: inherit; }
.codehilite { background: none; break-inside: avoid; page-break-inside: avoid; }
.codehilite pre { margin: 0; }
.k { color: #7c3aed; font-weight: 600; }
.kt { color: #0f766e; font-weight: 600; }
.n { color: #1f2937; }
.s, .s1, .s2, .sb, .sc, .sd, .se, .sh, .si, .sx { color: #047857; }
.c, .c1, .cm, .ch, .cp { color: #7a8595; font-style: italic; }
.m, .mi, .mf, .mh, .mo { color: #b45309; }
.nf, .nb { color: #1d4ed8; }
.nc, .nd, .ne { color: #b45309; }
.nf { color: #1d4ed8; font-weight: 600; }
.nv, .vc, .vg, .vi { color: #c2410c; }
.o, .ow { color: #b91c1c; }
.p { color: #475569; }
.err { background: none; color: inherit; }
table {
  border-collapse: collapse;
  width: 100%;
  margin: 8px 0 12px;
  font-size: 9.3pt;
  line-height: 1.45;
}
th, td { border: 1px solid #ccd4e0; padding: 4px 6px; text-align: left; vertical-align: top; }
th { background: #eef2f8; font-weight: 700; color: #0f172a; }
thead { display: table-header-group; }
tr { break-inside: avoid; page-break-inside: avoid; }
blockquote {
  margin: 9px 0 11px;
  padding: 7px 11px;
  border-left: 3px solid #c3ccd9;
  background: #f6f8fb;
  color: #3b4453;
  font-size: 10pt;
  break-inside: avoid;
  page-break-inside: avoid;
}
blockquote p { margin: 0 0 0.35em; }
blockquote p:last-child { margin-bottom: 0; }
blockquote strong { color: #0f172a; }
blockquote:first-of-type, .goal {
  border-left-color: #1d4ed8;
  background: #eef4ff;
  color: #23304a;
}
ul, ol { margin: 0 0 0.62em; padding-left: 1.5em; }
li { margin: 0.16em 0; }
img { max-width: 100%; }
figure { margin: 12px 0 14px; break-inside: avoid; page-break-inside: avoid; text-align: center; }
figcaption { margin-top: 5px; font-size: 9pt; color: #5b6472; text-align: center; }
hr { border: 0; border-top: 1px solid #dde3ec; margin: 14px 0; }
.bm { font-size: 1pt; color: #ffffff; line-height: 1pt; }

/* ---------- 封面 ---------- */
.cover {
  min-height: 244mm;
  break-after: page;
  page-break-after: always;
  display: flex;
  flex-direction: column;
  justify-content: center;
  border-top: 6mm solid #1d4ed8;
  padding-top: 6mm;
}
.cover .kicker { font-size: 10pt; letter-spacing: 2pt; color: #1d4ed8; font-weight: 700; margin-bottom: 8mm; }
.cover h1 { font-size: 34pt; line-height: 1.22; margin: 0 0 6mm; letter-spacing: -0.5pt; }
.cover .sub { font-size: 12pt; color: #4a5464; margin: 0 0 14mm; max-width: 140mm; }
.cover .meta { border-top: 1px solid #d7dee9; padding-top: 5mm; font-size: 9.6pt; color: #5b6472; }
.cover .meta b { color: #0f172a; }
.cover .parts { margin-top: 12mm; font-size: 10pt; color: #33405a; }
.cover .parts div { margin: 2.2mm 0; }
.cover .parts span { color: #8a94a6; margin-right: 4mm; }

/* ---------- 目录 ---------- */
.toc-wrap { break-after: page; page-break-after: always; }
.toc-wrap h1 { font-size: 20pt; margin: 0 0 6mm; border-bottom: 2px solid #1d4ed8; padding-bottom: 3mm; }
.toc-part { font-size: 11.5pt; font-weight: 700; color: #1d4ed8; margin: 6mm 0 1.6mm; }
.toc-row { display: flex; align-items: baseline; font-size: 10pt; color: #2b3543; padding: 0.9mm 0; }
.toc-row .num { width: 12mm; color: #8a94a6; font-family: "Cascadia Mono", Consolas, monospace; font-size: 9pt; }
.toc-row .txt { flex: 0 1 auto; }
.toc-row .dots { flex: 1 1 auto; border-bottom: 1px dotted #b9c2d0; margin: 0 3mm; position: relative; top: -1.2mm; }
.toc-row .pn { width: 10mm; text-align: right; color: #5b6472; font-family: "Cascadia Mono", Consolas, monospace; font-size: 9pt; }
.toc-row.ch { padding-left: 0; }

/* ---------- 章节 ---------- */
.chapter { break-before: page; page-break-before: always; }
.chapter-head { margin: 0 0 6mm; padding-bottom: 3mm; border-bottom: 1.5px solid #1d4ed8; }
.chapter-head .part-label { font-size: 9.5pt; color: #1d4ed8; font-weight: 700; letter-spacing: 0.6pt; margin-bottom: 2mm; }
.chapter-head h1 { font-size: 21pt; margin: 0; letter-spacing: -0.2pt; }
.chapter-head .chapter-no { float: right; font-size: 30pt; color: #e3e9f2; font-weight: 800; line-height: 1; }
.chapter h2 { font-size: 13.5pt; margin: 7mm 0 2.5mm; padding-left: 3mm; border-left: 3px solid #1d4ed8; }
.chapter h3 { font-size: 11.3pt; margin: 5mm 0 1.8mm; color: #24303f; }
@media screen {
  html { background: #d7d7d7; }
  body { padding: 16px 0; }
  body > section { width: 210mm; min-height: 297mm; margin: 0 auto 16px; background: #fff;
    box-shadow: 0 3px 18px rgba(0,0,0,.22); box-sizing: border-box; padding: 17mm 15mm; }
  .cover { border-top: 6mm solid #1d4ed8; }
  .chapter { break-before: auto; }
}
"""


def parse_summary():
    raw = open(os.path.join(BOOK, "SUMMARY.md"), encoding="utf-8").read()
    parts, cur = [], None
    for line in raw.splitlines():
        line = line.strip()
        m = re.match(r"^##\s+(.*)$", line)
        if m:
            cur = {"title": m.group(1), "chapters": []}
            parts.append(cur)
            continue
        m = re.match(r"^-\s+\[(.+?)\]\((.+?)\)\s*$", line)
        if m and cur is not None:
            cur["chapters"].append({"title": m.group(1), "src": m.group(2)})
    return parts


def data_uri(path):
    with open(path, "rb") as f:
        b = base64.b64encode(f.read()).decode("ascii")
    return "data:image/svg+xml;base64," + b


def chapter_body(md_text, img_map):
    md_text = re.sub(r"^#\s+第\s*\d+\s*章.*$", "", md_text, count=1, flags=re.M)
    body = markdown.markdown(md_text, extensions=MD_EXT, extension_configs=MD_CFG)
    for name, uri in img_map.items():
        body = body.replace("../images/" + name, uri)
    # 首个引用块 = 本章目标
    body = body.replace("<blockquote>", '<blockquote class="goal">', 1)
    return body


def main():
    pagemap = {}
    if "--pagemap" in sys.argv:
        pagemap = json.load(open(sys.argv[sys.argv.index("--pagemap") + 1], encoding="utf-8"))

    parts = parse_summary()
    os.makedirs(OUT_DIR, exist_ok=True)

    img_map = {}
    for f in sorted(os.listdir(os.path.join(BOOK, "images"))):
        if f.endswith(".svg"):
            img_map[f] = data_uri(os.path.join(BOOK, "images", f))

    toc_rows = []
    chapters_html = []
    idx = 0
    for part in parts:
        toc_rows.append('<div class="toc-part">%s</div>' % html.escape(part["title"]))
        for ch in part["chapters"]:
            idx += 1
            cid = "ch%02d" % idx
            src = os.path.join(BOOK, ch["src"].replace("/", os.sep))
            raw = open(src, encoding="utf-8").read()
            m = re.search(r"^#\s+第\s*(\d+)\s*章\s*(.+)$", raw, re.M)
            no, title = (m.group(1), m.group(2)) if m else ("", ch["title"])
            body = chapter_body(raw, img_map)
            pn = pagemap.get(cid, "")
            toc_rows.append(
                '<a class="toc-row ch" href="#%s"><span class="num">%s</span>'
                '<span class="txt">第 %s 章 %s</span><span class="dots"></span>'
                '<span class="pn">%s</span></a>' % (cid, no.zfill(2), no, html.escape(title), pn)
            )
            chapters_html.append(
                '<section class="chapter" id="%s"><header class="chapter-head">'
                '<span class="bm">%s</span><span class="chapter-no">%s</span>'
                '<div class="part-label">%s</div><h1>第 %s 章 %s</h1></header>%s</section>'
                % (cid, cid, no.zfill(2), html.escape(part["title"]), no, html.escape(title), body)
            )

    cover = (
        '<section class="cover">'
        '<div class="kicker">BINARY ANALYSIS &amp; PWN</div>'
        '<h1>%s</h1>'
        '<p class="sub">%s</p>'
        '<div class="meta">全书 5 大部分 · 36 章正文 · 31 张自绘技术图<br>'
        '每章包含：<b>本章目标</b>、正文、<b>本章小结</b>、<b>动手实践</b></div>'
        '<div class="parts">'
        '<div><span>第一部分</span>二进制分析基础：编译流程 · ELF · 加载 · 汇编 · 栈帧 · 安全编译选项</div>'
        '<div><span>第二部分</span>二进制漏洞介绍：栈 · 堆 · 整数 · 指针 · 越界 · 格式化串 · 信息泄露</div>'
        '<div><span>第三部分</span>漏洞利用：控制流劫持 · ROP · ret2libc · GOT/PLT · 堆利用 · 绕过保护</div>'
        '<div><span>第四部分</span>pwn 工具：静态分析 · 动态分析 · Sanitizer · 模糊测试 · pwntools</div>'
        '<div><span>第五部分</span>从入门到进阶：学习路线 · 解题工作流 · 速查表 · 进阶方向</div>'
        '</div></section>'
        % (html.escape(BOOK_TITLE), html.escape(BOOK_SUB))
    )

    doc = (
        '<!DOCTYPE html>\n<html lang="zh-CN">\n<head>\n<meta charset="utf-8">\n'
        '<title>%s</title>\n<style>%s</style>\n</head>\n<body>\n'
        '%s\n<section class="toc-wrap"><h1>目录</h1><nav>%s</nav></section>\n%s\n</body>\n</html>\n'
        % (html.escape(BOOK_TITLE), CSS, cover, "\n".join(toc_rows), "\n".join(chapters_html))
    )
    with open(OUT_HTML, "w", encoding="utf-8", newline="\n") as f:
        f.write(doc)
    print("written:", OUT_HTML)
    print("size   : %.2f MB" % (os.path.getsize(OUT_HTML) / 1024 / 1024))
    print("chapters:", len(chapters_html))


if __name__ == "__main__":
    main()
