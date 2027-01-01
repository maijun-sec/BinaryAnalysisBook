# -*- coding: utf-8 -*-
"""把书本源稿与构建好的站点打包成一个 zip。

用法:
    .venv/Scripts/python tools/package.py
"""
import os
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INCLUDE_DIRS = ["book", "site", "tools"]
INCLUDE_FILES = ["README.md", "STYLE_GUIDE.md", "pdf/二进制程序分析与Pwn入门.pdf"]
SKIP_DIRS = {".venv", "__pycache__", ".git"}
SKIP_PREFIX = ("_",)

OUT = os.path.join(ROOT, "二进制程序分析与Pwn入门.zip")


def main():
    if os.path.exists(OUT):
        os.replace(OUT, OUT + ".old")
    count = 0
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for d in INCLUDE_DIRS:
            base = os.path.join(ROOT, d)
            for dirpath, dirnames, filenames in os.walk(base):
                dirnames[:] = [x for x in dirnames if x not in SKIP_DIRS]
                for fn in filenames:
                    if fn.startswith(SKIP_PREFIX) or fn.endswith(".pyc"):
                        continue
                    full = os.path.join(dirpath, fn)
                    arc = os.path.relpath(full, ROOT).replace("\\", "/")
                    z.write(full, arc)
                    count += 1
        for fn in INCLUDE_FILES:
            full = os.path.join(ROOT, fn)
            if os.path.isfile(full):
                z.write(full, fn)
                count += 1
    print("zip entries : %d" % count)
    print("zip size    : %.2f MB" % (os.path.getsize(OUT) / 1024 / 1024))
    print("zip path    : %s" % OUT)


if __name__ == "__main__":
    main()
