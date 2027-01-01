# -*- coding: utf-8 -*-
import io, re
p = r"D:\workspace\binary_analysis\tools\build_site.py"
s = io.open(p, encoding="utf-8").read()

# --- 1) 清理所有顶栏里的 图示 链接，统���重建 ---
s = re.sub(r'\n\s*<a class="btn" href="\{prefix\}figures\.html">图示</a>', "", s)
s = re.sub(r'\n\s*<a class="btn" href="figures\.html">图示</a>', "", s)

# --- 2) render_page 模板：加 page 包裹层 + 正确的图示链接 ---
old = """  <button class="btn" id="themeBtn" title="切换主题">☾</button>
</header>

<aside class="sidebar">
{sidebar}
</aside>

<div class="main">
<main class="content">
{body}
{pager}
</main>
<nav class="toc-right">
{toc}
</nav>
</div>
"""
new = """  <a class="btn" href="{prefix}figures.html">图示</a>
  <button class="btn" id="themeBtn" title="切换主题">☾</button>
</header>

<aside class="sidebar">
{sidebar}
</aside>

<div class="main">
<div class="page">
<main class="content">
{body}
{pager}
</main>
<nav class="toc-right">
{toc}
</nav>
</div>
</div>
"""
assert old in s, "render_page template not found"
s = s.replace(old, new, 1)

# --- 3) build_figures 模板：加 page 层不需要，但顶栏补图示链接 ---
old_fig = """  <button class="btn" id="themeBtn" title="切换主题">☾</button>
</header>
<aside class="sidebar">
<div class="side-part">图示</div>"""
new_fig = """  <a class="btn" href="figures.html">图示</a>
  <button class="btn" id="themeBtn" title="切换主题">☾</button>
</header>
<aside class="sidebar">
<div class="side-part">图示</div>"""
assert old_fig in s, "figures template not found"
s = s.replace(old_fig, new_fig, 1)

# --- 4) build_index 模板：顶栏补图示链接 ---
old_idx = """  <button class="btn" id="themeBtn" title="切换主题">☾</button>
</header>

<aside class="sidebar">
%(sidebar)s
</aside>"""
new_idx = """  <a class="btn" href="figures.html">图示</a>
  <button class="btn" id="themeBtn" title="切换主题">☾</button>
</header>

<aside class="sidebar">
%(sidebar)s
</aside>"""
assert old_idx in s, "index template not found"
s = s.replace(old_idx, new_idx, 1)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)

# --- 5) CSS：.main 恢复 block，新增 .page flex ---
css_path = r"D:\workspace\binary_analysis\tools\assets\style.css"
css = io.open(css_path, encoding="utf-8").read()
old_main = """.main {
  margin-left: var(--sidebar-w);
  padding-top: var(--topbar-h);
  display: flex;
  align-items: flex-start;
  gap: 36px;
}"""
new_main = """.main {
  margin-left: var(--sidebar-w);
  padding-top: var(--topbar-h);
}
.page { display: flex; align-items: flex-start; gap: 36px; }"""
assert old_main in css, "css .main not found"
css = css.replace(old_main, new_main, 1)
css = css.replace(".main { margin-left: 0; display: block; }", ".main { margin-left: 0; }")
io.open(css_path, "w", encoding="utf-8", newline="\n").write(css)
print("patched builder + css")
