# -*- coding: utf-8 -*-
"""PDF 验收：目录页码一致性 / 代码块是否跨页 / 书签与链接。

目录页码以 HTML 源（实际渲染进 PDF 的内容）为准；
代码块用「同一页同时包含首行与末行」判定是否被截断。
"""
import json, os, re, sys
from pypdf import PdfReader

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK = os.path.join(ROOT, "book")
PDF = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "pdf", "二进制程序分析与Pwn入门.pdf")
HTML = os.path.join(ROOT, "pdf", "book-print.html")
TICK = chr(96); F3 = TICK * 3
BLOCK = re.compile(r"(?ms)^(?:" + re.escape(F3) + r"|~~~)([a-zA-Z0-9_+-]*)\n(.*?)^(?:" + re.escape(F3) + r"|~~~)[ \t]*$")

r = PdfReader(PDF)
pages = []
for p in r.pages:
    t = p.extract_text() or ""
    pages.append(re.sub(r"\s+", "", t))

# ---- 章节实际起始页 ----
starts = {}
for i, t in enumerate(pages, 1):
    for m in re.finditer(r"ch(\d{2})", t):
        cid = "ch" + m.group(1)
        starts.setdefault(cid, i)

# ---- 1. 目录页码（取自渲染源 HTML）----
html_txt = open(HTML, encoding="utf-8").read()
toc = {}
for m in re.finditer(r'href="#(ch\d\d)"[^>]*>.*?<span class="pn">(\d*)</span>', html_txt, re.S):
    toc[m.group(1)] = m.group(2)
print("目录条目:", len(toc))
bad = []
for cid, shown in sorted(toc.items()):
    actual = starts.get(cid)
    if actual is None:
        bad.append("%s 未在 PDF 中定位" % cid); continue
    if shown.strip() == "":
        bad.append("%s 目录页码为空" % cid); continue
    if int(shown) != actual:
        bad.append("%s 目录显示 %s，实际 %d" % (cid, shown, actual))
print("目录页码一致性:", "全部一致 (%d 章)" % len(toc) if not bad else "%d 处不符" % len(bad))
for b in bad[:10]:
    print("   - " + b)

# ---- 2. 代码块跨页检查 ----
split = []
checked = 0
ambiguous = 0
for part in sorted(os.listdir(BOOK)):
    pdir = os.path.join(BOOK, part)
    if not os.path.isdir(pdir):
        continue
    for f in sorted(os.listdir(pdir)):
        if not f.endswith(".md"):
            continue
        raw = open(os.path.join(pdir, f), encoding="utf-8").read()
        mch = re.search(r"^#\s+第\s*(\d+)\s*章", raw, re.M)
        if not mch:
            continue
        chap = int(mch.group(1))
        cid_here = "ch%02d" % (chap + 1)          # 导读占 ch01
        nxt = "ch%02d" % (chap + 2)
        lo = starts.get(cid_here, 1)
        hi = starts.get(nxt, len(pages))
        for bm in BLOCK.finditer(raw):
            code = bm.group(2)
            lines = [l for l in code.split("\n") if l.strip()]
            if len(lines) < 3:
                continue
            first = re.sub(r"\s+", "", lines[0])[:22]
            last = re.sub(r"\s+", "", lines[-1])[:22]
            if len(first) < 8 or len(last) < 8:
                continue
            checked += 1
            both = [i for i in range(lo, hi + 1)
                    if first in pages[i - 1] and last in pages[i - 1]]
            pf = [i for i in range(lo, hi + 1) if first in pages[i - 1]]
            pl = [i for i in range(lo, hi + 1) if last in pages[i - 1]]
            if not pf or not pl:
                ambiguous += 1
                continue
            if not both:
                split.append((f, chap, pf[0], pl[0], lines[0].strip()[:40], lines[-1].strip()[:40]))
print("代码块检查: 多行块 %d 个（另有 %d 个因首末行文本不唯一而跳过判定）" % (checked, ambiguous))
if split:
    print("跨页被截断: %d 个" % len(split))
    for s_ in split:
        print("   - %s (第%d章) 首行页 %d / 末行页 %d | %s ... %s" % s_)
else:
    print("没有任何代码块被跨页截断")

# ---- 3. 书签与链接 ----
def dump(items, depth=0):
    for it in items:
        if isinstance(it, list):
            dump(it, depth + 1)
        else:
            try:
                pg = r.get_destination_page_number(it) + 1
            except Exception:
                pg = "?"
            print("   " + "  " * depth + "- " + str(it.title)[:44] + "  -> p" + str(pg))
ol = r.outline
print("书签顶层条目:", len([x for x in ol if not isinstance(x, list)]))
dump(ol)
links = sum(len(p.get("/Annots").get_object()) for p in r.pages if p.get("/Annots"))
print("链接注释(可点击目录):", links)
print("总页数:", len(r.pages), " 页面尺寸: %.1f x %.1f mm" % (
    float(r.pages[0].mediabox.width) * 25.4 / 72, float(r.pages[0].mediabox.height) * 25.4 / 72))
