---
title: "Möller–Trumbore 射线与三角形求交：算法讲解视频"
date: "2026-12-20T14:55:00"
draft: false
description: "一段把 Möller–Trumbore 射线-三角形求交算法从数学基础讲到代码实现的视频：复习向量、重心坐标、叉积与点积、行列式和克拉默法则，再拆解论文推导与双面/单面两种代码路径。"
tags:
  - 光线追踪
  - 计算机图形学
  - Möller-Trumbore
  - 视频
categories:
  - 计算机图形学
showToc: false
cover:
  image: "images/covers/moller-trumbore-ray-triangle.jpg"
  alt: "Möller–Trumbore 射线三角形求交算法讲解视频封面"

---

> 本文为网络资料整理。

光线追踪里最频繁、也最要求速度的操作之一，是判断一条射线是否击中一个三角形，并求出交点。Möller–Trumbore 算法用重心坐标把这件事化成一个 3×3 线性方程组，配合克莱姆法则直接解出两个参数，避免了预先计算平面方程，是图形学里最经典的求交实现之一。

下面这段视频把算法从基础数学一路讲到代码：先用约三分钟复习指针、向量与射线、重心坐标、右手定则、叉积、点积、标量三重积、行列式、方程组与克莱姆法则，再进入论文推导，把代数变形对应回论文里的方程组；最后是代码分析，分别看双面三角形与单面三角形两条路径、正面三角形行列式为正的原因，以及"延迟除法"这种把多次除法合并成一次的优化技巧。

<iframe width="100%" height="480" src="https://www.youtube.com/embed/fK1RPmF_zjQ" title="Möller Trumbore Ray Triangle Intersection Explained" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen loading="lazy"></iframe>

如果想跟着视频动手，建议准备纸笔把每一步叉积与点积自己推一遍——这段的价值就在推导过程，而不是最终那几行代码。
