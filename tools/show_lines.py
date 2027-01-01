# -*- coding: utf-8 -*-
"""按行号批量打印上下文（校对核对用）。

用法: .venv/Scripts/python tools/show_lines.py targets.json [半径]
targets.json 形如 [["book/part3-exploit/ch18-ROP基础.md", 52], ...]
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def main():
    targets = json.load(open(sys.argv[1], encoding="utf-8"))
    radius = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    cache = {}
    for rel, ln in targets:
        path = os.path.join(ROOT, rel.replace("/", os.sep))
        if path not in cache:
            cache[path] = open(path, encoding="utf-8").read().splitlines()
        lines = cache[path]
        print("----- %s : L%d" % (rel, ln))
        for i in range(max(0, ln - 1 - radius), min(len(lines), ln + radius)):
            mark = ">>" if i + 1 == ln else "  "
            print("%s %4d %s" % (mark, i + 1, lines[i]))

if __name__ == "__main__":
    main()
