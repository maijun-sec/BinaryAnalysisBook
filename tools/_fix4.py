# -*- coding: utf-8 -*-
import io, re
root = r"D:\workspace\binary_analysis"

css_path = root + r"\tools\assets\style.css"
css = io.open(css_path, encoding="utf-8").read()
# 替换 .main / .content / .toc-right 三段定义
css = re.sub(r"\.main \{[^}]*\}", ".main {\n  margin-left: var(--sidebar-w);\n  padding-top: var(--topbar-h);\n  display: flex;\n  align-items: flex-start;\n  gap: 36px;\n}", css, count=1)
css = re.sub(r"\.content \{[^}]*\}", ".content { flex: 1 1 auto; min-width: 0; max-width: 840px; margin: 0 auto; padding: 34px 32px 96px; }", css, count=1)
css = re.sub(r"\.toc-right \{[^}]*\}", ".toc-right {\n  position: sticky;\n  top: calc(var(--topbar-h) + 28px);\n  flex: 0 0 var(--toc-w);\n  width: var(--toc-w);\n  margin-right: 26px;\n  max-height: calc(100vh - var(--topbar-h) - 60px);\n  overflow: auto;\n  font-size: 13px;\n  padding-top: 34px;\n}", css, count=1)
css = css.replace("@media (max-width: 1180px) { .toc-right { display: none; } }",
                  "@media (max-width: 1180px) { .toc-right { display: none; } .content { max-width: 840px; } }")
css = css.replace(".main { margin-left: 0; }", ".main { margin-left: 0; display: block; }")
io.open(css_path, "w", encoding="utf-8", newline="\n").write(css)

# 模板：把 nav.toc-right 移入 .main 内部
b_path = root + r"\tools\build_site.py"
b = io.open(b_path, encoding="utf-8").read()
old = """<div class="main">
<main class="content">
{body}
{pager}
</main>
</div>

<nav class="toc-right">
{toc}
</nav>
"""
new = """<div class="main">
<main class="content">
{body}
{pager}
</main>
<nav class="toc-right">
{toc}
</nav>
</div>
"""
assert old in b, "template pattern not found"
b = b.replace(old, new)
io.open(b_path, "w", encoding="utf-8", newline="\n").write(b)
print("layout patched")
