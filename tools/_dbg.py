# -*- coding: utf-8 -*-
import re, io
TICK = chr(96); F3 = TICK * 3
FENCE_RE = re.compile(r"(?ms)^(?:" + re.escape(F3) + r"|~~~).*?^(?:" + re.escape(F3) + r"|~~~)[ \t]*$", re.M)
p = r"D:\workspace\binary_analysis\book\part0-start\ch00-如何使用这本书.md"
raw = io.open(p, encoding="utf-8").read()
body = FENCE_RE.sub("", raw)
def cn(t): return sum(1 for c in t if "\u4e00" <= c <= "\u9fff")
print("raw len", len(raw), "cn", cn(raw))
print("body len", len(body), "cn", cn(body))
print("stripped regions:", len(FENCE_RE.findall(raw)))
for m in list(FENCE_RE.finditer(raw))[:3]:
    print("---", repr(raw[m.start():m.start()+40]), "...", repr(raw[max(0,m.end()-20):m.end()]))
