# -*- coding: utf-8 -*-
"""给 pdf_check.py 修正章节 -> cid 的映射（导读为 ch01，故 cid = 章号 + 1）。"""
import io, re
p = r"D:\workspace\binary_analysis\tools\pdf_check.py"
s = io.open(p, encoding="utf-8").read()

old = '''        chap = int(mch.group(1))
        lo = starts.get("ch%02d" % chap, 1)
        hi = starts.get("ch%02d" % (chap + 1), len(pages))'''
new = '''        chap = int(mch.group(1))
        cid_here = "ch%02d" % (chap + 1)          # 导读占 ch01
        nxt = "ch%02d" % (chap + 2)
        lo = starts.get(cid_here, 1)
        hi = starts.get(nxt, len(pages))'''
assert old in s
s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("pdf_check.py 映射已修正")
