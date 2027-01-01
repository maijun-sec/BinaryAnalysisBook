# -*- coding: utf-8 -*-
import io
p = r"D:\workspace\binary_analysis\tools\build_site.py"
s = io.open(p, encoding="utf-8").read()
old = "shutil.rmtree(SITE)"
new = "shutil.rmtree(SITE, ignore_errors=True)"
if old in s:
    s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched:", new in s)
