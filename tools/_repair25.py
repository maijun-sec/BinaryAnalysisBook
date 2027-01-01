# -*- coding: utf-8 -*-
"""修复 ch25 被误改的两处围栏。"""
import io
TICK = chr(96); F3 = TICK * 3
p = r"D:\workspace\binary_analysis\book\part3-exploit\ch25-one_gadget与实战.md"
s = io.open(p, encoding="utf-8", newline="").read()

fixes = [
    ("log.info(f'one_gadget = {hex(one_gadget)}')\n" + F3 + "python\n",
     "log.info(f'one_gadget = {hex(one_gadget)}')\n" + F3 + "\n"),
    ("    return process('./leak')" + F3 + "\n",
     "    return process('./leak')\n" + F3 + "\n"),
]
for old, new in fixes:
    if old in s:
        s = s.replace(old, new, 1)
        print("fixed:", old.replace("\n", "\\n")[:60])
    else:
        print("NOT FOUND:", old.replace("\n", "\\n")[:60])
io.open(p, "w", encoding="utf-8", newline="\n").write(s)

# 输出围栏结构
for i, ln in enumerate(s.split("\n"), 1):
    t = ln.strip()
    if t.startswith(F3) or t.startswith("~~~"):
        print(i, t)
