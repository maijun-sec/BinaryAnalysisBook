# -*- coding: utf-8 -*-
import io
p = r"D:\workspace\binary_analysis\tools\build_site.py"
s = io.open(p, encoding="utf-8").read()
old = '''<div class="side-part">开始之前</div>
<a class="side-link" href="part0-start/ch00-如何使用这本书.html"><span class="num">00</span>第 0 章 如何使用这本书</a>
__SIDEBAR__'''
new = '''__SIDEBAR__'''
assert old in s
s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("figures sidebar dedup")
