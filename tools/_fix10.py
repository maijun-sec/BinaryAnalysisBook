# -*- coding: utf-8 -*-
import io
p = r"D:\workspace\binary_analysis\tools\build_site.py"
s = io.open(p, encoding="utf-8").read()

old = '''<script src="assets/app.js"></script>
</body>
</html>
"""
'''
new = '''<script src="assets/app.js"></script>
</body>
</html>
""".replace("__BODY__", body)
'''
assert old in s, "figures template tail not found"
s = s.replace(old, new, 1)

s = s.replace('.replace("__BODY__", body_html)', "")
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched")
