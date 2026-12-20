---
title: "内网离线安装 VS Code Server 完整记录"
date: "2026-12-19T09:15:00"
draft: false
description: "在无法访问外网的内网 Linux 服务器上，离线部署 VS Code Server + Remote SSH 的两种可行方法。"
tags:
  - VSCode
  - SSH
  - 内网
  - 开发环境
categories:
  - 工具配置
showToc: true
TocOpen: false
cover:
  image: "images/covers/vscode-server-offline.jpg"
  alt: "内网离线安装 VS Code Server"

---

> 本文为网络资料整理与个人实践记录。

工欲善其事，必先利其器。经常开发 Linux 平台程序，但手头只有 Windows 桌面端和 Linux 服务器，而且都在内网、无法访问外网。想要一个跑在 Windows 下、又具备 Linux 开发环境（自动跳转、自动补全）的工具，自然想到 VS Code + Remote SSH。问题就落在：怎么在内网 Linux 服务器上离线装 VS Code Server。

如果只在 Windows 用 VS Code，它只是个编辑器，连某些 Linux 标准库函数原型都看不了。所以服务端这套必须装上。

## 一、安装 SSH 工具

Windows 端与服务器走 SSH 通信，需要能在 cmd/PowerShell 里用的 ssh。装 Git 会附带，高版本 Win10 自带、开启即可。在 cmd 里输入 `ssh`，能打印帮助信息就说明可用。

## 二、安装 Remote-SSH 插件

到 Visual Studio Marketplace 下载 Remote - SSH 插件包（`.vsix`），离线安装：

```
https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-ssh
```

装完重载 VS Code，左下角出现绿色远程按钮。

## 三、在服务器上装 VS Code Server

### 方法 1：从有外网的机器拷贝（最省事）

联网正常时，点左下角绿色按钮，命令框输入：

```bash
ssh [用户名]@[服务器IP]
```

输密码连上后，服务器会自动下载对应版本的 VS Code Server。装完 `$HOME` 下出现 `.vscode-server`，含三个目录：

- `bin`：服务端程序
- `extensions`：服务端插件
- `data`：用户数据

**离线做法**：在 `$HOME` 下新建 `.vscode-server/bin`，把"对应版本"的 Server 程序放进去。菜单「帮助 → 关于」能看到 Commit ID，它和 `$HOME/.vscode-server/bin/` 里的文件夹名一致——把那个文件夹整个打包拷过去即可。

### 方法 2：手动下载

多数情况没有现成程序可拷，得手动下载。记住 Commit ID，用这个链接下载 `vscode-server-linux-x64.tar.gz`：

```
https://update.code.visualstudio.com/commit:${commit_id}/server-linux-x64/stable
```

把 `${commit_id}` 换成实际值。然后建空目录：

```bash
mkdir -p ~/.vscode-server/bin
rm ~/.vscode-server/bin/* -rf
```

上传 tar.gz 到 `$HOME/.vscode-server/bin`，解压并改名：

```bash
cd ~/.vscode-server/bin
tar -zxf vscode-server-linux-x64.tar.gz
mv vscode-server-linux-x64 ${commit_id}
```

## 小技巧：插件批量迁移

给新服务器装插件最快的方式：把已装好插件的服务器上 `$HOME/.vscode-server/extensions` 打包，解压到新服务器对应位置。插件一般没有版本要求，Server 版本不同也能用。

## 小结

1. 前提：Windows 装 SSH 工具 + VS Code 装 Remote-SSH 插件（离线包）。
2. 核心目录：`$HOME/.vscode-server/` 下 `bin`（程序）、`extensions`（插件）、`data`（用户数据）。
3. 版本匹配的关键是 Commit ID（帮助→关于里查），既是 bin 下文件夹名，也是下载链接参数。
4. 离线两法：有外网机器拷 bin 最省事；否则用 commit 拼链接手动下载解压改名。
5. 插件迁移直接拷 extensions 目录，跨版本通常可用。
