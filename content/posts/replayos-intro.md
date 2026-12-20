---
title: "RePlayOS：为树莓派和 CRT 打造的复古游戏系统，把延迟压到 0 帧"
date: "2026-12-20T11:00:00"
draft: false
description: "拆解 RePlayOS 的设计哲学：自研 C 语言 libretro 前端（DRM/EGL/OpenGL ES + SDL3）、不靠 runahead 的 0 帧输入延迟、DynaRes 2.0 的 CRT 原生存真与即时刷新率切换、双屏配置、手机端 Replay Control 遥控，以及它刻意不做 PC 版、不做刮削、核心不可换的取舍逻辑。"
tags:
  - RePlayOS
  - 树莓派
  - 复古游戏
  - 模拟器
  - CRT
  - libretro
categories:
  - 系统折腾
showToc: true
TocOpen: false
cover:
  image: "images/covers/replayos-intro.jpg"
  alt: "RePlayOS 在双屏 CRT 掌机上的实机画面"

---

> 本文为网络资料整理。

树莓派上的复古游戏系统一抓一大把——RetroPie、Lakka、RecalBox、Batocera，各有各的玩法。RePlayOS 走了条不一样的路：它只做树莓派，只支持 64 位 ARM 机型，然后把全部精力砸在一件事上——**把延迟和画质压到接近甚至优于真机**。这是一篇关于它怎么做到、以及它刻意放弃了什么的系统梳理。

## 一、它是什么

RePlayOS 是一个 Linux 发行版，核心是一个精简的 libretro 前端，专门用来模拟经典游戏机、街机和电脑。它针对树莓派做了深度优化，同时照顾 LCD 和 CRT 两种屏幕。

![RePlayOS 官网首页：四种经典平台的实机演示（Punch-Out!!、Naomi、Time Crisis、SEGA Saturn）](/blog/images/replayos/01-homepage.png)

它不是又一个"套壳 RetroArch"的启动器。用项目自己的话说：RePlay 的前端**是一个完整的、基于 libretro 的前端**，和 RetroArch/Lakka 用的那种前端属于同一层级，而不是一个调用 RetroArch 的简易启动器。这个区别决定了后面几乎所有特性——双屏、游戏内菜单旋转、可变分辨率下的界面自适应、即时切换 CRT 时序——都是"自己掌控整个前端"才能做到的事。

## 二、技术底座：自研前端 + libretro 核心

理解 RePlayOS，先要理解 libretro 的分层：

- **libretro API** 是一套轻量级的 C 语言接口，暴露通用的音频、视频、输入回调。
- **核心（core）** 是一个个独立的动态库——某个游戏机模拟器、播放器或游戏，都用同一套 API 写出来。
- **前端（frontend）** 负责提供界面和平台相关的实现，把核心跑起来。

这套分层的好处是：核心开发者只管模拟逻辑，不用为 Direct3D、OpenGL、各种手柄和音频 API 各写一遍驱动。

RePlayOS 自带的前端是用 **C 语言**写的，直接基于：

- **DRM / EGL / OpenGL ES 3.x** ——视频输出（没有 X11，直接走 KMS/DRM）
- **SDL3** ——音频和输入设备

它同时支持 GL 和非 GL 的 libretro 核心。系统会自动识别树莓派型号，同一张 SD 卡可以插在任意受支持的机型上，核心和参数会自动按机型、模拟的系统、显示器类型配置好。

## 三、核心卖点：0 帧输入延迟，不靠 runahead

这是 RePlayOS 最硬的一张牌。

![双屏 CRT 掌机运行 Punch-Out!!：上屏游戏画面、下屏 HUD，中间可见 RePlayOS 启动画面](/blog/images/replayos/video-1.jpg)

默认状态下，系统就能做到 **0 帧输入延迟**，而且**不用 runahead**（一种靠"预演未来帧"来抵消延迟的技巧，代价是CPU开销和潜在画面错误）。官方的说法是：延迟可以和真机相当，某些核心配合自带的 runahead 实现，甚至比真机还低。

延迟压得这么狠，靠的是三处一起动手：

- **视频**：低延迟渲染管线，不额外缓存帧；显示滤镜和模拟滤镜只处理当前帧，不缓冲下一帧。
- **音频**：低延迟重采样引擎，平均延迟 **32 ms**。
- **输入**：一帧之内一次读取所有按键状态，省掉多次轮询。

另外有个容易被忽略的细节：USB 2.0 手柄和 USB 3.0 手柄的延迟其实没差别——USB 2.0 已经支持 1 ms（1000 Hz）轮询，绝大多数摇杆在两个口上用的是同样的轮询率，USB 3.0 的带宽优势并不能让按键响应更快。

![SEGA NAOMI 街机板运行 Dead or Alive 2，CRT 显示效果](/blog/images/replayos/video-2.jpg)

## 四、DynaRes 2.0：CRT 的原生存真

如果你用的是 CRT 电视、CRT 显示器或街机 CRT 屏，RePlayOS 会启用一个叫 **DynaRes** 的引擎。这是它区别于普通模拟系统的又一大块：

- **原生时序**：游戏按原始的水平和垂直分辨率、刷新率显示，不缩放、不插帧。
- **即时时序切换**：有些游戏在运行中会切换分辨率，DynaRes 能做到即时切换。
- **Calamity modeline 计算器**：基于 switchres 动态库计算各种显示模式。
- **隔行闪烁抑制**：对隔行扫描的游戏自动加线性滤波，减轻闪烁（略微牺牲锐度）。
- **软件级 X/Y 位置调整**：不用强制改 modeline，直接在菜单里调屏幕位置。
- **CRT 配置文件**：针对家用电视、PC 31kHz 显示器、街机 15/25/31kHz 屏分别调校。
- **双屏**：三种模式——克隆、左右并排、上下堆叠。

![CRT 上运行 SEGA Saturn 的 Radiant Silvergun，屏摄能看到清晰的扫描线](/blog/images/replayos/video-4.jpg)

LCD 屏也不用 CRT 滤镜吃灰：在树莓派 4 及以上，`VIDEO > DISPLAY FILTER` 提供四档扫描线强度和 CRT TV 模式（扫描线 + 精细荧光粉遮罩），另有 LCD Grid、RGB、BGR、DMG 等预设和 RGB/S-Video/Composite 模拟滤镜。DynaRes 还能在 LCD 上跑 **GRR（游戏刷新率）模式**——按游戏报告的刷新率输出，这和 VRR 不是一回事。

## 五、Replay Control：手机变成游戏库遥控器

![左侧 CRT 上的 ZX Spectrum 游戏与右侧手机端 Replay Control 界面](/blog/images/replayos/video-5.jpg)

Replay Control 是 RePlayOS 的配套 Web App，用手机、平板或电脑就能：

- 浏览游戏库、看封面和游戏信息
- 在电视上启动游戏
- 管理收藏（ favorites ）
- 通过局域网配置系统

它跑在浏览器里，不需要装 App，走本地网络，是社区贡献的一个配套应用。

## 六、其他值得注意的能力

**原生游戏**：树莓派 4/5 上支持 GameMaker 和 ScummVM 游戏（`.zgm` / `.zsvm` 归档）。

**新世代核心（实验性）**：树莓派 5 上通过 Vulkan 实验性支持 GameCube、Wii、Triforce；PS2 额外需要一个有效的 Insider token。Virtual Boy 在所有支持的机型上可用。Vulkan 是实验特性，OpenGL ES 仍是默认。

**RetroAchievements**：在兼容的核心和游戏里支持成就系统。

**光枪**：通过定制驱动支持 CRT 电视上的真实 GunCon2 光枪——配下面这张《Time Crisis》就懂了，这是街机玩家最在意的那种细节。

![CRT 上运行光枪游戏 Time Crisis Project Titan](/blog/images/replayos/video-3.jpg)

**Link Play**：核心管理的局域网多人游戏。

**更新**：签名、事务式更新，分稳定和测试两个通道。

**街机细节**：内置街机游戏数据库（正确显示游戏名）、投币计时模式、按玩家数/屏幕数/按键数/屏幕方向过滤游戏、六人支持、Kiosk 模式、开机直入游戏（做街机柜用）、按 H 键进入 halt 状态方便给 CRT 拍照。

## 七、它刻意不做什么（这部分最见功力）

一堆"不支持"其实比功能列表更能说明一个系统的性格：

- **不做 PC 版，也不做其他开发板**（Orange Pi 等）——因为大量特性依赖 ARM 架构和树莓派的 DRM/KMS、OpenGL ES；官方明确说"永远不会"。
- **核心不可自定义**——所有核心都经过多年测试、按机型和屏幕类型预配置好，不允许用户换。理由是平衡性能、模拟精度、兼容性和 bugs。
- **不做封面刮削（scraping）**——一是有悖"快、简单"的目标，二是 UI 布局根本放不下图片。
- **不轻易加功能**——"答案很可能是不"，因为要保持系统对用户和开发者都小而简单。

授权模式也很有意思：**双授权**——大部分组件自由开源，但前端是专有的。这不是纯开源项目，但也不遮掩。

## 八、小结

RePlayOS 的定位非常清晰：它不做通用模拟平台，而是把树莓派这一小块硬件吃透，用自研前端掌控从输入到显示的全过程，换来 0 帧延迟、CRT 原生存真和双屏这类"通用系统做不出来"的特性。它用一连串"不做"换来了"做到极致"——这在什么都想装的模拟器世界里，反而是一种难得的克制。

如果你的目标是"插上 SD 卡就能在 CRT 上获得接近真机的体验"，它值得一看；如果你的目标是"一个系统模拟所有平台、随便装核心随便折腾"，那它从一开始就不是为你准备的。

---

*本文为网络资料整理。*
