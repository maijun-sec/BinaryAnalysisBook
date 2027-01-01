import io
p = r"D:\workspace\binary_analysis\book\part0-start\ch00-如何使用这本书.md"
s = io.open(p, encoding="utf-8").read()
old = """## 0.1 小节标题

正文，使用短段落与列表；关键提示用引用块标出。

## 0.2 小节标题

代码块、表格、图示穿插其中。

## 本章小结

- 三到六条要点，串起本章的逻辑主线。

## 动手实践

1. 可以立刻打开终端执行的步骤。
"""
new = """~~~
# 第 N 章 章节名

> **本章目标**：读完这一章你能做什么。

## N.1 小节标题

正文，使用短段落与列表；关键提示用引用块标出。

## N.2 小节标题

代码块、表格、图示穿插其中。

## 本章小结

- 三到六条要点，串起本章的逻辑主线。

## 动手实践

1. 可以立刻打开终端执行的步骤。
~~~
"""
assert old in s, "pattern not found"
s = s.replace(old, new)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ch00 template block fixed")
