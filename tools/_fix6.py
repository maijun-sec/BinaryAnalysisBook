# -*- coding: utf-8 -*-
import io
p = r"D:\workspace\binary_analysis\README.md"
s = io.open(p, encoding="utf-8").read()
old = """## 在线阅读 / 本地构建

~~~
# 依赖：Python 3.8+（构建时使用项目内虚拟环境）"""
new = """## 在线阅读 / 本地构建

本仓库提供两种阅读方式：

1. **内置静态站点**（推荐）：纯 HTML，无需 Node，构建脚本见下方。
2. **GitBook CLI**：book/ 目录本身就是标准 GitBook 工程（README.md + SUMMARY.md + 章节目录），
   安装 GitBook 后执行 cd book && gitbook build 即可。

~~~
# 依赖：Python 3.8+（构建时使用项目内虚拟环境）"""
if old in s:
    s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("readme patched:", "GitBook CLI" in s)
