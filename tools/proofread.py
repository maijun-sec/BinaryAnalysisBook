# -*- coding: utf-8 -*-
"""全书机器校对扫描：错别字词典、标点、术语一致性、Markdown 结构缺陷。

只报高置信问题；语义层问题交由人工通读校对。

用法:
    .venv/Scripts/python tools/proofread.py --out pdf/proofread.txt
"""
import argparse
import json
import os
import re
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK = os.path.join(ROOT, "book")
CJK = r"一-龥"

TYPOS = [
    ("己经", "已经"), ("分辩", "分辨"), ("按装", "安装"), ("做为", "作为"),
    ("需然", "虽然"), ("既使", "即使"), ("即然", "既然"),
    ("迫不急待", "迫不及待"), ("不径而走", "不胫而走"),
    ("一如继往", "一如既往"), ("布署", "部署"), ("复盖", "覆盖"),
    ("名符其实", "名副其实"), ("按步就班", "按部就班"),
    ("变本加利", "变本加厉"), ("甘败下风", "甘拜下风"),
    ("相形见拙", "相形见绌"), ("莫明其妙", "莫名其妙"),
    ("声名狼籍", "声名狼藉"), ("再接再励", "再接再厉"),
    ("记忆尤新", "记忆犹新"), ("急燥", "急躁"), ("痉孪", "痉挛"),
    ("渡假", "度假"), ("曼延", "蔓延"), ("座标", "坐标"),
    ("坐位", "座位"), ("陷井", "陷阱"), ("身分", "身份"),
    ("凭添", "平添"), ("出奇不意", "出其不意"),
    ("谈笑风声", "谈笑风生"), ("走头无路", "走投无路"),
    ("循私舞弊", "徇私舞弊"), ("煅炼", "锻炼"), ("姿式", "姿势"),
    ("座落", "坐落"), ("浇铸", "浇铸"), ("帐号", "账号"),
    ("帐户", "账户"), ("沤心沥血", "呕心沥血"),
    ("负苞戴笠", "负薪戴笠"), ("各行其事", "各行其是"),
    ("一诺千斤", "一诺千金"), ("精兵减政", "精兵简政"),
    ("克不容缓", "刻不容缓"), ("震憾", "震撼"), ("破斧沉舟", "破釜沉舟"),
    ("卷土从来", "卷土重来"), ("针贬", "针砭"),
    ("振聋发聩", "震聋发聩"), ("计日程功", "计日成章"),
    ("曲突徙薪", "曲突徙薪"), ("不打自招", "不打自招"),
    ("一诺", "一诺"), ("委琐", "繁琐"), ("密ág", "密"),
]

# 语义层需人工判断的高频可疑写法（只统计次数，不逐行报）
CONTEXT_COUNTS = [
    ("登陆", "登录"), ("反应", "反映"), ("截止", "截至"),
    ("以致", "以至"), ("其它", "其他"), ("帐户/帐号", "账户/账号"),
    ("堆栈", "栈"), ("象素/图象", "像素/图像"), ("缓存", "缓冲区"),
    ("内存泄露", "内存泄漏"), ("地址泄露", "地址泄漏"),
]

TERM_GROUPS = [
    ("ELF", [r"ELF", r"elf"]),
    ("GDB", [r"GDB", r"gdb", r"Gdb"]),
    ("ROP", [r"ROP", r"rop"]),
    ("GOT", [r"GOT", r"got"]),
    ("PLT", [r"PLT", r"plt"]),
    ("PIE", [r"PIE", r"pie"]),
    ("ASLR", [r"ASLR", r"aslr"]),
    ("libc", [r"libc", r"Libc"]),
    ("pwntools", [r"pwntools", r"Pwntools", r"PwnTools"]),
    ("one_gadget", [r"one_gadget", r"one-gadget", r"onegadget"]),
    ("ret2libc", [r"ret2libc", r"ret2Libc"]),
    ("ret2plt", [r"ret2plt", r"ret2PLT"]),
    ("SROP", [r"SROP", r"srop"]),
    ("canary", [r"canary", r"Canary"]),
    ("ASan", [r"ASan", r"asan"]),
    ("UBSan", [r"UBSan", r"ubsan"]),
    ("MSan", [r"MSan", r"msan"]),
    ("AFL++", [r"AFL++", r"afl++"]),
    ("libFuzzer", [r"libFuzzer", r"libfuzzer"]),
    ("pwndbg", [r"pwndbg", r"Pwndbg", r"PwnDbg"]),
    ("栈帧", [r"栈帧", r"堆栈帧", r"堆栈框架"]),
    ("栈保护", [r"栈保护", r"canary"]),
    ("加载器", [r"加载器", r"装载器"]),
    ("链接器", [r"链接器", r"连接器"]),
    ("内存泄漏", [r"内存泄漏", r"内存泄露"]),
    ("地址泄漏", [r"地址泄漏", r"地址泄露"]),
    ("缓冲区溢出", [r"缓冲区溢出", r"缓存溢出"]),
    ("竞态条件", [r"竞态条件", r"条件竞争", r"竞争条件"]),
    ("ROP链", [r"ROP ?链", r"Rop ?链", r"rop ?链"]),
    ("gadget", [r"gadget", r"Gadget"]),
    ("入栈/压栈", [r"入栈", r"压栈"]),
    ("出栈/弹栈", [r"出栈", r"弹栈"]),
    ("函数调用约定", [r"调用约定", r"calling convention"]),
    ("返回值", [r"返回值", r"回传值"]),
    ("参数", [r"参数", r"引数"]),
    ("调试信息", [r"调试信息", r"除错资讯"]),
    ("内存布局", [r"内存布局", r"记忆体布局"]),
    ("链接期", [r"链接期", r"连结期"]),
    ("装载器/加载器", [r"装载器", r"加载器"]),
    ("系统调用", [r"系统调用", r"系统呼叫"]),
    ("寄存器", [r"寄存器", r"暂存器"]),
    ("文件描述符", [r"文件描述符", r"文件描述字"]),
]

# 合法叠词白名单
LEGIT_DUP = set(
    "刚渐慢悄轻静恰仅偏常往层步点滴天年声重连多高低小好明真一种件条行次遍家户人处时分秒"
    "帧默暗偷匆缓深稍略微阵阵字句事事纷纷滔滔泛泛历历脉脉头头空空默默紧紧渐渐"
    "往往对影影绰绰"
)


def mask_inline(text):
    """行内代码整体替换为一个非中文非空白的占位符，避免误判空格。"""
    out, i, n, in_code = [], 0, len(text), False
    while i < n:
        c = text[i]
        if c == "`":
            in_code = not in_code
            out.append("\uE000")
        elif in_code:
            out.append("\uE000")
        else:
            out.append(c)
        i += 1
    return "".join(out)


def fence_states(lines):
    states, inside, marker = [], False, None
    for ln in lines:
        m = re.match(r"^\s*(```+|~~~+)", ln)
        if m:
            tok = m.group(1)
            if not inside:
                inside, marker = True, tok[0]
                states.append(True)
                continue
            if tok[0] == marker:
                inside, marker = False, None
                states.append(True)
                continue
        states.append(inside)
    return states


def fence_balance(lines):
    """返回未闭合的围栏（python-markdown 要求成对，否则后续正文会被吞进代码块）。"""
    issues = []
    stack = []
    for i, ln in enumerate(lines, 1):
        m = re.match(r"^(\s*)(`{3,}|~{3,})(.*)$", ln)
        if not m:
            continue
        tok, rest = m.group(2), m.group(3)
        if stack and stack[-1][1][0] == tok[0] and len(tok) >= len(stack[-1][1]) and rest.strip() == "":
            stack.pop()
        else:
            stack.append((i, tok))
    for i, tok in stack:
        issues.append((i, "围栏未闭合", "缺少结束标记，代码块会吞掉后续正文", tok))
    return issues


def is_prose(ln):
    s = ln.strip()
    if not s:
        return False
    if re.match(r"^(#{1,6}\s|[-*+]\s|\d+\.\s|>\s*\||\||!\[|\[)", s):
        return False
    return True


def scan_file(path, rel):
    findings = []
    lines = open(path, encoding="utf-8").read().splitlines()
    codes = fence_states(lines)
    dup_lines = defaultdict(list)

    for idx, kind, snip, fix in fence_balance(lines):
        findings.append((idx, kind, snip[:78], fix))

    for idx, ln in enumerate(lines, 1):
        if codes[idx - 1]:
            continue
        m = mask_inline(ln)
        prose = is_prose(ln)
        s = ln.strip()

        for wrong, right in TYPOS:
            if wrong == right:
                continue
            if wrong in m:
                findings.append((idx, "错别字", s[:78], "%s → %s" % (wrong, right)))
        if prose:
            for mm in re.finditer(r"([%s])\1" % CJK, m):
                ch = mm.group(1)
                if ch in LEGIT_DUP:
                    continue
                findings.append((idx, "重复字", s[:78], "疑似重复的「%s」" % ch))
            for mm in re.finditer(r"[%s][,;:!?]|[,;:!?][%s]" % (CJK, CJK), m):
                findings.append((idx, "半角标点", s[:78], "改全角：%s" % mm.group(0)))
            for mm in re.finditer(r"[，。；：！？、）】》”] +\S", m):
                findings.append((idx, "标点后空格", s[:78], "删除标点后的空格"))
                break
            for mm in re.finditer(r"[%s] +[%s]" % (CJK, CJK), m):
                findings.append((idx, "中文间空格", s[:78], "删除中文之间的空格：%s" % mm.group(0)))
                break
            for mm in re.finditer(r"(?<=[0-9])(?=[%s])|(?<=[%s])(?=[0-9A-Za-z])" % (CJK, CJK), m):
                findings.append((idx, "中英文间距", s[:78], "补空格：%s" % mm.group(0)))
                break
            for mm in re.finditer(r"，，|。。|；；|：：|！！|？？|、、", m):
                findings.append((idx, "连续标点", s[:78], "删除重复标点"))
                break
        if re.search(r"（\s*）", m):
            findings.append((idx, "空括号", s[:78], "删除空括号或补内容"))
        if m.count("「") != m.count("」"):
            findings.append((idx, "引号不成对", s[:78], "检查「」配对"))
        if ln.count("`") % 2 == 1:
            findings.append((idx, "反引号不成对", s[:78], "检查行内代码反引号"))
        if re.search(r"TODO|FIXME|XXX|\?\?\?", m):
            findings.append((idx, "占位符", s[:78], "移除占位符"))
        if ln != ln.rstrip() and s:
            findings.append((idx, "行尾空格", s[:60], "删除行尾空格"))
        if len(s) >= 12 and not s.startswith("|"):
            dup_lines[s].append(idx)

    # 表格列数一致性（按相邻行分组）
    rows = [(i, l.strip()) for i, l in enumerate(lines, 1)
            if (not codes[i - 1]) and l.strip().startswith("|") and l.strip().endswith("|")]
    groups, cur, prev = [], [], None
    for i, t in rows:
        if prev is not None and i != prev + 1:
            groups.append(cur)
            cur = []
        cur.append((i, t))
        prev = i
    if cur:
        groups.append(cur)
    for g in groups:
        if len(g) < 2:
            continue
        cc = defaultdict(list)
        for i, t in g:
            cc[len(t.strip("|").split("|"))].append(i)
        if len(cc) > 1:
            for i, t in g:
                findings.append((i, "表格列数", t[:78], "该表列数不一致 %s" % sorted(cc.items())))

    for s, idxs in dup_lines.items():
        if len(idxs) > 1:
            findings.append((idxs[0], "重复行", s[:78], "重复出现于 %s" % idxs))

    prev_lv = 0
    for idx, ln in enumerate(lines, 1):
        if codes[idx - 1]:
            continue
        mm = re.match(r"^(#{1,6})\s+S", ln)
        if mm:
            lv = len(mm.group(1))
            if prev_lv and lv > prev_lv + 1:
                findings.append((idx, "标题跳级", ln.strip()[:78], "h%d → h%d" % (prev_lv, lv)))
            prev_lv = lv
    return findings


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    args = ap.parse_args()

    files = []
    for dirpath, dirnames, filenames in os.walk(BOOK):
        dirnames[:] = [d for d in dirnames if d not in ("images", "__pycache__")]
        for fn in sorted(filenames):
            if fn.endswith(".md"):
                files.append(os.path.join(dirpath, fn))
    files.sort()

    lines_out = []
    total = 0
    per_file = {}
    for p in files:
        rel = os.path.relpath(p, ROOT).replace("\\", "/")
        if rel in ("book/README.md", "book/SUMMARY.md"):
            continue
        f = scan_file(p, rel)
        if f:
            per_file[rel] = f
            total += len(f)
            lines_out.append("=== %s  (%d 处)" % (rel, len(f)))
            for idx, kind, snip, fix in f:
                lines_out.append("  L%-4d %-10s %s | %s" % (idx, kind, snip, fix))
    lines_out.append("")
    lines_out.append("命中合计：%d 处（章节文件 %d 个）" % (total, len(per_file)))

    lines_out.append("")
    lines_out.append("=== 术语写法不一致（需人工确认口径） ===")
    texts = [open(p, encoding="utf-8").read() for p in files]
    for name, pats in TERM_GROUPS:
        used = []
        for pat in pats:
            n = sum(len(re.findall(pat, t)) for t in texts)
            if n:
                used.append("%s×%d" % (pat, n))
        if len(used) > 1:
            lines_out.append("  %-16s %s" % (name, ", ".join(used)))

    lines_out.append("")
    lines_out.append("=== 语义层可疑写法出现次数（人工通读时重点看） ===")
    for pat, hint in CONTEXT_COUNTS:
        n = sum(len(re.findall(pat, t)) for t in texts)
        if n:
            lines_out.append("  %-12s 出现 %d 次 → 建议口径：%s" % (pat, n, hint))

    text = "\n".join(lines_out)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(text + "\n")
        print("报告已写入 %s" % args.out)
    print(text)


if __name__ == "__main__":
    main()
