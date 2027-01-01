# 《二进制程序分析与 Pwn 入门》写作规范

## 0. 定位与读者

- 面向已经会写 C 语言、但没接触过逆向与 pwn 的读者。
- 目标是建立**完整的概念地图**与**能动手的能力**，不追求内核级深度。
- 铁律：宁可少讲，不可讲错。宁可用「示意」标注，也不要编造具体数值。

## 1. 文件与目录

- 每章一个 Markdown 文件，命名 chNN-中文标题.md（NN 两位数，与章号一致）。
- 图片引用一律写成相对路径：../images/xxx.svg（章文件位于 book/partN-xxx/ 目录下）。
- 只允许创建自己负责目录下的文件；**禁止修改 book/images/ 与其他章目录**。

## 2. 每章结构（严格遵守）

~~~
# 第 N 章 章节名

> **本章目标**：一句话说清读完能做什么，随后用 2~4 条列出具体能力点。

## N.1 小节标题

正文……

## N.2 小节标题

正文……

## 本章小结

- 3~6 条要点，每条一句话。

## 动手实践

1. 具体、可执行的步骤（给出命令）。
2. ……
~~~

- 标题层级只用一级井号（章）、二级井号（小节）、必要时三级井号（子要点），不超过三级。
- 小节编号必须写成 N.M 形式，N 为章号。
- 章末固定两个二级标题：本章小结、动手实践，顺序不变。

## 3. 语言与排版（GitBook 风格）

- 段落短，一段只讲一件事；能用列表就不要写长段落。
- 提示框统一用引用块，四选一：要点 / 注意 / 警告 / 延伸。写法如下：

> **要点**
> - 一条要点
> - 另一条要点

- 代码块必须标注语言：c / cpp / bash / python / asm / gdb / text。
- 表格用 Markdown 表格，列数不超过 4。
- **不使用 emoji**；不写「接下来我们来看」「值得注意的是」「相信大家」这类口水话。
- 术语首次出现给出中英文，如「栈帧（stack frame）」「原语（primitive）」。
- 中文与英文、代码之间留空格；正文标点用中文全角（代码内除外）。

## 4. 图示使用规范

- 每章至少引用 1 张本书提供的图（图清单见文末），用 Markdown 图片语法。
- 图片下方空一行，紧跟一行**加粗图注**，格式：

~~~
![栈帧结构示意](../images/06-stack-frame-layout.svg)

**图 6-1 一个典型函数栈帧的内存布局**
~~~

- 图注要解释「图里该看什么」，不要只是重复文件名。
- 只允许引用清单中的文件名；写入前先确认文件存在（用 glob 或 read 校验目录）。

## 5. 技术准确性红线

- 寄存器名、指令语义、系统调用号、段名必须正确。
- 不确定的数值一律不写；教学示意值必须标注「（示意）」。
- C 示例必须能通过 gcc -Wall 编译；示例附近给出编译命令。
- 汇编示例统一用 **Intel 语法**，并提醒 objdump 默认输出 AT&T 语法。
- 涉及 glibc 版本差异必须注明版本，例如：
  - tcache：glibc 2.26 引入
  - tcache double-free 检测：glibc 2.29 加入
  - safe-linking：glibc 2.32 加入
  - __free_hook / __malloc_hook：glibc 2.34 移除
  - GOT 表项布局在 glibc 2.32 之后有所调整
- 不得编造 CVE 编号、比赛名称、工具不存在的功能。
- 利用类代码必须标注三件事：**目标编译选项**、**保护开关情况**、**关键假设**。

## 6. 代码示例规范

- 完整示例给完整可编译代码（含 main 函数）；片段必须显式标注「（片段）」。
- 漏洞代码给出「漏洞版 / 修复版」对照，修复版要说清修的是什么。
- pwntools 示例用 python 代码块，注明依赖 pwntools >= 4.0。
- 关键行必须加注释说明作用。

## 7. 篇幅与配比

- 正文 2000~3500 字（代码、图注不计入）。
- 每章至少 3 个代码块、1 张图、1 个表格。

## 8. 交付前自检清单

- [ ] 文件名与章号一致，文件写在指定目录。
- [ ] 含「本章小结」与「动手实践」两个二级标题。
- [ ] 所有 ../images/*.svg 引用真实存在。
- [ ] 每个代码块都标了语言。
- [ ] 无 emoji、无口水话。
- [ ] 无编造数值、无编造工具功能。
- [ ] 小节编号为 N.M 形式。

---

## 本书图示清单（book/images/）

| 文件名 | 内容 |
| --- | --- |
| 01-compile-pipeline.svg | 预处理、编译、汇编、链接四阶段与中间产物 |
| 02-elf-structure.svg | ELF 头、Program Header、Section Header 与主要节的布局 |
| 03-process-memory-layout.svg | 进程虚拟地址空间：栈、共享库、堆、数据段、代码段 |
| 04-dynamic-linking-flow.svg | execve 到映射段、ld.so、重定位、main 的加载流程 |
| 05-x86-registers.svg | 16 个通用寄存器各位宽与 RIP、RFLAGS、fs |
| 06-stack-frame-layout.svg | 栈帧布局、序言尾声、rbp 偏移速查表 |
| 07-security-features.svg | NX、PIE、ASLR、Canary、RELRO、FORTIFY、CET 七个特性 |
| 10-vuln-taxonomy.svg | 漏洞分类：按内存位置与缺陷类型两个维度 |
| 11-stack-overflow.svg | 栈溢出前后对比：buf、saved rbp、返回地址被覆盖 |
| 12-heap-chunk.svg | glibc chunk 头部结构、size 标志位、各类 bin |
| 13-object-lifecycle.svg | UAF、Double Free、DUP 三种生命周期事故时间线 |
| 14-integer-overflow.svg | 无符号回绕、有符号溢出、截断、符号混淆、校验与使用不一致 |
| 15-oob-offbyone.svg | 数组合法区间与 off-by-one 读写越界一字节 |
| 16-format-string.svg | printf 格式串危险用法、%x %s %n 能力与参数传递 |
| 17-info-leak.svg | 栈、libc、二进制、堆四类泄露及其用途 |
| 20-control-flow-hijack.svg | 覆盖返回地址到劫持控制流的完整链条 |
| 21-rop-chain.svg | ROP 链在栈上的排布与常用 gadget 表 |
| 22-ret2libc.svg | 泄露 libc、计算地址、调用 system 的两段式流程 |
| 23-got-plt.svg | PLT 桩代码、延迟绑定、GOT 三种状态与 RELRO 的影响 |
| 24-fmtstr-arbitrary-write.svg | 定位偏移、泄露地址、%n 写入的三步利用 |
| 25-heap-exploit-chain.svg | tcache poisoning 六步链条与经典 house 原语 |
| 26-bypass-matrix.svg | 各保护机制、阻断对象、绕过思路与难度对照表 |
| 27-shellcode-onegadget.svg | 自写 shellcode 与 one_gadget 两条捷径 |
| 30-toolchain-map.svg | 静态分析、动态分析、利用编写、检测自动化四类工具 |
| 31-gdb-workflow.svg | GDB 五阶段工作流与常用命令速查 |
| 32-sanitizer-pipeline.svg | Sanitizer 插桩原理与 ASan、UBSan、MSan、TSan 对照 |
| 33-fuzzing-loop.svg | 覆盖率引导的模糊测试循环 |
| 34-pwntools-script.svg | pwntools 脚本骨架与常用 API 表 |
| 40-roadmap.svg | 四阶段学习路线图与产出物 |
| 41-ctf-solve-flow.svg | CTF 解题七步流程与常用命令 |
| 42-syscall-table.svg | 常用系统调用编号、参数寄存器与调用约定 |
