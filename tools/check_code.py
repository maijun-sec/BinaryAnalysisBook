# -*- coding: utf-8 -*-
"""抽查书中的代码块：Python 语法编译 + C/asm 结构校验。

用法:
    .venv/Scripts/python tools/check_code.py
"""
import os
import re
import sys
import py_compile
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK = os.path.join(ROOT, "book")
TICK = chr(96)
F3 = TICK * 3

BLOCK_RE = re.compile(r"(?ms)^(?:" + re.escape(F3) + r"|~~~)([a-zA-Z0-9_+-]*)\n(.*?)^(?:" + re.escape(F3) + r"|~~~)[ \t]*$")


def extract(path):
    with open(path, encoding="utf-8") as f:
        raw = f.read()
    out = []
    for m in BLOCK_RE.finditer(raw):
        out.append((m.group(1).lower(), m.group(2)))
    return out


def balanced(code):
    pairs = {"(": ")", "[": "]", "{": "}"}
    stack = []
    i = 0
    n = len(code)
    while i < n:
        ch = code[i]
        if ch == "/" and i + 1 < n and code[i + 1] == "/":
            while i < n and code[i] != "\n":
                i += 1
            continue
        if ch == "/" and i + 1 < n and code[i + 1] == "*":
            j = code.find("*/", i + 2)
            i = (j + 2) if j != -1 else n
            continue
        if ch in "\"'":
            q = ch
            i += 1
            while i < n and code[i] != q:
                if code[i] == "\\":
                    i += 1
                i += 1
            i += 1
            continue
        if ch in pairs:
            stack.append(pairs[ch])
        elif ch in pairs.values():
            if not stack or stack[-1] != ch:
                return False, "括号不匹配: %s" % ch
            stack.pop()
        i += 1
    if stack:
        return False, "缺少闭合: %s" % "".join(stack)
    return True, ""


def main():
    stats = {"python": 0, "c": 0, "asm": 0, "bash": 0, "other": 0}
    problems = []
    py_ok = 0
    py_total = 0

    for part in sorted(os.listdir(BOOK)):
        pdir = os.path.join(BOOK, part)
        if not os.path.isdir(pdir):
            continue
        for f in sorted(os.listdir(pdir)):
            if not f.endswith(".md"):
                continue
            path = os.path.join(pdir, f)
            rel = os.path.join(part, f)
            for lang, code in extract(path):
                if lang in ("python", "py"):
                    stats["python"] += 1
                    py_total += 1
                    tmp = os.path.join(tempfile.gettempdir(), "_pwnbook_check.py")
                    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
                        fh.write(code)
                    try:
                        py_compile.compile(tmp, doraise=True, cfile=tmp + "c")
                        py_ok += 1
                    except Exception as e:
                        msg = str(e).split("\n")[-1]
                        problems.append("%s: python 语法错误 -> %s" % (rel, msg))
                elif lang == "c":
                    stats["c"] += 1
                    ok, why = balanced(code)
                    if not ok:
                        problems.append("%s: C 代码块 %s" % (rel, why))
                    if "int main" in code and code.count("{") != code.count("}"):
                        problems.append("%s: C 代码块花括号不平衡" % rel)
                elif lang in ("asm", "assembly"):
                    stats["asm"] += 1
                    ok, why = balanced(code)
                    if not ok:
                        problems.append("%s: 汇编块 %s" % (rel, why))
                elif lang in ("bash", "sh", "shell", "console"):
                    stats["bash"] += 1
                else:
                    stats["other"] += 1

    print("代码块统计:", stats)
    print("Python 语法编译通过: %d / %d" % (py_ok, py_total))
    if problems:
        print("发现问题 %d 条:" % len(problems))
        for p in problems:
            print("  - " + p)
    else:
        print("未发现结构性问题")


if __name__ == "__main__":
    main()
