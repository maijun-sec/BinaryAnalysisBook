# -*- coding: utf-8 -*-
"""PDF 收尾：叠加页码、写入章节书签（outline）、校验导航与链接。

用法:
    .venv/Scripts/python tools/pdf_finalize.py --in pdf/book-pass2.pdf --out pdf/二进制程序分析与Pwn入门.pdf
"""
import argparse
import json
import os
import re
import sys
import zlib

from pypdf import PdfReader, PdfWriter
from pypdf.generic import (
    ArrayObject, DecodedStreamObject, DictionaryObject, FloatObject, NameObject,
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK = os.path.join(ROOT, "book")
A4_W, A4_H = 595.276, 841.890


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


def make_overlay(w, page_no, width, height, fref):
    """生成一页只含页码的 overlay PDF 内容（Helvetica，ASCII 数字）。"""
    page = w.add_blank_page(width=width, height=height)
    text = "%d" % page_no
    size = 9.0
    # 粗略估算宽度以居中
    txt_w = len(text) * size * 0.5
    x = (width - txt_w) / 2.0
    y = 26
    content = ("BT /F1 %g Tf 0.35 0.38 0.44 rg 1 0 0 1 %g %g Tm (%s) Tj ET"
               % (size, x, y, text)).encode("latin-1")
    stream = DecodedStreamObject()
    stream.set_data(content)
    page[NameObject("/Contents")] = w._add_object(stream)
    page[NameObject("/Resources")] = DictionaryObject({
        NameObject("/Font"): DictionaryObject({NameObject("/F1"): fref}),
    })
    return page


def compress_page_streams(page):
    """合并 overlay 之后页面内容流变成未压缩存储，这里补一层 Flate，避免体积膨胀。"""
    contents = page.get("/Contents")
    if contents is None:
        return
    obj = contents.get_object() if hasattr(contents, "get_object") else contents
    items = [x.get_object() for x in obj] if isinstance(obj, ArrayObject) else [obj]
    for st in items:
        try:
            filt = st.get("/Filter")
            if filt is not None and "FlateDecode" in str(filt):
                continue
            data = st.get_data()
        except Exception:
            continue
        st.set_data(zlib.compress(data, 9))
        st[NameObject("/Filter")] = NameObject("/FlateDecode")
        if NameObject("/DecodeParms") in st:
            del st[NameObject("/DecodeParms")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out", dest="out", required=True)
    ap.add_argument("--pagemap", default=os.path.join(ROOT, "pdf", "pagemap.json"))
    args = ap.parse_args()

    reader = PdfReader(args.inp)
    n = len(reader.pages)
    pagemap = {}
    if os.path.isfile(args.pagemap):
        pagemap = json.load(open(args.pagemap, encoding="utf-8"))

    parts = parse_summary()

    # 重新扫描 marker，拿到最新的章节起始页
    starts = {}
    for i, page in enumerate(reader.pages, 1):
        t = re.sub(r"\s+", "", page.extract_text() or "")
        for m in re.finditer(r"ch(\d{2})", t):
            cid = "ch" + m.group(1)
            if cid not in starts:
                starts[cid] = i

    out = PdfWriter()
    for i in range(1, n + 1):
        out.add_page(reader.pages[i - 1])
    width = float(reader.pages[0].mediabox.width)
    height = float(reader.pages[0].mediabox.height)

    # 所有 overlay 页共用同一个字体对象，避免重复写入
    overlay = PdfWriter()
    font = DictionaryObject({
        NameObject("/Type"): NameObject("/Font"),
        NameObject("/Subtype"): NameObject("/Type1"),
        NameObject("/BaseFont"): NameObject("/Helvetica"),
        NameObject("/Encoding"): NameObject("/WinAnsiEncoding"),
    })
    fref = overlay._add_object(font)
    ov_pages = [make_overlay(overlay, i, width, height, fref) for i in range(1, n + 1)]

    # 叠加页码（第 1 页封面留白）
    for i in range(2, n + 1):
        out.pages[i - 1].merge_page(ov_pages[i - 1])

    # 重新压缩页面内容流
    for page in out.pages:
        compress_page_streams(page)

    # 书签：部分 -> 章节
    flat = []
    for part in parts:
        for ch in part["chapters"]:
            flat.append((part, ch))
    cid_of = {}
    part_first = {}
    for i, (part, ch) in enumerate(flat, 1):
        cid = "ch%02d" % i
        cid_of[(part["title"], ch["title"])] = cid
        p0 = starts.get(cid)
        if p0 and part["title"] not in part_first:
            part_first[part["title"]] = p0 - 1
    for part in parts:
        parent = out.add_outline_item(
            title=part["title"], page_number=part_first.get(part["title"], 0))
        for ch in part["chapters"]:
            cid = cid_of[(part["title"], ch["title"])]
            m = re.match(r"^第\s*(\d+)\s*章\s*(.+)$", ch["title"])
            title = ch["title"]
            if m:
                title = "第 %s 章 %s" % (m.group(1), m.group(2))
            page_no = starts.get(cid)
            if page_no:
                out.add_outline_item(title=title, page_number=page_no - 1, parent=parent)

    out.add_metadata({
        "/Title": "二进制程序分析与 Pwn 入门",
        "/Subject": "从机器码到漏洞利用的中文入门教程",
        "/Keywords": "binary analysis, pwn, ELF, ROP, ret2libc, heap exploitation, pwntools",
        "/Creator": "MCode 静态站点构建器 + Chromium 打印管线",
    })

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "wb") as f:
        out.write(f)

    # 校验
    final = PdfReader(args.out)
    fn = len(final.pages)
    outlines = []
    try:
        outlines = list(final.outline)
    except Exception:
        outlines = []
    links = 0
    for page in final.pages:
        try:
            annots = page.get("/Annots")
            if annots:
                links += len(annots.get_object())
        except Exception:
            pass
    box = final.pages[0].mediabox
    print("输出      :", args.out)
    print("页数      : %d (输入 %d)" % (fn, n))
    print("页面尺寸  : %.1f x %.1f mm" % (float(box.width) * 25.4 / 72, float(box.height) * 25.4 / 72))
    print("书签条目  :", len(outlines))
    print("链接注释  :", links)
    print("章节定位  : %d / %d" % (len(starts), len(flat)))
    print("文件大小  : %.2f MB" % (os.path.getsize(args.out) / 1048576.0))
    missing = [cid for cid in starts if starts[cid] <= 1]
    if missing:
        print("警告: 定位异常", missing)


if __name__ == "__main__":
    main()
