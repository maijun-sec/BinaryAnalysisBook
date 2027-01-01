# 二进制程序分析与 Pwn 入门

> 一本面向初学者的中文开源教程：从「机器码长什么样」一路讲到「怎么写出可用的漏洞利用」。

[![License: CC BY-NC 4.0](https://img.shields.io/badge/License-CC%20BY--NC%204.0-lightgrey.svg)](LICENSE)
[![语言](https://img.shields.io/badge/language-%E4%B8%AD%E6%96%87-blue.svg)](book/)

## 快速开始

| 形式 | 位置 |
| --- | --- |
| PDF（235 页 A4，章节独立起页、代码块不跨页、目录可点击） | [pdf/二进制程序分析与Pwn入门.pdf](pdf/) |
| **在线阅读（GitHub Pages）** | **https://maijun-sec.github.io/BinaryAnalysisBook/** |
| 本地静态站点 | [site/index.html](site/index.html) |
| Markdown 源稿 | [book/](book/) |
| 全书总目录 | [book/SUMMARY.md](book/SUMMARY.md) |

## 这本书讲什么

二进制分析与 pwn（漏洞利用）常被讲成一堆玄学名词：栈帧、canary、ret2libc、tcache。
本书的目标是把这些名词**还原成可以观察、可以验证的工程事实**：

- 每个概念都配**可运行的命令**与**可编译的代码**，而不是只给定义；
- 每个漏洞都讲清楚**成因、触发条件、可观察到的现象、修复方式**；
- 每条利用链都标注**前提条件**（编译选项、保护开关、关键假设），不把「能不能打」寄托在运气上；
- 31 张自绘技术图，把内存布局、栈帧、堆 chunk、调用约定这些抽象结构画成可以盯着一帧帧看的东西。

## 目录结构

| 部分 | 内容 | 章节数 |
| --- | --- | --- |
| 第 0 部分 | 如何使用这本书 | 1 |
| 第一部分 | 二进制分析基础：编译流程、ELF、加载过程、汇编、栈帧、安全编译选项 | 7 |
| 第二部分 | 二进制漏洞介绍：栈、堆、整数、指针、越界、格式化串、信息泄露、逻辑缺陷 | 9 |
| 第三部分 | 漏洞利用：控制流劫持、ROP、ret2libc、GOT/PLT、格式化串利用、堆利用、绕过保护、SROP | 9 |
| 第四部分 | 工具使用：静态分析、动态分析、Sanitizer、模糊测试、pwntools、环境搭建 | 6 |
| 第五部分 | 从入门到进阶：学习路线、解题工作流、速查表、进阶方向 | 4 |

全书 36 章、约 7.7 万中文字、31 张自绘技术图。

## 在线阅读 / 本地构建

本仓库提供两种阅读方式：

1. **内置静态站点**（推荐）：纯 HTML，无需 Node，构建脚本见下方。
2. **GitBook CLI**：book/ 目录本身就是标准 GitBook 工程（README.md + SUMMARY.md + 章节目录），
   安装 GitBook 后执行 cd book && gitbook build 即可。

~~~
# 依赖：Python 3.8+（构建时使用项目内虚拟环境）
python -m venv .venv
.venv/Scripts/python -m pip install markdown pygments pypdf pypdfium2 pillow

# 构建静态站点到 site/
.venv/Scripts/python tools/build_site.py

# 本地预览
python -m http.server 8000 --directory site
~~~

构建产物在 site/ 目录，是纯静态 HTML，可以直接用浏览器打开 index.html，也可用任意静态服务器托管。

### 重新生成 PDF

PDF 由「Markdown → 打印版 HTML → Chromium 打印管线」生成，脚本在 tools/ 下（需要 Node 与本机 Edge/Chrome）：

~~~
.venv/Scripts/python tools/build_print_html.py                 # 生成打印版 HTML
node tools/print_pdf.mjs --in pdf/book-print.html --out pdf/book-pass1.pdf
.venv/Scripts/python tools/pdf_analyze.py                      # 测量各章起始页
.venv/Scripts/python tools/build_print_html.py --pagemap pdf/pagemap.json
node tools/print_pdf.mjs --in pdf/book-print.html --out pdf/book-pass2.pdf
.venv/Scripts/python tools/pdf_finalize.py --in pdf/book-pass2.pdf --out "pdf/二进制程序分析与Pwn入门.pdf"
.venv/Scripts/python tools/pdf_check.py                        # 目录页码 / 代码块跨页 / 书签校验
~~~

## 目录结构说明

~~~
book/            Markdown 源稿（GitBook 风格）
  SUMMARY.md     总目录
  images/        31 张 SVG 技术图（由 tools/ 下的脚本生成）
  partN-xxx/     各部分章节
site/            构建好的静态站点（纯 HTML，含全文搜索与深浅色主题）
pdf/             成品 PDF（中间产物已忽略）
tools/
  svgkit.py      SVG 图示生成工具
  gen_*.py       各部分图示脚本
  build_site.py  静态站点构建器
  build_print_html.py / print_pdf.mjs   PDF 打印版生成
  pdf_*.py       PDF 终稿、校验与目检脚本
  verify.py / check_code.py / check_refs.py / audit_site.py   结构与引用校验
  proofread.py   全书机器校对扫描（错别字、标点、术语、围栏配对）
STYLE_GUIDE.md   写作规范
LICENSE          许可协议（CC BY-NC 4.0）
~~~

## 适合谁

- 会写 C 语言，但没接触过汇编与逆向的开发者；
- 想系统入门 CTF pwn 方向的学生；
- 需要给团队新人做 pwn 培训材料的人。

## 许可协议

本作品采用 **[知识共享 署名-非商业性使用 4.0 国际（CC BY-NC 4.0）](LICENSE)** 协议发布。
SPDX 标识：`CC-BY-NC-4.0`。

- **署名（Attribution）**：转载、改编或再分发本作品（含书稿、站点与 PDF）时，请注明作者与出处，并链接到本仓库。
- **非商业性（NonCommercial）**：不得用于商业目的。
- 协议全文见 [LICENSE](LICENSE)，也可在 <https://creativecommons.org/licenses/by-nc/4.0/deed.zh-hans> 查看中文版说明。

## 声明

本教程仅用于安全教学与漏洞研究。书中的示例程序均在本地构造，请勿用于未授权的测试。
