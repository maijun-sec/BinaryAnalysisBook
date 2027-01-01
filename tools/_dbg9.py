# -*- coding: utf-8 -*-
import re
from pypdf import PdfReader
p = r"D:\workspace\binary_analysis\pdf\book-pass2.pdf"
r = PdfReader(p)
for i in range(203, 220):
    t = re.sub(r"\s+", " ", (r.pages[i-1].extract_text() or ""))[:110]
    print("p%-4d %s" % (i, t))
