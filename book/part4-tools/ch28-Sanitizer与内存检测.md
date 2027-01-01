# 第 28 章 Sanitizer 与内存检测

> **本章目标**：学会用编译器自带的 Sanitizer 在运行时自动发现内存错误，并读懂它给出的报告，把「这个程序到底有没有漏洞」变成可验证的问题。
> - 理解 ASan 的影子内存与红区原理，知道它在什么时候会误报或不报
> - 用 UBSan 抓出整数溢出、越界索引等未定义行为
> - 看懂一份 ASan 报告中的错误类型、访问地址、分配点与释放点
> - 理解 Sanitizer 与 pwn 的关系：它能确认漏洞存在，但不能替代利用

## 28.1 Sanitizer 的工作方式：插桩加检查

Sanitizer 不是调试器，而是一套编译期插桩（instrumentation）加运行时检查的机制。编译器在生成代码时，为每一次内存访问、每一次整数运算插入额外的检查代码；运行时检查一旦发现问题，就打印一份报告并终止进程。

它解决的是人工审计的盲区问题。人读代码时容易漏掉「这个下标是不是超了」「这个长度是不是被截断了」这类细节，而编译器看得到每一次内存访问的确切地址和大小。把检查交给机器，人就可以把注意力放在逻辑本身。

图 28-1 画出这套机制与四种常用 Sanitizer 的分工。

![Sanitizer 插桩原理](../images/32-sanitizer-pipeline.svg)

**图 28-1 Sanitizer 插桩原理：编译期插桩、运行时检查、报告输出三个阶段，以及 ASan、UBSan、MSan、TSan 的对照**

| Sanitizer | 检出的问题 | 编译开关 | 要求 |
| --- | --- | --- | --- |
| ASan | 堆、栈越界、UAF、double free | `-fsanitize=address` | 目标重新编译 |
| UBSan | 整数溢出、越界索引、对齐、空指针 | `-fsanitize=undefined` | 目标重新编译 |
| MSan | 读取未初始化内存 | `-fsanitize=memory` | 目标与依赖全部插桩 |
| TSan | 数据竞争 | `-fsanitize=thread` | 目标重新编译 |

## 28.2 ASan：影子内存与红区

ASan（AddressSanitizer）的核心是影子内存（shadow memory）。

> **延伸**
> - ASan 会替换 `malloc`/`free`，并接管 `strcpy`、`memcpy`、`strlen` 等常见库函数的实现，因此即使这些函数本身没有插桩，涉及它们的越界也能被查出来。
> - 栈上的局部变量同样会被插入红区，栈缓冲区溢出因此也能被 ASan 抓到。
> - 释放掉的内存会被放进隔离区（quarantine），悬垂指针在相当长一段时间内仍指向不可访问的区域，从而被检查出来。

> **要点**
> - 应用内存的每 8 个字节对应影子区（shadow）里的 1 个字节，比值是 1 比 8。
> - 影子值为 0 表示这 8 个字节全部可访问；1 到 7 表示只有前若干个字节可访问；负值表示整片区域不可访问。

ASan 在每次分配的两侧插入红区（redzone），并把红区标记为不可访问。程序一旦越过边界读写红区，检查代码立刻发现影子值不对，打印报告并终止。

为了发现释放后使用（use-after-free），ASan 不会把释放掉的内存立刻归还给分配器，而是先放进隔离区（quarantine）保留一段时间——这段时间里那块内存不会被重新分配，悬垂指针才有机会被后续的访问检测到。

## 28.3 UBSan：未定义行为的检查清单

UBSan（UndefinedBehaviorSanitizer）检查的是 C 标准里「结果未定义」的行为，常见的有：

- 有符号整数溢出，比如 `int` 类型的最大值再加 1。
- 移位位数大于或等于类型位宽。
- 整数除以零。
- 数组下标越界，仅对编译期已知长度的数组有效。
- 空指针解引用。
- 对齐不满足要求，例如把指针转换成对齐要求更严格的类型（如 `int*` 转 `double*`）后再解引用。
- 对象大小或指针算术越界。

```bash
$ gcc -g -O1 -fsanitize=undefined -fno-sanitize-recover=all -o vuln_ubsan vuln.c
```

`-fno-sanitize-recover=all` 的作用是让检查失败时直接终止进程。默认情况下 UBSan 只打印一行警告然后继续执行，那样程序可能带着错误状态跑完后续逻辑，不利于定位问题。

如果希望错误直接触发异常而不是走库的报错流程，可以加 `-fsanitize-trap=undefined`，让编译器把检查改成一条陷入指令。这种写法在只关心「有没有未定义行为」而不关心错误消息时更干净。

```text
vuln.c:14:7: runtime error: signed integer overflow: 2147483647 + 1 cannot be represented in type 'int'
    14 |     i = i + 1;
      |       ^~~~~~
```

报告里包含文件名、行号、列号和触发的那一行源码，这是 UBSan 最好用的地方。

## 28.4 MSan 与 TSan

MSan（MemorySanitizer）检测读取未初始化内存。它的工作方式与其他 Sanitizer 不同：编译器把「已初始化」的标记同步写进影子内存，读取时如果发现对应的影子状态是「未初始化」，就报错。

> **注意**
> - MSan 只有 Clang 实现，而且要求目标程序及其依赖的库全部插桩。只要有一个未插桩的库，就会出现大量误报。因此 MSan 实际只适合能整体重新编译的项目，例如你自己写的、依赖很少的程序。

MSan 可以用 `MSAN_OPTIONS=track_origins=1` 打开「来源追踪」，报告里会额外指出未初始化的值最初来自哪里；代价是运行更慢、内存占用更高。TSan 也有自己的取舍：它靠给内存访问加时间戳来发现竞争，因此看不穿未插桩的库里的竞争，而且不能与 ASan 同时启用。

TSan（ThreadSanitizer）检测数据竞争（data race），即两个线程无同步地访问同一块内存，其中至少一个是写。它的报告会给两条栈回溯：一次是此前的写入位置，一次是当前触发竞争的访问位置。

```bash
$ gcc -g -O1 -fsanitize=thread -o vuln_tsan vuln.c
```

ASan 与 TSan 不能同时启用；ASan 与 UBSan 可以一起用。

## 28.5 编译与运行

准备一个同时含堆越界与整数溢出的程序：

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(void)
{
    char *buf = malloc(12);
    int i = 2147483647;

    if (buf == NULL) {
        return 1;
    }

    memset(buf, 'A', 13);    /* 越界写：分配了 12 字节却写了 13 字节 */
    i = i + 1;               /* 有符号整数溢出 */

    printf("%d %s\n", i, buf);
    free(buf);
    return 0;
}
```

```bash
$ gcc -g -O1 -fno-omit-frame-pointer -fsanitize=address -o vuln_asan vuln.c
$ gcc -g -O1 -fsanitize=undefined -fno-sanitize-recover=all -o vuln_ubsan vuln.c
$ gcc -g -O1 -fsanitize=address,undefined -o vuln_both vuln.c
$ ./vuln_asan
```

建议加上 `-fno-omit-frame-pointer`，这样栈回溯更完整。运行时的选项通过环境变量 `ASAN_OPTIONS` 与 `UBSAN_OPTIONS` 调整：

```bash
$ ASAN_OPTIONS=abort_on_error=1:detect_leaks=1:log_path=asan.log ./vuln_asan
$ UBSAN_OPTIONS=print_stacktrace=1:halt_on_error=1 ./vuln_ubsan
```

Linux 上 ASan 默认开启泄漏检测（LeakSanitizer），程序结束时报告没有被 `free` 的分配。`log_path` 让报告写进文件而不是标准输出，便于自动化收集。

## 28.6 读懂一份报告

```text
==12345==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x60200000eff4 at pc 0x0000004f2a1b bp 0x7ffd0c sp 0x7ffd0
READ of size 4 at 0x60200000eff4 thread T0
    #0 0x4f2a1b in vulnerable /tmp/vuln.c:4:12
    #1 0x7f4b0c in __libc_start_main /build/glibc/csu/libc-start.c:291

Address 0x60200000eff4 is located 0 bytes to the right of 12-byte region [0x60200000eff0,0x60200000effc)
allocated by thread T0 here:
    #0 0x5555 in malloc
    #1 0x4f29a4 in vulnerable /tmp/vuln.c:2:5

SUMMARY: AddressSanitizer: heap-buffer-overflow /tmp/vuln.c:4:12 in vulnerable
```

（示意输出。）逐行读：

- `ERROR` 行给出错误类型：`heap-buffer-overflow`、`stack-buffer-overflow`、`heap-use-after-free`、`attempting double-free`、`SEGV` 等。
- `READ of size 4` 或 `WRITE of size 13` 说明出错的是读还是写、一次多少字节；`thread T0` 是出错的线程。
- 第一段栈回溯是出错的位置；`allocated by` 之后是这块内存的分配点；如果是 UAF，还会有一段 `freed by` 给出释放点。
- `0 bytes to the right of 12-byte region` 表示越界访问发生在所分配区域的右侧紧邻位置，也就是偏移正好等于区域大小。
- 最后一行 `SUMMARY` 汇总错误类型、位置与函数名。

报告里的地址要变成函数名和源码行，靠的是符号化（symbolize）：ASan 会调用 `llvm-symbolizer` 或 `addr2line` 把地址还原成符号。所以发布时如果把符号剥掉了，报告就只剩地址，这时需要自己用 `addr2line -e ./vuln 0x4f2a1b` 还原。

三段栈回溯合起来，正好回答「哪里出错」「这块内存从哪来」「什么时候被释放」。

## 28.7 与 pwn 的关系：让程序提前崩溃

Sanitizer 对 pwn 而言不是「破坏工具」，反而有两处直接价值。

第一处是确认漏洞存在与位置。自己写的练习程序加 ASan 重新编译，一跑就知道有没有越界、有没有 UAF、UAF 的释放点在哪一行，比对着汇编猜快得多。写利用脚本之前先跑一遍 Sanitizer，可以避免把时间浪费在错误的方向上。

第二处是给「崩溃」一个精确的解释。普通崩溃只能看到 `SIGSEGV`，Sanitizer 能直接告诉你是哪种错误、读写了多少字节、偏移了多少。

> **警告**
> - Sanitizer 会改变内存布局。ASan 会在固定地址区间预留影子内存，并用自己的分配器替换 glibc 的 malloc/free，因此堆 chunk 的布局与原生完全不同。基于 ASan 报告推算 glibc 堆偏移的做法是错的。
> - Sanitizer 检测到错误就终止程序，程序不会继续走到你想观察的那条路径。想手工调试时，用 `-fsanitize-recover=address` 让它恢复执行，或干脆关掉 Sanitizer 重新编译一份。
> - 对只有二进制的题目，除非那个二进制本身就是带 Sanitizer 编译的（可用 `nm -D ./vuln | grep asan` 检查），否则无法插桩。

还有一条实用的用法：把 ASan 打开编译一份「参照版本」，把 ASan 关掉编译一份「真实版本」，两边跑同一组输入。参照版本负责精确报告漏洞位置，真实版本负责提供真实的内存布局与崩溃行为。两份二进制一起用，既能定位问题，又不破坏练习环境。

## 28.8 局限

| 限制 | 说明 |
| --- | --- |
| 需要重新编译 | 拿不到源码就无法插桩 |
| 改变内存布局 | 堆、栈布局与原生不同，地址与偏移不可直接套用 |
| 提前终止 | 出错即退出，观察不到后续路径 |
| 误报与漏报 | MSan 依赖未插桩的库会误报；某些逻辑漏洞（如只影响业务语义的越界）不会触发任何检查 |
| 性能开销 | ASan 大致慢一到两倍，TSan 更慢，不适合做性能测试 |

> **要点**
> - Sanitizer 的价值是「把可疑点变成确定结论」，不是「替代人工分析」。
> - 正确用法是：先用 Sanitizer 确认漏洞类型与位置，再关掉 Sanitizer 手工构造利用。

## 本章小结

- Sanitizer 的工作方式是编译期插桩、运行时检查、异常时打印报告并终止。
- ASan 用 1 比 8 的影子内存加红区检测越界、UAF 与 double free；MSan 检测未初始化读取但要求依赖全部插桩。
- UBSan 检测整数溢出、越界索引、对齐等未定义行为，报告直接给出行号与源码。
- 一份 ASan 报告要读三段：出错位置、分配点、释放点（UAF 时才有）。
- Sanitizer 改变了内存布局，因此只能用来确认漏洞，不能用来推导 glibc 堆偏移。
- 正确顺序是先用 Sanitizer 定位问题，再关闭它手工写利用。

## 动手实践

1. 编译并运行上面那段示例程序：

```bash
$ gcc -g -O1 -fno-omit-frame-pointer -fsanitize=address -o vuln_asan vuln.c
$ gcc -g -O1 -fsanitize=undefined -fno-sanitize-recover=all -o vuln_ubsan vuln.c
$ ./vuln_asan
$ ./vuln_ubsan
```

2. 在报告里找出：错误类型、读写方向与字节数、出错的源码行号、那块 12 字节内存的分配点分别在第几行。
3. 把 `memset(buf, 'A', 13)` 改成 `memset(buf, 'A', 12)`，重新编译运行，观察报告如何变化；再改成 `memset(buf, 'A', 11)`，看 ASan 是否保持沉默。
4. 制造一次释放后使用：

```c
#include <stdio.h>
#include <stdlib.h>

int main(void)
{
    char *buf = malloc(16);

    free(buf);
    printf("%c\n", buf[0]);    /* 释放后使用 */
    return 0;
}
```

```bash
$ gcc -g -O1 -fsanitize=address -o uaf vuln.c && ./uaf
```

在报告里同时找到 `allocated by` 与 `freed by` 两段回溯。
5. 用 `ASAN_OPTIONS=help=1` 列出 ASan 支持的环境变量，挑三个读说明，再改一个值重跑，观察行为变化。
