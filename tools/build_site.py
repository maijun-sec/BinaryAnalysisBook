# -*- coding: utf-8 -*-
"""把 book/ 下的 Markdown 源稿构建成 GitBook 风格的静态站点。

用法:
    .venv/Scripts/python tools/build_site.py
"""
import os
import re
import shutil
import html
import json

import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK = os.path.join(ROOT, "book")
SITE = os.path.join(ROOT, "site")
ASSETS = os.path.join(ROOT, "tools", "assets")

BOOK_TITLE = "二进制程序分析与 Pwn 入门"
BOOK_SUB = "从机器码到漏洞利用的中文入门教程"

# 页脚：许可信息。站点部署在仓库子路径下，页脚内链接一律使用绝对地址。
FOOTER_BODY = (
    '<p class="foot-main">本作品采用 '
    '<a href="https://creativecommons.org/licenses/by-nc/4.0/" target="_blank" rel="noopener noreferrer">'
    '知识共享 署名-非商业性使用 4.0 国际（CC BY-NC 4.0）</a> 协议发布'
    '（SPDX 标识：<code>CC-BY-NC-4.0</code>）。</p>'
    '<p class="foot-sub">转载、改编或再分发本作品（含书稿、站点与 PDF）时，请注明作者与出处并链接到 '
    '<a href="https://github.com/maijun-sec/BinaryAnalysisBook" target="_blank" rel="noopener noreferrer">源码仓库</a>；'
    '不得用于商业目的。协议全文见 '
    '<a href="https://github.com/maijun-sec/BinaryAnalysisBook/blob/main/LICENSE" target="_blank" rel="noopener noreferrer">LICENSE</a>。</p>'
    '<p class="foot-meta">《二进制程序分析与 Pwn 入门》· '
    '<a href="https://github.com/maijun-sec/BinaryAnalysisBook" target="_blank" rel="noopener noreferrer">GitHub 仓库</a> · '
    '<a href="https://raw.githubusercontent.com/maijun-sec/BinaryAnalysisBook/main/pdf/'
    '%E4%BA%8C%E8%BF%9B%E5%88%B6%E7%A8%8B%E5%BA%8F%E5%88%86%E6%9E%90%E4%B8%8EPwn%E5%85%A5%E9%97%A8.pdf" '
    'target="_blank" rel="noopener noreferrer">下载 PDF</a> · '
    '本教程仅用于安全教学与漏洞研究，请勿用于未授权的测试。</p>'
)


def footer_html(variant=""):
    """生成页脚。variant: "" 章节页（右侧留出目录列空位）、"wide" 首页、"grid" 图示页。"""
    spacer = '<div class="foot-spacer"></div>' if variant == "" else ""
    cls = "site-footer" + ((" " + variant) if variant else "")
    return ('<footer class="%s"><div class="foot-row"><div class="foot-inner">%s</div>%s</div></footer>'
            % (cls, FOOTER_BODY, spacer))

MD_EXT = [
    "extra", "tables", "fenced_code", "codehilite", "toc", "attr_list",
    "sane_lists", "md_in_html", "def_list", "footnotes",
]
MD_CFG = {
    "codehilite": {"guess_lang": False, "linenums": False, "noclasses": False},
    "toc": {"permalink": False, "toc_depth": "2-3"},
}


# ----------------------------------------------------------------- 目录解析
def parse_summary():
    path = os.path.join(BOOK, "SUMMARY.md")
    with open(path, encoding="utf-8") as f:
        raw = f.read()
    parts = []
    cur = None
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


def page_rel(from_dir, to_path):
    """返回从 from_dir 指向 to_path 的相对路径（统一用 /）。

    to_path 可以是站点内的相对路径（相对 site/ 根），先由 SITE 解析为绝对路径，
    避免 os.path.relpath 把它当成相对当前工作目录的路径。
    """
    if not os.path.isabs(to_path):
        to_path = os.path.join(SITE, to_path.replace("/", os.sep))
    rel = os.path.relpath(to_path, from_dir).replace("\\", "/")
    return rel


# ----------------------------------------------------------------- HTML 后处理
def decorate(html_text):
    # 提示框：把 > **要点** 之类的引用块加上语义类名
    mapping = [
        ("要点", "callout-tip"), ("注意", "callout-note"),
        ("警告", "callout-warn"), ("延伸", "callout-danger"),
    ]
    for word, cls in mapping:
        html_text = html_text.replace(
            "<blockquote>\n<p><strong>%s</strong>" % word,
            '<blockquote class="%s">\n<p><strong>%s</strong>' % (cls, word),
        )
    # 章首目标块
    html_text = html_text.replace("<h1>", '<h1 id="top">', 1)
    return html_text


def md_links_to_html(text):
    return re.sub(r'\]\(([^)#"]+?)\.md(#[^)]*)?\)', r'](\1.html\2)', text)


def extract_toc(body):
    items = []
    for m in re.finditer(r'<h([23])\s+id="([^"]+)">(.*?)</h[23]>', body, re.S):
        level, hid, txt = m.group(1), m.group(2), m.group(3)
        clean = re.sub(r"<[^>]+>", "", txt).strip()
        items.append((level, hid, clean))
    return items


def plain_text(body):
    body = re.sub(r"<pre.*?</pre>", " ", body, flags=re.S)
    body = re.sub(r"<[^>]+>", " ", body)
    body = html.unescape(body)
    return re.sub(r"\s+", " ", body).strip()


# ----------------------------------------------------------------- 页面模板
FIGURES = [
    ("01-compile-pipeline.svg", "编译四阶段：预处理、编译、汇编、链接与各自的中间产物", "第一部分"),
    ("02-elf-structure.svg", "ELF 文件结构：ELF 头、Program Header、Section Header 与主要节", "第一部分"),
    ("03-process-memory-layout.svg", "进程虚拟地址空间：栈、共享库、堆、数据段与代码段", "第一部分"),
    ("04-dynamic-linking-flow.svg", "从 execve 到 main：内核映射、动态链接器与重定位", "第一部分"),
    ("05-x86-registers.svg", "x86-64 的 16 个通用寄存器与 RIP、RFLAGS、fs 段寄存器", "第一部分"),
    ("06-stack-frame-layout.svg", "栈帧布局、序言尾声与基于 rbp 的偏移速查", "第一部分"),
    ("07-security-features.svg", "NX、PIE、ASLR、Canary、RELRO、FORTIFY、CET 七种防护", "第一部分"),
    ("10-vuln-taxonomy.svg", "漏洞分类：按内存位置与缺陷类型两个维度展开", "第二部分"),
    ("11-stack-overflow.svg", "栈溢出前后对比：缓冲区、saved rbp 与返回地址被覆盖", "第二部分"),
    ("12-heap-chunk.svg", "glibc chunk 头部结构、size 标志位与各类 bin", "第二部分"),
    ("13-object-lifecycle.svg", "UAF、Double Free 与 DUP 三种生命周期事故", "第二部分"),
    ("14-integer-overflow.svg", "无符号回绕、有符号溢出、截断与符号混淆", "第二部分"),
    ("15-oob-offbyone.svg", "数组合法区间与 off-by-one 读写越界一字节", "第二部分"),
    ("16-format-string.svg", "可控格式串的危害与 %x、%s、%n 的能力边界", "第二部分"),
    ("17-info-leak.svg", "栈、libc、二进制、堆四类信息泄露及其用途", "第二部分"),
    ("20-control-flow-hijack.svg", "从覆盖返回地址到劫持控制流的完整链条", "第三部分"),
    ("21-rop-chain.svg", "ROP 链在栈上的排布与常用 gadget 一览", "第三部分"),
    ("22-ret2libc.svg", "泄露 libc、计算基址、调用 system 的两段式流程", "第三部分"),
    ("23-got-plt.svg", "PLT 桩代码、延迟绑定、GOT 状态与 RELRO 的影响", "第三部分"),
    ("24-fmtstr-arbitrary-write.svg", "定位偏移、泄露地址、用 %n 写入的三步利用", "第三部分"),
    ("25-heap-exploit-chain.svg", "tcache poisoning 六步链条与经典 house 原语", "第三部分"),
    ("26-bypass-matrix.svg", "各保护机制、阻断对象、绕过思路与难度对照", "第三部分"),
    ("27-shellcode-onegadget.svg", "自写 shellcode 与 one_gadget 两条捷径", "第三部分"),
    ("30-toolchain-map.svg", "静态分析、动态分析、利用编写、检测自动化四类工具", "第四部分"),
    ("31-gdb-workflow.svg", "GDB 五阶段工作流与常用命令速查", "第四部分"),
    ("32-sanitizer-pipeline.svg", "Sanitizer 插桩原理与 ASan、UBSan、MSan、TSan 对照", "第四部分"),
    ("33-fuzzing-loop.svg", "覆盖率引导的模糊测试循环", "第四部分"),
    ("34-pwntools-script.svg", "pwntools 脚本骨架与常用 API", "第四部分"),
    ("40-roadmap.svg", "四阶段学习路线图与各阶段产出物", "第五部分"),
    ("41-ctf-solve-flow.svg", "CTF 解题七步流程与常用命令", "第五部分"),
    ("42-syscall-table.svg", "常用系统调用编号、参数寄存器与调用约定", "第五部分"),
]


def build_figures():
    cards = []
    for name, cap, part in FIGURES:
        cards.append(
            '<figure class="fig"><img src="images/%s" alt="%s" loading="lazy">'
            '<figcaption><b>%s</b><span>%s</span></figcaption></figure>'
            % (name, html.escape(cap), html.escape(cap), html.escape(part))
        )
    body = (
        '<section class="hero" style="padding-bottom:10px">'
        '<h1 style="font-size:32px">全部图示索引</h1>'
        '<p class="sub">全书 %d 张技术图，全部由 tools/ 下的绘图脚本生成，随书可改可重绘。</p>'
        '</section><section class="figgrid">%s</section>' % (len(FIGURES), "".join(cards))
    )
    return """<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>全部图示索引 | __BOOK__</title>
<link rel="stylesheet" href="assets/style.css">
</head>
<body>
<header class="topbar">
  <button class="btn menu-btn" id="menuBtn" title="目录">☰</button>
  <a class="brand" href="index.html"><span class="logo">BP</span><span>__BOOK__</span></a>
  <span class="spacer"></span>
  <div class="searchbox">
    <input id="searchInput" type="search" placeholder="搜索全书内容…" autocomplete="off">
    <kbd>Ctrl K</kbd>
  </div>
  <a class="btn" href="figures.html">图示</a>
  <button class="btn" id="themeBtn" title="切换主题">☾</button>
</header>
<aside class="sidebar">
<div class="side-part">图示</div>
<a class="side-link" href="figures.html">全部图示索引</a>
__SIDEBAR__
</aside>
<div class="main">
__BODY__
__FOOTER__
</div>
<div id="searchPanel"></div>
<script>window.__SEARCH_INDEX__ = "search-index.json";</script>
<script src="assets/app.js"></script>
</body>
</html>
""".replace("__BODY__", body).replace("__FOOTER__", footer_html("grid"))


def render_page(title, body, sidebar, toc_items, rel_prefix, pager="", desc=""):
    toc_html = ""
    if toc_items:
        rows = ['<div class="t-h">本页目录</div>']
        for lv, hid, txt in toc_items:
            rows.append('<a class="lv%s" href="#%s">%s</a>' % (lv, hid, html.escape(txt)))
        toc_html = "\n".join(rows)
    desc_html = ('<meta name="description" content="%s">' % html.escape(desc[:160])) if desc else ""
    return """<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | {book}</title>
{desc}
<link rel="stylesheet" href="{prefix}assets/style.css">
</head>
<body>
<header class="topbar">
  <button class="btn menu-btn" id="menuBtn" title="目录">☰</button>
  <a class="brand" href="{prefix}index.html"><span class="logo">BP</span><span>{book}</span></a>
  <span class="spacer"></span>
  <div class="searchbox">
    <input id="searchInput" type="search" placeholder="搜索全书内容…" autocomplete="off">
    <kbd>Ctrl K</kbd>
  </div>
  <a class="btn" href="{prefix}figures.html">图示</a>
  <button class="btn" id="themeBtn" title="切换主题">☾</button>
</header>

<aside class="sidebar">
{sidebar}
</aside>

<div class="main">
<div class="page">
<main class="content">
{body}
{pager}
</main>
<nav class="toc-right">
{toc}
</nav>
</div>
{footer}
</div>

<div id="searchPanel"></div>
<script>window.__SEARCH_INDEX__ = "{prefix}search-index.json";</script>
<script src="{prefix}assets/app.js"></script>
</body>
</html>
""".format(
        title=html.escape(title), book=html.escape(BOOK_TITLE), desc=desc_html,
        prefix=rel_prefix, sidebar=sidebar, body=body, toc=toc_html, pager=pager,
        footer=footer_html(),
    )


def build_sidebar(parts, current_src, from_dir):
    out = []
    for part in parts:
        out.append('<div class="side-part">%s</div>' % html.escape(part["title"]))
        for ch in part["chapters"]:
            href = page_rel(from_dir, ch["src"].replace(".md", ".html"))
            active = " active" if ch["src"] == current_src else ""
            num = ""
            m = re.match(r"^第\s*(\d+)\s*章", ch["title"])
            if m:
                num = '<span class="num">%s</span>' % m.group(1).zfill(2)
            out.append('<a class="side-link%s" href="%s">%s%s</a>' % (active, href, num, html.escape(ch["title"])))
    return "\n".join(out)


def build_pager(parts, current_src, from_dir):
    flat = []
    for part in parts:
        for ch in part["chapters"]:
            flat.append(ch)
    idx = next((i for i, c in enumerate(flat) if c["src"] == current_src), -1)
    if idx < 0:
        return ""
    prev_html = next_html = ""
    if idx > 0:
        c = flat[idx - 1]
        prev_html = '<a class="prev" href="%s"><small>上一章</small><b>%s</b></a>' % (
            page_rel(from_dir, c["src"].replace(".md", ".html")), html.escape(c["title"]))
    if idx < len(flat) - 1:
        c = flat[idx + 1]
        next_html = '<a class="next" href="%s"><small>下一章</small><b>%s</b></a>' % (
            page_rel(from_dir, c["src"].replace(".md", ".html")), html.escape(c["title"]))
    if not (prev_html or next_html):
        return ""
    return '<div class="pager">%s%s</div>' % (prev_html, next_html)


def main():
    parts = parse_summary()
    if os.path.isdir(SITE):
        shutil.rmtree(SITE, ignore_errors=True)
    os.makedirs(SITE, exist_ok=True)

    # 资源
    os.makedirs(os.path.join(SITE, "assets"), exist_ok=True)
    for name in ("style.css", "app.js"):
        shutil.copy2(os.path.join(ASSETS, name), os.path.join(SITE, "assets", name))

    # 图片
    img_src = os.path.join(BOOK, "images")
    img_dst = os.path.join(SITE, "images")
    os.makedirs(img_dst, exist_ok=True)
    for name in sorted(os.listdir(img_src)):
        if name.lower().endswith(".svg"):
            shutil.copy2(os.path.join(img_src, name), os.path.join(img_dst, name))

    search_docs = []
    built = 0
    missing = []

    for part in parts:
        for ch in part["chapters"]:
            src_path = os.path.join(BOOK, ch["src"].replace("/", os.sep))
            if not os.path.isfile(src_path):
                missing.append(ch["src"])
                continue
            with open(src_path, encoding="utf-8") as f:
                raw = f.read()
            raw = md_links_to_html(raw)
            body = markdown.markdown(raw, extensions=MD_EXT, extension_configs=MD_CFG)
            body = decorate(body)
            toc_items = extract_toc(body)

            out_path = os.path.join(SITE, ch["src"].replace(".md", ".html").replace("/", os.sep))
            os.makedirs(os.path.dirname(out_path), exist_ok=True)
            from_dir = os.path.dirname(out_path)
            rel_prefix = page_rel(from_dir, "index.html").rsplit("/", 1)[0]
            rel_prefix = (rel_prefix + "/") if not rel_prefix.endswith("/") else rel_prefix
            if rel_prefix == "./":
                rel_prefix = ""

            sidebar = build_sidebar(parts, ch["src"], from_dir)
            pager = build_pager(parts, ch["src"], from_dir)
            page = render_page(ch["title"], body, sidebar, toc_items, rel_prefix,
                               pager=pager, desc=plain_text(body)[:200])
            with open(out_path, "w", encoding="utf-8", newline="\n") as f:
                f.write(page)

            search_docs.append({
                "title": ch["title"],
                "part": part["title"],
                "url": ch["src"].replace(".md", ".html").replace("/", os.sep),
                "text": plain_text(body)[:4000],
            })
            built += 1

    # 首页
    idx_body = build_index(parts)
    with open(os.path.join(SITE, "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(idx_body)

    # 图示索引页
    side = []
    for part in parts:
        side.append('<div class="side-part">%s</div>' % html.escape(part["title"]))
        for ch in part["chapters"]:
            href = ch["src"].replace(".md", ".html").replace("/", "/")
            num = ""
            m = re.match(r"^第\s*(\d+)\s*章", ch["title"])
            if m:
                num = '<span class="num">%s</span>' % m.group(1).zfill(2)
            side.append('<a class="side-link" href="%s">%s%s</a>' % (href, num, html.escape(ch["title"])))
    fig_html = build_figures().replace("__SIDEBAR__", "\n".join(side))
    fig_html = fig_html.replace("__BOOK__", html.escape(BOOK_TITLE))
    with open(os.path.join(SITE, "figures.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(fig_html)

    with open(os.path.join(SITE, "search-index.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(search_docs, f, ensure_ascii=False)

    print("built pages : %d" % built)
    print("missing src : %s" % (", ".join(missing) if missing else "none"))
    print("site dir    : %s" % SITE)


def build_index(parts):
    cards = [
        ("第一部分 · 基础", "编译流程、ELF 结构、加载过程、汇编、栈帧、安全编译选项"),
        ("第二部分 · 漏洞", "栈溢出、堆漏洞、整数溢出、指针生命周期、越界、格式化串、信息泄露"),
        ("第三部分 · 利用", "控制流劫持、ROP、ret2libc、GOT/PLT、格式化串利用、堆利用、绕过保护"),
        ("第四部分 · 工具", "静态分析、动态分析、Sanitizer、模糊测试、pwntools、环境搭建"),
        ("第五部分 · 进阶", "学习路线、解题工作流、常用速查表、进阶方向与资源"),
    ]
    hero = ['<section class="hero">']
    hero.append("<h1>%s</h1>" % html.escape(BOOK_TITLE))
    hero.append('<p class="sub">%s。全书 31 张自绘技术图、35 章正文、每章都带可运行代码与动手实验。</p>'
                % html.escape(BOOK_SUB))
    hero.append('<div class="tags">')
    for t in ["Linux ELF", "x86-64 汇编", "栈帧与调用约定", "漏洞原理", "ROP 与 ret2libc",
              "堆利用入门", "GDB / pwntools", "CTF pwn"]:
        hero.append('<span class="tag">%s</span>' % t)
    hero.append("</div>")
    hero.append('<div style="margin:0 0 6px"><a class="btn" href="figures.html">查看全部 31 张技术图 →</a></div>')
    hero.append('<div class="card-grid">')
    for title, desc in cards:
        hero.append('<div class="card"><h3>%s</h3><p>%s</p></div>' % (html.escape(title), html.escape(desc)))
    hero.append("</div></section>")

    toc = ['<section class="hero" style="padding-top:8px">']
    for part in parts:
        toc.append('<div class="toc-part">%s<span>%d 章</span></div>' % (
            html.escape(part["title"]), len(part["chapters"])))
        for ch in part["chapters"]:
            m = re.match(r"^第\s*(\d+)\s*章", ch["title"])
            num = m.group(1) if m else ""
            toc.append('<a class="toc-item" href="%s"><span class="n">%s</span><span>%s</span></a>' % (
                ch["src"].replace(".md", ".html").replace("/", "/"), num, html.escape(ch["title"])))
    toc.append("</section>")

    side_rows = []
    for p_ in parts:
        side_rows.append('<div class="side-part">%s</div>' % html.escape(p_["title"]))
        for ch in p_["chapters"]:
            href = ch["src"].replace(".md", ".html").replace("/", "/")
            m2 = re.match(r"^第\s*(\d+)\s*章", ch["title"])
            num = '<span class="num">%s</span>' % m2.group(1).zfill(2) if m2 else ""
            side_rows.append('<a class="side-link" href="%s">%s%s</a>' % (href, num, html.escape(ch["title"])))
    side_rows.append('<div class="side-part">图示</div>')
    side_rows.append('<a class="side-link" href="figures.html">全部图示索引</a>')
    sidebar = "\n".join(side_rows)
    return """<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(book)s</title>
<meta name="description" content="%(sub)s">
<link rel="stylesheet" href="assets/style.css">
</head>
<body>
<header class="topbar">
  <button class="btn menu-btn" id="menuBtn" title="目录">☰</button>
  <a class="brand" href="index.html"><span class="logo">BP</span><span>%(book)s</span></a>
  <span class="spacer"></span>
  <div class="searchbox">
    <input id="searchInput" type="search" placeholder="搜索全书内容…" autocomplete="off">
    <kbd>Ctrl K</kbd>
  </div>
  <a class="btn" href="figures.html">图示</a>
  <button class="btn" id="themeBtn" title="切换主题">☾</button>
</header>

<aside class="sidebar">
%(sidebar)s
</aside>

<div class="main">
%(hero)s
%(toc)s
%(footer)s
</div>

<div id="searchPanel"></div>
<script>window.__SEARCH_INDEX__ = "search-index.json";</script>
<script src="assets/app.js"></script>
</body>
</html>
""" % {"book": html.escape(BOOK_TITLE), "sub": html.escape(BOOK_SUB),
       "sidebar": sidebar, "hero": "\n".join(hero), "toc": "\n".join(toc),
       "footer": footer_html("wide")}


if __name__ == "__main__":
    main()
