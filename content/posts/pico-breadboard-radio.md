---
title: "面包板上的短波收音机：用 Pi Pico 手搓一台 Tayloe 检波 SDR"
date: "2026-12-20T10:45:00"
draft: false
description: "一台 0–30 MHz、CW/SSB/AM/FM 全模式、三节 AAA 电池供电、电流小于 50mA 的完全独立 SDR 接收机。拆解 Tayloe 检波器与 PIO 本振的工作原理，以及三项关键改进：电容抑制运放饱和、动态改系统时钟提升 NCO 精度、改用廉价 MCP6022 运放。"
tags:
  - SDR
  - Raspberry Pi Pico
  - Tayloe 检波
  - 短波收音机
  - 面包板
  - 业余无线电
categories:
  - 硬件折腾
showToc: true
TocOpen: false
cover:
  image: "images/covers/pico-breadboard-radio.jpg"
  alt: "面包板上的 Pi Pico 短波收音机"

---

> 本文为网络资料整理。

用一块树莓派 Pico、一把通孔元件和一块面包板，能不能做出一台真正能收台的短波收音机？这个项目的答案是能——而且不需要电脑、不需要声卡，三节 AAA 电池就能跑好几个小时。

它有个朴素的目标：做一个极简但实用的平台，方便在上面做各种实验、改造和升级。下面是这台机器的设计与改进记录。

## 一、它能做什么

- **0–30 MHz 覆盖**：长波、中波、短波广播，以及 HF 业余无线电波段
- **CW / SSB / AM / FM** 四种解调模式
- **OLED 显示屏**（128×64 SSD1306，I2C）
- **简易频谱仪**（spectrum scope）
- **耳机输出**
- **500 个通用存储频道**
- **三节 AAA 电池供电，电流小于 50 mA**

完整独立（standalone）是它最大的特点——出门带着就能收，不依赖任何外部计算设备。

![3D 打印蓝色外壳里的面包板收音机，开盖可见 Pico、运放与模拟开关](/blog/images/pico-breadboard-radio/breadboard_radio_lid_off.png)

## 二、核心：Tayloe 检波器

这台机器的心脏是一个 **Tayloe 检波器（Tayloe detector）**——一种在自制 SDR 里极受欢迎的架构，胜在简单而性能好。

它解决的问题是：Pico 的 ADC 只能采样到 250 kHz 带宽，怎么才能接收高达 30 MHz 的信号？答案是先把高频搬移下来。

![Tayloe 检波原理：RF 经 4:1 模拟开关（LO 由 Pico PIO 产生），四路 LPF 后由差分放大器输出 IQ 到 Pico ADC](/blog/images/pico-breadboard-radio/breadboard_radio_tayloe_diagram.png)

工作过程：

1. **本振（LO）**由 Pico 的 PIO（可编程 IO）直接产生，范围覆盖 0–30 MHz。
2. LO 驱动一个 4:1 模拟开关（实际用的是 74CBTLV3253），以本振的四个相位（0°/90°/180°/270°）依次对输入 RF 信号采样。
3. 四路采样信号各经过一个低通滤波器（LPF）积分。
4. 两两做差，得到 I 和 Q 两路正交基带信号。

I/Q 的妙处在于：**同时拿到幅度和相位**，于是能判断信号的频率相对本振是高还是低，进而区分 USB/LSB，也能做各种数字解调。AD 转换后，剩下的解调工作全在 Pico 的软件里完成。

音频输出用的是最简单的 PWM 方式：Pico 的 PWM 经 RC 低通滤掉载波纹波，输出功率足以直接驱动耳机，甚至能推小喇叭（当然外接功放效果更好）。

## 三、元件清单要点

核心元件：

| 元件 | 型号 / 值 | 作用 |
|---|---|---|
| IC1 | MCP6022 双运放 | 差分放大、滤波 |
| IC2 | Raspberry Pi Pico（或 Pico 2） | ADC、PIO 本振、数字解调 |
| IC3 | 74CBTLV3253 | 4:2 模拟多路复用器（Tayloe 开关） |
| SW1 | 带按键旋转编码器 | 调谐 / 菜单 |
| L1/FB1 | 100 µH 电感 / 磁珠 | 电源滤波 |
| 显示 | 0.96 寸 128×64 I2C OLED | 频谱、频率、菜单 |
| 天线 | BNC 或 SMA 母座 | 接天线 |
| 音频 | 3.5 mm 立体声座 | 耳机 |

其余是若干电阻（10k、1k、100Ω、82Ω×4、56k×2）和电容（100n、10n、100µ、56n×4、10µ×3、470n、220p×2）。全部通孔元件，面包板直接插。

![面包板上的实际接线](/blog/images/pico-breadboard-radio/breadboard_radio_circuit.png)

## 四、三项关键改进

这一版在原版设计基础上吸收了大量反馈，做了三处很有价值的改进。这三处恰好都是自制 SDR 里的典型坑。

### 改进一：加电容解决运放饱和

高频段下，Tayloe 检波器里的运放会饱和，导致对镜像/混叠信号的抑制变差。试了不少办法，最后从 truSDX 收发信机的设计里找到了答案——**加两个电容**就解决了所有高频段运放饱和问题，高波段性能明显改善。

![抑制运放饱和所加的两个电容](/blog/images/pico-breadboard-radio/breadboard_radio_capacitors.png)

### 改进二：动态改变系统时钟，提升 NCO 精度

原设计用 PIO 的小数分频产生本振频率，精度只能到目标频率附近约 100 kHz。虽然对 250 kHz 的 ADC 带宽够用，但要做得更准，也有办法。

思路很巧：**微调 Pico 的系统时钟频率**。固件原本跑在 125 MHz，通过调整 PLL，系统时钟可以在 125–133 MHz（不超频的上限）之间变化，共 23 个可选频点。选择"系统时钟 + PIO 分频器"的最佳组合后，本振精度可以达到 **±8 kHz**（原来约 ±60 kHz）。

这个改进还带来两个连锁好处：

- 带宽可以收窄到 **±12 kHz**；
- 可以对 IQ 信号做 **10 倍过采样**，大幅改善混叠抑制——这是原设计的弱项。

需要注意的是，PIO 本振精度是 ±8 kHz，但整机的**频率分辨率远优于 1 Hz**：软件在接收机前端另外实现了一个超高分辨率的 NCO 和混频器做细调。两级分工——PIO 管粗调，软件 NCO 管细调。

![不同系统时钟下的本振精度对比](/blog/images/pico-breadboard-radio/breadboard_radio_nco_accuracy.png)

### 改进三：换成便宜运放

原设计用 LT6231 运放——Tayloe 检波器里的热门选择，噪声极低，但价格大约是 Pico 的两倍。原设计需要 60 MHz 的增益带宽积（GBP），LT6231 的 215 MHz 绰绰有余。

改进二之后，带宽收窄、可以过采样，所需 GBP 降到了 10 MHz 以下。于是改用 **MCP6022**（GBP 10 MHz），价格不到 Pico 的一半。它的噪声性能不如 LT6231，但已经不会成为整机性能的瓶颈——**成本降了，性能反而够用**。这是很漂亮的一次工程权衡。

## 五、天线与外壳

天线推荐放在高处、最好室外或阁楼的随机线天线。如果要在室内用或追求便携，**you-loop 天线**是个不错的选择——一种能抵消噪声的巧妙设计，效果不错；缺点是输出电平偏低，需要灵敏的接收机或加前置放大器。搭配一个廉价宽带 LNA 即可，下面的实验都是这套配置。

![廉价宽带 LNA](/blog/images/pico-breadboard-radio/breadboard_radio_lna.jpg)

外壳是用 FreeCAD 设计的 3D 打印盒。既然是实验性机器，干脆**不盖上盖**——方便随时改线。

## 六、实测

实测中调谐了多个广播电台、探索了 HAM 波段，还接电脑声卡试了 FT-8 等数字模式。结果是：即使用室内天线，也成功收到了多个大陆的信号。数字模式方面，PSK Reporter 上也能看到它的解码记录。

![PSK Reporter 上记录的解码信号](/blog/images/pico-breadboard-radio/breadboard_radio_psk_reporter.png)

## 七、小结

这台面包板收音机的价值不在于指标追平商用机——它比不上昂贵的商用电台。它的意义在于：**用极低的成本和门槛，给出一个能真正收台的、完全开放的实验平台**。Tayloe 检波 + PIO 本振 + 软件解调这套架构，把一台短波 SDR 压缩到了一块面包板上；而那三项改进——抑制运放饱和、动态时钟提升精度、顺势换便宜运放——更是一个教科书级的"发现问题→理解机理→简化设计"的工程样本。

代码和预编译固件（.uf2 格式）均已开源：

- 项目仓库：[github.com/dawsonjon/PicoRX](https://github.com/dawsonjon/PicoRX)
- 预编译固件下载：[PicoRX Releases](https://github.com/dawsonjon/PicoRX/releases)

值得动手时照着搭一台。

---

*本文为网络资料整理。*
