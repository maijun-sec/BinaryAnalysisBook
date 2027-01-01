# -*- coding: utf-8 -*-
"""把 PDF 的若干页渲染成 PNG，用于人工目检。"""
import os, sys
import pypdfium2 as pdfium

ROOT = r"D:\workspace\binary_analysis"
PDF = os.path.join(ROOT, "pdf", "二进制程序分析与Pwn入门.pdf")
OUT = os.path.join(ROOT, "pdf", "preview")
os.makedirs(OUT, exist_ok=True)

pages = [int(x) for x in sys.argv[1:]] or [1, 2, 3, 9, 13, 20, 104, 234]
doc = pdfium.PdfDocument(PDF)
for n in pages:
    page = doc[n - 1]
    bmp = page.render(scale=1.6)
    img = bmp.to_pil()
    p = os.path.join(OUT, "p%03d.png" % n)
    img.save(p)
    print(p, img.size)
