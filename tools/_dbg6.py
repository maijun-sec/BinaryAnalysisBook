# -*- coding: utf-8 -*-
import io
TICK = chr(96); F3 = TICK * 3
p = r"D:\workspace\binary_analysis\book\part3-exploit\ch25-one_gadget与实战.md"
s = io.open(p, encoding="utf-8", newline="").read()
print("anchor occurrences:", s.count("def leak_libc(p):"))
i = s.find("def leak_libc(p):")
print("first anchor idx:", i)
print("---- context before anchor ----")
print(repr(s[max(0,i-400):i+40]))
