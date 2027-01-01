# -*- coding: utf-8 -*-
import io
p = r"D:\workspace\binary_analysis\tools\build_site.py"
s = io.open(p, encoding="utf-8").read()
old = '''    sidebar = "".join('<div class="side-part">%s</div>' % html.escape(p["title"]) for p in parts)'''
new = '''    side_rows = []
    for p_ in parts:
        side_rows.append('<div class="side-part">%s</div>' % html.escape(p_["title"]))
        for ch in p_["chapters"]:
            href = ch["src"].replace(".md", ".html").replace("/", "/")
            m2 = re.match(r"^第\\s*(\\d+)\\s*章", ch["title"])
            num = '<span class="num">%s</span>' % m2.group(1).zfill(2) if m2 else ""
            side_rows.append('<a class="side-link" href="%s">%s%s</a>' % (href, num, html.escape(ch["title"])))
    side_rows.append('<div class="side-part">图示</div>')
    side_rows.append('<a class="side-link" href="figures.html">全部图示索引</a>')
    sidebar = "\\n".join(side_rows)'''
assert old in s
s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("index sidebar patched")
