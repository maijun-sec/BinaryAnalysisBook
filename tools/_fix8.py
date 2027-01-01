# -*- coding: utf-8 -*-
import io
p = r"D:\workspace\binary_analysis\tools\build_site.py"
s = io.open(p, encoding="utf-8").read()

figures_block = '''
FIGURES = [
    ("01-compile-pipeline.svg", "编译四阶段：预处理、编译、汇编、链接与各自的中间产物", "第一部分"),
    ("02-elf-structure.svg", "ELF 文件结构：ELF 头、Program Header、Section Header 与主要节", "第一部分"),
    ("03-process-memory-layout.svg", "进程虚拟地址空间：栈、共享库、堆、数据段与代码段", "第一部分"),
    ("04-dynamic-linking-flow.svg", "从 execve 到 main：内核映射、动态链接器与重定位", "第一部分"),
    ("05-x86-registers.svg", "x86-64 的 16 个通用寄存器与 RIP、RFLAGS、fs 段寄存器", "第一部分"),
    ("06-stack-frame-layout.svg", "栈帧布局、序言尾声与基于 rbp 的偏移速查", "第一部分"),
    ("07-security-features.svg", "NX、PIE、ASLR、Canary、RELRO、FORTIFY、CET 七种防护", "第一部分"),
    ("10-vuln-taxonomy.svg", "漏洞分类：按内存位置与缺陷类型两个维度展开", "第二部分"),
    ("11-stack-overflow.svg", "栈溢出前后对比：缓冲区、saved rbp 与返回地址被覆盖", "第二部分"),
    ("12-heap-chunk.svg", "glibc chunk 头部结构、size 标志位与各类 bin", "第二部分"),
    ("13-object-lifecycle.svg", "UAF、Double Free 与 DUP 三种生命周期事故", "第二部分"),
    ("14-integer-overflow.svg", "无符号回绕、有符号溢出、截断与符号混淆", "第二部分"),
    ("15-oob-offbyone.svg", "数组合法区间与 off-by-one 读写越界一字节", "第二部分"),
    ("16-format-string.svg", "可控格式串的危害与 %x、%s、%n 的能力边界", "第二部分"),
    ("17-info-leak.svg", "栈、libc、二进制、堆四类信息泄露及其用途", "第二部分"),
    ("20-control-flow-hijack.svg", "从覆盖返回地址到劫持控制流的完整链条", "第三部分"),
    ("21-rop-chain.svg", "ROP 链在栈上的排布与常用 gadget 一览", "第三部分"),
    ("22-ret2libc.svg", "泄露 libc、计算基址、调用 system 的两段式流程", "第三部分"),
    ("23-got-plt.svg", "PLT 桩代码、延迟绑定、GOT 状态与 RELRO 的影响", "第三部分"),
    ("24-fmtstr-arbitrary-write.svg", "定位偏移、泄露地址、用 %n 写入的三步利用", "第三部分"),
    ("25-heap-exploit-chain.svg", "tcache poisoning 六步链条与经典 house 原语", "第三部分"),
    ("26-bypass-matrix.svg", "各保护机制、阻断对象、绕过思路与难度对照", "第三部分"),
    ("27-shellcode-onegadget.svg", "自写 shellcode 与 one_gadget 两条捷径", "第三部分"),
    ("30-toolchain-map.svg", "静态分析、动态分析、利用编写、检测自动化四类工具", "第四部分"),
    ("31-gdb-workflow.svg", "GDB 五阶段工作流与常用命令速查", "第四部分"),
    ("32-sanitizer-pipeline.svg", "Sanitizer 插桩原理与 ASan、UBSan、MSan、TSan 对照", "第四部分"),
    ("33-fuzzing-loop.svg", "覆盖率引导的模糊测试循环", "第四部分"),
    ("34-pwntools-script.svg", "pwntools 脚本骨架与常用 API", "第四部分"),
    ("40-roadmap.svg", "四阶段学习路线图与各阶段产出物", "第五部分"),
    ("41-ctf-solve-flow.svg", "CTF 解题七步流程与常用命令", "第五部分"),
    ("42-syscall-table.svg", "常用系统调用编号、参数寄存器与调用约定", "第五部分"),
]


def build_figures():
    cards = []
    for name, cap, part in FIGURES:
        cards.append(
            '<figure class="fig"><img src="images/%s" alt="%s" loading="lazy">'
            '<figcaption><b>%s</b><span>%s</span></figcaption></figure>'
            % (name, html.escape(cap), html.escape(cap), html.escape(part))
        )
    body = (
        '<section class="hero" style="padding-bottom:10px">'
        '<h1 style="font-size:32px">全部图示索引</h1>'
        '<p class="sub">全书 %d 张技术图，全部由 tools/ 下的绘图脚本生成，随书可改可重绘。</p>'
        '</section><section class="figgrid">%s</section>' % (len(FIGURES), "".join(cards))
    )
    return """<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>全部图示索引 | __BOOK__</title>
<link rel="stylesheet" href="assets/style.css">
</head>
<body>
<header class="topbar">
  <button class="btn menu-btn" id="menuBtn" title="目录">☰</button>
  <a class="brand" href="index.html"><span class="logo">BP</span><span>__BOOK__</span></a>
  <span class="spacer"></span>
  <div class="searchbox">
    <input id="searchInput" type="search" placeholder="搜索全书内容…" autocomplete="off">
    <kbd>Ctrl K</kbd>
  </div>
  <button class="btn" id="themeBtn" title="切换主题">☾</button>
</header>
<aside class="sidebar">
<div class="side-part">图示</div>
<a class="side-link" href="figures.html">全部图示索引</a>
<div class="side-part">开始之前</div>
<a class="side-link" href="part0-start/ch00-如何使用这本书.html"><span class="num">00</span>第 0 章 如何使用这本书</a>
__SIDEBAR__
</aside>
<div class="main">
__BODY__
</div>
<div id="searchPanel"></div>
<script>window.__SEARCH_INDEX__ = "search-index.json";</script>
<script src="assets/app.js"></script>
</body>
</html>
"""

'''

# 1) 插入 FIGURES 与 build_figures
anchor = "def render_page("
assert anchor in s
s = s.replace(anchor, figures_block.lstrip("\n") + "\n" + anchor, 1)

# 2) 在 main() 中生成 figures.html
old_main = '''    # 首页
    idx_body = build_index(parts)
    with open(os.path.join(SITE, "index.html"), "w", encoding="utf-8", newline="\\n") as f:
        f.write(idx_body)
'''
new_main = '''    # 首页
    idx_body = build_index(parts)
    with open(os.path.join(SITE, "index.html"), "w", encoding="utf-8", newline="\\n") as f:
        f.write(idx_body)

    # 图示索引页
    side = []
    for part in parts:
        side.append('<div class="side-part">%s</div>' % html.escape(part["title"]))
        for ch in part["chapters"]:
            href = ch["src"].replace(".md", ".html").replace("/", "/")
            num = ""
            m = re.match(r"^第\\s*(\\d+)\\s*章", ch["title"])
            if m:
                num = '<span class="num">%s</span>' % m.group(1).zfill(2)
            side.append('<a class="side-link" href="%s">%s%s</a>' % (href, num, html.escape(ch["title"])))
    fig_html = build_figures().replace("__SIDEBAR__", "\\n".join(side))
    fig_html = fig_html.replace("__BOOK__", html.escape(BOOK_TITLE)).replace("__BODY__", body_html)
    with open(os.path.join(SITE, "figures.html"), "w", encoding="utf-8", newline="\\n") as f:
        f.write(fig_html)
'''
assert old_main in s
s = s.replace(old_main, new_main, 1)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("builder patched for figures page")
