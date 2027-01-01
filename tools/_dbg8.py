# -*- coding: utf-8 -*-
import re
from pypdf import PdfReader
p = r"D:\workspace\binary_analysis\pdf\book-pass2.pdf"
r = PdfReader(p)
pages = [re.sub(r"\s+", "", (pg.extract_text() or "")) for pg in r.pages]
starts = {}
for i, t in enumerate(pages, 1):
    for m in re.finditer(r"ch(\d{2})", t):
        cid = "ch" + m.group(1)
        if cid not in starts:
            starts[cid] = i
print("starts:", {k: starts[k] for k in sorted(starts)})
print()
for i in range(200, 220):
    t = pages[i-1]
    hits = re.findall(r"ch\d{2}", t)
    print("p%-4d chXX: %s" % (i, hits[:6]))
