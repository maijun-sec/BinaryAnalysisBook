# -*- coding: utf-8 -*-
import io, re
p = r"D:\workspace\binary_analysis\book\part0-start\ch00-如何使用这本书.md"
s = io.open(p, encoding="utf-8").read()

pairs = [
("~~~\n源码  →  编译", "~~~text\n源码  →  编译"),
("~~~\n# 第 N 章 章节名", "~~~text\n# 第 N 章 章节名"),
("~~~\ndocker pull pwntools/pwntools", "~~~bash\ndocker pull pwntools/pwntools"),
("~~~\ngcc --version && gdb --version", "~~~bash\ngcc --version && gdb --version"),
("~~~\npip3 install pwntools", "~~~bash\npip3 install pwntools"),
("~~~\n$ gcc -o hello hello.c", "~~~bash\n$ gcc -o hello hello.c"),
("~~~\n$ readelf -h hello", "~~~bash\n$ readelf -h hello"),
("~~~\n$ gdb ./hello", "~~~gdb\n$ gdb ./hello"),
]
for a, b in pairs:
    if a in s:
        s = s.replace(a, b, 1)

extra = """
## 0.9 全书图示索引

全书 31 张技术图全部由本书的绘图脚本生成（tools/ 目录下的 svgkit.py 与 gen_*.py），可以按需修改后重新生成。图的分工大致如下：

| 部分 | 图示 | 作用 |
| --- | --- | --- |
| 第一部分 | 编译流程、ELF 结构、进程内存布局、动态链接流程、寄存器、栈帧、安全特性 | 建立「二进制长什么样」的整体印象 |
| 第二部分 | 漏洞分类、栈溢出、堆 chunk、对象生命周期、整数溢出、off-by-one、格式化串、信息泄露 | 把每类漏洞的内存现场画清楚 |
| 第三部分 | 控制流劫持、ROP 链、ret2libc、GOT/PLT、格式化串任意写、堆利用链、绕过矩阵、shellcode | 把利用链的每一步可视化 |
| 第四部分 | 工具全景、GDB 工作流、Sanitizer、模糊测试、pwntools | 说明工具在什么时候出场 |
| 第五部分 | 学习路线、解题流程、系统调用表 | 把方法论固化下来 |

如果你想自己画图，tools/svgkit.py 提供了一套极简的绘图接口（box / arrow / codeblock / table / note 等），几十行代码就能产出一张风格统一的图。

"""

anchor = "\n## 本章小结\n"
if "0.9 全书图示索引" not in s:
    s = s.replace(anchor, extra + anchor, 1)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ch00 updated")
