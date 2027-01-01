# -*- coding: utf-8 -*-
import io, re
TICK = chr(96); F3 = TICK * 3
p = r"D:\workspace\binary_analysis\book\part3-exploit\ch24-SROP与高级技巧.md"
raw = io.open(p, encoding="utf-8").read()
for i, ln in enumerate(raw.split("\n"), 1):
    if ln.strip().startswith(F3) or ln.strip().startswith("~~~"):
        print(i, repr(ln))
