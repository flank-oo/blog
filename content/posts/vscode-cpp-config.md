---
title: "VSCode 搭建 C++ 开发环境：launch.json 与 tasks.json 配置详解（Windows）"
date: "2026-12-19T09:00:00"
draft: false
description: "在 Windows 下用 VSCode + mingw-w64 搭建 C++ 开发环境，讲透 launch.json 与 tasks.json 的每个关键字段。"
tags:
  - VSCode
  - C++
  - 开发环境
categories:
  - 工具配置
showToc: true
TocOpen: false
cover:
  image: "images/covers/vscode-cpp-config.jpg"
  alt: "VSCode C++ 开发环境配置"

---

> 本文为网络资料整理与个人实践记录。

在 Windows 上用 VSCode 写 C++，最容易卡住的不是装软件，而是搞懂 `.vscode` 目录下那两个 JSON 文件到底在管什么。这篇把环境搭建和配置含义一次讲清楚。

## 一、环境三件套

1. **VSCode**：本体，装好后顺便装 C++ 扩展（`Ctrl+Shift+X` 搜 C++）。
2. **mingw-w64**：提供 Windows 上的 GCC 编译器和 GDB 调试器。
3. **MSYS2**：用来装 mingw-w64 的包管理器。

### 安装 mingw-w64

从 [MSYS2](https://www.msys2.org/) 下载安装程序，装好后按需要装 GCC：

```bash
pacman -S mingw-w64-x86_64-gcc
```

装完整工具链：

```bash
pacman -S --needed base-devel mingw-w64-x86_64-toolchain
```

在 MSYS2 终端执行，一路回车接受默认即可。

最后把 `C:\msys64\mingw64\bin` 加进 Windows 的 `Path` 环境变量：搜索栏输入 `sysdm.cpl` → 环境变量 → Path → 添加该路径 → 确定。

验证一下：

```bash
gcc --version
gdb --version
```

## 二、创建工程

用命令行建个目录并用 VSCode 打开：

```bash
mkdir projects
cd projects
mkdir helloworld
cd helloworld
code .
```

弹 Workspace Trust 时选 **Yes, I trust the authors**。

工程目录下的 `.vscode` 文件夹里通常有三个文件：

- `tasks.json`：构建指令（怎么编译）
- `launch.json`：调试器设置（怎么调试）
- `c_cpp_properties.json`：编译器路径与 IntelliSense 配置

## 三、写代码并编译

新建 `helloworld.cpp`：

```cpp
#include <iostream>
#include <vector>
#include <string>

using namespace std;

int main()
{
    vector<string> msg {"Hello", "C++", "World", "from", "VS Code"};

    for (const string& word : msg)
    {
        cout << word << " ";
    }
    cout << endl;
}
```

编译运行：

```bash
g++ .\helloworld.cpp   # 生成 a.exe
.\a.exe                # 运行
```

带调试信息、自定义输出名：

```bash
g++ -g .\helloworld.cpp -o mySingleHelloworld
```

- `-g`：生成的可执行文件带调试信息
- `-o`：自定义输出文件名

## 四、launch.json：管调试

点击左侧 **Run and Debug** 按钮创建 `launch.json`，选 **C++ (GDB/LLDB)**，在 `configurations` 的 `[]` 里点 **Add Configuration** → **C/C++: (gdb) 启动**。

### 三个必需属性

| 属性 | 含义 |
| --- | --- |
| `type` | 调试器类型，如 `cppdbg`（C++）、`node`、`go` |
| `request` | 请求类型，`launch`（启动）或 `attach`（附加） |
| `name` | 配置下拉菜单里显示的名字 |

### 常用属性

- `program`：要运行的可执行文件，需先构建出 `helloworld.exe`

  ```json
  "program": "${workspaceFolder}\\helloworld.exe",
  ```

- `args`：传给程序的调试参数，可为空
- `cwd`：工作目录

  ```json
  "cwd": "${workspaceFolder}",
  ```

- `preLaunchTask`：`"C/C++: g++.exe 生成活动文件"`，表示调试前先执行的构建任务
- `miDebuggerPath`：gdb.exe 路径。若缺失，装多架构 gdb：

  ```bash
  pacman -S mingw-w64-x86_64-gdb-multiarch
  ```

## 五、tasks.json：管构建

点编辑器右上角播放按钮 → 选 **C/C++: g++.exe build and debug active file**，`.vscode` 下生成 `tasks.json`：

```json
{
    "tasks": [
        {
            "type": "cppbuild",
            "label": "C/C++: g++.exe 生成活动文件",
            "command": "C:\\msys64\\mingw64\\bin\\g++.exe",
            "args": [
                "-fdiagnostics-color=always",
                "-g",
                "${file}",
                "-o",
                "${fileDirname}\\${fileBasenameNoExtension}.exe"
            ],
            "options": { "cwd": "${fileDirname}" },
            "problemMatcher": ["$gcc"],
            "group": { "kind": "build", "isDefault": true },
            "detail": "调试器生成的任务。"
        }
    ],
    "version": "2.0.0"
}
```

变量含义可参考 VSCode 的 variables reference 文档。

### 多文件项目

单文件默认的 `${file}` 只编译当前文件。多文件项目改成：

- 用 `"${workspaceFolder}/*.cpp"` 代替 `${file}`，编译所有 `.cpp`
- 输出路径改为 `"${workspaceFolder}\\myProgram.exe"`

## 六、调试

加断点，按 `F5`，选择配置即可开始调试。运行结束后终端会输出结果。

## 小结

1. 环境三件套：VSCode + C++ 扩展 + mingw-w64（经 MSYS2），并把 `C:\msys64\mingw64\bin` 加入 Path。
2. 编译：`g++ .\helloworld.cpp` → `.\a.exe`；`-g` 带调试信息，`-o` 自定义名称。
3. `launch.json` 管调试，三个必需属性 `type`/`request`/`name`，核心是 `program`、`cwd`、`preLaunchTask`。
4. `tasks.json` 管构建，默认单文件；多文件改 `"${workspaceFolder}/*.cpp"`。
5. F5 一键调试前，确认 `miDebuggerPath` 指向真实存在的 gdb.exe。
