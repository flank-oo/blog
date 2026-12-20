---
title: "自制声呐扫描仪：相控阵的实践实验"
date: "2026-12-20T15:00:00"
draft: false
description: "一段动手向的视频：用现成元件搭出一套声呐扫描仪，把相控阵的波束形成从原理搬到工作台上，看超声换能器阵列、驱动电路与回波成像是怎么串起来的。"
tags:
  - 声呐
  - 相控阵
  - 超声波
  - 自制
  - 视频
categories:
  - 电子制作
showToc: false
cover:
  image: "images/covers/diy-sonar-scanner.jpg"
  alt: "自制声呐扫描仪视频封面：相控阵换能器板与声波干涉图"

---

> 本文为网络资料整理。

相控阵声呐听起来很遥远——靠控制阵列里每个阵元的发射相位，把声束在空间里"电子扫描"，不用任何机械转动。但它的核心并不玄妙：多个换能器按一定间距排列，给它们不同时延的驱动信号，波前就在某个方向相干叠加，形成一个指向性很强的波束；改变时延，波束就跟着转向。

这段视频把这件事搬到了工作台上：用一块排布着多个超声换能器的阵列板、驱动与接收电路，实际搭出一套可以扫描的声呐装置，并展示回波如何被采集、处理、最终形成图像。比起纸上的公式，亲手看到波束随相位改变而偏转、回波强度随目标位置变化，更容易把"波束形成"跟真实的物理信号对应起来。

<iframe width="100%" height="480" src="https://www.youtube.com/embed/z4uxC7ISd-c" title="DIY sonar scanner (practical experiments)" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen loading="lazy"></iframe>

适合对超声波、阵列信号处理或自制仪器感兴趣的人，作为从理论走向动手的一支参考视频。
