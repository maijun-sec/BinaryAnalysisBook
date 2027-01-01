# -*- coding: utf-8 -*-
import io, re
TICK = chr(96); F3 = TICK * 3
BLOCK = re.compile(r"(?ms)^(?:" + re.escape(F3) + r"|~~~)([a-zA-Z0-9_+-]*)\n(.*?)^(?:" + re.escape(F3) + r"|~~~)[ \t]*$")
for f, lo, hi in [(r"D:\workspace\binary_analysis\book\part3-exploit\ch22-堆利用入门.md", 0, 100),
                  (r"D:\workspace\binary_analysis\book\part4-tools\ch31-环境搭建与工作流.md", 0, 100)]:
    raw = io.open(f, encoding="utf-8").read()
    print("=" * 70)
    print(f)
    for bm in BLOCK.finditer(raw):
        code = bm.group(2)
        lines = code.split("\n")
        if len(lines) > 25:
            print("--- lang=%s lines=%d ---" % (bm.group(1), len(lines)))
            for i, l in enumerate(lines):
                print("%3d| %s" % (i, l))
