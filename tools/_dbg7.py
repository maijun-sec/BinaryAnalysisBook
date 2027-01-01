# -*- coding: utf-8 -*-
import re
from pypdf import PdfReader
p = r"D:\workspace\binary_analysis\pdf\book-pass2.pdf"
r = PdfReader(p)
for i, pg in enumerate(r.pages, 1):
    t = re.sub(r"\s+", "", pg.extract_text() or "")
    if "elf.checksec()" in t:
        j = t.find("elf.checksec()")
        print("p%d: ...%s..." % (i, t[max(0,j-90):j+30]))
    if "frompwnimport*" in t and i > 200:
        print("p%d 含 from pwn import *" % i)
