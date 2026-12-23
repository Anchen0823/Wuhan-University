# 武汉大学 · 珞珈山三维校园

**当前版本为 Windows 本地版**　[构建与使用](desktop/README.md) · [写实庭院的 Blender 源码](model/c4/README.md)

在 Windows x64 上运行 `npm ci` 和 `npm run client`，然后双击 `客户端/武汉大学.exe`。校园底图、分区模型与贴图全部内嵌，可离线漫游。精细档用原始烘焙贴图。流畅档减少几何与反射开销。可收藏机位、复制视角码和保存无界面截图。代码与模型资源在仓库中维护，已编译的程序留在本机。

[旧版网页预览](https://anchen0823.github.io/Wuhan-University/)　·　[全校鸟瞰](https://anchen0823.github.io/Wuhan-University/#all)　·　[下载 Blender 模型](https://github.com/Anchen0823/Wuhan-University/raw/refs/heads/main/Wuhan-University.blend)

![从樱花大道上方看老斋舍、石阶和老图书馆，Blender Cycles 渲染](public/preview.png)

从樱花大道沿石阶登上樱顶，能透过三座门楼看到老图书馆。向东转到九一二操场，可以看到行政楼与老理学院分居运动场南北两端。拉远镜头，文理、工学、信息、医学四个学部与东湖岸线一同展开。

这是武汉大学的非官方校园外观模型，使用 Blender 5.3.1 建模，使用 Three.js 在浏览器中展示。封面由随附的 Blender 文件渲染。

## 从国软 C4 走到竹园操场

[![20 舍白天的写实庭院，Blender Cycles 渲染](public/c4/daylight.webp)](https://anchen0823.github.io/Wuhan-University/#c4/walk)

启动客户端即可在 20 舍和 19 舍之间行走。右侧链环「我的机位」提供八个步行起点。网页只保留早期快照，下文网页链接和离线渲染用于对照。穿过东侧院门继续沿坡游览，滚轮拉远可看[楼群全貌](https://anchen0823.github.io/Wuhan-University/#c4)。[樱顶](https://anchen0823.github.io/Wuhan-University/#hill)、[星湖](https://anchen0823.github.io/Wuhan-University/#xinghu/walk)与[竹园操场](https://anchen0823.github.io/Wuhan-University/#zhuyuan)仍可直达。

庭院采用独立窗框、百叶、空调支架、车棚和两轮车网格。窗玻璃随观察角度反射环境，湿地反光沿铺装坡度变化。点「院内机位」可以对照新旧模型的离线渲染，再选一个机位进入实时场景。实拍未覆盖的墙面、车位、地面水迹与配景均为近似。Windows 本地版的春日和雪暮共用写实庭院与同一套步行地面。拉远后或写实资源不可用时，仍显示原校园模型。竹园操场补充弧形看台、出入口、张拉篷和桁架。模型上的看台分色、道路高差和桥亭连接细节有估算。

[![20 舍和楼间院落，原校园工程的 Cycles 渲染](renders/c4.jpg)](https://anchen0823.github.io/Wuhan-University/#c4)

[从 20 舍出发](https://anchen0823.github.io/Wuhan-University/#west-road/route)后，点播放键或拖动剖面。路线经过实验楼北侧、体育馆南侧的上坡、[21 舍旁的下行台阶](https://anchen0823.github.io/Wuhan-University/#west-road/route@347)和[星湖路](https://anchen0823.github.io/Wuhan-University/#west-road/route@480)，最后到达竹园操场西侧。漫游中可暂停、切换速度、复制当前进度链接。

| [20 舍 · 原模型院内渲染](https://anchen0823.github.io/Wuhan-University/#c4/walk) | [20 舍 · 院门外的坡道](https://anchen0823.github.io/Wuhan-University/?season=winter#c4/detail) |
| --- | --- |
| [![20 舍窗列、车棚和楼间通道](renders/c4-walk.jpg)](https://anchen0823.github.io/Wuhan-University/#c4/walk) | [![雪中的院门与坡道](renders/c4-detail-winter.jpg)](https://anchen0823.github.io/Wuhan-University/?season=winter#c4/detail) |

路线长约 672 米，距离按模型平面计算。剖面由三角地形上 376 个采样点生成，纵向放大显示，高差相对 20 舍庭院。公开高程格网不能分辨单级台阶，路面、坡向变化点和台阶尺寸均有人工估计。这条路线用于查看模型。

## 雪后从星湖走到星湖路

[![星湖畔看九曲桥和博望亭，桥沿灯带倒映在水中](renders/xinghu-walk-winter.jpg)](https://anchen0823.github.io/Wuhan-University/#xinghu/walk)

从[星湖西岸](https://anchen0823.github.io/Wuhan-University/#xinghu/walk)看九曲桥，按 `V` 到[博望亭](https://anchen0823.github.io/Wuhan-University/#xinghu/detail)近处看翘檐和石栏。再按一次，镜头升到湖面上空。点顶部的雪花或按 `T`，可在同一个位置对比[白天](https://anchen0823.github.io/Wuhan-University/?season=spring#xinghu/walk)与[雪暮](https://anchen0823.github.io/Wuhan-University/?season=winter#xinghu/walk)。

| [竹园坡亭 · 林间石阶](https://anchen0823.github.io/Wuhan-University/#grove/detail) | [星湖石径 · 林下石桌](https://anchen0823.github.io/Wuhan-University/#stonegarden/detail) |
| --- | --- |
| [![雪坡上的石阶与木亭](renders/grove-detail-winter.jpg)](https://anchen0823.github.io/Wuhan-University/#grove/detail) | [![雪后的石桌与鼓凳](renders/stonegarden-detail-winter.jpg)](https://anchen0823.github.io/Wuhan-University/#stonegarden/detail) |
| [**星湖路 · 沿街店铺**](https://anchen0823.github.io/Wuhan-University/#lake-road/walk) | [**咖啡店 · 砖墙与平台**](https://anchen0823.github.io/Wuhan-University/#coffee/walk) |
| [![从人行道看街灯与停车带](renders/lake-road-walk-winter.jpg)](https://anchen0823.github.io/Wuhan-University/#lake-road/walk) | [![咖啡店外的橙色坐凳](renders/coffee-walk-winter.jpg)](https://anchen0823.github.io/Wuhan-University/#coffee/walk) |

## 从南看台出发

[站到竹园操场南看台](https://anchen0823.github.io/Wuhan-University/#zhuyuan/walk)，近处是爬梯和篮球架，朝北能看见图书馆。点「主席台」转到跑道东侧的四峰白篷。回到全貌后，可以从「校园导览」挑选下一站。

| [竹园操场 · 南看台](https://anchen0823.github.io/Wuhan-University/#zhuyuan/walk) | [计算机学院 · 桂园广场](https://anchen0823.github.io/Wuhan-University/#cs/walk) |
| --- | --- |
| [![从竹园操场望向图书馆](renders/zhuyuan-walk.jpg)](https://anchen0823.github.io/Wuhan-University/#zhuyuan/walk) | [![计算机学院门廊和金色院名](renders/cs-walk.jpg)](https://anchen0823.github.io/Wuhan-University/#cs/walk) |
| [**卓尔体育馆 · 北门**](https://anchen0823.github.io/Wuhan-University/#zall/walk) | [**雷军科技楼 · 东门**](https://anchen0823.github.io/Wuhan-University/#lei/walk) |
| [![广场尽头的三组宽阶](renders/zall-walk.jpg)](https://anchen0823.github.io/Wuhan-University/#zall/walk) | [![雷军科技楼东门与前庭](renders/lei-walk.jpg)](https://anchen0823.github.io/Wuhan-University/#lei/walk) |

[查看 43 张高清渲染图和对应的三维机位](renders/README.md)

## 选一条路线

- **星湖散步**　[竹林小径](https://anchen0823.github.io/Wuhan-University/#grove/walk) → [九曲桥](https://anchen0823.github.io/Wuhan-University/#xinghu/walk) → [林下汀步](https://anchen0823.github.io/Wuhan-University/#stonegarden/walk) → [星湖路步道](https://anchen0823.github.io/Wuhan-University/#lake-road/detail) → [咖啡店](https://anchen0823.github.io/Wuhan-University/#coffee/walk)
- **信息学部**　[竹园操场](https://anchen0823.github.io/Wuhan-University/#zhuyuan) → [主席台](https://anchen0823.github.io/Wuhan-University/#zhuyuan/detail) → [信息学部图书馆](https://anchen0823.github.io/Wuhan-University/#it-library/walk)
- **桂园及周边**　[计算机学院](https://anchen0823.github.io/Wuhan-University/#cs/walk) → [卓尔体育馆](https://anchen0823.github.io/Wuhan-University/#zall/walk) → [振华楼](https://anchen0823.github.io/Wuhan-University/#zhenhua/walk) → [雷军科技楼](https://anchen0823.github.io/Wuhan-University/#lei/walk) → [书形雕塑](https://anchen0823.github.io/Wuhan-University/#lei/detail)
- **樱园**　[老斋舍](https://anchen0823.github.io/Wuhan-University/#sakura) → [老图书馆](https://anchen0823.github.io/Wuhan-University/#library) → [宋卿体育馆](https://anchen0823.github.io/Wuhan-University/#gym)
- **校园中轴**　[正门牌坊](https://anchen0823.github.io/Wuhan-University/#gate) → [万林艺术博物馆](https://anchen0823.github.io/Wuhan-University/#museum) → [行政楼](https://anchen0823.github.io/Wuhan-University/#hall) → [九一二操场](https://anchen0823.github.io/Wuhan-University/#field) → [老理学院](https://anchen0823.github.io/Wuhan-University/#science)
- **东湖之滨**　[珞珈山](https://anchen0823.github.io/Wuhan-University/#luojia) → [文理学部](https://anchen0823.github.io/Wuhan-University/#arts) → [工学部](https://anchen0823.github.io/Wuhan-University/#eng) → [信息学部](https://anchen0823.github.io/Wuhan-University/#it) → [医学部](https://anchen0823.github.io/Wuhan-University/#med)

## 如何游览

点「校园导览」或按 `/`，试试搜索「国软 C4」「20 舍」「计院」「信图」「信部十八舍」「九曲桥」。方向键 ↑ ↓ 选择结果，回车前往。按学部筛选，也可以在小地图上直接点选位置。橙色圆点标出当前视角中心。

底栏有 30 站精选路线。导览另收录 270 栋有地图名称的建筑。点选建筑可以定位，例如[信息学部 18 舍](https://anchen0823.github.io/Wuhan-University/#w953298307)的屋顶会显示金色轮廓。地图建筑的楼高和外观多为估算。也可以直接搜索「博望亭」「林间石阶」「石桌」「林荫步道」或「店外平台」前往特写。

| 操作 | 方法 |
| --- | --- |
| 地面与特写 | 移动鼠标环顾，单击锁定指针，`Esc` 释放。`W A S D` 行走，按住 `Shift` 快走，`Q E` 转头。沿坡漫游中按行走键可接管，再点播放回到最近的路段 |
| 俯瞰 | **左键拖动平移**，**Shift + 左键拖动旋转**。右键留给浏览器。键盘用 `W A S D` 平移，`Q E` 旋转 |
| 20 舍庭院 | 按 `1` 至 `5` 换机位。第 5 个机位从车棚前看向东侧院角，机位面板提供同方向的楼上俯视渲染。按 `H` 隐藏或显示界面。地面漫游时滚轮先调整视角宽度，继续拉远进入鸟瞰 |
| 放大或拉远 | 指向想看的地方滚动滚轮，双击地面或屋顶可拉近。按 `+` 或 `-` 围绕视角中心缩放 |
| 手机游览 | 单指旋转，双指平移或捏合缩放，双点拉近 |
| 换景、切机位 | `←` `→` 切换精选地点，`M` 打开地图。15 处标有眼睛图标的地点可按 `V` 在全貌、地面及可用特写间循环 |
| 春日、雪暮 | 按 `T` 或点雪花切换光照和积雪。星湖一带的地面和特写默认展示雪暮，其他机位默认展示春日。手动选择会随视角链接保留 |
| 恢复构图 | 顶部的返回箭头或浏览器后退可回到跳转前的视角。`R` 恢复当前机位，`Home` 回到全校鸟瞰 |
| 分享、保存 | 右侧链接按钮会复制带当前相机位置和角度的网址。相机按钮可保存不带界面的图片 |

手动拖动或缩放可以随时接管飞行和自动环绕。按 `Esc` 可停止环绕或关闭面板。

## 还原范围

- **重点建筑**　樱顶老图书馆、四栋老斋舍、三道拱门及石阶、行政楼、九一二操场、老理学院、宋卿体育馆和 2013 年新牌坊均单独建模。老文学院、老外文楼、万林艺术博物馆等按主要造型简化。校门前后文字分别采用楷体近似和手绘篆字。
- **实景参考**　根据校园实拍照片和视频，重建了计算机学院的门廊与双塔、卓尔体育馆的宽阶与百叶、振华楼的竖肋、雷军科技楼的前庭，以及竹园操场和信息学部图书馆。白篷的桁架、球架、座席、灯具、书形雕塑等均为三维几何。实拍素材只供比对，未作为贴图或随仓库发布。
- **国软与信息学部西区**　按楼栋平面与七层记录重建 20 舍和 19 舍。灰蓝墙裙、窄窗、空调外机、玻璃车棚和停车场参考现场照片。未拍到的 20 舍立面参照对楼推定。实验楼高度、车棚长度、门窗排列、楼牌样式、树种和车辆为近似。北边旧运动场、星湖体育馆和东岸测绘遥感实验室按影像与地图重建外形。
- **星湖一带**　湖岸、桥的折点及相邻宿舍楼的平面以公开地图为依据。参照 8 张雪后实拍，细化了博望亭、桥栏、坡亭、石桌、行道树、停车带和店外平台。近处的湖水实时反射场景，拉远后切回普通水面。坡亭与石桌的位置、建筑高度、开间、灯光和积雪分布为估计，店招图形与店铺排列有简化。
- **校园与环境**　楼体基于地图轮廓，包括部分天井与校外街区。其他区域主要表现总体布局与体量。地表使用高程网格，局部调整了场地和台阶高差。道路铺装由地图数据生成。树木、樱花、行人和日照为程序化配景。
- **局限**　地图、影像与照片的时间各异。背立面、楼高、窗格、屋面、部分道路和绿化均有估算。雕塑细小刻字以浮雕笔画示意，场地边缘可能有局部穿插。校外建筑和东湖只取邻近地段，未建室内。不能作为测绘、导航或工程依据。

## 使用模型

全校基础模型可直接用 Blender 5.3.1 打开 [Wuhan-University.blend](Wuhan-University.blend)。单位为米，X 向东、Y 向北、Z 向上。建筑分学部、地标和材质组织，主体颜色来自面角属性 `Pigment`。地表贴图已打包，题字已转为网格。材质预览或 F12 可查看地表和光照。15,164 棵树共享 40 个树木网格，编辑单棵前可将其网格设为单用户。

在「场景属性 → 自定义属性」中将 `雪暮` 设为 `1`，即可用 Cycles 查看积雪、店铺和桥灯。设为 `0` 恢复春日。相机按地点和机位命名，详见[渲染目录](renders/README.md)。

**写实庭院的 Blender 工程独立生成。** [建模脚本、重建命令和材质出处](model/c4/README.md) 与全校工程共用定位、朝向和地形。仓库内的运行资源已经生成，构建客户端无需运行 Blender。

客户端用 WebView2 运行 Three.js 与 WebGL 2。默认先读庭院的几何、贴图与载入图，精细档约 5.74 MB，流畅档约 1.06 MB。12 个 GLB 随客户端分区存放，离开院子后才解析目标区域。静止时停止重绘。第三方组件与许可随程序提供。

在 Node.js 22.12 或以上版本使用 `npm run dev` 调试渲染层。`npm run build` 输出到 `output/desktop/site/`。`npm run client` 在此基础上构建 Windows 程序。旧版网页留在 `docs/`，客户端构建不会改写该目录。

### 从脚本重建全校基础模型

以下命令会覆盖同名模型和网页资源。手工编辑过的文件请先另存。需要系统 Python 3、Blender 5.3.1、可用于中文的 TrueType 字体、npm 依赖。默认字体为 Windows 的 simkai.ttf，可设置环境变量 `CAMPUS_FONT` 指定其他字体路径。

```sh
python -m pip install numpy scipy Pillow shapely mapbox-earcut
python model/land.py
python model/blocks.py
python model/guide.py
blender -b --factory-startup --python-exit-code 1 -P model/build.py
npm run pack
npm run build
```

| 模块 | 用途 |
| --- | --- |
| [layout.py](model/layout.py)、[land.py](model/land.py) | 局部坐标、地形、场地整平、道路与植被位置 |
| [geom.py](model/geom.py)、[blocks.py](model/blocks.py) | 网格工具、建筑平面、立面开窗和天井，同时从相同的楼栋数据生成 [建筑索引](src/catalog.json) |
| [cherry.py](model/cherry.py)、[axis.py](model/axis.py)、[gate.py](model/gate.py) | 樱顶、九一二周边、体育馆与正门 |
| [details.py](model/details.py)、[trees.py](model/trees.py) | 院楼、博物馆、运动场、配景与树木原型 |
| [guiyuan.py](model/guiyuan.py)、[technology.py](model/technology.py)、[zhuyuan.py](model/zhuyuan.py) | 桂园广场两侧、雷军科技楼和振华楼、竹园操场与图书馆 |
| [modern.py](model/modern.py)、[gardens.py](model/gardens.py)、[finish.py](model/finish.py) | 立面构件、配景、近景树木与材质 |
| [star_site.py](model/star_site.py)、[starbridge.py](model/starbridge.py)、[star_detail.py](model/star_detail.py) | 星湖岸线、桥面和桥墩、石栏与亭顶构件 |
| [starpark.py](model/starpark.py)、[starstreet.py](model/starstreet.py)、[star_trees.py](model/star_trees.py) | 竹园坡亭、石径、宿舍与商铺、行道树和沿湖植被 |
| [star_finish.py](model/star_finish.py)、[xinghu.js](src/xinghu.js) | Blender 雪暮材质和灯光、网页水面反射与路灯 |
| [views.json](model/views.json)、[views.py](model/views.py)、[render.py](model/render.py) | Blender 与网页版共用的机位、坐标转换、高清渲染 |
| [guoruan.py](model/guoruan.py)、[west_context.py](model/west_context.py) | 20 舍、19 舍、星湖综合实验大楼、运动场和周边建筑 |
| [west_site.py](model/west_site.py)、[west_road.py](model/west_road.py)、[route.js](src/route.js) | 西区地形、坡道、街沿、台阶与交互剖面 |
| [pack.mjs](model/pack.mjs)、[stream.js](src/stream.js) | 按区域拆分并压缩场景，优先加载当前视角 |
| [build.py](model/build.py) | Blender 场景、材质、相机、光照与 GLB 导出 |
| [places.js](src/places.js)、[main.js](src/main.js)、[light.js](src/light.js)、[field.js](src/field.js) | 导览视角、交互、实例渲染、表面纹理、环境光遮蔽与场地标线抗锯齿 |
| [controls.js](src/controls.js)、[terrain.js](src/terrain.js) | 相机控制、触屏手势、地表高度查询与鼠标拾取 |
| [directory.js](src/directory.js)、[guide.js](src/guide.js) | 地名检索、学部筛选、楼栋轮廓匹配和小地图 |

## 数据与参考

庭院使用 [Poly Haven 的 CC0 材质和天空](model/c4/README.md#材质来源)，网站只请求本站文件。

交互设计参考了[广西大学校园地图](https://wcqqq1214.github.io/gxu-campus-3d/)的简称搜索和视角分享、[重庆大学 3D 校园地图](https://zhipenggui.github.io/cqu-campus-3d/)的分区选择与建筑点选，以及[复旦校园项目](https://github.com/bennix/FudanCampus#邯郸校区地图与街景)中地图和景点之间的切换方式。

[地图数据](model/map.json)中的校园边界、建筑、道路、地块和湖岸 © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)，按 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 提供。分区关系包括 [文理](https://www.openstreetmap.org/relation/20349098)、[工学](https://www.openstreetmap.org/relation/20349097)、[信息](https://www.openstreetmap.org/relation/7728026)、[医学](https://www.openstreetmap.org/relation/20406341)。[提取脚本](model/extract.py)保留了局部投影与数据结构。平面以 WGS84 经度 114.36°、纬度 30.54° 为原点，经纬差分别乘以 95,960 和 110,860。建筑的负编号表示 relation。

西区楼栋参考 [20 舍](https://www.openstreetmap.org/way/104218601)、[19 舍](https://www.openstreetmap.org/way/104218615)、[星湖综合实验大楼](https://www.openstreetmap.org/way/505746697)的地图记录与 [Esri 西区影像](https://www.arcgis.com/home/webmap/viewer.html?center=114.3498,30.5296&level=19&basemap=satellite)。上下坡走向参考[体育馆南侧步道](https://www.openstreetmap.org/way/1382928324)、[西区台阶](https://www.openstreetmap.org/way/1382928325)与[星湖路](https://www.openstreetmap.org/way/104372409)。湖东实验室的门廊细节与名称参考[武汉大学测绘遥感信息工程全国重点实验室官网](https://liesmars.whu.edu.cn/bsgk/jj.htm)，外墙、入口朝向和门牌文字布局有简化。

高程网格来自 [Mapzen Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/)，使用 [Terrarium 13/6698/3365](https://s3.amazonaws.com/elevation-tiles-prod/terrarium/13/6698/3365.png) 局部数据，参见[数据源及署名](https://github.com/tilezen/joerd/blob/master/docs/attribution.md)。场景高程采用近似湖面基准，经平滑与场地修整。

外观核对参考 [Esri World Imagery](https://www.arcgis.com/home/webmap/viewer.html?center=114.358,30.541&level=17&basemap=satellite)、[武汉大学早期建筑](https://zh.wikipedia.org/wiki/武汉大学早期建筑)、[校门尺寸报道](https://www.zjcsc.org/2013/1024/512.html) 和 Wikimedia Commons 照片，包括 [校门](https://commons.wikimedia.org/wiki/File:Wuhan_University_Gate_2014.jpg)、[牌坊背面](https://commons.wikimedia.org/wiki/File:Wuhan_University_Paifang_2024.jpg)、[老斋舍](https://commons.wikimedia.org/wiki/File:Wuhan_University_Sakura_Castle.jpg)、[老图书馆](https://commons.wikimedia.org/wiki/File:Whu_old_library.JPG)、[行政楼](https://commons.wikimedia.org/wiki/File:Wuhan_University_Administration_Building.jpg)、[老理学院](https://commons.wikimedia.org/wiki/File:WHU-sci3.jpg)、[宋卿体育馆](https://commons.wikimedia.org/wiki/File:20231125_Songqing_Tiyuguan.jpg)。仓库未收录参考照片和卫星底图。

[网页依赖及许可](public/THIRD_PARTY.txt)
