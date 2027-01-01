# 第 13 章 越界访问与 off-by-one

> **本章目标**：区分越界读与越界写的危害，学会用「长度差恰好为 1」识别 off-by-one，并理解终止符缺失如何制造越界。
> - 说清 OOB 读与 OOB 写各自带来什么后果。
> - 归纳全局数组、栈数组、堆数组三类场景的差异。
> - 掌握 off-by-one 的识别方法，以及 off-by-null 与 off-by-one 的差异。

## 13.1 越界读与越界写

越界访问（out-of-bounds access，简称 OOB）指读写落在合法区间之外。读与写的危害完全不同：

| 类型 | 后果 | 典型用途 |
| --- | --- | --- |
| 越界读 | 泄露相邻内存的内容 | 拿栈地址、libc 地址、堆指针、canary 字节 |
| 越界写 | 破坏相邻内存的内容 | 改写返回地址、chunk 元数据、GOT 表项、函数指针 |

越界读是攻击链的第一环，通常无害无感；越界写是决定性的一环，一旦命中关键数据就可能直接接管控制流。两者也可以组合：先用读泄露 canary，再用写精确覆盖。

## 13.2 三类越界场景

| 场景 | 越界后落在谁身上 | 危害 |
| --- | --- | --- |
| 全局数组（data / BSS） | 相邻全局变量，或 GOT 表项 | 改写函数指针或全局标志 |
| 栈数组 | 局部变量、canary、saved rbp、返回地址 | 控制流破坏 |
| 堆数组 | 下一个 chunk 的头部（prev_size 与 size） | 堆元数据破坏 |

堆上的 off-by-one 尤其致命：用户数据末尾多写一个字节，落点正好是下一个 chunk 的 size 字段低字节。size 的低字节被改动，分配器对这块内存的认知就变了，后续的分配、合并与释放都会走向不可预测的分支。

## 13.3 终止符缺失导致的越界

字符串在 C 里依赖终止符。strcpy、strcat、sprintf 这类函数都不检查目标容量，strlen 则依赖终止符来确定长度。于是终止符缺失会同时制造两种越界：

```c
/* 漏洞版：读入时没有补终止符，随后按字符串处理 */
#include <unistd.h>
#include <stdio.h>
#include <string.h>

int main(void)
{
    char buf[32];
    ssize_t n = read(0, buf, sizeof(buf));   /* 漏洞点一：没有为终止符留位置 */
    if (n < 0) return 1;
    printf("%s\n", buf);                     /* 漏洞点二：strlen 会读到 buf 之外 */
    return 0;
}
```

printf 内部的 strlen 会一直向后找零字节，直到撞上栈上某个恰好为零的字节为止。如果输入把栈上后续的字节全部填满非零值，它就会一路读到不可访问的页面，触发 SIGSEGV；如果提前撞上了零字节，它就把那段内存当作字符串打印出来——**这本身就是一次信息泄露**。

修复版：

```c
/* 修复版：读入长度受限，且显式补终止符 */
#include <unistd.h>
#include <stdio.h>

int main(void)
{
    char buf[32];
    ssize_t n = read(0, buf, sizeof(buf) - 1);  /* 关键：留出一个字节给终止符 */
    if (n < 0) return 1;
    buf[n] = '\0';                              /* 关键：显式写入终止符 */
    printf("%s\n", buf);
    return 0;
}
```

注意 strncpy 的陷阱：它最多写入 n 个字节，但**不会自动补终止符**，当源串长度不小于 n 时，目标缓冲区最后一个字节仍然是垃圾。稳妥的写法是 strncpy 之后手工补一个零字节，或者直接用 snprintf。

## 13.4 off-by-one 的识别方法

off-by-one（差一错误）指的是越界的幅度恰好是一个字节或一个元素。识别它的判据很具体：

> **写入长度与缓冲区声明长度之差恰好为 1；或者循环边界少了一轮（该用 < 却用了 <=）。**

图 13-1 给出了合法区间与越界一格的关系：

![数组合法区间与 off-by-one](../images/15-oob-offbyone.svg)

**图 13-1 这张图要读的是 buf[0] 到 buf[3] 是合法区间，buf[4] 开始就是越界；如果程序声明 buf[4] 却写到了 buf[4]，那这个错误就是差一错误。图右侧分别给出写越界与读越界各一字节的后果。**

典型的 off-by-one 写法有三种：

```c
/* 片段：三种典型的差一写法 */
char buf[32];
for (int i = 0; i <= 32; i++) buf[i] = getchar();   /* 循环上界多了一轮 */

char other[64];
strcpy(other, user_input);                           /* 源串恰好 64 字节时会写 65 字节 */

char small[8];
memcpy(small, src, 9);                              /* 长度常量比容量大 1 */
```

第二种尤其隐蔽：strcpy 的语义是「拷贝源串并补一个终止符」，因此它写入的字节数是 strlen(src) + 1。目标缓冲区必须比源串长度**多一个字节**才能容纳终止符。

## 13.5 off-by-null 与 off-by-one

两者都只越界一个字节，区别在于溢出的那个字节是什么：

| 类型 | 溢出字节 | 常见效果 |
| --- | --- | --- |
| off-by-null | 0x00 | 清零相邻对象的最低字节，常用于抹掉某个标志位或长度字段 |
| off-by-one | 任意字节 | 篡改相邻对象最低字节，例如改写 chunk 的 size 低位 |

识别方法：看溢出写入的字节是不是零。off-by-null 的危险性在于它「看起来无害」——清零一个字节往往不会立刻触发崩溃，却能悄悄改变程序的行为。

## 13.6 两种结果：相邻对象还是不可访问页

越界之后会发生什么，取决于越界落点：

1. **落在相邻对象上**：读写都成功，程序继续运行。写越界表现为静默破坏（数据被改、校验和不再匹配），读越界表现为静默泄露。这类问题在测试中往往不会主动暴露。
2. **落在不可访问的页上**：触发页错误，内核投递 SIGSEGV，进程立刻崩溃。这类问题反而更容易被发现。

因此「测试时没崩」不能作为「代码安全」的证据。一段有越界的程序可能恰好一直落在相邻对象上，直到某天输入变长才崩掉。

## 13.7 漏洞版与修复版

```c
/* 漏洞版：循环上界多了一轮，写越界一个字节 */
#include <stdio.h>
#include <string.h>

static void copy_line(char *dst, size_t cap, const char *src)
{
    size_t i = 0;

    for (; i < cap && src[i] != '\0'; i++)
        dst[i] = src[i];
    dst[i] = '\0';          /* i 可以等于 cap，写入 dst[cap]，越界一个字节 */
}

int main(void)
{
    char buf[16];
    copy_line(buf, sizeof(buf), "0123456789abcdefghij");
    printf("%s\n", buf);
    return 0;
}
```

```c
/* 修复版：为终止符预留位置，写入下标始终小于容量 */
#include <stdio.h>
#include <string.h>

static int copy_line(char *dst, size_t cap, const char *src)
{
    size_t i = 0;

    if (cap == 0) return -1;
    for (; i + 1 < cap && src[i] != '\0'; i++)   /* 关键：i + 1 < cap */
        dst[i] = src[i];
    dst[i] = '\0';                                 /* 关键：下标最大为 cap-1 */
    return (int)i;
}

int main(void)
{
    char buf[16];
    if (copy_line(buf, sizeof(buf), "0123456789abcdefghij") < 0) return 1;
    printf("%s\n", buf);
    return 0;
}
```

修复版改了两处：循环条件写成 i + 1 < cap 为终止符留位置，写入终止符时下标最多是容量减一。用 AddressSanitizer 可以直接指出这类错误：

```bash
$ gcc -fsanitize=address -g -o obo obo.c
$ ./obo
==12345==ERROR: AddressSanitizer: stack-buffer-overflow on address 0x7fff...
WRITE of size 1 at 0x7fff... thread T0
（示意）
```

## 13.8 动态数组扩容与 realloc 陷阱

动态数组的扩容是 off-by-one 与悬垂指针的高发地带：

```c
/* （片段）动态数组扩容的两种写法 */
#include <stdlib.h>

static char *grow_bad(char *p, size_t n)
{
    p = realloc(p, n);              /* 错误一：失败时丢失原指针，内存泄漏 */
    return p;                       /* 错误二：块可能被搬走，旧指针全部悬垂 */
}

static char *grow_ok(char *p, size_t n)
{
    char *q = realloc(p, n);        /* 正确：先用临时指针接住返回值 */
    if (q == NULL) return p;        /* 失败时保留原指针，由调用方决定 */
    return q;
}
```

两个要点：

- **先算新大小再分配**：容量翻倍时 2 * n 本身可能溢出（第 11 章），应当用 __builtin_mul_overflow 检查。
- **用临时指针接收结果**：p = realloc(p, ...) 的写法在失败时会丢掉原指针；正确写法是 q = realloc(p, n)，成功后再让 p 指向新块。

还有一条容易忽略的规则：realloc 成功返回的新指针可能与旧指针不同，因此所有在扩容前保存的该块内部指针（数组元素地址、结构体里的自引用指针）在扩容后全部失效，必须重新计算。

## 13.9 越界读如何转化为信息泄露

越界读本身危害有限，危害在于它读到的内容：

| 越界落点 | 读到的内容 | 用途 |
| --- | --- | --- |
| 栈上 canary 附近 | canary 的低字节（固定为零） | 确认 canary 的位置，再配合逐字节泄露拼出完整值 |
| 栈上的指针变量 | 栈地址、libc 地址 | 算出基址 |
| 堆上相邻 chunk 的头部 | fd 与 bk 指针、size | 摸清堆布局 |
| 全局变量区 | 全局指针、GOT 表项地址 | 定位可改写的位置 |

因此「读一字节」和「读四字节」的价值可能相差很大，而能读多少完全取决于越界的长度。canary 的最低字节恒为零这一点，让只读一个字节就能确认 canary 的位置；完整值仍需要逐字节泄露。

## 13.10 边界检查的三条实践规则

1. **每个索引都要有对应的上界检查，且检查使用的类型与索引类型一致。** 越界判定用 size_t、索引用 int 时，负下标会被转成巨大的正数而绕过检查。
2. **处理字符串先算长度，并把终止符算进去。** 目标容量必须大于等于 strlen(src) + 1。
3. **用带长度的接口代替无边界接口。** snprintf 取代 sprintf，strnlen 取代 strlen 做边界检查，memcpy 的长度参数必须来自已校验的变量。

## 13.11 常见字符串与内存函数各自的边界行为

| 函数 | 目标容量检查 | 是否写终止符 | 使用建议 |
| --- | --- | --- | --- |
| strcpy | 无 | 会 | 避免使用 |
| strncpy | 最多写 n 个字节 | 不保证 | 之后手工补零 |
| strcat | 无 | 会 | 避免使用 |
| strncat | 最多追加 n 个字节 | 会（另加终止符） | 目标容量须再减 1 |
| sprintf | 无 | 会 | 避免使用 |
| snprintf | 有 | 会 | 首选 |
| memcpy | 无 | 不写 | 长度必须自证 |
| memmove | 无 | 不写 | 长度必须自证 |

表里最值得注意的两行是 strncpy 与 memcpy：前者看似有长度参数却不管终止符，后者的长度完全靠调用者保证。任何一次「长度自证」失败都会变成越界写。

另外注意 strncat 的容量要求：它的第三个参数是「最多追加多少字节」，并且总会追加终止符，所以目标缓冲区必须额外留出 1 字节的终止符位置。

## 本章小结

- 越界读主要造成信息泄露，越界写主要破坏控制数据，二者在攻击链里前后相接。
- 全局数组越界落在相邻全局变量，栈数组越界落在 canary 与返回地址，堆数组越界落在下一个 chunk 的头部。
- 终止符缺失会同时制造越界读与越界写，修复要留位置并显式补零。
- off-by-one 的判据是长度差恰好为 1，循环边界用错比较符是常见来源。
- off-by-null 溢出的是零字节，off-by-one 溢出的是任意字节；越界落在相邻对象时不会崩溃，不能据此判断安全。

## 动手实践

1. 编译第 13.7 节的漏洞版，用 AddressSanitizer 观察越界位置：

   ```bash
   gcc -O0 -g -fsanitize=address -o obo_vuln obo.c
   ./obo_vuln
   ```

2. 把第 13.3 节的例子编译后，用 200 个非零字节喂给 stdin，观察是否崩溃与是否打印出多余内容：

   ```bash
   python -c "import sys; sys.stdout.buffer.write(b'A'*200)" | ./no_nul
   ```

3. 用 GDB 观察栈上 buf 之后的字节，确认哪些字节被当成了字符串终止符：

   ```gdb
   (gdb) x/16bx $rbp-0x40
   ```

4. 在自己的代码里检索所有字符串拷贝函数调用，逐一确认目标容量与源长度加一的关系。

5. 用 grep 检索循环上界，比较使用 <= 与 < 的位置，判断是否存在差一错误。
