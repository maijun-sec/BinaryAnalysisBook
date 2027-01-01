# -*- coding: utf-8 -*-
import io

# 1) CSS：图示网格
css_path = r"D:\workspace\binary_analysis\tools\assets\style.css"
css = io.open(css_path, encoding="utf-8").read()
if ".figgrid" not in css:
    css += """
/* ---------- 图示索引页 ---------- */
.figgrid {
  max-width: 1180px; margin: 0 auto; padding: 0 32px 90px;
  display: grid; grid-template-columns: repeat(auto-fill, minmax(330px, 1fr)); gap: 22px;
}
.fig { margin: 0; border: 1px solid var(--border); border-radius: 12px; overflow: hidden;
  background: var(--bg-soft); box-shadow: var(--shadow); }
.fig img { width: 100%; display: block; border: 0; border-radius: 0; box-shadow: none; margin: 0; background: #fff; }
.fig figcaption { padding: 11px 14px 13px; font-size: 13px; color: var(--text-soft); }
.fig figcaption b { display: block; color: var(--text); font-weight: 600; font-size: 13.5px; line-height: 1.5; }
.fig figcaption span { color: var(--text-faint); font-size: 12px; }
"""
    io.open(css_path, "w", encoding="utf-8", newline="\n").write(css)
    print("css: figgrid added")

# 2) 模板：顶栏加「图示」入口 + 首页加链接
b_path = r"D:\workspace\binary_analysis\tools\build_site.py"
b = io.open(b_path, encoding="utf-8").read()
old_btn = """  <button class="btn" id="themeBtn" title="切换主题">☾</button>"""
new_btn = """  <a class="btn" href="{prefix}figures.html">图示</a>
  <button class="btn" id="themeBtn" title="切换主题">☾</button>"""
assert old_btn in b
b = b.replace(old_btn, new_btn, 1)

old_home_btn = """  <button class="btn" id="themeBtn" title="切换主题">☾</button>"""
# 首页模板是独立字符串，替换其中的 themeBtn（第二处已被替换，这里再替换一次即可）
b = b.replace(old_home_btn, """  <a class="btn" href="figures.html">图示</a>
  <button class="btn" id="themeBtn" title="切换主题">☾</button>""", 1)

old_hero = '''    hero.append('<div class="card-grid">')'''
new_hero = '''    hero.append('<div style="margin:0 0 6px"><a class="btn" href="figures.html">查看全部 31 张技术图 →</a></div>')
    hero.append('<div class="card-grid">')'''
assert old_hero in b
b = b.replace(old_hero, new_hero, 1)

io.open(b_path, "w", encoding="utf-8", newline="\n").write(b)
print("builder: figures links added")
