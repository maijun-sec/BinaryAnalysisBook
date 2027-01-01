# 第 2 章 ELF 文件格式

> **本章目标**
>
> 读完本章，你能独立用 readelf 拆解一个可执行文件，并解释每个头字段、每个段的类型、每个节的用途。
>
> - 说清 ELF 头里 e_type、e_machine、e_entry、e_phoff、e_shoff、e_shnum、e_shstrndx 各是什么
> - 区分 Program Header 与 Section Header，知道两者分别服务于谁
> - 认出 PT_LOAD、PT_INTERP、PT_DYNAMIC、PT_GNU_STACK、PT_GNU_RELRO 五个关键段类型
> - 说出 .text/.rodata/.data/.bss/.plt/.got/.dynamic/.symtab/.strtab/.interp/.init_array 各自装什么
> - 读懂符号表与重定位表，知道链接器据此做了什么

## 2.1 ELF 是什么

ELF（Executable and Linkable Format，可执行与可链接格式）是 Unix  system's 标准二进制格式，Linux 上的可执行文件、动态库、核心转储、目标文件都是 ELF。它由两部分构成：

- **文件头（ELF Header）**：固定在文件最开头，描述文件本身的属性。
- **两张表**：Program Header Table（程序头表）和 Section Header Table（节头表），加上它们指向的实际内容。

一个 64 位 ELF 文件的整体布局是：ELF 头 → Program Header Table → 若干节的内容 → Section Header Table。Program Header Table 和 Section Header Table 本身在文件里通常不连续，中间夹着大量节内容。

![ELF 文件结构总览](../images/02-elf-structure.svg)

**图 2-1 ELF 文件的内部布局，重点看两个头表的位置和它们各自管辖的区域**

## 2.2 ELF 头：文件的第一张身份证

ELF 头在 64 位系统上固定 64 字节。字段含义如下：

| 字段 | 含义 | 典型值 |
| --- | --- | --- |
| e_ident | 16 字节标识序列 | 7f 45 4c 46 ... |
| e_type | 文件类型 | ET_DYN / ET_EXEC |
| e_machine | 目标架构 | EM_X86_64（值 62） |
| e_entry | 程序入口虚拟地址 | 如 0x1060 |
| e_phoff | 程序头表在文件中的偏移 | 通常 64 |
| e_shoff | 节头表在文件中的偏移 | 如 0x3608 |
| e_shnum | 节头表条目数 | 如 31 |
| e_shstrndx | 节名字符串表的下标 | 如 30 |

e_ident 内部还有几个固定位置的小字段：前 4 字节是魔数 `7f "ELF"`；第 5 字节 `EI_CLASS` 取 1 表示 32 位、2 表示 64 位；第 6 字节 `EI_DATA` 取 1 表示小端、2 表示大端。x86-64 平台是"64 位 + 小端"。

e_phoff 与 e_shoff 是两个偏移量，不是地址，它们指向的是**文件内的字节位置**。e_shstrndx 指向的节存放着所有节的名字，readelf 显示的那些 `.text`、`.data` 就是从这里读出来的字符串。

实际输出长这样：

```text
$ readelf -h hello
ELF Header:
  Magic:   7f 45 4c 46 02 01 01 00 00 00 00 00 00 00 00 00
  Class:                             ELF64
  Data:                              2's complement, little endian
  Version:                           1 (current)
  OS/ABI:                            UNIX - System V
  ABI Version:                       0
  Type:                              DYN (Position-Independent Executable file)
  Machine:                           Advanced Micro Devices X86-64
  Version:                           0x1
  Entry point address:               0x1060
  Start of program headers:          64 (bytes into file)
  Start of section headers:          13832 (bytes into file)
  Flags:                             0x0
  Size of this header:               64 (bytes)
  Size of program headers:           56 (bytes)
  Number of program headers:         13
  Size of section headers:           64 (bytes)
  Number of section headers:         31
  Section header string table index: 30
```

> **要点**
>
> - `Type: DYN` 不代表它是动态库。PIE 可执行文件同样是 ET_DYN，它和共享库的区别在于是否带 `PT_INTERP`。
> - `Entry point address` 是**虚拟地址**，不是文件偏移，也不是磁盘上的地址。ASLR 存在时它只是个基址加偏移的偏移量。

## 2.3 Program Header：给操作系统看的段表

Program Header 的每一项（`Elf64_Phdr`，64 位下 56 字节）描述一个**段（segment）**。段是内核视角下的"按权限打包、并要连续映射的一块文件内容"。

主要字段是 p_type、p_offset、p_vaddr、p_filesz、p_memsz、p_flags、p_align。其中 p_filesz 与 p_memsz 的差值很关键：前者是文件里实际占的字节数，后者是映射后在内存里占的字节数。差值大于 0 的部分（比如 `.bss`）由内核映射成零页，不占文件空间。

`p_flags` 是权限位：`PF_R`(4) 可读、`PF_W`(2) 可写、`PF_X`(1) 可执行。内核按这个位给映射的页设置权限。

必须认识的段类型：

| 段类型 | 作用 |
| --- | --- |
| PT_LOAD | 一块需要映射进内存的内容，通常权限是 R、E 或 RW |
| PT_INTERP | 存放动态链接器路径，指定用哪个解释器加载本程序 |
| PT_DYNAMIC | 指向 `.dynamic` 节，是动态链接器的主要输入 |
| PT_GNU_STACK | 声明栈是否可执行，决定 NX 是否生效 |
| PT_GNU_RELRO | 标记一个区间，重定位完成后会被 mprotect 成只读 |

另有 PT_NOTE（构建信息、ABI 标记）、PT_PHDR（程序头表自身的位置）、PT_GNU_EH_FRAME（异常展开表）、PT_TLS（线程局部存储）等。

```text
$ readelf -lW hello
  Type           Offset             VirtAddr           PhysAddr
                 FileSiz            MemSiz              Flags  Align
  PHDR           0x0000000000000040 0x0000000000000040 0x0000000000000040
                 0x00000000000002d8 0x00000000000002d8  R      0x8
  INTERP         0x0000000000000318 0x0000000000000318 0x0000000000000318
                 0x000000000000001c 0x000000000000001c  R      0x1
      [Requesting program interpreter: /lib64/ld-linux-x86-64.so.2]
  LOAD           0x0000000000000000 0x0000000000000000 0x0000000000000000
                 0x0000000000000690 0x0000000000000690 R      0x1000
  LOAD           0x0000000000000690 0x0000000000000690 0x0000000000000690
                 0x0000000000000248 0x0000000000000248 R E    0x1000
  DYNAMIC        0x00000000000006c8 0x00000000000006c8 0x00000000000006c8
                 0x00000000000000c0 0x00000000000000c0 RW     0x8
  NOTE           0x0000000000000338 0x0000000000000338 0x0000000000000338
                 0x0000000000000034 0x0000000000000034 R      0x4
  GNU_EH_FRAME   0x000000000000036c 0x000000000000036c 0x000000000000036c
                 0x0000000000000014 0x0000000000000014 R      0x4
  GNU_STACK      0x0000000000000000 0x0000000000000000 0x0000000000000000
                 0x0000000000000000 0x0000000000000000 RW     0x10
  GNU_RELRO      0x00000000000006c8 0x00000000000006c8 0x00000000000006c8
                 0x00000000000000a0 0x00000000000000a0 R      0x1
```

注意最后三行：GNU_STACK 的 Flags 是 `RW`（没有 X），说明栈不可执行；GNU_RELRO 覆盖了 `.dynamic` 和 `.got` 所在的区间。

## 2.4 Section Header：给工具看的节表

节（section）是按**内容属性**划分的单位。节头（`Elf64_Shdr`，64 字节）描述每个节的类型、地址、偏移、大小、权限等。

字段里最需要记住的是：

- `sh_type`：节的内容类型。
- `sh_flags`：权限位，`SHF_ALLOC`(2) 表示运行时占用内存，`SHF_EXECINSTR`(4) 表示含可执行代码，`SHF_WRITE`(1) 表示可写。
- `sh_addr`：运行时虚拟地址；不占内存的节（如 `.comment`）为 0。
- `sh_offset` / `sh_size`：在文件中的位置和长度。
- `sh_link` / `sh_info`：关联信息，例如符号表的 `sh_link` 指向它用的字符串表。

常见的 sh_type 取值：`SHT_PROGBITS`(1)、`SHT_SYMTAB`(2)、`SHT_STRTAB`(3)、`SHT_RELA`(4)、`SHT_DYNAMIC`(6)、`SHT_NOBITS`(8)、`SHT_DYNSYM`(11)、`SHT_INIT_ARRAY`(14)、`SHT_FINI_ARRAY`(15)。

> **注意**
>
> `SHT_NOBITS` 是个特例：这种节在文件里**不占任何字节**，只有内存里的空间。`.bss` 就是它。readelf 里它的 Offset 和 Size 有值，但文件大小并没有因此增加。

## 2.5 常见节速查

| 节名 | 内容 | 运行时占用内存 |
| --- | --- | --- |
| .text | 机器码（函数体） | 是，可执行 |
| .rodata | 只读数据：字符串常量、跳转表 | 是 |
| .data | 已初始化的全局/静态变量 | 是，可写 |
| .bss | 未初始化或零初始化的全局变量 | 是，可写，不占文件 |
| .plt / .got | 过程链接表 / 全局偏移表 | 是 |
| .dynamic | 动态链接信息表 | 是 |
| .dynsym / .dynstr | 动态符号表及其字符串表 | 是 |
| .symtab / .strtab | 静态符号表及其字符串表 | 否 |
| .rela.dyn / .rela.plt | 动态重定位表 / PLT 重定位表 | 是 |
| .interp | 动态链接器路径 | 是 |
| .init_array / .fini_array | 构造/析构函数指针数组 | 是 |
| .eh_frame | 异常展开信息 | 是 |

`.symtab` 和 `.strtab` 之所以"运行时占用内存 = 否"，是因为它们只服务于链接期和调试期，进程运行并不需要它们留在内存里。内核加载时根本不读节头表。

## 2.6 符号表与重定位表

**符号表（.symtab）**里每一条是一个 `Elf64_Sym`（24 字节）：

- `st_name`：符号名在 `.strtab` 中的偏移。
- `st_info`：高 4 位是绑定（local / global / weak），低 4 位是类型（NOTYPE / OBJECT / FUNC / SECTION / FILE）。
- `st_value`：符号的值。对函数是地址，对对象是所属节的虚拟地址，对 SECTION 类型是该节的偏移。
- `st_size`：符号占用的字节数。
- `st_shndx`：所属节的序号。

readelf 用字母表示绑定和类型，例如 `FUNC`、`OBJECT`、`GLOBAL`、`WEAK`。

**重定位表（.rela.*）**里每条是一个 `Elf64_Rela`（24 字节）：`r_offset`（要修改的位置）、`r_info`（符号索引与重定位类型打包）、`r_addend`（附加的修正量）。x86-64 的重定位类型里最常见的是 `R_X86_64_RELATIVE`（相对基址修正）、`R_X86_64_GLOB_DAT`（填入全局数据地址）、`R_X86_64_JUMP_SLOT`（PLT 延迟绑定的跳转槽）、`R_X86_64_64` 与 `R_X86_64_PC32`（普通地址/相对地址修正）。

```text
$ readelf -r hello

Relocation section '.rela.dyn' at offset 0x45c contains 6 entries:
    Offset             Info             Type               Symbol's Value  Symbol's Name + Addend
0000000000003df8  0000000000000001 R_X86_64_GLOB_DAT 0000000000000000 __libc_start_main@GLIBC_2.34 + 0
0000000000003df0  0000000000000001 R_X86_64_GLOB_DAT 0000000000000000 stdout@GLIBC_2.2.5 + 0
0000000000003e00  0000000000000006 R_X86_64_GLOB_DAT 0000000000000000 __gmon_start__@GLIBC_2.2.5 + 0
...
```

重定位的 `Offset` 列指向的是 **GOT 表项的位置**，不是指令的位置。链接器把符号解析结果写进这些位置，程序运行时才能通过 GOT 找到真实的函数地址。

## 2.7 节 vs 段：最容易搞混的一对概念

一句话概括：

- **段（segment）是给内核看的**：决定文件里哪些字节被映射到内存的什么位置、带什么权限。内核只读 Program Header Table。
- **节（section）是给链接器和工具看的**：按内容属性把文件分类组织，方便定位"代码在哪""常量在哪""符号在哪"。链接器、objdump、readelf 依赖它，进程运行不依赖它。

两者的关系是**多对多**：多个节可以被合并进同一个 LOAD 段（例如 `.text` 和 `.rodata` 常被放进同一个 R+E 段），一个 LOAD 段里也可能包含若干个不连续的节。段的粒度受页大小和对齐约束，节的粒度由内容决定。

> **要点**
>
> - 静态分析找函数地址，用节表；动态调试找内存权限，用段表。
> - `.bss` 在节表里有大小，在文件里却不存在；用 `ls -l` 看文件大小和 `readelf -S` 看 `.bss` 大小，结果对不上是正常的。

## 2.8 readelf 与 objdump 实操

```bash
# 文件头：类型、架构、入口地址
readelf -h hello
# 程序头（段表）
readelf -l hello
readelf -lW hello            # -W 宽格式，不截断
# 节头（节表）
readelf -S hello
# 符号表（-s 包含 .symtab 与 .dynsym）
readelf -s hello
# 重定位表
readelf -r hello
# 动态节：依赖的库、绑定信息
readelf -d hello
# 注释段（构建信息）
readelf -n hello

# objdump 视角
objdump -f hello             # 文件头摘要
objdump -h hello             # 节头
objdump -x hello             # 全部头信息
objdump -d hello             # 反汇编 .text
objdump -D hello             # 反汇编所有含代码的节
objdump -s -j .rodata hello  # 十六进制转储某个节
```

常用组合拳：先用 `readelf -h` 确认类型和入口，再用 `readelf -S` 找到 `.text` 的地址和大小，最后用 `objdump -d --start-address=... --stop-address=...` 只反汇编关心的那一段。

```bash
objdump -d -M intel --start-address=0x1060 --stop-address=0x1080 hello
```

## 本章小结

- ELF 由文件头加 Program Header Table、Section Header Table 两张表构成，整体布局是 ELF 头、程序头表、节内容、节头表。
- ELF 头的关键字段是 e_type、e_machine、e_entry、e_phoff、e_shoff、e_shnum、e_shstrndx；e_entry 是虚拟地址，e_phoff/e_shoff 是文件偏移。
- 段服务于内核，节服务于工具；一个 LOAD 段里往往装着多个节，节的划分不受页对齐限制。
- PT_LOAD 决定映射，PT_INTERP 指定动态链接器，PT_DYNAMIC 指向动态信息，PT_GNU_STACK 决定栈是否可执行，PT_GNU_RELRO 标记只读化区间。
- `.symtab`/`.strtab` 供链接与调试，`.dynsym`/`.dynstr` 是运行时动态链接器必需的，strip 不会删后者。
- 重定位表记录"哪个位置的什么字节要按什么方式修改"，链接器靠它把占位变成真实地址。

## 动手实践

1. 编译一个带全局变量、字符串常量和静态函数的程序，并生成带调试信息的版本：

   ```bash
   cat > elf_demo.c <<'EOF'
   #include <stdio.h>
   int g_counter = 0;
   const char *g_msg = "hello elf";
   static int helper(int v) { return v * 2; }
   int main(void) {
       g_counter = helper(21);
       printf("%s %d\n", g_msg, g_counter);
       return 0;
   }
   EOF
   gcc -g -O0 elf_demo.c -o elf_demo
   ```

2. 把文件头、两张表都看一遍：

   ```bash
   readelf -h elf_demo
   readelf -lW elf_demo
   readelf -SW elf_demo
   ```

3. 找出 `.bss` 的大小，并解释为什么文件大小没有因此变大：

   ```bash
   readelf -SW elf_demo | grep -E "\.bss|\.data"
   ls -l elf_demo
   ```

4. 对比静态符号表和动态符号表：

   ```bash
   readelf -sW elf_demo | grep -E "FUNC" | head -20
   readelf --dyn-syms -W elf_demo
   ```

5. 观察 strip 之后的变化，以及动态链接必需节是否还在：

   ```bash
   cp elf_demo elf_demo_stripped
   strip --strip-all elf_demo_stripped
   readelf -SW elf_demo_stripped | grep -E "symtab|strtab|dynsym|dynstr"
   readelf -h elf_demo_stripped | grep "Number of section headers"
   ```
