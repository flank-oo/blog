---
title: "Gauss Speedway：把直线电机铺成一条 PCB 赛道"
date: 2026-12-20T19:00:00
tags:
  - PCB
  - 直线电机
  - 步进电机
  - KiCad
  - 磁悬浮
  - 电子制作
categories:
  - 电机与运动控制
cover:
  image: "images/covers/gauss-speedway.png"
---

本文为网络资料整理。

一块 PCB 就是一条赛道，几个装了磁铁的 3D 打印小车放上去，通上合适的电流，它们就会自己绕着弯道跑起来。没有轮子电机，没有齿轮传动——驱动力直接来自铺在电路板上的铜线。这就是 Gauss Speedway：一块把直线电机展开成环形轨道的 PCB。

先看成品在赛道上跑的样子：

<iframe width="100%" height="420" src="https://video.jeffmcbride.net/videos/embed/wrsMyasJeySPU69xMyjtJD" frameborder="0" allowfullscreen sandbox="allow-same-origin allow-scripts allow-popups allow-forms"></iframe>

<iframe width="100%" height="420" src="https://player.vimeo.com/video/771275219" frameborder="0" allow="autoplay; fullscreen; picture-in-picture" allowfullscreen></iframe>

## 一、它是怎么推动小车的

基本原理只有一条：载流导线在磁场中受到的力正比于 **B × I**，力的方向同时垂直于电流方向和磁场方向。把磁铁的磁极朝上朝下装在小车里，磁场垂直穿过 PCB；轨道上的铜线沿赛道横向排布，电流一流动，小车就获得沿赛道方向的推力。翻转磁铁极性，或者反过来电流方向，小车就往回跑。

轨道上的导线分成 A、B 两相，相位差 90°，相当于一台被“摊平”的两相双极步进电机。控制器还会做细分的微步进，每个电流周期走 16 步，所以小车运行得相当平滑。

![两相轨道与护轨](/blog/images/gauss-speedway/np_A_B_diagram.png)

弯道是另一个问题：车过弯时会被甩向外侧，必须有什么东西把它推回来。方案是在赛道外缘再铺一组“护轨”走线，它的电流方向安排成产生向内的力。小车一旦偏离中心，靠近一侧护轨产生的回推力就变大，自然被推回中线。

![护轨把小车保持在赛道中心](/blog/images/gauss-speedway/guard_rails.png)

## 二、第一版原型与一个有趣的动量把戏

最早那块测试板就能跑起来，只是形状还很简单：

<iframe width="100%" height="420" src="https://player.vimeo.com/video/771279438" frameborder="0" allow="autoplay; fullscreen; picture-in-picture" allowfullscreen></iframe>

调试中发现一个很有意思的现象：如果换相速度太快，小车加速跟不上，反而会进入一个稳定的“慢速模式”，只以换相速度的一小部分前进。这时候只要从外面轻推它一下，它就能追上正常速度。

下面这段视频里，一辆车撞上另一辆，把对方推到了正常速度，自己却丢了动量，卡在慢速模式里，等着下一圈被别人撞回来——像一场迷你接力赛。

<iframe width="100%" height="420" src="https://player.vimeo.com/video/777973155" frameborder="0" allow="autoplay; fullscreen; picture-in-picture" allowfullscreen></iframe>

## 三、电流控制：三组可双向流动的驱动

电路要管三路电流：A 相、B 相和护轨，而且都要能正反向。护轨走线电阻不到 1 Ω，轨道相线大约 5 Ω，想让电流在不同电压、不同走线电阻下都稳定可控，每一路驱动器都串了一个较大的电感，并在轨道两端接电容。KiCad 里用 net-tie 来代表这些轨道走线。

![单路电流驱动器原理图](/blog/images/gauss-speedway/drive_schematic.png)

电感并不是绝对必需的——只要电压和峰值导通电流不烧东西，省掉它也能跑。但那样纹波电流很难看，也不够灵活。实际选的电感型号是 SRR1260A-680M。

触摸按键由单片机自带的触摸感应外设处理，几个铜焊盘经电阻接到引脚就行，这部分反而最省事。

中途还走过一段弯路：想给小车做无线遥控和无线充电，甚至用矢量网络分析仪测过线圈耦合、调仿真模型。双车道版本也做过，结果忽略了密集磁铁之间的相互吸引。最后发现用遥控开小车并不好玩，于是这些分支全砍掉，回到“放上去就能跑”的成品形态。

![早期遥控与供电实验](/blog/images/gauss-speedway/slot_controller.png)

## 四、PCB 与轨道生成

原型用两层板勉强够用，最终版必须上四层：两层板没法把信号从赛道外引到内侧，除非把控制电子全部放在板外，那样板子会大到塞不进 3D 打印机。四层板还有个额外好处——第二层离表层更近，单位电流的推力更大。代价只是成本更高。

![生成的赛道布线](/blog/images/gauss-speedway/racetrack_layout.png)

轨道不是手画的。最早用 KiCad 的 Python 插件直接往 PCB 里画线和过孔，把新生成的走线放进一个 group，方便整体选中、移动或删除。之所以不用 footprint，是因为 footprint 里的铜图形没有电气连通性——不能把网络赋给形状，也不能从焊盘拉线连过去，DRC 就废了；而且生成后还想能在 pcbnew 里手动微调。

![赛道原理图](/blog/images/gauss-speedway/racetrack_schematic.png)

后来这套工具演化成了一个更通用的做法：先在一条直线上定义轨道的一个重复周期（平行线、横向线、过孔三类元素），再把 DXF 里画好的任意曲线路径导入，把这个周期沿路径弯曲复制，并自动微调节距，让闭环轨道的首尾走线严丝合缝地接上。

![用轨道生成工具做出的第二版赛道](/blog/images/gauss-speedway/MagTrack_rev2.png)

![四层成品板](/blog/images/gauss-speedway/frame.png)

## 五、磁铁小车

外壳是 3D 打印的，用 0.2 mm 喷嘴；磁铁是 2 mm × 1 mm 的钕铁硼小圆片，用中等粘度 CA 胶粘进车底。最关键的是**所有磁铁的极性方向必须一致**。有个简单办法：先装一颗作为参考，再把一叠磁铁吸上去，然后一颗一颗拿下来安装；用记号笔在“朝上”的一面点个小点，装的时候随时能核对方向。

![两辆小车的正反面](/blog/images/gauss-speedway/cars.jpg)

装磁铁的过程：

<iframe width="100%" height="420" src="https://video.jeffmcbride.net/videos/embed/fQiqsxaNsDFj38h99BFZfT" frameborder="0" allowfullscreen sandbox="allow-same-origin allow-scripts allow-popups allow-forms"></iframe>

## 六、它能不能悬浮起来？

一阶近似下磁场垂直指向板面，但这只在磁铁正中心成立；离开中心后磁力线向上弯，于是出现了垂直方向的分力。实际上两相电流会让小车在前进过程中受到上下振荡的 z 向力，只是相比推力很小，不会造成麻烦。

护轨离磁铁更远，那里磁场弯曲明显得多。能不能借护轨实现悬浮？要把力变成向上，就得反接电流，让护轨的切向力朝外——这本身是不稳定的。理论上可以加一条中间轨，用中间轨与两侧轨之间的电容差快速测出横向位移，再做反馈控制。

![悬浮方案示意图](/blog/images/gauss-speedway/magnet_levitation_diagram.png)

问题是小车不只会平移，还能绕 Z 轴转动；一旦悬浮起来，俯仰和横滚也出现了。俯仰是稳定的，但横滚和左右位移强耦合，找不到解耦的办法。结论是这套结构做不了悬浮——除非有人能想到别的办法。

## 七、任意 XY 运动

同样的原理还能扩展成平面内的任意运动：铺两层互相垂直 90° 的走线，分别驱动，就能让磁体在 X/Y 两个方向移动。类似的结构可以考虑用于背光显微镜的载物台。

<iframe width="100%" height="420" src="https://video.jeffmcbride.net/videos/embed/qgJoEM2iXvaUTqEFmjDKNZ" frameborder="0" allowfullscreen sandbox="allow-same-origin allow-scripts allow-popups allow-forms"></iframe>

## 八、别人拿去做了什么

把项目放到网上之后，最有意思的事情发生了：有人基于同样的原理做出了一张“双核 32 位、RISC-V、USB-C、高速、超节日”的磁性-propulsion 圣诞贺卡。插上 USB-C，把驯鹿和雪橇放到轨道上，底部三个按键控制三档正反转，另一个按键播放圣诞旋律并让装饰跳一小段舞。

它的驱动做了几处针对成本和量产的改动：改用 USB-C 5 V 供电（运行时约 500 mA）；主控换成约 20 美分、5 V 兼容的 CH32V003；驱动器用导通电阻 0.3 Ω 的 DRV8833 替代 1.2 Ω 的 ZXBM5210，效率更高。四层板的内层用 1 oz 铜降低相线电阻，并指定 L1/L2 之间的半固化片厚度来缩小间距、增强磁场。驱动与装饰各用一颗单片机，通过 I2C 同步灯光和蜂鸣器。

![贺卡上的相位与护轨布线](/blog/images/gauss-speedway/np_PCB_track.png)

![铜层细节](/blog/images/gauss-speedway/np_PCB_copper.png)

![3D 打印的雪橇](/blog/images/gauss-speedway/np_sleigh_1.jpg)

![装好磁铁的驯鹿](/blog/images/gauss-speedway/np_deer_1.jpg)

![做好的场景装饰](/blog/images/gauss-speedway/np_single_decoration.jpg)

批量做 50 张时，不含税和运输的成本大致是：PCB 140 美元、元件 127 美元、贴片费 46 美元、耗材与喷漆 40 美元、磁铁 35 美元、螺丝 10 美元，合计 398 美元，约合每张 8 美元。小批量（比如 5 片贴片）会贵得多。

<iframe width="100%" height="420" src="https://www.youtube.com/embed/rN7HYXmgxzk" frameborder="0" allow="accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>

## 结语

这类项目的价值主要来自过程本身的乐趣。从“磁铁在网格里移动”的设想，到玩具赛道、无线遥控的弯路，再到一块插上电就能跑的四层 PCB，中间踩过的坑和最终那个简洁的结果一样有意思。硬件设计、控制程序和轨道生成脚本都以开源方式发布，想照着做一条自己的赛道并不难。
