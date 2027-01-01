# 第 30 章 pwntools 使用

> **本章目标**：掌握 pwntools 的核心对象与常用接口，把「手工敲 socket 收发字节」变成几行可复用的 Python 代码。
> - 用 ELF、process、remote、gdb.debug 四类对象统一处理本地与远程目标
> - 用 context 设置架构与日志级别，让脚本的字节序不再出错
> - 用 ROP、fmtstr_payload、cyclic 构造 payload 并定位溢出偏移
> - 熟练使用常用 IO 方法，并知道 send 阻塞、gdb 找不到等常见报错的处理方式

本章示例基于 pwntools >= 4.0。

## 30.1 安装与依赖

```bash
$ sudo apt update
$ sudo apt install -y python3 python3-dev python3-pip gdb
$ python3 -m pip install --upgrade pwntools
$ python3 -c "from pwn import *; print(context.arch)"
```

pwntools 官方面向 Linux 与 macOS；Windows 上建议放进 WSL 里跑。

pwntools 依赖不少需要现场编译的扩展，装不上时最常见的原因是系统缺少编译工具链或头文件。装好后可以用 `python3 -c "from pwn import *; print(context.arch)"` 验证导入是否正常。命令行入口 `pwn` 除了 `checksec`，还有 `asm`、`elf`、`disasm` 等子命令，可以当小工具用。

多人共用一台机器时，建议用虚拟环境隔离依赖，避免不同项目的 pwntools 版本互相覆盖：

```bash
$ python3 -m venv ~/.venvs/pwn
$ source ~/.venvs/pwn/bin/activate
$ pip install --upgrade pwntools
```

升级依赖时 pwntools 会提示运行 `python3 -m pwnlib.update`，照做即可补齐可选组件。`python3-dev` 提供编译部分依赖所需的头文件，`gdb` 是 `gdb.debug()` 的前提。装完之后可以再用 `python3 -m pwnlib.update` 拉齐可选依赖。

pwntools 自带命令行入口 `pwn`，其中最常用的是 `pwn checksec`：

```bash
$ pwn checksec --file ./vuln
```

## 30.2 核心对象：ELF、process、remote、gdb

图 30-1 是一个 pwntools 脚本的骨架与常用 API 表。

![pwntools 脚本骨架](../images/34-pwntools-script.svg)

**图 30-1 pwntools 脚本骨架：上半部分是脚本的基本结构，下半部分是常用 API 与用途对照**

一个典型脚本长这样：

```python
from pwn import *

context.arch = 'amd64'          # 目标架构，决定 pack 的字节序与宽度
context.log_level = 'info'       # 改成 'debug' 可打印收发的数据

elf = ELF('./vuln')              # 解析目标 ELF
libc = ELF('./libc.so.6')        # 解析配套 libc

p = process('./vuln')            # 启动本地进程
# p = remote('127.0.0.1', 13337)  # 或连接远程服务
```

ELF 对象提供的信息：

| 写法 | 含义 |
| --- | --- |
| `elf.plt['puts']` | puts 在 PLT 中的地址 |
| `elf.got['puts']` | puts 在 GOT 中的地址 |
| `elf.symbols['main']` | main 的地址 |
| `elf.bss(0x100)` | .bss 中偏移 0x100 处的地址 |
| `elf.search(b'/bin/sh')` | 在文件中查找字符串的位置 |
| `elf.checksec()` | 打印安全属性 |
| `libc.symbols['system']` | libc 中 system 的偏移 |
| `libc.search(b'/bin/sh')` | libc 中 /bin/sh 的偏移 |

（表里的地址在本地运行时是文件内的虚拟地址；PIE 打开时，真正的地址要等程序运行起来、泄露基址之后才能算出来。）

除了表中的属性，ELF 对象还提供一些便捷方法：`elf.search(b'/bin/sh')` 在文件中查找字符串位置，`elf.bss(0x100)` 给出 .bss 中某处的地址，`elf.read(0x1000, 4)` 读文件指定偏移的内容，`elf.get_section_by_name('.text')` 取到具体的节对象。libc 对象用起来完全一样。

一个典型场景是把 `elf` 和 `libc` 两个对象配合起来：`elf` 提供目标自身的 PLT、GOT 与函数地址，`libc` 提供 libc 内部函数的偏移。泄露出 libc 基址之后，把 `libc.symbols['system']` 加上基址就得到真实地址，再配合 `rop.call()` 调用，整条利用链就串起来了。

本地与远程用同一套 IO 代码，差别只在构造目标对象那一行，这是 pwntools 最大的价值。

process 对象还提供了 `p.stdin`、`p.stdout`、`p.stderr` 三个管道对象，可以直接读写；`p.alive()` 判断进程是否还在运行，`p.poll()` 返回退出状态，`p.wait()` 等待结束，`p.clean()` 丢掉残留数据。remote 对象则多出 `p.sock`、`p.connected()` 这类网络相关的接口。

```python
# 附加到正在运行的进程做调试
import os
pid = os.fork()
if pid == 0:
    os.execv('./vuln', ['./vuln'])
else:
    gdb.attach(pid, 'b *main\nc\n')
```

`gdb.debug()` 是更常用的做法：它直接以调试模式启动目标，并把一段 GDB 脚本交给它执行。

```python
gdb.debug('./vuln', gdbscript='''
b *main
c
''')
```

`gdbscript` 的内容就是普通 GDB 命令，多行用三引号包裹。调试结束后进程退出，脚本随之结束，适合「先看清某个函数再继续写利用」的节奏。

## 30.3 context：架构与日志级别

`context` 是 pwntools 的全局配置，写在脚本最前面：

```python
context.binary = './vuln'        # 自动设置 arch 与 endian
context.log_level = 'debug'      # 打开后能看到 [+] Received / [>] Sent
```

除了 `arch` 与 `log_level`，常用的还有 `context.os`（决定用哪套系统调用约定，默认 `linux`）、`context.endian`（大小端，默认小端）、`context.bits`（由架构推导）。`context.clear()` 可以把全局配置恢复到初始状态，一份脚本里要切换多种架构时很有用。

- `context.arch`：`'amd64'`、`'i386'`、`'arm'`、`'aarch64'`、`'mips'` 等。架构错了，`p64` 与 `p32` 就会用错宽度。
- `context.binary = './vuln'`：直接读目标自动确定架构与端序，比手写 `context.arch` 更省心。
- `context.log_level`：`'debug'` 会打印每一笔收发数据，调试 IO 时非常有用；稳定后改成 `'info'` 或 `'error'`。
- `context.timeout`：全局超时，影响所有阻塞调用。

## 30.4 构造 payload

**ROP 链**

```python
rop = ROP(elf)
rop.call(elf.plt['puts'], libc.symbols['puts'])   # 调用 puts，把 puts 的真实地址打出来
rop.call(elf.plt['main'])                         # 再跳回 main，重新走一遍流程

print(rop.dump())                                 # 打印这条链由哪些 gadget 组成
payload = rop.chain()                             # 生成最终的字节串
```

`ROP` 会用 ropgadget 在二进制里挖掘 gadget。构造时如果目标地址不能含某些字节，可以加上 `badchars` 参数：

```python
rop = ROP(elf, badchars=b'\x00')
```

**格式化字符串写入**

```python
offset = 6                                       # 格式串参数从第几个位置开始
payload = fmtstr_payload(offset, {target_addr: value}, write_size='short')
```

`fmtstr_payload` 会自动构造出「先泄露、再对齐、最后用 %n 写入」的完整负载。

偏移量指的是格式串参数从第几个位置开始被 printf 读取，它取决于栈上的布局与调用约定，通常需要实测：先让程序打印一次栈上的若干个指针，找出其中看起来像栈地址的那个，它的位置就是偏移。pwntools 的 `fmtstr_payload` 已经处理了对齐与写入顺序，直接用即可。`write_size` 指定每次写入的字节数（'byte'、'short'、'int' 等）。偏移量通常先用 `cyclic` 的办法或打循环测试确定。

**定位溢出偏移**

```python
payload = cyclic(300)
p.sendline(payload)
# 程序崩溃后，在 gdb 里拿到被覆盖的返回地址，再用：
offset = cyclic_find(0x6161616161616161)
```

`cyclic_find` 既接受整数也接受字节串，返回该值在循环模式中的偏移。

构造 payload 时还有几个常用小工具：`p32` 与 `p64` 按架构打包整数，`flat()` 把若干值依次拼接，`fit()` 按字节数对齐到指定宽度，`elf.bss()` 取得可写的缓冲区地址，`asm()` 直接把汇编字符串汇编成机器码，`shellcraft` 则提供了现成的 shellcode 片段生成器。

## 30.5 常用 IO 方法

| 方法 | 作用 | 备注 |
| --- | --- | --- |
| `send(data)` | 发送原始字节 | 不补换行 |
| `sendline(data)` | 发送并追加换行 | 最常用 |
| `recv(n)` | 接收恰好 n 字节 | n 不足会一直等 |
| `recvline()` | 接收一行 | 含行尾换行 |
| `recvuntil(delim)` | 接收直到分隔符 | 含分隔符本身 |
| `recvall()` | 接收剩余全部数据 | 直到对端关闭 |
| `sendlineafter(delim, data)` | 等到分隔符后发送一行 | 远程交互首选 |
| `sendafter(delim, data)` | 等到分隔符后发送 | 不补换行 |
| `interactive()` | 接管输入输出 | 手动收尾时用 |
| `clean()` | 丢弃缓冲区里的残留数据 | 防止读到旧数据 |
| `unrecv(data)` | 把数据塞回缓冲区 | 用于构造假数据 |

典型交互骨架：

```python
p.recvuntil(b'name: ')        # 先等提示符，再发数据
p.sendlineafter(b'name: ', b'AAAA')
p.interactive()
```

> **注意**
> - pwntools 默认会一直等待对端数据。所有可能阻塞的调用都建议显式给 `timeout` 参数，或者设置 `context.timeout`。
> - `recvuntil` 用的分隔符必须和程序实际输出的完全一致，多一个空格或少一个换行都会卡住。打开 `context.log_level = 'debug'` 看清程序到底吐了什么。

`recvall` 与 `recv` 的区别值得注意：`recv(n)` 要求凑够 n 个字节才算成功，`recvall()` 则是把剩下的全部读光直到对端关闭。做「先收一大段再解析」的程序时用 `recvall()` 更省事，但也更容易因为对端不关闭而一直等，所以同样需要配合 `timeout` 使用。

所有接收类方法都接受 `timeout` 参数，写法是 `p.recvuntil(b'name: ', timeout=2)`。超时后 pwntools 会抛出异常，配合 `try/except` 就能把「程序没有按预期输出」这种情况变成可处理的分支，而不是让脚本直接崩掉。

## 30.6 本地调试与远程脚本的差异

| 方面 | 本地 | 远程 |
| --- | --- | --- |
| 目标对象 | `process('./vuln')` | `remote(host, port)` |
| libc 来源 | 本机就是 libc | 需要题目提供或从泄露地址反查 |
| PIE 基址 | 关闭 ASLR 后已知 | 必须先泄露 |
| 调试 | 可用 `gdb.debug()` | 无法直接调试，只能分析数据 |
| 失败表现 | 立刻崩溃退出 | 超时或连接断开 |

把脚本拆成「泄露地址、计算地址、构造 payload、触发漏洞」四个函数是个好习惯。远程测试失败时，先打印出泄露到的地址是否合理，再看构造出的 payload 长度是否与预期一致，这样能把问题定位到具体一段。

远程脚本要额外处理两类问题：程序没按预期输出时的超时，以及中途连接断开时的异常。写的时候把「泄露地址」「构造 payload」「触发漏洞」三段用函数分开，远程失败时能快速定位是哪一段出的问题。

## 30.7 常见报错与排查

| 现象 | 常见原因 | 处理 |
| --- | --- | --- |
| `ImportError: No module named pwnlib` | 没装或装到了别的 Python | `python3 -m pip install --upgrade pwntools`，确认解释器版本一致 |
| `ImportError: No module named 'cffi'` | 缺编译依赖 | 安装 `python3-dev` 后重装 |
| `Could not find gdb` | 没装 gdb 或不在 PATH | 安装 `gdb`；多架构用 `gdb-multiarch` |
| `Context arch mismatch` | `context.arch` 与目标不符 | 用 `context.binary = './vuln'` 自动设置 |
| `KeyError: 'main'` | 目标被 strip | 用 `nm` 找地址，或用 `elf.search` |
| 脚本卡在 `send` | 对端没在读，或没先收提示符 | 先 `recvuntil`；加 `timeout` |
| `EOFError` / 目标退出 | 程序崩了或正常结束 | 先分清是崩溃还是正常退出；崩溃时回看 debug 日志 |

排查的顺序建议固定下来：先看 debug 日志里的收发字节，再看架构与字节序是否匹配，最后才怀疑偏移和分隔符。绝大多数「脚本没反应」的问题在第一步就能看出来。

还有一类常见问题要单独记住：`p32` 与 `p64` 的宽度必须和目标架构一致。目标是 32 位却用了 `p64`，写出的地址会多出四个零，直接把栈打乱；目标开了 PIE 却用了文件里的绝对地址，也会在第一次使用时就崩掉。写脚本时用 `context.arch` 与 `context.binary` 统一管理，比手动记忆更可靠。

- 排查时先看 `debug` 日志，确认最后到底收发了什么。

调试顺序永远是：先让 `context.log_level = 'debug'` 跑一遍，把收发的原始字节抄下来；再怀疑字节序、偏移或分隔符。

## 本章小结

- pwntools 用 ELF、process、remote、gdb 四类对象覆盖「解析目标、跑目标、连目标、调目标」。
- `context.arch` 决定字节序与宽度，`context.log_level = 'debug'` 是排查 IO 问题的第一手段。
- `ROP` 挖 gadget 并生成链，`fmtstr_payload` 生成格式化字符串写入负载，`cyclic_find` 定位溢出偏移。
- 常用 IO 里 `recvuntil` 与 `sendlineafter` 组合使用最频繁，`clean()` 用来清掉残留数据。
- 本地与远程共用一套脚本，差别集中在目标对象、libc 来源和 PIE 基址三处。

一个实用的写法是让脚本自己决定连本地还是连远程：

```python
import sys

if len(sys.argv) > 1 and sys.argv[1] == 'remote':
    p = remote('127.0.0.1', 13337)
else:
    p = process('./vuln')
```

这样调试时用本地、提交时只改一个参数，不必维护两份脚本。
- 报错排查先看 debug 日志，再查架构、依赖与分隔符。

## 动手实践

1. 安装并验证：

```bash
$ python3 -m pip install --upgrade pwntools
$ python3 -c "from pwn import *; print(context.arch, context.bits)"
```

2. 写一个能跑通的骨架脚本：

```python
from pwn import *

context.binary = './vuln'
context.log_level = 'debug'

elf = ELF('./vuln')
libc = ELF('./libc.so.6')

p = process('./vuln')
p.recvuntil(b'name: ')
p.sendline(b'AAAA')
p.interactive()
```

3. 用 `elf.plt['puts']` 与 `libc.symbols['puts']` 构造一段泄露代码，并用 `rop.dump()` 打印链的结构，确认每个 gadget 的作用。

```python
rop = ROP(elf)
rop.call(elf.plt['puts'], libc.symbols['puts'])
rop.call(elf.plt['main'])
print(rop.dump())
```

4. 用 `cyclic` 定位溢出偏移：

```python
from pwn import *
context.arch = 'amd64'

p = process('./vuln')
p.sendline(cyclic(300))
# 崩溃后执行：
print(cyclic_find(0x6161616161616161))
```

5. 把脚本改成远程版，只改目标对象那一行，并给所有阻塞调用加上 `timeout`。
