# -*- coding: utf-8 -*-
import io, re
p = r"D:\workspace\binary_analysis\book\part3-exploit\ch25-one_gadget与实战.md"
s = io.open(p, encoding="utf-8", newline="").read()
print("CRLF count:", s.count("\r\n"), " LF count:", s.count("\n"))
for m in re.finditer(r".{0,30}return process.{0,20}", s):
    print(repr(m.group(0)))
