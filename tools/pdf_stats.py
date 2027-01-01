# -*- coding: utf-8 -*-
import io, os, re
TICK = chr(96); F3 = TICK * 3
BOOK = r"D:\workspace\binary_analysis\book"
BLOCK = re.compile(r"(?ms)^(?:" + re.escape(F3) + r"|~~~)([a-zA-Z0-9_+-]*)\n(.*?)^(?:" + re.escape(F3) + r"|~~~)[ \t]*$")
rows = []
for part in sorted(os.listdir(BOOK)):
    pdir = os.path.join(BOOK, part)
    if not os.path.isdir(pdir):
        continue
    for f in sorted(os.listdir(pdir)):
        if not f.endswith(".md"):
            continue
        raw = io.open(os.path.join(pdir, f), encoding="utf-8").read()
        for m in BLOCK.finditer(raw):
            code = m.group(2)
            lines = code.split("\n")
            if lines and lines[-1] == "":
                lines = lines[:-1]
            longest = max((len(l) for l in lines), default=0)
            rows.append((len(lines), longest, f, m.group(1)))
rows.sort(reverse=True)
print("代码块总数:", len(rows))
print("最长的 12 个（行数 / 最长行字符数 / 文件）:")
for n, lo, f, lang in rows[:12]:
    print("  %3d 行  %3d 字符  %-28s %s" % (n, lo, f[:26], lang))
import statistics
print("行数中位数:", statistics.median(r[0] for r in rows), "  平均:", round(statistics.mean(r[0] for r in rows), 1))
print("最长行字符数最大:", max(r[1] for r in rows))
print("超过 45 行的块:", sum(1 for r in rows if r[0] > 45))
print("行宽超过 92 字符的块:", sum(1 for r in rows if r[1] > 92))
