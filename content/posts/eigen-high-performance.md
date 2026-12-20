---
title: "Eigen 高性能使用规范：内存对齐、表达式模板与求解器选择"
date: "2026-12-19T09:25:00"
draft: false
description: "从实际 coredump 和性能问题出发，整理 Eigen 的类型选择、参数传递、表达式优化、内存对齐与编译选项全套规范。"
tags:
  - C++
  - Eigen
  - 性能优化
  - 线性代数
categories:
  - 开发实践
showToc: true
TocOpen: false
cover:
  image: "images/covers/eigen-high-performance.jpg"
  alt: "Eigen 高性能计算"

---

> 本文为网络资料整理与个人实践记录。

之所以整理这份规范，是因为实际工作中连着踩了两个坑：定位 coredump 发现是 Eigen 内存未对齐；优化性能时发现隐含的动态内存申请来自用了动态矩阵。很多人会用 Eigen，但不知道怎么高效地用——这篇把规范系统梳理一遍。

Eigen 是用于线性代数的 C++ 模板库：矩阵、向量、数值求解器及相关算法。

## 一、头文件包含

按需包含，只引需要的：

```cpp
#include <Eigen/Core>
#include <Eigen/Dense>
#include <Eigen/Geometry>  // Quaternion, Transform
```

禁用 `using namespace Eigen`，避免名称冲突。

## 二、类型选择与初始化

### 优先固定大小矩阵

| 场景 | 类型推荐 |
| --- | --- |
| 2D/3D 向量 | `Vector2f / Vector2d`、`Vector3f / Vector3d` |
| 小矩阵（≤ 4x4） | `Matrix3f`、`Matrix4d` |
| 大矩阵（> 4x4） | `MatrixXf`、`MatrixXd`（注意维度与性能） |

不推荐 `Matrix<double, 3, 1>`，用 `Vector3d` 更简洁。

### 初始化

```cpp
Eigen::Vector3d pos(1.0, 2.0, 3.0);
Eigen::Matrix3d rot = Eigen::Matrix3d::Identity();
```

用 `setZero()`、`setIdentity()` 初始化，不要手动循环清零。`reserve()` 和 `conservativeResize()` 可能频繁触发 reallocation，要小心。

## 三、参数传递

| 目的 | 写法 | 理由 |
| --- | --- | --- |
| 只读 | `const Eigen::Vector3d&` | 零拷贝，性能高 |
| 接受表达式/子块 | `const Eigen::Ref<const Eigen::Vector3d>&` | 通用接口 |
| 可修改 | `Eigen::Vector3d&` | 允许修改 |
| 可修改 + 表达式 | `Eigen::Ref<Eigen::Vector3d>` | 修改临时块等 |

不推荐值传参（多一次拷贝），推荐引用传参。

## 四、性能优化九条

**1. 别用动态矩阵处理小维度**

```cpp
Eigen::MatrixXd A(3,3);  // 不推荐：每次 malloc/free
Eigen::Matrix3d A;       // 推荐
```

**2. 避免临时物件**

```cpp
auto result = A * B + C.inverse() * D;  // 不推荐：auto 会变动态矩阵

Eigen::Matrix3d tmp = C.inverse() * D;  // 推荐
Eigen::Matrix3d result = A * B + tmp;
// 更优
Eigen::Matrix3d result = C.inverse() * D;
result.noalias() += A * B;
```

避免用 `auto`——它默认推成动态矩阵，会动态申请内存。

**3. 利用表达式模板**：合并操作减少临时变量。

```cpp
temp1 = A * B; temp2 = C * D; result = temp1 + temp2;  // 不推荐
result = A * B + C * D;                                 // 推荐
```

除非涉及求逆、堆叠，不要人为拆分。避免 `.eval()`（除非真要 materialize）。

**4. 用 `.noalias()` 防止多余拷贝**：左值右值无混叠时（如 `C != A && C != B`）。

```cpp
C = A * B;          // 慢：内部有别名检测
C.noalias() = A * B; // 快
```

**5. 避免直接求逆**：求逆代价高、数值不稳定，改用 solve 系列。

```cpp
x = A.ldlt().solve(b);                          // A 对称正定
x = A.partialPivLu().solve(b);                  // 通用矩阵
Eigen::PartialPivLU<Eigen::Matrix3d> lu(A); x = lu.solve(b);  // 固定类型
```

| 方法 | 适用矩阵 | 相对速度 | 稳定性 | 适用规模 |
| --- | --- | --- | --- | --- |
| `inverse()` | 通用 | 基准 | 中等 | ≤ 100x100 |
| LU | 通用方阵 | 1.2x | 高 | 100–1000 |
| LDLT | 对称 | 2.0x | 高 | — |
| LLT | 对称正定 | 2.3x | 很高 | — |

**6. 数据映射零拷贝**：`Eigen::Map<Eigen::Matrix4d> matrix(data);` 直接操作外部内存。

**7. 逐元素优化**：用 `.array()` 或 `.cwiseProduct()`。

**8. 复合赋值**：优先 `+=`、`-=`，如 `A += B * C;`。

**9. 并行化**：大矩阵运算自动多线程，`Eigen::setNbThreads(4)` 设置、`nbThreads()` 查询，按需配置避免抢占资源。

## 五、内存对齐（头等大事）

固定尺寸对象要加对齐宏，否则 SIMD 错误、某些平台崩溃：

```cpp
struct Pose {
    EIGEN_MAKE_ALIGNED_OPERATOR_NEW
    Eigen::Vector3d position;
    Eigen::Quaterniond orientation;
};
```

STL 容器配对齐分配器：

```cpp
std::vector<Eigen::Vector3d, Eigen::aligned_allocator<Eigen::Vector3d>> points;
```

用 `std::vector` 需 `#include <Eigen/StdVector>`。

- Eigen 3.3 **必须**用 `aligned_allocator`，否则地址未对齐 SIGSEGV。
- Eigen 3.4 在 C++17、gcc7/clang5 以上由编译器搞定对齐。
- 类中用了 `EIGEN_MAKE_ALIGNED_OPERATOR_NEW` 后，可不再对 vector 指定 `aligned_allocator`。

## 六、显式类型转换

避免隐式转换，统一标量类型或显式转换：

```cpp
Eigen::Vector2d vd(1.0, 2.0);
Eigen::Vector2f vf = vd.cast<float>();
```

`.cast<>()` 只转类型，不改维度。

## 七、特殊情况

默认列优先（兼容 Fortran/MATLAB）。需要行优先：

```cpp
Eigen::Matrix<float, 4, 4, Eigen::RowMajor> mat;
```

兼容 CUDA / OpenCV：Eigen 列主序，CUDA 默认行主序，CPU→GPU 复制注意顺序；cuBLAS 默认列主序与 Eigen 一致。显式指定 `RowMajor` 保证布局一致。

## 八、配套 CMake 选项

有 static/全局 Eigen 变量可能引发 alignment 问题：

```cmake
add_definitions(-DEIGEN_DONT_ALIGN_STATICALLY=1)
```

此宏只影响静态变量对齐，不影响动态分配对象（安全）。没有静态全局变量就别定义，以保留性能优化。

## 九、编译优化

```sh
-O3 -march=native -ffast-math
```

- `-O3`：循环展开、内联、向量化
- `-march`：开启 SIMD 指令集（建议指定具体架构，交叉编译时尤其）
- `-ffast-math`：放宽 IEEE 754

有得有失，一般建议 `-O2`，性能特别关键再上 `-O3`。

Nvidia 芯片参考：orin 用 `-march=armv8.2-a -mtune=cortex-a78ae`，thor 用 `-march=armv9-a -mtune=neoverse-v3ae`（`mtune` 有些编译器不支持可删）。

检查 SIMD 是否生效：

```cpp
std::cout << Eigen::SimdInstructionSetsInUse() << std::endl;
```

## 小结

1. 按需 include、禁用 `using namespace Eigen`；优先固定尺寸矩阵、引用传参。
2. 性能三忌：动态矩阵处理小维度、`auto` 承接表达式、直接 `inverse()`；改用 `Matrix3d`、显式类型、`ldlt()`/`LU().solve()`。
3. 表达式尽量合并、无别名用 `.noalias()`，少用 `.eval()`。
4. 对齐是头等大事：固定尺寸成员加 `EIGEN_MAKE_ALIGNED_OPERATOR_NEW`，STL 容器配 `aligned_allocator`（3.3 必须、3.4+C++17 编译器搞定），静态全局加 `-DEIGEN_DONT_ALIGN_STATICALLY=1`。
5. CUDA/OpenCV 注意列主序 vs 行主序；编译用 O2/O3 + march + ffast-math，用 `SimdInstructionSetsInUse()` 验证 SIMD。
