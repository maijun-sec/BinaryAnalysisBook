# -*- coding: utf-8 -*-
import io, os, re

TICK = chr(96); F3 = TICK * 3
D = r"D:\workspace\binary_analysis\book\part5-roadmap"

def guess(first, block):
    f = first.strip()
    if f.startswith("(gdb)") or "gdb>" in f:
        return "gdb"
    if f.startswith("from ") or f.startswith("import ") or "pwnlib" in f:
        return "python"
    if f.startswith("$ ") or f.startswith("#!") or f.startswith("gcc ") or f.startswith("cd "):
        return "bash"
    if "→" in f and "ELF" in f:
        return "text"
    if f.startswith("# exp.py"):
        return "python"
    if f.startswith("ROPgadget") or f.startswith("one_gadget"):
        return "bash"
    if f.startswith("# 编译"):
        return "bash"
    return "text"

for name in sorted(os.listdir(D)):
    if not name.endswith(".md"):
        continue
    p = os.path.join(D, name)
    s = io.open(p, encoding="utf-8").read()
    lines = s.split("\n")
    out = []
    i = 0
    changed = 0
    while i < len(lines):
        line = lines[i]
        if line.strip() in ("~~~", F3):
            # 收集块内容
            j = i + 1
            body = []
            while j < len(lines) and lines[j].strip() not in ("~~~", F3):
                body.append(lines[j]); j += 1
            first = body[0] if body else ""
            out.append(line + guess(first, body))
            changed += 1
            out.extend(body)
            i = j + 1
            continue
        out.append(line)
        i += 1
    io.open(p, "w", encoding="utf-8", newline="\n").write("\n".join(out))
    print(name, "fences labeled:", changed)
