# -*- coding: utf-8 -*-
"""把 ch25 里超高的 66 行脚本拆成两段，保证排版时不会被跨页截断。"""
import io

TICK = chr(96)
F3 = TICK * 3

p = r"D:\workspace\binary_analysis\book\part3-exploit\ch25-one_gadget与实战.md"
s = io.open(p, encoding="utf-8", newline="").read()

shebang = "#!/usr/bin/env python3"
si = s.find(shebang)
if si < 0:
    raise SystemExit("shebang not found")

open_idx = s.rfind(F3 + "\n", 0, si)
if open_idx < 0:
    raise SystemExit("opening fence not found")

close_idx = s.find("\n" + F3 + "\n", si)
if close_idx < 0:
    raise SystemExit("closing fence not found")
close_end = close_idx + 1 + len(F3) + 1   # 含结尾换行

body = s[open_idx + len(F3) + 1: close_idx + 1]

split_at = "\n\ndef leak_libc(p):"
if split_at not in body:
    raise SystemExit("split marker not found")
part1, part2 = body.split(split_at, 1)

transition = ("\n\n（接上）下面是泄露 libc 地址并触发 system 的那一半：\n\n"
              + F3 + "python\n# ===== 第二部分：泄露 libc 并触发 system =====\n"
              + "def leak_libc(p):" + part2)

new_block = F3 + "python\n" + part1 + F3 + transition + F3
s2 = s[:open_idx] + new_block + s[close_end:]

io.open(p, "w", encoding="utf-8", newline="\n").write(s2)

lines1 = part1.split("\n")
lines2 = part2.split("\n")
print("前半段行数:", len(lines1), " 后半段行数:", len(lines2))
print("首行:", lines1[0][:50])
print("前半段末行:", lines1[-2][:50] if len(lines1) > 1 else "")
print("后半段首行:", lines2[0][:50])
print("末行:", lines2[-2][:50] if len(lines2) > 1 else "")
