---
title: "全自动编译 Qt5 静态库：从零配置 vcpkg 实战"
date: "2026-12-19T09:05:00"
draft: false
description: "用 vcpkg 全自动编译 Qt5 静态库，实现静态链接、摆脱一堆 dll 依赖的完整流程与踩坑记录。"
tags:
  - Qt
  - vcpkg
  - C++
  - 静态编译
categories:
  - 开发环境
showToc: true
TocOpen: false
cover:
  image: "images/covers/qt5-static-build.jpg"
  alt: "Qt5 静态库编译"

---

> 本文为网络资料整理与个人实践记录。

想让 Qt 程序静态链接、发布时不用带一堆 dll？最省事的路子是让 vcpkg 全自动编译 Qt5 静态库——不用自己编译 OpenSSL，也不用手动下载一堆前置库。这篇记录从零到构建套件的完整流程。

## 0. 准备 Visual Studio

去官网下载 Visual Studio 2022 社区版，勾选「使用 C++ 的桌面开发」安装。

## 1. 安装 Qt 在线开发环境

Qt 官方已不再提供离线包，只能用在线安装器。到清华源下载：

```
https://mirrors.tuna.tsinghua.edu.cn/qt/official_releases/online_installers/
```

下载后别直接双击，用命令行带国内镜像参数启动（路径换成实际位置）：

```sh
"C:\Users\Administrator\Downloads\qt-unified-windows-x64-online.exe" --mirror https://mirrors.ustc.edu.cn/qtproject
```

这样走 USTC 源，国内不挂代理也很快。

安装步骤：

1. 登录 Qt 账号（没有就 sign up 注册）。
2. 同意协议。
3. 遥测数据选项任选。
4. 选自定义安装目录。
5. 筛选条件勾选 **Archive**，点 **Filter** 重新载入版本列表。
6. 选版本，本文编译 Qt5，选 `5.15.2` 的 MSVC 2019 32bit / 64bit。
7. 同意协议，等待下载安装，Finish。

## 2. 安装 vcpkg

> 磁盘是硬门槛：只编 64 位留 **72GB+**，64 + 32 位都编留 **126GB**。编译中途占用极大。

进入目标盘（本文用 D 盘）：

```sh
D:
cd D:\
```

国内访问 GitHub 慢，先设代理（端口按自己的代理工具改，建议 2000–50000，避免超过六万进自由端口段被占用）：

```sh
git config --global http.proxy http://127.0.0.1:6521
git config --global https.proxy http://127.0.0.1:6521
set HTTP_PROXY=http://127.0.0.1:6521
set HTTPS_PROXY=http://127.0.0.1:6521
```

下载并引导：

```sh
git clone https://github.com/microsoft/vcpkg
cd D:\vcpkg\
bootstrap-vcpkg.bat
```

把 `vcpkg.exe` 所在目录加进 PATH。

## 3. 编译安装 Qt5 静态库

重开一个控制台，重设代理并进入 vcpkg 目录（步骤同 2）。

一键编译：

```sh
vcpkg install qt5:x64-windows-static
```

过程中大量 GitHub 下载请求，务必保持代理通畅。每 10 分钟看一眼进度；出错看日志最底部的原因，网络没问题的话多半是磁盘空间不足。实测固态盘插电约 1 小时 6 分钟，下载源码流量约 5GB。

还要编 32 位就接着执行：

```sh
vcpkg install qt5:x86-windows-static
```

实测约 43 分钟。

## 4. 接入开发环境

先让 MSVC 和 CMake 识别 vcpkg：

```sh
vcpkg integrate install
```

CMake 项目加参数：

```
-DCMAKE_TOOLCHAIN_FILE=D:/vcpkg/scripts/buildsystems/vcpkg.cmake
```

移除则用 `vcpkg integrate remove`。

Qt Creator 还需手动配置构建套件：

1. 打开或新建一个 Qt 项目。
2. 「项目」选项卡 →「管理构建套件」。
3. 切到「Qt 版本」选项卡 → 点「添加」。
4. 选 qmake 文件：`vcpkg\installed\x64-windows-static\tools\qt5\bin`。
5. 此时版本列表出现 `5.15.12 (qt5)`，点「应用」。
6. 切到「构建套件(Kit)」选项卡 →「添加」，命名 `qt5 vcpkg static`，Qt 版本选刚加的 `5.15.12 (qt5)`，确定。
7. 项目里选中这个套件，用 **Release** 模式构建。

产物在 `build-项目-qt5_vcpkg_static-Release\release` 下，静态链接的程序不依赖一堆 dll 就能跑。

## 5. 清理中间文件（可选）

编译完不导出 vcpkg 包的话，这些可以删：

| 目录 | 能否删 | 说明 |
| --- | --- | --- |
| `vcpkg\buildtrees` | 可删 | 源码与中间文件，编了 32 位能释放约 73GB |
| `AppData\Local\vcpkg` | 酌情 | 约 7GB 缓存，删后其它项目编译变慢，建议定期清理 |
| `vcpkg\downloads` | 可删 | 约 1.8GB 下载缓存 |
| `vcpkg\packages` | **不建议删** | 影响尚不明确，可能影响依赖记录 |

## 6. 收尾

别忘了取消 git 代理，否则代理关闭后 git 无法联网：

```sh
git config --global --unset http.proxy
git config --global --unset https.proxy
```

## 操作截图

{{< collapse summary="展开查看 29 张操作截图" >}}

![步骤截图 01](/blog/images/qt5-static/01.png)
![步骤截图 02](/blog/images/qt5-static/02.png)
![步骤截图 03](/blog/images/qt5-static/03.png)
![步骤截图 04](/blog/images/qt5-static/04.png)
![步骤截图 05](/blog/images/qt5-static/05.png)
![步骤截图 06](/blog/images/qt5-static/06.png)
![步骤截图 07](/blog/images/qt5-static/07.png)
![步骤截图 08](/blog/images/qt5-static/08.png)
![步骤截图 09](/blog/images/qt5-static/09.png)
![步骤截图 10](/blog/images/qt5-static/10.png)
![步骤截图 11](/blog/images/qt5-static/11.png)
![步骤截图 12](/blog/images/qt5-static/12.png)
![步骤截图 13](/blog/images/qt5-static/13.png)
![步骤截图 14](/blog/images/qt5-static/14.png)
![步骤截图 15](/blog/images/qt5-static/15.png)
![步骤截图 16](/blog/images/qt5-static/16.png)
![步骤截图 17](/blog/images/qt5-static/17.png)
![步骤截图 18](/blog/images/qt5-static/18.png)
![步骤截图 19](/blog/images/qt5-static/19.png)
![步骤截图 20](/blog/images/qt5-static/20.png)
![步骤截图 21](/blog/images/qt5-static/21.png)
![步骤截图 22](/blog/images/qt5-static/22.png)
![步骤截图 23](/blog/images/qt5-static/23.png)
![步骤截图 24](/blog/images/qt5-static/24.png)
![步骤截图 25](/blog/images/qt5-static/25.png)
![步骤截图 26](/blog/images/qt5-static/26.png)
![步骤截图 27](/blog/images/qt5-static/27.png)
![步骤截图 28](/blog/images/qt5-static/28.png)
![步骤截图 29](/blog/images/qt5-static/29.png)

{{< /collapse >}}

## 小结

1. 三件套：VS2022（C++ 桌面开发）+ Qt 在线安装包（USTC 源）+ vcpkg。
2. 磁盘硬门槛：64 位 72GB+，64+32 位 126GB。
3. 一键编译 `vcpkg install qt5:x64-windows-static`，32 位再跑 `x86-windows-static`。
4. 集成 `vcpkg integrate install`，CMake 加 `CMAKE_TOOLCHAIN_FILE`，Qt Creator 加 qmake 路径与构建套件。
5. 收尾删 buildtrees/downloads/AppData 缓存省空间，packages 保留，最后 unset git 代理。
