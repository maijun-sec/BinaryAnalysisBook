# -*- coding: utf-8 -*-
"""分析渲染出的 PDF：页数、页面尺寸、章节起始页、空白页、图片数。"""
import json
import os
import re
import sys

from pypdf import PdfReader

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDF = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "pdf", "book-pass1.pdf")
OUTMAP = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "pdf", "pagemap.json")

reader = PdfReader(PDF)
n = len(reader.pages)
box = reader.pages[0].mediabox
w_mm = float(box.width) * 25.4 / 72
h_mm = float(box.height) * 25.4 / 72
print("PDF      :", os.path.basename(PDF))
print("页数     :", n)
print("页面尺寸 : %.1f x %.1f mm" % (w_mm, h_mm))

pagemap = {}
blank = []
img_pages = 0
total_imgs = 0
for i, page in enumerate(reader.pages, 1):
    try:
        text = page.extract_text() or ""
    except Exception:
        text = ""
    flat = re.sub(r"\s+", "", text)
    if len(flat) < 12:
        blank.append(i)
    for m in re.finditer(r"ch(\d{2})", flat):
        cid = "ch" + m.group(1)
        if cid not in pagemap:
            pagemap[cid] = i
    try:
        imgs = page.get("/Resources", {}).get("/XObject", {})
        count = 0
        for k in imgs:
            obj = imgs[k].get_object()
            if obj.get("/Subtype") == "/Image":
                count += 1
        total_imgs += count
        if count:
            img_pages += 1
    except Exception:
        pass

print("含图页面 :", img_pages, " 图像对象总数:", total_imgs)
print("章节定位 :", len(pagemap), "/ 36")
if blank:
    print("疑似空白页:", blank)
else:
    print("无空白页")

# 目录页自身占用的页数（目录里的条目文本也会出现）
toc_pages = []
for i, page in enumerate(reader.pages, 1):
    t = re.sub(r"\s+", "", page.extract_text() or "")
    if "目录" in t and i < 12:
        toc_pages.append(i)
print("目录页(候选):", toc_pages)

with open(OUTMAP, "w", encoding="utf-8") as f:
    json.dump(pagemap, f, ensure_ascii=False, indent=2)
print("pagemap ->", OUTMAP)
