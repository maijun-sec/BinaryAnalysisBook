# -*- coding: utf-8 -*-
import io
p = r"D:\workspace\binary_analysis\tools\build_site.py"
s = io.open(p, encoding="utf-8").read()

old = '''def page_rel(from_dir, to_path):
    """返回从 from_dir 指向 to_path 的相对路径（统一用 /）。"""
    rel = os.path.relpath(to_path, from_dir).replace("\\", "/")
    return rel'''
new = '''def page_rel(from_dir, to_path):
    """返回从 from_dir 指向 to_path 的相对路径（统一用 /）。

    to_path 可以是站点内的相对路径（相对 site/ 根），由 SITE 解析为绝对路径，
    避免 os.path.relpath 把它当成相对当前工作目录的路径。
    """
    if not os.path.isabs(to_path):
        to_path = os.path.join(SITE, to_path.replace("/", os.sep))
    rel = os.path.relpath(to_path, from_dir).replace("\\", "/")
    return rel'''
assert old in s, "page_rel not found"
s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)

# 审计脚本：限制输出条数
a = r"D:\workspace\binary_analysis\tools\audit_site.py"
t = io.open(a, encoding="utf-8").read()
t = t.replace("    for b in sorted(set(bad)):\n        print(\"  - \" + b)",
              "    for b in sorted(set(bad))[:20]:\n        print(\"  - \" + b)\n    if len(set(bad)) > 20:\n        print(\"  ... 共 %d 条\" % len(set(bad)))")
io.open(a, "w", encoding="utf-8", newline="\n").write(t)
print("patched")
