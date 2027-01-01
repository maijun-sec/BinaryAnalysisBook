# -*- coding: utf-8 -*-
import io, re
TICK = chr(96); F3 = TICK * 3
p = r"D:\workspace\binary_analysis\book\part3-exploit\ch24-SROP与高级技巧.md"
raw = io.open(p, encoding="utf-8").read()
lines = raw.split("\n")
i = 0
n = 0
while i < len(lines):
    ln = lines[i].strip()
    if ln in ("~~~", F3) or (ln.startswith(F3) and len(ln) > 3) or (ln.startswith("~~~") and len(ln) > 3):
        label = ln[3:].strip() if len(ln) > 3 else "(none)"
        j = i + 1
        body = []
        while j < len(lines) and lines[j].strip() not in ("~~~", F3):
            body.append(lines[j]); j += 1
        n += 1
        print("block %d label=%-8s lines=%d first=%s" % (n, label, len(body), (body[0][:70] if body else "")))
        i = j + 1
        continue
    i += 1
