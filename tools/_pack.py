# -*- coding: utf-8 -*-
import io, os, glob, zipfile

ROOT = r"D:\workspace\binary_analysis"

# 1) 清理临时脚本
removed = []
for f in glob.glob(os.path.join(ROOT, "tools", "_*.py")):
    os.remove(f)
    removed.append(os.path.basename(f))

# 2) 打包
out_zip = os.path.join(ROOT, "二进制程序分析与Pwn入门.zip")
if os.path.exists(out_zip):
    os.remove(out_zip)

include_dirs = ["book", "site", "tools"]
include_files = ["README.md", "STYLE_GUIDE.md"]
skip_dirs = {".venv", "__pycache__", ".git"}

count = 0
with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as z:
    for d in include_dirs:
        base = os.path.join(ROOT, d)
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = [x for x in dirnames if x not in skip_dirs]
            for fn in filenames:
                full = os.path.join(dirpath, fn)
                arc = os.path.relpath(full, ROOT).replace("\\", "/")
                z.write(full, arc)
                count += 1
    for fn in include_files:
        full = os.path.join(ROOT, fn)
        if os.path.isfile(full):
            z.write(full, fn)
            count += 1

print("removed temp:", removed)
print("zip entries:", count)
print("zip size(MB): %.2f" % (os.path.getsize(out_zip) / 1024 / 1024))
print("zip path:", out_zip)
