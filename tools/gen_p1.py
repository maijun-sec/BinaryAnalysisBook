# -*- coding: utf-8 -*-
"""第一部分图示生成器"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import Canvas, C, MONO

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "book", "images")
os.makedirs(OUT, exist_ok=True)


def p(path):
    return os.path.join(OUT, path)


# ------------------------------------------------------------------ 01 编译流程
def d01():
    c = Canvas(960, 600, title="从 C 源码到可执行文件")
    c.title("从 C 源码到可执行文件：编译的四个阶段", y=34, size=18)
    c.caption(480, 58, "gcc 一步到位完成全部阶段，用不同参数可以停在任意阶段", size=12)

    stages = [
        ("main.c", "C 源文件", C["slatebg"], C["slate"], "gcc -E"),
        ("预处理", "展开宏、包含头文件\n生成 main.i", C["bluebg"], C["blue"], "gcc -S"),
        ("编译", "语法语义分析\n生成 main.s", C["purplebg"], C["purple"], "gcc -c"),
        ("汇编", "文本转机器码\n生成 main.o", C["amberbg"], C["amber"], "ld"),
        ("链接", "合并目标文件\n重定位符号", C["tealbg"], C["teal"], "chmod +x"),
        ("a.out", "ELF 可执行文件\n可直接运行", C["greenbg"], C["green"], ""),
    ]
    x = 22
    w = 132
    gap = 32
    for i, (name, sub, bg, fg, cmd) in enumerate(stages):
        y = 108
        c.box(x, y, w, 86, name, sub=sub, fill=bg, stroke=fg, size=15, radius=10)
        if i < len(stages) - 1:
            c.arrow(x + w + 4, y + 43, x + w + gap - 4, y + 43, color=fg, sw=2)
            if cmd:
                c.text(x + w + gap / 2, y - 12, cmd, size=11, fill=fg, weight="700")
        x += w + gap

    # 中间产物
    c.panel(22, 228, 916, 150, "各阶段的中间产物（都可以落盘观察）")
    files = [
        ("main.i", "预处理后的 C 文本", C["bluebg"], C["blue"]),
        ("main.s", "汇编代码（AT&T 语法）", C["purplebg"], C["purple"]),
        ("main.o", "可重定位目标文件", C["amberbg"], C["amber"]),
        ("a.out", "可执行文件", C["greenbg"], C["green"]),
    ]
    fx = 44
    for name, desc, bg, fg in files:
        c.box(fx, 262, 196, 54, name, sub=desc, fill=bg, stroke=fg, size=13.5, radius=8)
        fx += 216
    c.text(44, 360, "gcc main.c -o hello   等价于 预处理 + 编译 + 汇编 + 链接", size=12.5,
           anchor="start", fill=C["muted"], family=MONO)

    c.note(22, 396, 916, [
        "目标文件(.o) 是可重定位的：里面包含 .text 代码段、.data 数据段和符号表，地址尚未确定。",
        "链接器把多个 .o 和 .so 合并成最终 ELF，并解析出代码里引用的每个函数/变量地址。",
    ], kind="info")

    c.text(22, 480, "为什么逆向从 ELF 开始？", size=14, anchor="start", weight="700", fill=C["ink"])
    lines = [
        "1. 源码丢失后，程序只剩下 ELF 里的机器码 —— 逆向的战场。",
        "2. ELF 头记录了入口地址、段布局、依赖哪些动态库，决定了程序如何被加载。",
        "3. 漏洞的根因（越界、UAF、整数溢出）都能在机器码和运行时内存里找到对应的证据。",
    ]
    yy = 506
    for ln in lines:
        c.bullet(26, yy, ln, size=12.5, bullet_color=C["blue"])
        yy += 22
    c.save(p("01-compile-pipeline.svg"))


# ------------------------------------------------------------------ 02 ELF 结构
def d02():
    c = Canvas(980, 660, title="ELF 文件结构")
    c.title("ELF 文件结构：段、节与两个头表", y=34, size=18)
    c.caption(470, 58, "一个典型 x86-64 可执行文件的内部布局（简化）", size=12)

    x, w = 40, 520
    c.box(x, 80, w, 56, "ELF Header", sub="e_ident | e_type | e_machine | e_entry | e_phoff | e_shoff",
          fill=C["bluebg"], stroke=C["blue"], size=14.5)
    c.box(x, 146, w, 48, "Program Header Table", sub="phdr 数组：内核据此把文件映射进内存",
          fill=C["purplebg"], stroke=C["purple"], size=14)
    c.panel(x, 204, w, 268, "节内容（Section Contents）")
    secs = [
        ".interp", ".dynsym", ".rela.dyn", ".plt", ".text", ".rodata",
        ".eh_frame", ".init_array", ".dynamic", ".got", ".data", ".bss",
    ]
    cx, cy = x + 16, 240
    for i, s in enumerate(secs):
        col = i % 3
        row = i // 3
        bx = cx + col * 164
        by = cy + row * 54
        fill = C["greenbg"] if s == ".text" else (C["amberbg"] if s in (".got", ".plt") else "#ffffff")
        stroke = C["green"] if s == ".text" else (C["amber"] if s in (".got", ".plt") else C["line"])
        c.box(bx, by, 152, 44, s, fill=fill, stroke=stroke, size=12.5, family=MONO, weight="600")
    c.box(x, 484, w, 52, "Section Header Table", sub="shdr 数组：链接期使用，运行时可整体丢弃",
          fill=C["slatebg"], stroke=C["slate"], size=14)
    c.text(x, 560, "文件偏移（file offset）自下而上递增", size=12, anchor="start",
           fill=C["muted"], style="italic")

    # 右侧注解
    ax = 600
    ann = [
        ("e_entry", "程序入口地址，指向 _start（静态链接时是 _start，动态链接时由内核先跳 ld.so）", C["blue"]),
        ("Program Header", "描述 LOAD / DYNAMIC / INTERP 等可加载段，是内核与动态链接器的工作依据", C["purple"]),
        (".text", "可执行代码所在处，R/X 权限，反汇编看到的就是它", C["green"]),
        (".plt / .got", "过程链接表与全局偏移表，实现动态库函数的延迟绑定", C["amber"]),
        (".rodata / .data / .bss", "只读常量 / 已初始化全局变量 / 未初始化（零填充）全局变量", C["teal"]),
        ("Section Header", "按名字组织内容，方便链接器与 objdump 使用，加载时不参与", C["slate"]),
    ]
    yy = 96
    for name, desc, col in ann:
        c.label(ax, yy, name, size=12.5, fill=col, weight="700")
        c.text(ax, yy + 18, desc, size=11.8, anchor="start", fill=C["ink"])
        yy += 22
        # 手动换行
        words = desc
        approx = 42
        if len(words) > approx:
            cut = words[:approx]
            c.text(ax, yy, words[approx:], size=11.8, anchor="start", fill=C["ink"])
            yy += 22
        c.line(ax, yy - 6, ax + w - 8, yy - 6, stroke="#e2e8f0", sw=1)
        yy += 16

    c.note(40, 588, 580, [
        "段（Segment）是给操作系统看的：内核按 LOAD 段把文件内容 mmap 进进程。",
        "节（Section）是给链接器和工具看的：把代码、常量、符号等分类组织。",
    ], kind="info", size=11.5)
    c.save(p("02-elf-structure.svg"))


# ------------------------------------------------------------------ 03 进程内存布局
def d03():
    c = Canvas(960, 640, title="进程虚拟地址空间布局")
    c.title("进程虚拟地址空间：栈、堆与数据段", y=34, size=18)
    c.caption(480, 58, "Linux x86-64 用户态典型布局（地址从高到低）", size=12)

    x, w = 130, 380
    regions = [
        ("栈 Stack", "局部变量、返回地址、栈帧\nrsp 向下增长（高地址 → 低地址）", C["redbg"], C["red"], "RW"),
        ("共享库 / mmap 区", "libc.so、ld-linux、文件映射\n动态链接器在此工作", C["purplebg"], C["purple"], "R-X"),
        ("堆 Heap", "malloc 分配的内存\nbrk 向上增长（低地址 → 高地址）", C["amberbg"], C["amber"], "RW"),
        (".bss", "未初始化的全局变量（零填充）", C["tealbg"], C["teal"], "RW"),
        (".data", "已初始化的全局变量", C["greenbg"], C["green"], "RW"),
        (".rodata", "字符串常量、跳转表（只读）", C["bluebg"], C["blue"], "R"),
        (".text", "程序代码", C["slatebg"], C["slate"], "R-X"),
    ]
    y = 84
    heights = [86, 72, 82, 54, 54, 54, 54]
    for (name, desc, bg, fg, perm), hh in zip(regions, heights):
        c.box(x, y, w, hh, name, sub=desc, fill=bg, stroke=fg, size=14.5, radius=8)
        c.chip(x + w + 14, y + hh / 2 - 13, 46, 26, perm, fill="#ffffff", stroke=fg, size=11.5,
               tcolor=fg, radius=6)
        y += hh + 8

    c.text(x + w / 2, 74, "高地址  0x7ffffffff000", size=12, family=MONO, fill=C["muted"])
    c.text(x + w / 2, 552, "低地址  0x000000000000", size=12, family=MONO, fill=C["muted"])

    # 增长箭头
    c.arrow(x + w + 40, 180, x + w + 40, 300, "栈向下增长", color=C["red"], lsize=11.5, ldy=0)
    c.arrow(x + w + 40, 320, x + w + 40, 250, "堆向上增长", color=C["amber"], lsize=11.5, ldy=0)

    # 右侧说明
    ax = 620
    c.label(ax, 100, "为什么重要", size=14, weight="700")
    notes = [
        "栈在函数返回时被整体回收，堆必须由 malloc/free 配对管理。",
        "缓冲区溢出写坏栈上返回地址，就能劫持程序的控制流。",
        "UAF 写坏堆上的 chunk 元数据，可能拿到任意读写。",
        "代码段只读 + NX，shellcode 不能直接写在栈上执行。",
        "ASLR 让每次运行基址都不同，必须先泄漏再计算。",
    ]
    yy = 128
    for n in notes:
        c.bullet(ax, yy, n, size=12, bullet_color=C["blue"])
        yy += 26
    c.note(ax, 274, 300, [
        "泄露一个栈地址 ⇒ 绕过 ASLR 得到栈基址。",
        "泄露一个 libc 地址 ⇒ 得到 libc 基址，进而算出 system() 等函数地址。",
        "这两种「信息泄露」是第 2 部分与第 3 部分之间的桥梁。",
    ], kind="warn", size=11.5)
    c.save(p("03-process-memory-layout.svg"))


# ------------------------------------------------------------------ 04 动态链接流程
def d04():
    c = Canvas(900, 700, title="ELF 程序加载与动态链接流程")
    c.title("一个动态链接程序从 execve 到 main 的完整旅程", y=34, size=18)

    steps = [
        ("1. execve()", "内核收到系统调用，校验 ELF 头，\n读取 Program Header", C["bluebg"], C["blue"]),
        ("2. 映射段", "按 LOAD 段 mmap 建立新的地址空间，\n设置栈，装载 .interp（动态链接器路径）", C["bluebg"], C["blue"]),
        ("3. 跳转 ld.so", "内核把控制权交给 ld-linux-x86-64.so.2，\n而不是程序自己的 _start", C["purplebg"], C["purple"]),
        ("4. 重定位", "ld.so 读取 .dynamic，处理 .rela.dyn/.rela.plt，\n符号解析与地址绑定", C["amberbg"], C["amber"]),
        ("5. 初始化", "调用 __libc_start_main → 构造器 → main()", C["greenbg"], C["green"]),
        ("6. 退出", "main 返回 → exit() → 析构函数 → _exit()", C["slatebg"], C["slate"]),
    ]
    y = 76
    for name, desc, bg, fg in steps:
        c.box(120, y, 660, 74, name, sub=desc, fill=bg, stroke=fg, size=14.5, radius=9)
        if y > 80:
            c.arrow(450, y - 22, 450, y - 4, color=fg, sw=2)
        y += 96

    c.note(120, 660, 660, [
        "关键点：程序入口其实是 ld.so。pwn 题目里“程序崩在 __libc_start_main 附近”多半是栈被破坏、返回地址被改。",
    ], kind="warn", size=11.5)
    c.save(p("04-dynamic-linking-flow.svg"))


# ------------------------------------------------------------------ 05 寄存器
def d05():
    c = Canvas(960, 600, title="x86-64 寄存器")
    c.title("x86-64 通用寄存器与特殊寄存器", y=34, size=18)
    c.caption(480, 58, "Intel 语法下最常用的 16 个通用寄存器", size=12)

    rows = [
        ["rax", "eax", "ax", "ah", "al", "返回值 / 乘除"],
        ["rbx", "ebx", "bx", "bh", "bl", "被调用者保存"],
        ["rcx", "ecx", "cx", "ch", "cl", "循环计数"],
        ["rdx", "edx", "dx", "dh", "dl", "返回值 / IO"],
        ["rsi", "esi", "si", "sil", "第 2 参数"],
        ["rdi", "edi", "di", "dil", "第 1 参数"],
        ["rbp", "ebp", "bp", "bpl", "基址指针 / 帧指针"],
        ["rsp", "esp", "sp", "spl", "栈指针"],
        ["r8", "r8d", "r8w", "-", "r8b", "第 6 参数"],
        ["r9", "r9d", "r9w", "-", "r9b", "第 7 参数"],
        ["r10", "r10d", "r10w", "-", "r10b", "第 8 参数"],
        ["r11", "r11d", "r11w", "-", "r11b", "被调用者保存 / 临时"],
        ["r12", "r12d", "r12w", "-", "r12b", "被调用者保存"],
        ["r13", "r13d", "r13w", "-", "r13b", "被调用者保存"],
        ["r14", "r14d", "r14w", "-", "r14b", "被调用者保存"],
        ["r15", "r15d", "r15w", "-", "r15b", "被调用者保存"],
    ]
    head = ["64 位", "32 位", "16 位", "8 位(高)", "8 位(低)", "典型用途"]
    cw = [70, 70, 70, 70, 70, 150]
    c.table(40, 80, sum(cw), cw, rows, head=head, size=11.5, rowh=22, mono_cols=(0, 1, 2, 3, 4, 5))

    ax = 520
    c.box(ax, 80, 400, 54, "rip", sub="指令指针：下一条要执行的指令地址（不能在汇编中直接 mov）",
          fill=C["redbg"], stroke=C["red"], size=14, family=MONO)
    c.box(ax, 144, 400, 54, "rflags", sub="标志寄存器：ZF CF SF OF PF DF，条件跳转靠它",
          fill=C["amberbg"], stroke=C["amber"], size=14, family=MONO)
    c.box(ax, 208, 400, 54, "fs / gs", sub="段寄存器：fs:0x28 存放栈保护 canary",
          fill=C["purplebg"], stroke=C["purple"], size=14, family=MONO)

    c.panel(ax, 278, 400, 118, "64 位模式下 x86-64 的特别之处")
    notes = [
        "• 通用寄存器从 16 个扩展到 16 个（新增 r8–r15）",
        "• 引入 32 位寻址的扩展寄存器 rax–r15",
        "• 寻址空间扩展到 48 位（实际 47 位）",
    ]
    yy = 306
    for n in notes:
        c.text(ax + 12, yy, n, size=11.8, anchor="start", fill=C["ink"])
        yy += 24

    c.note(ax, 410, 400, [
        "写利用时最常用：rdi/rsi/rdx 传参数，rax 存返回值，rsp 定位栈，rbp 定位当前栈帧。",
        "SysV AMD64 约定：整数/指针参数依次放入 rdi, rsi, rdx, rcx, r8, r9。",
        "syscall 约定不同：系统调用号放 rax，参数同样放 rdi, rsi, rdx, r10, r8, r9，rcx/r11 被破坏。",
    ], kind="info", size=11.5)
    c.save(p("05-x86-registers.svg"))


# ------------------------------------------------------------------ 06 栈帧
def d06():
    c = Canvas(960, 620, title="栈帧布局")
    c.title("x86-64 栈帧：序言、尾声与变量偏移", y=34, size=18)
    c.caption(480, 58, "System V AMD64 调用约定下，一个典型函数调用瞬间的栈布局", size=12)

    x, w = 60, 360
    y = 84
    blocks = [
        ("调用者栈帧", "caller 的局部变量与保存的 rbp", 58, C["slatebg"], C["slate"]),
        ("返回地址", "被调用者返回时 pop 到 rip（溢出目标）", 40, C["redbg"], C["red"]),
        ("保存的 rbp", "caller 的 rbp，序言 push rbp 压入", 36, C["purplebg"], C["purple"]),
        ("局部变量区", "buf[64]、len、i 等", 76, C["bluebg"], C["blue"]),
        ("rsp", "当前栈顶，序言 sub rsp, N 调整", 40, C["amberbg"], C["amber"]),
    ]
    for name, desc, hh, bg, fg in blocks:
        c.box(x, y, w, hh, name, sub=desc, fill=bg, stroke=fg, size=13.5, radius=8)
        y += hh + 6

    c.text(x + w / 2, 74, "高地址", size=11.5, family=MONO, fill=C["muted"])
    c.text(x + w / 2, 424, "低地址 (rsp)", size=11.5, family=MONO, fill=C["muted"])

    # 汇编序言
    c.codeblock(470, 84, 450, [
        "0000000000401126 <vuln>:",
        "  push   rbp            ; 保存调用者的 rbp",
        "  mov    rbp, rsp       ; rbp 指向当前栈帧底部",
        "  sub    rsp, 0x40      ; 0x40 = 64 字节局部空间",
        "  lea    rax, [rbp-0x28] ; &buf",
        "  mov    edi, 0x28      ; len = 40",
        "  call   read           ; read(0, buf, 40)",
        "  ...",
        "  leave                  ; 等价于 mov rsp,rbp; pop rbp",
        "  ret",
    ], size=12.5, lh=19, title="objdump -d 风格的反汇编")

    # 偏移表
    c.panel(470, 330, 450, 180, "常用偏移速查（假设 buf[64] 位于 rbp-0x28）")
    rows = [
        ["[rbp+0x00]", "保存的 rbp"],
        ["[rbp+0x08]", "返回地址"],
        ["[rbp-0x08]", "临时变量 1"],
        ["[rbp-0x28]", "buf 的起始地址"],
        ["[rbp-0x40]", "buf 结束位置之上 / 栈空间边界"],
    ]
    c.table(486, 356, 418, [130, 288], rows, head=["表达式", "含义"], size=11.5, rowh=22,
            mono_cols=(0,))

    c.note(60, 440, 360, [
        "bp 即 base pointer（帧指针），rsp 即 stack pointer（栈顶指针）。",
        "编译器插入序言/尾声，让函数内的变量用 rbp 的固定偏移寻址，",
        "即使调用者传参用的是 rsp 变化也不影响定位。",
        "若启用 -fomit-frame-pointer，rbp 可能被当普通寄存器用，",
        "此时偏移需要靠反汇编逐条确认。",
    ], kind="info", size=11.5)
    c.save(p("06-stack-frame-layout.svg"))


# ------------------------------------------------------------------ 07 安全特性
def d07():
    c = Canvas(960, 640, title="二进制安全特性")
    c.title("编译期与系统级的安全防护机制", y=34, size=18)
    c.caption(480, 58, "它们分别阻断了哪一类漏洞利用", size=12)

    feats = [
        ("NX / DEP", "数据段不可执行", "栈、堆上的数据页禁止执行，\nshellcode 不能直接写栈再跳转", C["purplebg"], C["purple"]),
        ("PIE + ASLR", "地址随机化", "可执行文件与库每次加载基址随机，\n攻击者无法硬编码地址", C["bluebg"], C["blue"]),
        ("Stack Canary", "栈溢出检测", "在返回地址前放一个随机值，\n函数返回时校验，被破坏则崩溃", C["redbg"], C["red"]),
        ("RELRO", "重定位表只读", "Full RELRO 让 .got 不可写，\n阻断 GOT 覆写类利用", C["amberbg"], C["amber"]),
        ("FORTIFY_SOURCE", "强化 libc 调用", "printf/sprintf 等加边界检查，\n把部分溢出变成直接崩溃", C["tealbg"], C["teal"]),
        ("CET / Shadow Stack", "控制流完整性", "硬件校验返回地址，\n间接跳转必须落在合法目标", C["greenbg"], C["green"]),
    ]
    x, y = 40, 92
    for i, (name, tag, desc, bg, fg) in enumerate(feats):
        bx = x + (i % 3) * 300
        by = y + (i // 3) * 168
        c.box(bx, by, 276, 146, name, sub=desc, fill=bg, stroke=fg, size=15, radius=10)
        c.chip(bx + 12, by + 12, 96, 24, tag, fill="#ffffff", stroke=fg, size=11, tcolor=fg)

    c.codeblock(40, 440, 880, [
        "$ checksec --file=./vuln",
        "RELRO   STACK CANARY  NX  PIE  RPATH   RUNPATH  FORTIFIED",
        "Full    Canary found   NX  PIE  no     no       no",
        "",
        "$ gcc -fno-stack-protector -no-pie -Wl,-z,relro,-z,now -o vuln vuln.c   # 故意关掉保护",
    ], size=12, lh=18, title="用 checksec 查看当前二进制的保护状态")

    c.note(40, 570, 880, [
        "学习阶段建议：先用全保护的程序理解原理，再用 -fno-stack-protector -no-pie 编写练习题复现经典利用。",
        "保护机制不是互斥的，真实的 CTF 题往往只关了其中一两项。",
    ], kind="warn", size=11.5)
    c.save(p("07-security-features.svg"))


if __name__ == "__main__":
    d01(); d02(); d03(); d04(); d05(); d06(); d07()
    print("part1 diagrams done")
