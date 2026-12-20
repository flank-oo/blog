---
title: "Go Modules 代理配置：goproxy 与 GOPRIVATE 的正确姿势"
date: "2026-12-19T09:10:00"
draft: false
description: "用 go env -w 配置模块代理、私有仓库与校验开关，解决国内拉包慢和私有仓库走代理的问题。"
tags:
  - Go
  - Go Modules
  - 开发环境
categories:
  - 工具配置
showToc: true
TocOpen: false
cover:
  image: "images/covers/go-mod-proxy.jpg"
  alt: "Go Modules 代理配置"

---

> 本文为网络资料整理与个人实践记录。

现在写 Go 基本都用 1.11 引入的 module 做包管理。默认拉取地址在国内经常卡住，配好代理能省很多时间。四条命令搞定。

## 环境

- 操作系统：Windows 10
- 工具：GoLand
- Go 版本：1.17（配置方式对后续版本同样适用）

## 配置步骤

**1、开启 go module 模式**（开启后会忽略 `GOPATH` 和 `vendor` 目录）：

```bash
go env -w GO111MODULE=on
```

**2、配置阿里镜像代理**：

```bash
go env -w GOPROXY="https://mirrors.aliyun.com/goproxy/,direct"
```

末尾的 `direct` 是兜底：代理拉不到时回退到直连。

**3、配置私有仓库不走代理**：

```bash
go env -w GOPRIVATE="*github.com"
```

匹配到的仓库会绕过 `GOPROXY` 和 `GOSUMDB` 直接拉取，适合公司私有仓库。按需把模式改成自己的域名，比如 `git.company.com`。

**4、关闭包校验**（配合私有仓库）：

```bash
go env -w GOSUMDB=off
```

配完用 `go env GOPROXY GOPRIVATE` 确认一下即可。

## 小结

1. `GO111MODULE=on` 开启模块模式，忽略 GOPATH/vendor。
2. `GOPROXY` 指向阿里镜像 + `direct` 兜底，解决国内拉取慢。
3. `GOPRIVATE` 标记私有仓库绕过代理。
4. `GOSUMDB=off` 关闭包校验，配合私有仓库使用。

> 提示：`go env -w` 的配置写入用户级环境变量，不用每次设；想恢复默认用 `go env -u <变量名>`。
