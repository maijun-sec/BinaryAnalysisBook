# -*- coding: utf-8 -*-
import io, re
TICK = chr(96); F3 = TICK * 3
p = r"D:\workspace\binary_analysis\book\part3-exploit\ch24-SROP与高级技巧.md"
s = io.open(p, encoding="utf-8").read()
BLOCK = re.compile(r"(?ms)^(?:" + re.escape(F3) + r"|~~~)python[ \t]*\n(.*?)^(?:" + re.escape(F3) + r"|~~~)[ \t]*$")

def fix_block(m):
    code = m.group(1)
    out = []
    for line in code.split("\n"):
        # 把行尾的 ; 注释改成 # 注释
        if ";" in line and "#" not in line.split(";")[0]:
            idx = line.find(";")
            head, tail = line[:idx], line[idx + 1:].strip()
            tail = tail.replace(";", "，")
            line = head + "  # " + tail
        out.append(line)
    return m.group(0).split("\n")[0] + "\n" + "\n".join(out)

new_s, n = BLOCK.subn(fix_block, s)
io.open(p, "w", encoding="utf-8", newline="\n").write(new_s)
print("python blocks fixed:", n)
