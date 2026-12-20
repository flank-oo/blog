---
title: "MATLAB 地形生成三法：矩形迭代、傅里叶逆变换与分形柏林噪声"
date: "2026-12-20T15:25:00"
draft: false
description: "三种程序化地形生成方法的原理与 MATLAB 实现：四角插值的矩形迭代法（递归版与循环版，速度差 80 倍）、随机相位谱配合二维傅里叶逆变换的单体山景、以及用梯度向量与 Fade 平滑函数的分形柏林噪声（多尺度叠加与模拟云雾）。附完整代码与迭代过程动图。"
tags:
  - MATLAB
  - 地形生成
  - 柏林噪声
  - 傅里叶变换
  - 分形
categories:
  - 信号处理
showToc: true
TocOpen: false
cover:
  image: "images/covers/matlab-terrain-generation.jpg"
  alt: "MATLAB 地形生成三法封面：分形柏林噪声叠加出的多峰地形"

---

> 本文为网络资料整理。

程序化生成地形是图形学里很经典的一类问题：想从几个简单规则出发，得到看起来自然起伏的山地。这里整理三种思路——矩形迭代、傅里叶逆变换、分形柏林噪声——原理不同，效果也各有侧重。

## 一、矩形迭代法

方法很直白：先定下矩阵四个角的初值，然后反复做中点插值并叠加噪声。四个角 `w, x, y, z` 的一次迭代是：

$$
\begin{bmatrix} w & x \\ y & z \end{bmatrix}
\longrightarrow
\begin{bmatrix}
w & \frac{w+x}{2} & x \\
\frac{w+y}{2} & \frac{w+x+y+z}{4} & \frac{x+z}{2} \\
y & \frac{y+z}{2} & z
\end{bmatrix} + \text{noise}
$$

也就是把每条边的中点和正中心都填上邻近值的平均，再加一个随尺度递减的随机扰动。不断递归下去，网格越来越细，地形轮廓就出来了。

![矩形迭代法网格细化过程（动图）](/blog/images/matlab-terrain/01-iteration.gif)

### 递归版

```matlab
function B = land(A)
    N = size(A,1);
    d = (N+1)/2;              % 中心索引
    level = log2(N-1);
    scalef = 0.05*(2^(0.9*level));   % 噪声幅度随层级衰减

    B = A;
    B(d,d) = mean([A(1,1),A(1,N),A(N,1)]) + scalef*randn;
    B(1,d) = mean([A(1,1),A(1,N)])       + scalef*randn;
    B(d,1) = mean([A(1,1),A(N,1)])       + scalef*randn;
    B(d,N) = mean([A(1,N),A(N,N)])       + scalef*randn;
    B(N,d) = mean([A(N,1),A(N,N)])       + scalef*randn;

    if N > 3
        B(1:d,1:d) = land(B(1:d,1:d));
        B(1:d,d:N) = land(B(1:d,d:N));
        B(d:N,1:d) = land(B(d:N,1:d));
        B(d:N,d:N) = land(B(d:N,d:N));
    end
end
```

代码很短，逻辑也清楚，但矩阵一大递归调用暴增，速度掉得很快。

### 循环版：核心十行

用循环按层填充，同样的结果，速度快得多：

```matlab
function A = sqLand(A)
    N = size(A,1);              % N = 2^k + 1
    tcyc = log2(N-1);
    for i = tcyc:-1:1
        s = 2^(i-1);
        scalef = 0.05*(2^(0.9*i));
        % 竖直边中点
        A(s+1:2*s:N, 1:s:N) = (A(1:2*s:N-1, 1:s:N) + A(2*s+1:2*s:N, 1:s:N))/2;
        % 水平边中点
        A(1:s:N, s+1:2*s:N) = (A(1:s:N, 1:2*s:N-1) + A(1:s:N, 2*s+1:2*s:N))/2;
        % 叠加噪声
        A(s+1:2*s:N, 1:s:N) = A(s+1:2*s:N, 1:s:N) + scalef.*randn(2^(tcyc-i), 2^(tcyc-i+1)+1);
        A(1:2*s:N, s+1:2*s:N) = A(1:2*s:N, s+1:2*s:N) + scalef.*randn(2^(tcyc-i)+1, 2^(tcyc-i));
    end
end
```

规模取 `N = 2^11 + 1` 实测：递归版约 **8.3 秒**，循环版约 **0.1 秒**，差了近 80 倍。

### 绘图

把低于海平面的部分抬平，可以做出"岛屿"效果：

```matlab
k = 2^5 + 1;
A = zeros(k);
A([1 k],[1 k]) = [1, 1.25; 1.1, 2.0];
B = sqLand(A);

colormap('copper')
Bisland = max(B, mean(B));       % 海平面以下抬平
Bmax = max(max(Bisland));
Bmin = min(min(Bisland));

subplot(221), meshz(B)
axis([0 k 0 k min(min(B)) Bmax]); title('Default view')

subplot(222), meshz(Bisland)
axis([0 k 0 k Bmin Bmax]); title('Sea level clipped')

subplot(223), meshz(Bisland); view([-75,40])
axis([0 k 0 k Bmin Bmax]); title('view([-75 40])')

subplot(224), meshz(Bisland); view([240 55])
axis([0 k 0 k Bmin Bmax]); title('view([240 55])')
```

## 二、傅里叶逆变换法

思路是换到频域造地形：生成一个满足特定条件的随机系数矩阵，再做二维傅里叶逆变换。核心只有几行：

```matlab
X  = linspace(0,1,200)';
CL = (-cos(X*2*pi)+1).^.2;             % 边缘衰减包络
r  = (X-.5)'.^2 + (X-.5).^2;
surf(X, X', abs(ifftn(exp(7i*rand(200))./r.^.9)) .* (CL*CL') * 30)
```

`exp(7i*rand(...))` 提供随机相位，除以 `r.^.9` 让低频成分占优（地形大尺度起伏），再乘以边缘包络让四周趋近于零，最后 `ifftn` 变回空间域。

![傅里叶逆变换生成的单体山景](/blog/images/matlab-terrain/03-fourier.png)

这种方法适合生成**单体景观**——一座孤立山峰，山峰周围平滑衰减。想做多山峰的大型连续地形会比较困难。

## 三、分形柏林噪声法

柏林噪声是程序化纹理的基石。做法是先构造一张稀疏的基本网格，每个格点上分配一个梯度向量；细分网格上每一点与最近的四个基本格点梯度做内积，再加权求和。

![基本网格与梯度向量](/blog/images/matlab-terrain/04-perlin-grid.png)

### 为什么需要平滑函数

如果直接线性插值，得到的噪声在格点处有折角，不够自然。解决办法是先把插值系数 `p, q` 通过一个平滑函数映射，让它们在 0 和 1 处的导数为零。

**Smoothstep**：

$$
\text{Smoothstep}(x) =
\begin{cases}
0 & x \le 0 \\
3x^2 - 2x^3 & 0 < x < 1 \\
1 & x \ge 1
\end{cases}
$$

**Fade**（更平滑，二阶导数也为零）：

$$
\text{Fade}(x) =
\begin{cases}
0 & x \le 0 \\
6x^5 - 15x^4 + 10x^3 & 0 < x < 1 \\
1 & x \ge 1
\end{cases}
$$

![线性插值示意](/blog/images/matlab-terrain/05-interp1.png)

![插值权重对比](/blog/images/matlab-terrain/06-interp2.png)

### 柏林噪声生成函数

```matlab
function [Z,X,Y] = perlinNoise2(XLim,YLim,N,M,method,showNeg)
    if nargin < 6, showNeg = false; end

    [X,Y] = meshgrid(linspace(XLim(1),XLim(2),N+2), ...
                     linspace(YLim(1),YLim(2),M+2));
    X = X(2:end-1,2:end-1);  Y = Y(2:end-1,2:end-1);

    if nargin < 5, method = 1; end
    Msize = [diff(XLim)+1, diff(YLim)+1];
    switch method
        case 1
            % 从 8 个固定方向中随机选
            U = randi([1,2],Msize);
            V = (3-U)./sqrt(5)./2.*(randi([0,1],Msize)-0.5).*2;
            U = U./sqrt(5)./2.*(randi([0,1],Msize)-0.5).*2;
        case 2
            % 圆内任意方向、任意长度
            R = rand(Msize).*0.5;
            T = rand(Msize).*2.*pi;
            U = R.*cos(T);  V = R.*sin(T);
    end

    Xl = floor(X);  Xr = ceil(X);
    Yd = floor(Y);  Yu = ceil(Y);
    % 四个角点的梯度
    Ilu = sub2ind(Msize, Xl-XLim(1)+1, Yu-YLim(1)+1);
    Iru = sub2ind(Msize, Xr-XLim(1)+1, Yu-YLim(1)+1);
    Ild = sub2ind(Msize, Xl-XLim(1)+1, Yd-YLim(1)+1);
    Ird = sub2ind(Msize, Xr-XLim(1)+1, Yd-YLim(1)+1);
    Ulu = U(Ilu); Vlu = V(Ilu);  Uru = U(Iru); Vru = V(Iru);
    Uld = U(Ild); Vld = V(Ild);  Urd = U(Ird); Vrd = V(Ird);

    fade = @(u) 6.*u.^5 - 15.*u.^4 + 10.*u.^3;
    Zyu = (Ulu.*(X-Xl)+Vlu.*(Y-Yu)).*fade(Xr-X) + ...
          (Uru.*(X-Xr)+Vru.*(Y-Yu)).*fade(X-Xl);
    Zyd = (Uld.*(X-Xl)+Vld.*(Y-Yd)).*fade(Xr-X) + ...
          (Urd.*(X-Xr)+Vrd.*(Y-Yd)).*fade(X-Xl);
    Z = Zyu.*fade(Y-Yd) + Zyd.*fade(Yu-Y);

    if showNeg, Z = Z + 0.5; end
    Z(Z>1) = 1;  Z(Z<0) = 0;
end
```

`method = 1` 时梯度从 8 个固定方向里选，`method = 2` 时是圆内任意方向任意长度。`showNeg = true` 会把噪声整体抬 0.5 再截断，保留更多凹陷。

![单个柏林噪声](/blog/images/matlab-terrain/07-perlin-single.png)

### 多尺度叠加：分形噪声

单一尺度的柏林噪声看着太"平"。把不同尺度（频率翻倍、幅度按 `p^k` 衰减）的噪声叠加，就得到分形地形：

```matlab
method = 1;
[Z1,X1,Y1] = perlinNoise2([0 10],[0 10],120,120,method);
Z2 = perlinNoise2([0 20],[0 20],120,120,method);
Z3 = perlinNoise2([0 40],[0 40],120,120,method);
Z4 = perlinNoise2([0 80],[0 80],120,120,method);

figure()
subplot(221), pcolor(X1,Y1,Z1); shading interp
subplot(222), pcolor(X1,Y1,Z2); shading interp
subplot(223), pcolor(X1,Y1,Z3); shading interp
subplot(224), pcolor(X1,Y1,Z4); shading interp

figure()
p = 0.3;                       % 不同尺度占比
surf(X1,Y1, Z1 + Z2.*p + Z3.*p^2 + Z4.*p^3);
```

![不同尺度的柏林噪声](/blog/images/matlab-terrain/08-perlin-scales.png)

![多尺度叠加得到的分形地形](/blog/images/matlab-terrain/09-perlin-stack.png)

### 模拟云雾

把占比调大、保留负值部分，再换成灰度色图，同一套噪声立刻变成云雾：

```matlab
p = 0.8;  method = 1;  showNeg = true;
[Z1,X1,Y1] = perlinNoise2([0 10],[0 10],120,120,method,showNeg);
Z2 = perlinNoise2([0 20],[0 20],120,120,method,showNeg);
Z3 = perlinNoise2([0 40],[0 40],120,120,method,showNeg);
Z4 = perlinNoise2([0 80],[0 80],120,120,method,showNeg);
pcolor(X1,Y1, Z1 + Z2.*p + Z3.*p^2 + Z4.*p^3)
shading interp
colormap("gray")
```

![柏林噪声模拟的云雾](/blog/images/matlab-terrain/10-perlin-cloud.png)

## 三种方法怎么选

- **矩形迭代**：规则最直观，适合演示"中点位移"的思想；用循环版避免递归开销。生成的地形有明显的自相似结构。
- **傅里叶逆变换**：代码最短，单体山峰效果自然，但难以扩展到连绵多峰。
- **分形柏林噪声**：最灵活，尺度、幅度、梯度分布都可调；既能做地形，也能做云、雾、纹理，是实际项目里最常用的一种。

三种方法本质上都在做同一件事——把某种随机性按尺度组织起来，让结果既有变化又保持连续。理解了这一点，具体用哪个公式就只是工程取舍了。
