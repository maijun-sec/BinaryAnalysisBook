# -*- coding: utf-8 -*-
"""第二部分图示生成器"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import Canvas, C, MONO

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "book", "images")
os.makedirs(OUT, exist_ok=True)
def p(n): return os.path.join(OUT, n)


def d10():
    c = Canvas(960, 620, title="漏洞分类全景")
    c.title("二进制漏洞分类：按内存位置与缺陷类型两个维度", y=34, size=18)
    c.caption(480, 58, "同一个根因往往同时落在两个维度上，例如 UAF 是「堆上 + 生命周期错误」", size=12)

    c.box(330, 84, 300, 54, "内存安全缺陷", sub="Memory Safety Vulnerability",
          fill=C["slatebg"], stroke=C["slate"], size=15.5, radius=10)

    c.label(230, 180, "按内存位置", size=14, weight="700")
    c.label(560, 180, "按缺陷类型", size=14, weight="700")

    left = [
        ("栈 Stack", "栈缓冲区溢出\n栈上数组越界\n返回地址/指针被覆盖", C["redbg"], C["red"]),
        ("堆 Heap", "UAF / 悬垂指针\nDouble Free\n堆元数据破坏", C["amberbg"], C["amber"]),
        ("数据段 Data", "全局数组越界\n未初始化变量\n.got 覆写", C["tealbg"], C["teal"]),
        ("逻辑 Logic", "整数溢出/截断\n检查逻辑绕过\n竞态条件", C["bluebg"], C["blue"]),
    ]
    right = [
        ("越界访问 OOB", "读写超出合法边界", C["red"]),
        ("对象生命周期", "UAF / DUP / double free", C["amber"]),
        ("整数问题", "溢出、回绕、截断、符号混淆", C["blue"]),
        ("格式化字符串", "printf(user_input)", C["purple"]),
        ("指针失效", "空指针解引用、野指针", C["pink"]),
        ("信息泄露", "未初始化内存、栈残留", C["teal"]),
    ]
    y = 202
    for name, desc, bg, fg in left:
        c.box(60, y, 300, 74, name, sub=desc, fill=bg, stroke=fg, size=14, radius=9)
        c.arrow(360, y + 37, 330 - 2, 111, color=C["line"], sw=1.2, lsize=0)
        y += 86
    y = 202
    for name, desc, fg in right:
        c.box(600, y, 320, 50, name, sub=desc, fill="#ffffff", stroke=fg, size=13, radius=8)
        c.arrow(600 - 2, y + 25, 632, 111, color=C["line"], sw=1.2, lsize=0)
        y += 58

    c.note(60, 552, 860, [
        "读越界：往往泄露信息（栈地址、libc 地址、canary），是攻击链的第一步。",
        "写越界：往往能破坏控制数据（返回地址、堆元数据、函数指针），直接破坏控制流。",
        "逻辑缺陷：本身不越界，但会绕过长度/权限校验，最终仍导向越界或任意读写。",
    ], kind="info", size=11.5)
    c.save(p("10-vuln-taxonomy.svg"))


def d11():
    c = Canvas(960, 620, title="栈缓冲区溢出")
    c.title("栈缓冲区溢出：一次输入如何覆盖返回地址", y=34, size=18)

    c.label(250, 92, "正常情况", size=14, weight="700", anchor="middle")
    c.label(700, 92, "溢出的情况", size=14, weight="700", anchor="middle")

    x, w = 90, 320
    y = 108
    good = [
        ("返回地址 0x401256", "", 34, C["redbg"], C["red"]),
        ("保存的 rbp", "", 30, C["purplebg"], C["purple"]),
        ("buf[64]", "合法数据 + \\0", 62, C["bluebg"], C["blue"]),
        ("rsp", "", 30, C["amberbg"], C["amber"]),
    ]
    for name, sub, hh, bg, fg in good:
        c.box(x, y, w, hh, name, sub=sub or None, fill=bg, stroke=fg, size=12.5, radius=7)
        y += hh + 6

    x2 = 540
    y = 108
    bad = [
        ("返回地址 0x41414141", "被 'A' 覆盖", 34, C["redbg"], C["red"]),
        ("保存的 rbp 0x41414141", "被 'A' 覆盖", 30, C["purplebg"], C["purple"]),
        ("buf[64]", "被 'A' 填满", 62, C["bluebg"], C["blue"]),
        ("rsp", "", 30, C["amberbg"], C["amber"]),
    ]
    for name, sub, hh, bg, fg in bad:
        c.box(x2, y, w, hh, name, sub=sub or None, fill=bg, stroke=fg, size=12.5, radius=7)
        y += hh + 6

    c.arrow(250, 268, 250, 290, color=C["blue"], sw=1.6, lsize=0)
    c.text(250, 310, "read(0, buf, 1024)", size=11.5, family=MONO, fill=C["blue"])
    c.arrow(700, 268, 700, 290, color=C["red"], sw=1.6, lsize=0)
    c.text(700, 310, "read(0, buf, 1024)", size=11.5, family=MONO, fill=C["red"])

    c.text(250, 342, "栈顶向下写：buf → saved rbp → 返回地址", size=11.8, fill=C["muted"])
    c.text(700, 342, "写入顺序由低地址向高地址推进", size=11.8, fill=C["muted"])

    c.codeblock(60, 366, 840, [
        "// vuln.c —— 典型的栈缓冲区溢出",
        "void vulnerable() {",
        "    char buf[64];",
        "    read(0, buf, 1024);   // 长度校验缺失，一次读 1024 字节进 64 字节缓冲区",
        "}",
    ], size=12.5, lh=19, title="漏洞代码")

    c.note(60, 500, 840, [
        "关键要素：① 缓冲区大小 64；② 写入长度 1024；③ 两者之间没有边界检查。",
        "编译器生成的栈帧在 buf 之上依次是 saved rbp 与返回地址，按低地址→高地址排列，",
        "所以从 buf 开始的连续写入会依次覆盖它们。",
        "启用了 Stack Canary 时，canary 位于 saved rbp 之前，返回前会校验，溢出直接 __stack_chk_fail 崩溃。",
    ], kind="danger", size=11.5)
    c.save(p("11-stack-overflow.svg"))


def d12():
    c = Canvas(960, 640, title="glibc 堆 chunk 结构")
    c.title("glibc 堆：chunk 结构与 bin 分类", y=34, size=18)

    c.label(60, 92, "一个 64 位 chunk 的内存布局", size=14, weight="700", anchor="start")
    x, w = 60, 700
    y = 106
    fields = [
        ("prev_size", 90, C["slatebg"], C["slate"], "前一个 chunk 的大小\n（空闲时才有效）"),
        ("size", 90, C["bluebg"], C["blue"], "本 chunk 大小\n低 3 位是标志位"),
        ("fd", 78, C["amberbg"], C["amber"], "前向指针\n空闲时指向下一个空闲块"),
        ("bk", 78, C["amberbg"], C["amber"], "后向指针\n空闲时指向上一个空闲块"),
        ("user data", 150, C["greenbg"], C["green"], "交给用户的那部分内存\nmalloc 返回的指针指向这里"),
    ]
    cx = x
    for name, ww, bg, fg, desc in fields:
        c.box(cx, y, ww, 52, name, fill=bg, stroke=fg, size=12.5, family=MONO)
        c.text(cx + ww / 2, y + 78, desc, size=10.8, fill=C["muted"])
        cx += ww
    c.text(x, 208, "← 16 字节 chunk 头部（malloc_chunk）", size=11.5, anchor="start", fill=C["muted"])

    c.panel(60, 232, 700, 150, "size 字段低 3 位标志")
    flags = [
        ["PREV_INUSE", "前一个 chunk 正在使用中（prev_size 才有效）"],
        ["IS_MMAPPED", "该 chunk 由 mmap 直接分配（较大内存）"],
        ["NON_MAIN_ARENA", "该 chunk 属于非主 arena（线程私有堆）"],
    ]
    c.table(76, 258, 668, [170, 498], flags, head=["标志位", "含义"], size=11.5, rowh=24, mono_cols=(0,))

    c.panel(60, 400, 700, 130, "free() 之后：user data 被复用为链表指针")
    c.codeblock(76, 428, 668, [
        "free(p):   chunk->fd = tcache_head;   // tcache 下一步",
        "            chunk->bk = NULL;",
        "            chunk->size |= PREV_INUSE;",
    ], size=12, lh=18)

    # 右侧 bin 说明
    ax = 790
    bins = [
        ("tcache", "每线程最多 7 个小块，链表单指针\n—— 现代 glibc 的头号攻击目标"),
        ("fastbin", "≤ 0x80 的小块，LIFO 链表\n—— fastbin dup 经典场景"),
        ("unsorted bin", "剩余大小无法精确匹配的 chunk\n—— 泄露 libc 常用"),
        ("small/large bin", "按大小排序的双向链表\n—— 合并、拆分逻辑复杂"),
    ]
    yy = 100
    for name, desc in bins:
        c.label(ax, yy, name, size=12.5, weight="700", fill=C["ink"])
        c.text(ax, yy + 18, desc, size=11.2, anchor="start", fill=C["muted"])
        yy += 20 + 18 * (1 + desc.count("\n"))
    c.save(p("12-heap-chunk.svg"))


def d13():
    c = Canvas(960, 640, title="对象生命周期与内存错误")
    c.title("一份内存的三种典型生命周期事故", y=34, size=18)

    def timeline(y, title, color, steps, marks):
        c.label(40, y, title, size=14, weight="700", anchor="start", fill=color)
        x = 60
        for i, s in enumerate(steps):
            bg = C["redbg"] if i in marks else C["slatebg"]
            fg = C["red"] if i in marks else C["slate"]
            c.box(x, y + 14, 130, 54, s, fill=bg, stroke=fg, size=12.5, radius=8)
            if i < len(steps) - 1:
                c.arrow(x + 132, y + 41, x + 148, y + 41, color=C["line"], sw=1.4, lsize=0)
            x += 150
        return y + 80

    y = 88
    y = timeline(y, "① Use-After-Free（释放后使用）", C["red"],
                 ["p = malloc()", "free(p)", "use(*p)", "malloc() → 复用该块"],
                 [2])
    c.text(60, y - 4, "释放后内存仍被引用；重新分配后旧指针指向新对象，读写即造成类型混淆。",
           size=11.8, anchor="start", fill=C["muted"])

    y = timeline(y + 24, "② Double Free（重复释放）", C["amber"],
                 ["p = malloc()", "free(p)", "free(p) 再次", "堆元数据被破坏"],
                 [2])
    c.text(60, y - 4, "同一个 chunk 被两次送回 bin，链表自环/交叉，glibc 会检测并 abort。",
           size=11.8, anchor="start", fill=C["muted"])

    y = timeline(y + 24, "③ 悬垂指针 / Double Free 变体 DUP", C["purple"],
                 ["p = malloc()", "q = p", "free(p)", "q 仍然有效 → DUP"],
                 [2])
    c.text(60, y - 4, "同一块内存有两个有效指针，free(q) 后 p 又变悬垂，是 UAF 与 double free 的混合体。",
           size=11.8, anchor="start", fill=C["muted"])

    c.note(40, 372, 880, [
        "共同点：内存的生命周期管理与「指针是否仍然有效」脱节。",
        "成因通常是「按值传递指针」「异常路径未释放」「容器删除元素后未置空」「引用计数写错」。",
        "危害：泄露堆数据、破坏堆元数据、进一步任意读写、拿下 libc 地址。",
    ], kind="danger", size=11.5)

    c.codeblock(40, 470, 880, [
        "// 典型触发场景：删除元素后仍使用其指针",
        "struct Node *n = list->head;      // n 指向堆上的节点",
        "free(n->data);",
        "free(n);                           // n 已经是悬垂指针",
        "printf(\"%s\\n\", n->data);          // UAF：读取已释放内存",
        "",
        "// 更隐蔽的：循环中按值遍历并 free",
        "for (i = 0; i < len; i++) free(items[i]);   // items[i] 可能已被释放",
    ], size=12, lh=18, title="常见触发代码")
    c.save(p("13-object-lifecycle.svg"))


def d14():
    c = Canvas(960, 600, title="整数溢出与截断")
    c.title("整数溢出、回绕与截断：越界的根源", y=34, size=18)

    c.label(50, 96, "① 无符号回绕（Unsigned Wraparound）", size=14, weight="700", anchor="start")
    c.codeblock(50, 110, 420, [
        "size_t n = 0x100000000;   // 2^32",
        "size_t total = n * 4;     // 回绕成 0！",
        "buf = malloc(total);      // 只申请 0 字节",
        "memcpy(buf, src, n);      // 写入 4GB → 堆溢出",
    ], size=12, lh=18)
    c.label(500, 96, "② 有符号溢出（未定义行为）", size=14, weight="700", anchor="start")
    c.codeblock(500, 110, 410, [
        "int a = 0x7fffffff;",
        "int b = a + 1;            // UB：编译器可假定不溢出",
        "// 优化后可能直接返回 a，校验形同虚设",
    ], size=12, lh=18)

    c.label(50, 250, "③ 截断（Truncation）", size=14, weight="700", anchor="start")
    c.codeblock(50, 264, 420, [
        "// 64 位长度被塞进 32 位字段",
        "uint64_t len = 0x100000010ULL;",
        "uint32_t l32 = (uint32_t)len;  // = 0x10，校验通过",
        "memcpy(dst, src, l32);        // 但别处仍按 len 处理",
    ], size=12, lh=18)
    c.label(500, 250, "④ 符号/无符号混淆", size=14, weight="700", anchor="start")
    c.codeblock(500, 264, 410, [
        "int n = -1;",
        "if (n > 0) { ... }            // 不成立",
        "if ((unsigned)n > 0) { ... }  // 成立！-1 变成巨大正数",
    ], size=12, lh=18)

    c.label(50, 410, "⑤ 典型「校验—使用」不一致", size=14, weight="700", anchor="start")
    c.panel(50, 424, 860, 92, "校验时用一个类型，实际使用时换了另一个类型")
    c.codeblock(66, 446, 828, [
        "if (len <= sizeof(buf)) { ... }      // len 为 int，sizeof 为 size_t(unsigned)",
        "memcpy(buf, data, len);              // len<0 时变成巨大的 size_t → 溢出",
    ], size=12, lh=18)

    c.note(50, 534, 860, [
        "防御要点：长度计算全程使用 size_t 并检查乘法溢出；"
        "校验用与使用完全相同的类型；必要时用 __builtin_add_overflow / __int128 中间结果。",
    ], kind="ok", size=11.5)
    c.save(p("14-integer-overflow.svg"))


def d15():
    c = Canvas(960, 600, title="数组越界与 off-by-one")
    c.title("数组越界与 off-by-one：边界在哪里？", y=34, size=18)

    c.label(50, 96, "合法区间与越界一格", size=14, weight="700", anchor="start")
    x, y, cell = 50, 110, 74
    for i in range(6):
        if i < 4:
            c.box(x + i * cell, y, cell - 6, 50, "buf[%d]" % i, fill=C["greenbg"], stroke=C["green"], size=12)
        else:
            c.box(x + i * cell, y, cell - 6, 50, "越界" if i == 4 else "越界",
                  fill=C["redbg"], stroke=C["red"], size=12)
    c.text(x, y + 66, "合法：buf[0] ~ buf[3]      越界：buf[4]（off-by-one）及以上",
           size=11.8, anchor="start", fill=C["muted"])

    c.label(50, 210, "off-by-one 的两种后果", size=14, weight="700", anchor="start")
    c.box(50, 224, 410, 150, "写越界一字节", sub=(
        "strcpy / memcpy 多写一个字节\n"
        "→ 覆盖相邻对象的最低字节\n"
        "→ 堆上：破坏下一个 chunk 的 size\n"
        "→ 栈上：破坏局部变量或 canary 低位"),
        fill=C["redbg"], stroke=C["red"], size=14, radius=9)
    c.box(490, 224, 410, 150, "读越界一字节", sub=(
        "buf[len-1] 误写成 buf[len]\n"
        "→ 读到相邻对象的首字节\n"
        "→ 泄露栈地址 / 堆指针 / canary\n"
        "→ 常被用来绕过 canary"),
        fill=C["amberbg"], stroke=C["amber"], size=14, radius=9)

    c.codeblock(50, 396, 850, [
        "// off-by-one 读：泄露 canary 低字节，为后续溢出做准备",
        "char buf[32];",
        "read(0, buf, 32);",
        "for (int i = 31; i < 33; i++) putchar(buf[i]);   // 读到 buf[32]，即 canary 低字节",
    ], size=12, lh=18, title="经典 off-by-one 读示例")

    c.note(50, 500, 850, [
        "判断一个「疑似越界」是不是 off-by-one：看读写长度与缓冲区声明长度之差是不是恰好 1。",
        "读越界常用于信息泄露，写越界常用于破坏元数据，两者都能接进同一条利用链。",
    ], kind="info", size=11.5)
    c.save(p("15-oob-offbyone.svg"))


def d16():
    c = Canvas(960, 640, title="格式化字符串漏洞")
    c.title("格式化字符串漏洞：printf 把你的输入当成了格式", y=34, size=18)

    c.codeblock(40, 76, 420, [
        "// 安全写法",
        "printf(\"%s\", user_input);   // 格式串固定",
        "",
        "// 危险写法",
        "printf(user_input);          // 格式串被控制",
    ], size=12.5, lh=20, title="一行之差")

    c.label(500, 92, "格式串里能放什么", size=14, weight="700", anchor="start")
    fmts = [
        ["%p / %x", "以十六进制打印栈上的参数值", "信息泄露"],
        ["%s", "把参数当作指针并解引用成字符串", "任意读"],
        ["%d / %u", "按整数打印", "信息泄露"],
        ["%n", "把已打印字符数写入参数指向的地址", "任意写"],
        ["%hn / %hhn", "写入 2 字节 / 1 字节", "任意写的精细控制"],
    ]
    c.table(500, 106, 420, [96, 218, 106], fmts, head=["格式", "行为", "能力"], size=11.5, rowh=24,
            mono_cols=(0,))

    c.label(40, 210, "参数从哪里来：x86-64 变参调用", size=14, weight="700", anchor="start")
    c.panel(40, 224, 880, 150, "printf 的可变参数从寄存器 + 栈上依次取")
    c.text(60, 268, "寄存器：rdi(格式串)  rsi  rdx  rcx  r8  r9", size=13, anchor="start",
           family=MONO, fill=C["blue"])
    c.text(60, 298, "栈上：   之后依次是 printf 栈帧里的返回地址、saved rbp、局部变量……",
           size=13, anchor="start", family=MONO, fill=C["purple"])
    c.text(60, 328, "所以 %1$x 取 rsi，%6$x 取 r9，%7$x 开始进入栈帧（可以拿到 canary！）",
           size=13, anchor="start", family=MONO, fill=C["ink"])
    c.text(60, 356, "→ 偏移量是逐个试出来的，不同编译选项下会变，用 pwntools fmtstr_payload 自动定位",
           size=11.8, anchor="start", fill=C["muted"])

    c.note(40, 394, 880, [
        "利用面：① 用 %p/%x 逐个探测栈上内容，泄露 canary、libc 地址、栈地址；",
        "② 用 %n/%hn/%hhn 把指定字长写入指定地址（通常先泄露 GOT 表项地址，再用它换任意写）。",
        "现代 glibc 对 %n 的处理加了限制（不再直接输出），但任意读写能力依然成立。",
    ], kind="danger", size=11.5)

    c.codeblock(40, 496, 880, [
        "$ ./vuln AAAA%x.%x.%x.%x.%x.%x.%x.%x",
        "AAAA0x414141410x1ffffdd50x7ffd3c4b3a28x0x1 (/bin/sh) ...",
    ], size=12, lh=18, title="观察一次泄露")
    c.save(p("16-format-string.svg"))


def d17():
    c = Canvas(960, 620, title="信息泄露")
    c.title("信息泄露：利用链的第一环", y=34, size=18)

    leaks = [
        ("栈地址", "未初始化局部变量\n栈上残留的指针\nprintf(%p)", "→ 算出栈基址与 canary 位置", C["redbg"], C["red"]),
        ("libc 地址", "GOT 表项（未解析）\n栈上残留的 libc 指针\n%s 解引用", "→ 得到 libc 基址，算出 system()", C["purplebg"], C["purple"]),
        ("二进制基址", "main 等函数地址\n（PIE 时随机）", "→ 得到 ELF 基址与 GOT 地址", C["bluebg"], C["blue"]),
        ("堆地址", "UAF 读出的 fd/bk\n未初始化的堆指针", "→ 定位堆布局与元数据", C["amberbg"], C["amber"]),
    ]
    x = 40
    for name, src, use, bg, fg in leaks:
        c.box(x, 88, 212, 176, name, fill=bg, stroke=fg, size=14.5, radius=9)
        c.text(x + 106, 142, src, size=11.2, fill=C["ink"])
        c.line(x + 20, 196, x + 192, 196, stroke="#ffffff", sw=1.4)
        c.text(x + 106, 222, use, size=11.2, fill=fg, weight="600")
        x += 232

    c.label(40, 300, "泄露 → 计算 → 利用：一条典型的两段式攻击", size=14, weight="700", anchor="start")
    steps = [
        ("第 1 段：泄露", "puts(puts@got) 打印 GOT 内容\n拿到 libc 中 puts 的真实地址", C["bluebg"], C["blue"]),
        ("第 2 段：利用", "libc_base = leaked - offset\nsystem(\"/bin/sh\")", C["greenbg"], C["green"]),
    ]
    x = 40
    for name, desc, bg, fg in steps:
        c.box(x, 314, 400, 76, name, sub=desc, fill=bg, stroke=fg, size=14, radius=9)
        x += 430
    c.arrow(445, 352, 470, 352, color=C["slate"], sw=2, lsize=0)

    c.note(40, 410, 880, [
        "泄露本身通常不是「直接拿到 flag」，它的作用是让后续的任意地址写入变得可行。",
        "没有 ASLR 的题目可以直接硬编码 libc 地址；有 ASLR 时必须先泄露。",
        "泄露常常就藏在「越界读」「格式化串」「UAF 读」这三类漏洞里。",
    ], kind="warn", size=11.5)

    c.codeblock(40, 500, 880, [
        "// 泄露 GOT 条目的典型套路：先调用一次 puts@plt，让它把真实地址打印出来",
        "pop rdi; ret          ; rdi = puts@GOT",
        "call puts@plt        ; 打印出 libc 中 puts 的地址",
        "pop rdi; ret          ; rdi = main（返回到 main 重新来一轮）",
        "ret",
    ], size=12, lh=18, title="ret2libc 第一段")
    c.save(p("17-info-leak.svg"))


if __name__ == "__main__":
    for f in (d10, d11, d12, d13, d14, d15, d16, d17):
        f()
    print("part2 diagrams done")
