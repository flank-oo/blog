---
title: "QGIS 地图制作完全指南：从安装到立体卫星图"
date: "2026-12-20"
draft: false
description: "一份 QGIS 实操笔记：安装与汉化、QuickMapServices 插件导入底图、XYZ Tiles 手动接高德/OSM/天地图、矢量数据符号化与标注、打印布局导出，最后用 VRT 掩膜裁剪加 PS 动感模糊做出立体地图效果。附常用在线地图 XYZ/WMTS 地址清单。"
tags:
  - QGIS
  - GIS
  - 地图制作
  - 遥感
  - XYZ Tiles
categories:
  - 工具教程
showToc: true
TocOpen: false
---

> 本文整理自站酷作者 Gillian吉莉安的 QGIS 使用指南，按原创口吻重新组织，保留了全部操作步骤与在线地图地址清单。原文链接见文末。

做地图不一定非要写代码。QGIS 是一个免费、开源的桌面 GIS 软件，能直接把在线卫星影像、行政区划矢量数据叠在一起，符号化、标注、排版导出一套流程走完，还能把平面地图做成带立体感的成品图。这份笔记把从安装到出图的完整路径走了一遍。

![QGIS 地图制作全流程思维导图](/blog/images/qgis-guide/00-mindmap.png)

整条路线分五段：装软件 → 用插件导入底图 → 手动接 XYZ 瓦片 → 制图与导出 → 美化出成品。下面逐段拆。

## 一、安装软件

### 下载与安装

到 QGIS 官网 `qgis.org`，右上角点 Download 拿安装包，按向导一路装下去即可。安装时会让你选择是否生成开始菜单快捷方式和桌面快捷方式，按需勾选。

![QGIS 官网首页：Free and Open Source，支持 Windows / Mac / Linux](/blog/images/qgis-guide/qgis-official.png)

装好后打开主界面，第一件事通常是**切中文**：

`Settings → Options → General`，勾选 **Override System Locale**，在右侧的 User interface translation 下拉框里选"简体中文"，点 OK 后重启软件生效。

## 二、用 QuickMapServices 插件导入底图

这是最省事的一条路——底图多、速度快、稳定，尤其在后面需要用代码批量操作底图时，强烈推荐。

1. 打开 QGIS，菜单【插件】→【管理并安装插件…】。
2. 搜索 `QuickMapServices`，选中点 Install，等装完关闭窗口。
3. 工具栏会多出三个图标，选**带 + 号的那个地球**，打开就能看到大量底图，单击即可导入。

有个常见的坑：有些人装完发现底图没截图里那么多。这是因为一部分底图需要额外获取。点底部的 `Settings → More services → Get contributed pack`，把扩展包拉下来就有了。

4. 以 Bing 卫星影像为例：点带 + 号的地球 → Bing → Bing Satellite，底图就出现在界面左下角的图层区。

## 三、用 XYZ Tiles 手动导入地图资源

插件之外，也能手动接瓦片服务。这条路更灵活，但受网速影响，加载可能不全。

1. 界面左侧找到【XYZ Tiles】，右键【新建连接…】。
2. 填 Name 和 URL，点 OK 保存。以高德卫星影像为例：

   - 名称：高德卫星影像
   - URL：`https://webst01.is.autonavi.com/appmaptile?style=6&x={x}&y={y}&z={z}`

3. 展开【XYZ Tiles】，双击刚建好的"高德卫星影像"，底图加载到图层区。

### 常用在线地图地址清单

这份清单是本节的核心价值，直接抄即可。

**XYZ 类：**

| 底图 | URL 模板 |
| --- | --- |
| OSM 地图 | `http://openwhatevermap.xyz/` |
| 高德矢量图 | `https://webrd02.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=8&x={x}&y={y}&z={z}` |
| 高德遥感图 | `http://webst02.is.autonavi.com/appmaptile?style=6&x={x}&y={y}&z={z}` |
| OSM 标准底图 | `https://tile.openstreetmap.org/{z}/{x}/{y}.png` |
| Stamen 水彩图 | `http://a.tile.stamen.com/watercolor/{z}/{x}/{y}.jpg` |
| Mapbox 底图 | `https://api.mapbox.com/styles/v1/mapbox/streets-v10/tiles/256/{z}/{x}/{y}?access_token=<mapbox key>` |

**天地图 WMTS 类**（需要把 `<tianditu key>` 换成自己申请的 key）：

| 图层 | URL 模板 |
| --- | --- |
| 矢量图 | `https://t6.tianditu.gov.cn/vec_w/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER=vec&STYLE=default&TILEMATRIXSET=w&FORMAT=tiles&TILECOL={x}&TILEROW={y}&TILEMATRIX={z}&tk=<tianditu key>` |
| 矢量注记 | `https://t2.tianditu.gov.cn/cva_w/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER=cva&STYLE=default&TILEMATRIXSET=w&FORMAT=tiles&TILECOL={x}&TILEROW={y}&TILEMATRIX={z}&tk=<tianditu key>` |
| 遥感图 | `https://t3.tianditu.gov.cn/img_w/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER=img&STYLE=default&TILEMATRIXSET=w&FORMAT=tiles&TILECOL={x}&TILEROW={y}&TILEMATRIX={z}&tk=<tianditu key>` |
| 遥感注记 | `https://t2.tianditu.gov.cn/cia_w/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER=cia&STYLE=default&TILEMATRIXSET=w&FORMAT=tiles&TILECOL={x}&TILEROW={y}&TILEMATRIX={z}&tk=<tianditu key>` |

**WMTS / WFS：**

- Mapbox WMTS：`https://api.mapbox.com/styles/v1/mapbox/streets-v11/wmts?access_token=<mapbox key>`
- 天地图 WFS：`http://gisserver.tianditu.gov.cn/TDTService/wf`

> 注意：Mapbox 和天地图的在线服务都需要各自的 key，去对应平台免费申请即可。

## 四、制图流程及导出

以上海为例，走一遍完整制图流程。

### 1. 获取矢量数据

打开阿里云 DataV 地理小工具 `datav.aliyun.com/portal/school/atlas/area_selector`，选择上海市，下载地图数据的 JSON 文件。

![阿里云 DataV 范围选择器：可下载各级行政区划的 GeoJSON](/blog/images/qgis-guide/datav-aliyun.png)

### 2. 加载数据

把"上海.json"直接拖到 QGIS 左下角的图层区；或者菜单【图层】→【添加图层】→【添加矢量图层】，也可用快捷键 `Shift+Ctrl+V` 打开添加数据窗口。

### 3. 符号化（按行政区上色）

双击图层（或右键【属性】）进入属性管理，选【符号化】，窗口顶端选【分类】：

- 【值】选择 `name` 字段；
- 点"分类"按钮，各个行政区就会按名字分开；
- 点"符号"调节透明度等参数。

想改配色，还是进【符号化】，每个区域的颜色都可以单独修改、复制、粘贴。

### 4. 添加标注

进图层【属性】→【标注】，顶端选【单一标注】，设置文本字号、颜色、格式、描边、位置等。窗口底部点【apply】可随时预览，全部调好点【OK】。

### 5. 打印布局与导出

菜单【工程】→【新建打印布局】（快捷键 `Ctrl+P`），给布局命名。在新界面里长按鼠标左键选【添加地图】，拉出需要的区域——注意，渲染出来的地图大小与工程里鼠标的缩放比例有关。

接着添加 Bing Satellite 作底图，**图层顺序很关键**：JSON 矢量在上层，卫星底图在下层。

再从菜单栏添加指北针、比例尺、图例等组件，右侧可改参数。最后【布局】→【导出为…】选格式，命名"上海卫星地图"即可。

## 五、地图美化及使用

这一节是把普通地图做成"成品图"的关键。

### 1. 只保留目标区域（浦东新区为例）

选中 Bing Satellite 图层，右键【导出】→【另存为…】：

- **不要勾选**"创建 VRT"；
- 文件名填 `shs`；
- 计算图层一定要选"上海市"；
- 分辨率水平、垂直都设为 16（值越小越清晰，但渲染越慢）。

### 2. 按掩膜裁剪栅格

选中刚得到的 `shs` 图层，打开工具箱，搜索【按掩膜图层裁剪栅格】，双击：

- 输入图层选 `shs`；
- 掩膜图层选"上海市"；
- **掩膜图层右侧的绿色图标一定要勾上**，否则无效——它的作用是遍历图层、拆分单独输出。

点【运行】后，把新图层拖进一个新建的 group1 分组，隐藏其他图层，就能得到干净的浦东新区卫星图。

### 3. Photoshop 做立体效果

把导出的 PNG 拖进 PS，复制两层：

1. 底层填充深色作背景；
2. 选中上层，用魔棒工具选白色区域并删除，再复制一层备用；
3. 对中间图层执行【滤镜】→【模糊】→【动感模糊】，参数参考：角度 90°、距离 90 像素；
4. 把中间图层往下移动 90 像素，立体效果就出来了。

## 小结

这条路线的价值在于**完全免费、全程可控**：QGIS 负责数据获取、叠加、符号化、排版，在线瓦片提供底图，最后 PS 补一个立体效果。从行政区划 JSON 到一张能直接放进汇报材料的卫星地图，中间没有一步需要写 GIS 代码。

几个最容易踩的坑再强调一遍：汉化要勾 Override System Locale 并重启；QuickMapServices 底图不全就装 contributed pack；图层顺序决定矢量与底图谁盖谁；掩膜裁剪时那个绿色图标必须勾；动感模糊的角度和距离决定立体感的强度。

## 参考

- 原文：[站酷 · [QGIS]-使用指南获取地图教程](https://www.zcool.com.cn/article/ZMTYyNzk2MA==.html)（Gillian吉莉安）
- [小沐学GIS：QGIS 安装和入门使用](https://blog.csdn.net/hhy321/article/details/136437615)
- [QGIS 操作：中文设置](https://blog.csdn.net/weixin_45905741/article/details/137539922)
- [在 QGIS 中导入 Google、Bing、高德等地图和卫星影像](https://blog.csdn.net/x572722344/article/details/108121725)
- [QGIS 制图：矢量数据制图流程及导出](https://blog.csdn.net/qq_44894692/article/details/125971781)
