# -*- coding: utf-8 -*-
import os, re, sys
from pypdf import PdfReader
p = r"D:\workspace\binary_analysis\pdf\book-pass1.pdf"
r = PdfReader(p)
print("总页数:", len(r.pages))
for i in [1,2,3,4,5,6,7,50,51,52,53,54]:
    pg = r.pages[i-1]
    t = re.sub(r"\s+", " ", (pg.extract_text() or ""))[:150]
    data = pg.get_contents().get_data()
    print("p%-4d len=%-7d %s" % (i, len(data), t))
