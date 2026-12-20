---
title: "Tang Nano 20K 上手：一块 20 元 FPGA 板能做什么"
date: "2026-12-20T10:35:00"
draft: false
description: "从为什么需要 FPGA 讲起，梳理 Tang Nano 20K（GOWIN GW2AR-18，20736 个 LUT4）的硬件规格、LUT 与 block RAM 的底层逻辑、完整的 FPGA 开发六步流程，以及一个开关控 LED 的最小 Verilog 示例与约束文件；最后记录 Linux 下 GOWIN IDE 的安装踩坑。"
tags:
  - FPGA
  - Tang Nano 20K
  - GOWIN
  - Verilog
  - 高云
  - 硬件
categories:
  - 硬件折腾
showToc: true
TocOpen: false
cover:
  image: "images/covers/tang-nano-20k-fpga.jpg"
  alt: "Tang Nano 20K FPGA 开发板"

---

> 本文为网络资料整理与个人实践记录。

FPGA 曾经是"神秘又昂贵"的代名词，如今花很小的代价就能买到一块相当能打的板子。这篇以 Tang Nano 20K 为主平台，把 FPGA 的核心逻辑和最小开发流程捋一遍——从" why FPGA"到第一个能跑起来的设计。

## 为什么是 FPGA

早年想做一颗定制芯片，得带着一车钱去找半导体厂。后来有人想到：可以先做出一块布满"未提交逻辑块"的芯片，定制时只设计这些块之间的连线——钱还是要一车，只是车小了些。再后来进一步：连块之间的电气连接也能配置（熔断丝、EEPROM 或 RAM 单元记住连接关系），于是同一批芯片可以卖给很多人，各自配出自己的"定制芯片"。这就是 FPGA。

什么时候非用 FPGA 不可？经典的课堂例子是红绿灯——因为它能展示状态机。但红绿灯用 8 位单片机就能做，学习价值之外没必要上 FPGA。换个场景：火箭上有几百个数字传感器，任何一个都必须在几微秒内触发告警。处理器得分组采样、响应中断或额外加硬件；而 FPGA 可以直接实现一个"巨大的或门"——持续盯着每一个输入，芯片里其他不相干的逻辑不会抢走它的执行时间。用单片机大概也能做，但不容易。这类问题，FPGA 是更合适的答案。

当然，你也可以在 FPGA 上搭 CPU，有些 FPGA 干脆把 CPU 封装在同一颗芯片里。这是个甜点区：适合软件做的事交给软件，适合硬件做的事留在 FPGA。

## Tang Nano 20K 的硬件

FPGA 很难横向比较，因为各家的"积木块"不一样。类比 PC 内存：1 GB 和 4 GB 好比，但完整图景还取决于速度、带宽和时序。FPGA 同理——两块芯片可能有相近的积木数量，但一块的积木功能强得多。

Tang Nano 20K 用的是 GOWIN 的 **GW2AR-LV18QN88C8/I7**：

- **20,736 个四输入查找表（LUT4）**，15,552 个触发器
- 最高时钟取决于逻辑与布线，没有单一有用的"FPGA 主频"；设计得当时在几百 MHz 区间很从容
- 同时有分布式 RAM 和专用 block RAM
- 芯片内封装了一颗独立的 **8 MByte、32 位 SDR SDRAM**——这是它最亮眼的地方。当然访问它要耗掉一些 FPGA 资源，但远少于用 FPGA 逻辑去搭 8 MB RAM
- 48 个 18×18 乘法器，可多种方式配置
- 板载可编程时钟发生器、64 Mbit QSPI Flash，以及音频、LCD、microSD、HDMI 接口
- 板上一颗单片机负责配置时钟发生器、通过 JTAG 烧芯片、给主机提供虚拟串口

![Tang Nano 20K 开发板实拍：FPGA 主芯片、USB 口、LED 与面包板](/blog/images/tang-nano-20k/tang.jpg)

## FPGA 开发六步走

FPGA 的基本工作流：

1. 用 HDL（这里用 Verilog，VHDL 也常见）描述想要的逻辑
2. 定义一个连接外部世界的"顶层模块"
3. 写约束文件，主要告诉工具哪个引脚连到顶层的哪个端口
4. 综合（synthesis）：把 HDL 转成原语
5. 布局布线（place & route）：把原语分配到具体芯片资源，生成比特流
6. 把比特流下载到 FPGA 的 RAM，或烧到配置 Flash（后者掉电不丢）

这些既可以用 GOWIN IDE 完成，也可以用后面会提到的开源工具。

## LUT：芯片里没有"门"

你可能会想直接画原理图。有些 FPGA 工具支持，但 GOWIN IDE 不支持——不过它能把你的设计画成原理图给你看。做大规模设计时原理图很痛苦：一个七段译码器为什么要手画？用类似软件的语言描述就好。

芯片里其实并没有现成的"未提交门电路"，而是查找表（LUT）。所以当你写 $Z = A \lor (B \land C) \oplus D$，工具不会真去找与门、或门、异或门，而是生成一张真值表并把它写进查找表。这正是 LUT（Look-Up Table）重要的原因。

## 最小设计：开关控 LED

来看能做的最简单的事：

```verilog
module top(output led1, output led, input sw0, input sw1);
  assign led  = ~(sw0 | sw1);
  assign led1 = ~(sw0 & sw1);
endmodule
```

这里没有哪一行"依次执行"——它直接告诉 FPGA 设计软件：把两个开关接到逻辑门，取反后连到 LED。运行时这不是代码，是**连线**。板上的 LED 是低电平点亮，所以这段代码就是：两个输入（当作开关）算或、与，分别输出到两个 LED。20K 上的开关已下拉，FPGA 里不必再加上下拉；按下开关时输出逻辑 1。

![GOWIN 生成的 RTL 视图：两个开关经门电路与反相器连到 LED](/blog/images/tang-nano-20k/rtl.png)

怎么把外设接到"代码"？靠约束文件，用 Floorplan 编辑器做最方便（它会生成文件，你也可以直接改）。关键几行：

```
IO_LOC "led"  15;
IO_PORT "led" IO_TYPE=LVCMOS33 PULL_MODE=UP DRIVE=8 BANK_VCCIO=3.3;
IO_LOC "sw1"  88;
IO_PORT "sw1" IO_TYPE=LVCMOS33 PULL_MODE=NONE BANK_VCCIO=3.3;
IO_LOC "sw0"  87;
IO_PORT "sw0" IO_TYPE=LVCMOS33 PULL_MODE=NONE BANK_VCCIO=3.3;
```

原理图有两种视图：一种是你预期的门电路图，另一种是 opaque 的 LUT 盒子。

![在线逻辑仿真器里的 LED 演示电路（Bootcamp 0）](/blog/images/tang-nano-20k/simlight.gif)

## Linux 下安装 GOWIN IDE 的坑

GOWIN 软件有 Linux 版，但我在非受支持发行版上花了不少功夫：

- **依赖**：自己补齐依赖不算太难
- **libfreetype.so.6**：程序一开始报这个错。删掉软件自带的私有副本、链接到系统版本，能往前走一步
- **库路径**：要运行起来，得把 GOWIN 的 lib 目录设进（或加进）`LD_LIBRARY_PATH`，否则它会误用系统库
- **烧录器**：为免跟系统其他驱动冲突，建 `/etc/udev/rules.d/99-tang-nano-20k.rules`，内容：

```
SUBSYSTEM=="usb", DRIVER=="ftdi_sio", ATTRS{idVendor}=="0403", ATTRS{idProduct}=="6010", ATTR{bInterfaceNumber}=="00", RUN+="/bin/sh -c 'echo $kernel > /sys/bus/usb/drivers/ftdi_sio/unbind'"
```

这些修法对我有效，对你未必需要或未必适用。开源工具通常更少折腾，但 GOWIN 工具里有些功能很好用，比如可以勾选始终使用你选的外部编辑器——这个小特性很贴心。

## 小结

这篇只是开篇：从"为什么需要 FPGA"到最小设计跑通。后面会继续看开源工具、IP、同步逻辑，以及怎么用板载逻辑分析仪。想补数字逻辑基础的话，FPGA Bootcamp 0 用浏览器里的免费工具就能学，完全不需要 FPGA 板。

对做 FPGA / ADC 采集这类活的人来说，Tang Nano 20K 这套"低价板 + 完整工具链"的组合，足够把一个想法从 HDL 推到实际引脚上跑起来。
