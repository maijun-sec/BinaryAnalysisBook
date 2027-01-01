# -*- coding: utf-8 -*-
"""第四、五部分图示生成器"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import Canvas, C, MONO

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "book", "images")
os.makedirs(OUT, exist_ok=True)
def p(n): return os.path.join(OUT, n)


def d30():
    c = Canvas(960, 660, title="pwn 工具全景")
    c.title("pwn 常用工具地图", y=34, size=18)
    c.caption(480, 58, "按用途分成四类；实际做题时通常需要配合使用", size=12)

    cols = [
        ("静态分析", C["bluebg"], C["blue"], [
            ("file", "判断文件类型、是否 stripped"),
            ("readelf", "查看 ELF 头、段、节、重定位"),
            ("objdump", "反汇编与反编译中间表示"),
            ("nm / strings", "符号表 / 可打印字符串"),
            ("R2 / Ghidra / IDA", "交互式反汇编与伪代码"),
        ]),
        ("动态分析", C["purplebg"], C["purple"], [
            ("gdb / pwndbg", "断点、单步、查看内存与寄存器"),
            ("lldb", "macOS 上的替代方案"),
            ("strace / ltrace", "系统调用 / 库函数调用跟踪"),
            ("LD_PRELOAD", "劫持指定库函数的行为"),
            ("/proc/self", "查看进程的真实内存布局"),
        ]),
        ("利用编写", C["greenbg"], C["green"], [
            ("pwntools", "Python 库：进程交互、rop、payload"),
            ("ROPgadget", "在二进制/libc 中检索 gadget"),
            ("one_gadget", "寻找 execve(\"/bin/sh\") 的现成片段"),
            ("checksec", "查看 ELF 安全属性"),
            ("gdb.attach", "把 gdb 挂到正在运行的进程上"),
        ]),
        ("检测与自动化", C["amberbg"], C["amber"], [
            ("ASan / UBSan", "运行时检测越界、UAF、整数溢出"),
            ("AFL++", "覆盖率引导的模糊测试"),
            ("libFuzzer", "LLVM 内置的 libFuzzer 模糊测试"),
            ("angr / angr-exec", "符号执行辅助分析"),
            ("GDB + Python", "在 gdb 里写脚本自动化"),
        ]),
    ]
    x = 30
    for name, bg, fg, items in cols:
        c.box(x, 86, 220, 44, name, fill=bg, stroke=fg, size=15, radius=9)
        y = 142
        for tool, desc in items:
            c.rect(x, y, 220, 96, fill="#ffffff", stroke="#e2e8f0", rx=7, sw=1.2)
            c.text(x + 110, y + 28, tool, size=12.5, fill=fg, weight="700")
            c.text(x + 110, y + 50, desc, size=10.8, fill=C["muted"])
            y += 104
        x += 236

    c.note(30, 596, 900, [
        "最小起步组合：file + checksec（看清目标）+ objdump/readelf（看静态）"
        "+ gdb（看动态）+ pwntools（写利用）。",
        "其余工具在需要时再学，不必一次全上。",
    ], kind="info", size=11.5)
    c.save(p("30-toolchain-map.svg"))


def d31():
    c = Canvas(960, 640, title="GDB 工作流")
    c.title("用 GDB 走完一轮分析", y=34, size=18)

    steps = [
        ("启动", ["gdb ./vuln", "run < input.txt", "start", "b *main"], C["bluebg"], C["blue"]),
        ("看静态", ["disas main", "disas vuln", "x/20i $pc", "info functions"], C["purplebg"], C["purple"]),
        ("看动态", ["b *0x401236", "c", "si / ni", "x/16gx $rsp", "p/x $rdi"], C["greenbg"], C["green"]),
        ("查内存", ["vmmap", "info proc mappings", "p/x *0x404050", "x/s $rdi"], C["amberbg"], C["amber"]),
        ("算地址", ["p/x &main", "p/x $rsp - $rbp", "x/40gx $rbp-0x40"], C["tealbg"], C["teal"]),
    ]
    x = 30
    for name, cmds, bg, fg in steps:
        c.box(x, 86, 172, 40, name, fill=bg, stroke=fg, size=14, radius=8)
        c.codeblock(x, 134, 172, cmds, size=10.5, lh=17, pad=8)
        x += 186

    c.label(40, 340, "常用命令速记", size=14, weight="700", anchor="start")
    rows = [
        ["b *0x401236 / b main", "在地址 / 函数名处下断点"],
        ["c / si / ni / s", "继续 / 步进指令 / 步过调用 / 步进源码"],
        ["r / run < in", "运行程序，可重定向输入"],
        ["disas / u / x/i", "反汇编 / 反编译 / 打印指令"],
        ["x/20gx $rsp", "以 8 字节为粒度查看内存"],
        ["x/s $rdi", "把地址当字符串读出来"],
        ["p/x &var / p $rax", "打印变量 / 寄存器的值"],
        ["vmmap / info proc", "查看内存映射布局"],
        ["gdb -p <pid>", "附加到正在运行的进程"],
        ["catch syscall open", "在系统调用入口处停下"],
    ]
    c.table(40, 354, 880, [250, 630], rows, head=["命令", "作用"], size=11.5, rowh=23,
            mono_cols=(0,))

    c.note(40, 606, 880, [
        "pwndbg（gdb 插件）把上述命令封装成 checksec / vmmap / context / telescope 等命令，"
        "做 pwn 强烈建议安装。",
    ], kind="info", size=11.5)
    c.save(p("31-gdb-workflow.svg"))


def d32():
    c = Canvas(960, 560, title="Sanitizer 原理")
    c.title("Sanitizer：编译期插桩 + 运行时检查", y=34, size=18)

    c.box(40, 90, 250, 90, "编译期插桩", sub=("给每次内存访问加上\n影子内存（shadow memory）检查"),
          fill=C["bluebg"], stroke=C["blue"], size=14.5, radius=9)
    c.box(390, 90, 250, 90, "运行时检查", sub=("访问前比对影子内存\n发现异常立刻终止并报告"),
          fill=C["purplebg"], stroke=C["purple"], size=14.5, radius=9)
    c.box(740, 90, 180, 90, "报告", sub=("打印出错类型、\n地址与调用栈", ),
          fill=C["redbg"], stroke=C["red"], size=14.5, radius=9)
    c.arrow(292, 135, 386, 135, color=C["slate"], sw=2, lsize=0)
    c.arrow(642, 135, 736, 135, color=C["slate"], sw=2, lsize=0)

    c.label(40, 216, "常用组合", size=14, weight="700", anchor="start")
    san = [
        ("ASan", "AddressSanitizer", "堆/栈越界、UAF、double free", "-fsanitize=address", C["bluebg"], C["blue"]),
        ("UBSan", "UndefinedBehaviorSanitizer", "整数溢出、越界索引、类型混淆", "-fsanitize=undefined", C["amberbg"], C["amber"]),
        ("MSan", "MemorySanitizer", "未初始化内存读取", "-fsanitize=memory", C["purplebg"], C["purple"]),
        ("TSan", "ThreadSanitizer", "数据竞争", "-fsanitize=thread", C["greenbg"], C["green"]),
    ]
    y = 230
    for short, full, what, flag, bg, fg in san:
        c.box(40, y, 880, 54, short + "  ·  " + full, sub=what + "        " + flag,
              fill=bg, stroke=fg, size=13.5, radius=8)
        y += 62

    c.codeblock(40, 494, 880, [
        "$ gcc -fsanitize=address -g -O1 -o vuln vuln.c",
        "$ ./vuln",
        "==12345==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x60200000eff4",
        "READ of size 4 at 0x60200000eff4 thread T0",
        "    #0 0x4f2a1b in vulnerable /tmp/vuln.c:4",
    ], size=11.5, lh=18, title="典型输出")
    c.save(p("32-sanitizer-pipeline.svg"))


def d33():
    c = Canvas(960, 560, title="模糊测试循环")
    c.title("覆盖率引导的模糊测试（AFL++ / libFuzzer）", y=34, size=18)

    c.box(120, 96, 220, 70, "种子语料", sub="初始输入集合\ncorpus/", fill=C["bluebg"], stroke=C["blue"], size=14)
    c.box(430, 96, 220, 70, "变异", sub="翻转字节 / 拼接 / 字典\ndictionary", fill=C["purplebg"], stroke=C["purple"], size=14)
    c.box(740, 96, 180, 70, "执行目标", sub="被测程序", fill=C["slatebg"], stroke=C["slate"], size=14)
    c.arrow(342, 131, 426, 131, color=C["slate"], sw=2, lsize=0)
    c.arrow(652, 131, 736, 131, color=C["slate"], sw=2, lsize=0)

    c.box(740, 260, 180, 70, "覆盖率反馈", sub="新覆盖路径 → 入库", fill=C["greenbg"], stroke=C["green"], size=14)
    c.path("M 830 168 L 830 256", stroke=C["slate"], sw=2, marker=True)
    c.path("M 736 295 C 600 295 560 230 400 180 C 300 150 240 150 226 168",
           stroke=C["slate"], sw=2, marker=True)
    c.text(470, 268, "发现新路径就保存下来，进入下一轮变异", size=11.8, fill=C["muted"])

    c.box(120, 260, 240, 70, "崩溃 / 挂起", sub="崩溃样例保存到 crashes/", fill=C["redbg"], stroke=C["red"], size=14)
    c.path("M 736 250 C 560 200 400 290 364 295", stroke=C["red"], sw=2, dash="6 4", marker=True)

    c.note(120, 372, 700, [
        "AFL++ 的三个关键机制：① 插桩统计边（edge）覆盖率；② 队列式变异；",
        "③ 崩溃去重与语料自动扩充。",
        "对 pwn 而言，fuzzing 的价值在于「帮你找到漏洞输入」，但要判断漏洞类型与可利用性，",
        "仍然需要人工逆向。",
    ], kind="info", size=11.5)

    c.codeblock(120, 490, 700, [
        "$ afl-fuzz -i corpus -o out -- ./vuln",
        "$ afl-cmin -i corpus -o min -i in   # 精简语料",
    ], size=12, lh=18, title="AFL++ 基本用法")
    c.save(p("33-fuzzing-loop.svg"))


def d34():
    c = Canvas(960, 620, title="pwntools 脚本结构")
    c.title("一个 pwntools 脚本的骨架", y=34, size=18)

    c.codeblock(40, 80, 880, [
        "from pwn import *",
        "",
        "context.arch = 'amd64'",
        "context.log_level = 'debug'          # 打印发送/接收的数据",
        "elf = ELF('./vuln')                  # 解析 ELF：函数、PLT、GOT 地址",
        "libc = ELF('./libc.so.6')            # 解析 libc 基址与偏移",
        "",
        "p = process('./vuln')                # 本地运行（调试时用 gdb.debug）",
        "# p = remote('host', 13337)          # 远程连接",
        "",
        "offset = 72                          # 到返回地址的偏移",
        "payload  = b'A' * offset",
        "payload += p64(elf.plt['puts'])      # 用 ELF 对象的地址",
        "",
        "p.sendlineafter(b'name:', payload)  # 发送并继续交互",
        "p.interactive()                      # 接管输入输出",
    ], size=12.5, lh=20, title="vuln.py")

    c.label(40, 452, "常用 API", size=14, weight="700", anchor="start")
    rows = [
        ["ELF('./bin')", "读取 ELF，提供 .plt / .got / .symbols / .address"],
        ["process('./bin')", "启动本地进程，自动管理 stdin/stdout"],
        ["remote(host, port)", "连接远程服务（题目给的就是这种）"],
        ["gdb.debug('./bin', gdbscript)", "启动并在 gdb 中调试"],
        ["rop.ROP(elf)", "搜索 gadget，构造 ROP 链"],
        ["fmtstr_payload(offset, {addr: value})", "生成格式化字符串写入 payload"],
        ["p.sendline / recvuntil / interactive", "与目标交互的常用方法"],
    ]
    c.table(40, 466, 880, [300, 580], rows, head=["API", "用途"], size=11.5, rowh=24, mono_cols=(0,))
    c.save(p("34-pwntools-script.svg"))


def d40():
    c = Canvas(960, 600, title="学习路线图")
    c.title("从零到能独立做出 pwn 题的四阶段路线", y=34, size=18)

    stages = [
        ("阶段 1：环境与基础", "1~2 周", [
            "装好虚拟机/Docker 与 pwntools",
            "读懂 C 语言内存模型",
            "会用 file/readelf/objdump",
            "会写简单的汇编",
        ], C["bluebg"], C["blue"]),
        ("阶段 2：静态与动态", "2~4 周", [
            "GDB 常用命令与断点技巧",
            "看汇编还原 C 逻辑",
            "看懂栈帧与调用约定",
            "编译选项与保护机制",
        ], C["purplebg"], C["purple"]),
        ("阶段 3：漏洞与利用", "1~3 个月", [
            "栈溢出 → ret2text → ret2libc",
            "格式化字符串读写",
            "堆 UAF 与 tcache poisoning",
            "绕过 canary / ASLR / PIE",
        ], C["amberbg"], C["amber"]),
        ("阶段 4：实战与深入", "持续", [
            "做 CTF pwn 入门题",
            "读真实 CVE 分析",
            "学习内核与进阶堆利用",
            "尝试 0-day 与漏洞挖掘",
        ], C["greenbg"], C["green"]),
    ]
    x = 34
    for name, dur, items, bg, fg in stages:
        c.box(x, 88, 216, 52, name, sub=dur, fill=bg, stroke=fg, size=14, radius=9)
        y = 152
        for it in items:
            c.rect(x, y, 216, 62, fill="#ffffff", stroke="#e2e8f0", rx=7, sw=1.2)
            c.text(x + 108, y + 38, it, size=11.5, fill=C["ink"])
            y += 68
        x += 232
    c.arrow(250, 114, 268, 114, color=C["line"], sw=2, lsize=0)
    c.arrow(482, 114, 500, 114, color=C["line"], sw=2, lsize=0)
    c.arrow(714, 114, 732, 114, color=C["line"], sw=2, lsize=0)

    c.note(34, 452, 892, [
        "每个阶段的验收标准：能独立写出上面那四行对应的产出，而不是「看懂了教程」。",
        "最常见的失败模式：只看不动手。每一道概念都必须自己敲一遍、用 gdb 看一遍。",
        "时间只是参考，取决于你每天投入多少。",
    ], kind="info", size=11.5)

    c.label(34, 540, "配套产出物（学完就能拿出来给人看）", size=13.5, weight="700", anchor="start")
    c.text(34, 564, "① 自己编译并分析过的 ELF 样本集    ② 一个能跑通的栈溢出 + ret2libc 脚本    "
                    "③ 一份常用命令速查表", size=12, anchor="start", fill=C["muted"])
    c.save(p("40-roadmap.svg"))


def d41():
    c = Canvas(960, 600, title="CTF 解题工作流")
    c.title("拿到一道 pwn 题之后的固定动作", y=34, size=18)

    steps = [
        ("1. 信息收集", "file / checksec / ldd\n确认架构、保护、依赖库", C["bluebg"], C["blue"]),
        ("2. 静态分析", "objdump / IDA / Ghidra\n找危险函数、找 main 与输入点", C["purplebg"], C["purple"]),
        ("3. 动态分析", "gdb 跟踪输入与内存\n确认漏洞触发条件", C["tealbg"], C["teal"]),
        ("4. 确定漏洞类型", "栈溢出？UAF？\n格式化串？逻辑缺陷？", C["amberbg"], C["amber"]),
        ("5. 设计利用", "绕 canary / ASLR / PIE\n选泄露点与跳转目标", C["greenbg"], C["green"]),
        ("6. 本地验证", "构造 payload\n反复调试直到成功", C["pinkbg"], C["pink"]),
        ("7. 远程提交", "补上远程交互逻辑\n注意 libc 版本差异", C["slatebg"], C["slate"]),
    ]
    x = 26
    for name, desc, bg, fg in steps:
        c.box(x, 100, 122, 128, name, sub=desc, fill=bg, stroke=fg, size=13, radius=9)
        if x < 800:
            c.arrow(x + 122, 164, x + 134, 164, color=C["line"], sw=1.6, lsize=0)
        x += 134

    c.label(26, 268, "每一步的常用命令", size=14, weight="700", anchor="start")
    rows = [
        ["信息收集", "file ./pwn ; checksec --file=./pwn ; ldd ./pwn ; readelf -h ./pwn"],
        ["静态分析", "objdump -d ./pwn | less ; strings ./pwn ; nm ./pwn | grep read"],
        ["动态分析", "gdb ./pwn ; b *main ; run ; vmmap ; x/40gx $rbp-0x40"],
        ["利用编写", "python3 -c \"from pwn import *; print(ELF('./pwn').plt)\""],
    ]
    c.table(26, 282, 908, [110, 798], rows, head=["阶段", "命令"], size=11.5, rowh=25, mono_cols=(1,))

    c.note(26, 420, 908, [
        "三个最常见的翻车点：① 偏移算错（用 gdb 的 cyclic pattern 自动化定位）；",
        "② 远程 libc 版本和本地不一致（先泄露再对齐版本）；③ 忘了栈对齐导致 movaps 崩溃（补一个 ret 对齐）。",
    ], kind="danger", size=11.5)

    c.codeblock(26, 510, 908, [
        "# 定位偏移：让程序回显输入，用 cyclic 模式找到返回地址的位置",
        "from pwn import *",
        "pattern = cyclic(300)",
        "p.sendlineafter(b'name:', pattern)",
        "print(cyclic_find(p.recv()))",
    ], size=11.5, lh=18, title="别手算偏移")
    c.save(p("41-ctf-solve-flow.svg"))


def d42():
    c = Canvas(960, 600, title="常用系统调用速查")
    c.title("x86-64 常用 syscall 编号与参数寄存器", y=34, size=18)

    rows = [
        ["0", "read", "rdi=fd, rsi=buf, rdx=count", "从 fd 读数据到 buf"],
        ["1", "write", "rdi=fd, rsi=buf, rdx=count", "把 buf 写入 fd"],
        ["2", "open", "rdi=path, rsi=flags, rdx=mode", "打开文件"],
        ["3", "close", "rdi=fd", "关闭文件描述符"],
        ["9", "mmap", "rdi=addr, rsi=len, rdx=prot, r10=flags", "映射内存，可用来改权限"],
        ["10", "mprotect", "rdi=addr, rsi=len, rdx=prot", "修改内存页权限"],
        ["11", "munmap", "rdi=addr, rsi=len", "解除映射"],
        ["12", "brk", "rdi=addr", "调整数据段边界（堆）"],
        ["59", "execve", "rdi=path, rsi=argv, rdx=envp", "执行新程序"],
        ["60", "exit", "rdi=status", "退出进程"],
        ["62", "kill", "rdi=pid, rsi=sig", "发送信号"],
        ["231", "exit_group", "rdi=status", "退出整个线程组"],
    ]
    c.table(40, 84, 560, [50, 110, 240, 160], rows,
            head=["编号", "名称", "参数寄存器", "用途"], size=11.5, rowh=24, mono_cols=(0, 1, 2))

    ax = 630
    c.panel(ax, 84, 290, 150, "系统调用约定")
    c.text(ax + 16, 122, "rax = 系统调用号", size=12.5, anchor="start", family=MONO, fill=C["ink"])
    c.text(ax + 16, 150, "rdi rsi rdx r10 r8 r9", size=12.5, anchor="start", family=MONO, fill=C["ink"])
    c.text(ax + 16, 178, "= 参数 1~6", size=12.5, anchor="start", family=MONO, fill=C["ink"])
    c.text(ax + 16, 210, "执行 syscall 指令", size=12.5, anchor="start", family=MONO, fill=C["red"])

    c.panel(ax, 250, 290, 130, "注意")
    c.text(ax + 16, 286, "• rcx 与 r11 会被破坏", size=12, anchor="start", fill=C["ink"])
    c.text(ax + 16, 310, "• 第 4 个参数用 r10", size=12, anchor="start", fill=C["ink"])
    c.text(ax + 16, 334, "• 返回值在 rax（负值表示错误）", size=12, anchor="start", fill=C["ink"])
    c.text(ax + 16, 358, "• 需 16 字节栈对齐", size=12, anchor="start", fill=C["ink"])

    c.codeblock(630, 400, 290, [
        "// execve(\"/bin/sh\", 0, 0)",
        "xor rsi, rsi",
        "xor rdx, rdx",
        "push rsi",
        "mov rdi, 0x68732f6e69622f",
        "push rdi",
        "mov rdi, rsp",
        "mov al, 59",
        "syscall",
    ], size=11, lh=16)

    c.note(40, 470, 560, [
        "系统调用号可以在目标系统上查：",
        "  $ cat /usr/include/asm/unistd_64.h",
        "  或 $ausyscall --dump | grep execve",
    ], kind="info", size=11.5)
    c.save(p("42-syscall-table.svg"))


if __name__ == "__main__":
    for f in (d30, d31, d32, d33, d34, d40, d41, d42):
        f()
    print("part4/5 diagrams done")
