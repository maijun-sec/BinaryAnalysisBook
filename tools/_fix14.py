# -*- coding: utf-8 -*-
import io
TICK = chr(96); F3 = TICK * 3
p = r"D:\workspace\binary_analysis\book\part3-exploit\ch24-SROP与高级技巧.md"
lines = io.open(p, encoding="utf-8").read().split("\n")

out = []
for ln in lines:
    # 修复被改坏的行内注释
    if "libc 中的 syscall" in ln and "#" in ln:
        ln = ln.replace("# libc 中的 syscall ， ret", "# libc 中 syscall ; ret 的地址")
    # 修复 1：ret2csu python 块缺少闭合围栏
    if ln.startswith("## 24.2 ret2dlresolve"):
        while out and out[-1].strip() == "":
            out.pop()
        out.append(F3)
        out.append("")
    out.append(ln)
    # 修复 2：SROP python 块缺少闭合围栏
    if ln.strip() == "payload += frame.bytes()":
        out.append("")
        out.append(F3)

io.open(p, "w", encoding="utf-8", newline="\n").write("\n".join(out))
print("ch24 fences repaired")
