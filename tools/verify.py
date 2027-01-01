# -*- coding: utf-8 -*-
"""全书自检脚本：结构、图片引用、代码块语言、编号、篇幅、emoji。

用法:
    .venv/Scripts/python tools/verify.py
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK = os.path.join(ROOT, "book")
IMG = os.path.join(BOOK, "images")

TICK = chr(96)
F3 = TICK * 3
FENCE_RE = re.compile(r"(?ms)^(?:" + re.escape(F3) + r"|~~~).*?^(?:" + re.escape(F3) + r"|~~~)[ \t]*$", re.M)
OPEN_RE = re.compile(r"(?m)^(?:" + re.escape(F3) + r"|~~~)([^\n]*)$")

EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F\u2190-\u21FF\u2B00-\u2BFF]")
ALLOW = set("←→↑↓⇒⟶─—…·×≥≤≠±∓∈∉⊂∪∩∅→↔")


def is_emoji(ch):
    if ch in ALLOW:
        return False
    return bool(EMOJI.match(ch))


def cn_chars(text):
    return sum(1 for ch in text if "\u4e00" <= ch <= "\u9fff")


def strip_fences(text):
    return FENCE_RE.sub("", text)


def check(path):
    name = os.path.basename(path)
    issues = []
    with open(path, encoding="utf-8") as f:
        raw = f.read()

    body = strip_fences(raw)

    m = re.search(r"^#\s+第\s*(\d+)\s*章\s*(.+)$", raw, re.M)
    chap = None
    if not m:
        issues.append("缺少一级标题「# 第 N 章 ...」")
    else:
        chap = int(m.group(1))

    if "## 本章小结" not in raw:
        issues.append("缺少 ## 本章小结")
    if "## 动手实践" not in raw:
        issues.append("缺少 ## 动手实践")

    if chap is not None:
        for h in re.findall(r"^##\s+(\d+)\.(\d+)", body, re.M):
            if int(h[0]) != chap:
                issues.append("小节编号 %s.%s 与章号 %d 不一致" % (h[0], h[1], chap))
                break

    for ref in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", raw):
        if ref.startswith("http"):
            continue
        p = os.path.normpath(os.path.join(os.path.dirname(path), ref))
        if not os.path.isfile(p):
            issues.append("图片缺失: %s" % ref)

    in_fence = False
    for line in raw.splitlines():
        if line.startswith(F3) or line.startswith("~~~"):
            if not in_fence:
                info = line[3:].strip()
                if not info:
                    issues.append("代码块缺少语言标注")
                in_fence = True
            else:
                in_fence = False

    found = set(ch for ch in raw if is_emoji(ch))
    if found:
        issues.append("包含 emoji: %s" % " ".join(sorted(found)))

    n = cn_chars(body)
    return name, chap, n, issues


def main():
    rows = []
    total_issues = 0
    for part in sorted(os.listdir(BOOK)):
        pdir = os.path.join(BOOK, part)
        if not os.path.isdir(pdir):
            continue
        for f in sorted(os.listdir(pdir)):
            if not f.endswith(".md"):
                continue
            name, chap, n, issues = check(os.path.join(pdir, f))
            rows.append((part, name, chap, n, issues))
            total_issues += len(issues)

    print("%-16s %-40s %4s %7s" % ("目录", "文件", "章", "中文字数"))
    print("-" * 80)
    for part, name, chap, n, issues in rows:
        flag = "" if not issues else "   <%d 处问题>" % len(issues)
        print("%-16s %-40s %4s %7d%s" % (part, name[:38], chap if chap else "-", n, flag))
        for it in issues:
            print("      - " + it)
    print("-" * 80)
    print("章节数: %d   中文字数合计: %d   问题合计: %d"
          % (len(rows), sum(r[3] for r in rows), total_issues))

    used = set()
    for part, name, chap, n, issues in rows:
        with open(os.path.join(BOOK, part, name), encoding="utf-8") as f:
            raw = f.read()
        for ref in re.findall(r"!\[[^\]]*\]\(\.\./images/([^)]+)\)", raw):
            used.add(ref)
    allimg = set(f for f in os.listdir(IMG) if f.endswith(".svg"))
    print("图示: 共 %d 张, 被引用 %d 张, 未被引用: %s"
          % (len(allimg), len(used), ", ".join(sorted(allimg - used)) or "无"))


if __name__ == "__main__":
    main()
