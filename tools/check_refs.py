# -*- coding: utf-8 -*-
"""交叉引用检查：正文中提到的「第 N 章」「第 N.M 节」是否存在。"""
import os, re

ROOT = r"D:\workspace\binary_analysis"
BOOK = os.path.join(ROOT, "book")

chap_titles = {}   # 章号 -> 标题
sec_of_chap = {}   # 章号 -> set(小节号)
chap_order = []

for part in sorted(os.listdir(BOOK)):
    pdir = os.path.join(BOOK, part)
    if not os.path.isdir(pdir):
        continue
    for f in sorted(os.listdir(pdir)):
        if not f.endswith(".md"):
            continue
        raw = io_text = open(os.path.join(pdir, f), encoding="utf-8").read()
        m = re.search(r"^#\s+第\s*(\d+)\s*章\s*(.+)$", raw, re.M)
        if not m:
            continue
        n = int(m.group(1))
        chap_titles[n] = m.group(2).strip()
        chap_order.append(n)
        secs = set()
        for h in re.findall(r"^##\s+(\d+)\.(\d+)", raw, re.M):
            if int(h[0]) == n:
                secs.add(int(h[1]))
        sec_of_chap[n] = secs

problems = []
for part in sorted(os.listdir(BOOK)):
    pdir = os.path.join(BOOK, part)
    if not os.path.isdir(pdir):
        continue
    for f in sorted(os.listdir(pdir)):
        if not f.endswith(".md"):
            continue
        path = os.path.join(pdir, f)
        raw = open(path, encoding="utf-8").read()
        body = re.sub(r"(?ms)^~~~.*?^~~~\s*$", "", raw)
        body = re.sub(r"(?ms)^" + re.escape(chr(96)*3) + r".*?^" + re.escape(chr(96)*3) + r"\s*$", "", body)
        for m in re.finditer(r"第\s*(\d+)\.(\d+)\s*节", body):
            c, s = int(m.group(1)), int(m.group(2))
            if c not in chap_titles:
                problems.append("%s -> 第 %d.%d 节（章 %d 不存在）" % (f, c, s, c))
            elif s not in sec_of_chap.get(c, set()):
                problems.append("%s -> 第 %d.%d 节（该章无 %d.%d，实际小节：%s）"
                                % (f, c, s, c, s, sorted(sec_of_chap.get(c, set()))))
        for m in re.finditer(r"第\s*(\d+)\s*章", body):
            c = int(m.group(1))
            if c not in chap_titles and c != 0:
                problems.append("%s -> 第 %d 章（不存在）" % (f, c))

print("章节号范围:", min(chap_titles), "-", max(chap_titles), " 共", len(chap_titles), "章")
print("交叉引用问题:", len(problems))
seen = set()
for p in problems:
    if p not in seen:
        seen.add(p)
        print("  - " + p)
