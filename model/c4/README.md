# 国软 C4 写实庭院

[实时庭院](https://anchen0823.github.io/Wuhan-University/#c4/walk) · [楼群全貌](https://anchen0823.github.io/Wuhan-University/#c4) · [院外坡道](https://anchen0823.github.io/Wuhan-University/#c4/detail) · [沿坡漫游](https://anchen0823.github.io/Wuhan-University/#west-road/route)

20 舍、19 舍及其车棚与原校园共用米制坐标、高程、相机和路线。首页先展示庭院。沿坡路线直接把院子嵌入校园，走出大门时使用同一街景。低端设备使用较少的几何面和较小的贴图。精细档额外渲染一遍低分辨率镜像，按地面坡度和湿润度合成。春日和雪暮共用同一套庭院几何与碰撞面，切季保留当前相机。

## 构建渲染层

只需 Node.js 22.12 或以上版本。在仓库根目录执行下列命令。WebGL 2 和支持 gzip 流解压的现代浏览器可以显示写实庭院，解压或资源载入失败时仍可浏览校园底图。

```sh
npm ci
npm run build
npm run check:c4
npm run preview
```

| 资源 | 本地精细档 | 本地流畅档 |
| --- | ---: | ---: |
| 客户端读取的庭院资源，含载入图 | 5,743,567 B | 1,059,591 B |
| 全部庭院几何三角面，含植被实例 | 1,779,791 | 613,558 |
| 地面反射 | 斜面镜像与局部探针 | 局部探针 |

数值不计网页程序、可选对照图和后续校园下载。相机裁剪会减少实际绘制量。用 `?quality=lite` 或 `?quality=full` 复查两档。对照面板为离线渲染，实时画面会有差别。

## 重新生成 Blender 工程和贴图

此步骤只在调整模型时需要。以下命令在仓库根目录执行，默认把临时工程、渲染和烘焙写到 `output/c4-realism/`。手工编辑后请先另存，或用环境变量 `WHU_C4_OUT` 指定新的工作目录。重建通过 Blender 5.3.1 测试。需要 Python 3、项目根目录说明中的建模依赖及中文字体。可用 NVIDIA OptiX 时启用 GPU，其余设备回退到 CPU。

```sh
python model/c4/assets.py
blender -b --factory-startup --python-exit-code 1 -P model/c4/assemble.py
blender -b output/c4-realism/shell.blend --python-exit-code 1 -P model/c4/look.py -- --trees --save --width 1184 --samples 14 --out lens 01
blender -b output/c4-realism/WHU-C4.blend --python-exit-code 1 -P model/c4/preflight.py
blender -b output/c4-realism/WHU-C4.blend --python-exit-code 1 -P model/c4/stills.py
blender -b output/c4-realism/WHU-C4.blend --python-exit-code 1 -P model/c4/bake.py
blender -b output/c4-realism/WHU-C4.blend --python-exit-code 1 -P model/c4/export.py
npm run pack:c4
npm run build
npm run check:c4
```

自定义工作目录时同步替换命令中的工程路径。材质缓存固定在 `output/c4-realism/assets/`，不会随临时目录变化。重新打包会更新 `public/c4/` 下的网页资源。`npm run build` 将渲染层输出到 `output/desktop/site/`。运行 `npm run client` 生成完整的 [Windows 客户端](../../desktop/README.md)。

打包时会清除 Cycles 写入 JPEG 的文件路径、时间、场景与相机注释。精细档保留压缩图像数据，逐张核对解码像素。客户端构建还检查运行文件中是否残留私人目录与图片元数据。

## 接入方式

- [architecture.py](architecture.py) 和 [landscape.py](landscape.py) 复用全校模型的构件和局部地形。[court_fit.py](court_fit.py) 增加车棚压条和排水、院门围挡、检查井和管线。[assemble.py](assemble.py) 读取 [views.json](../views.json) 的主相机。[look.py](look.py) 设置灯光、材质与植物。工程内嵌 12 张贴图和 11 台相机。原有 10 台相机保留，第 11 台只用于「东侧院角」俯视对照。
- [bake.py](bake.py) 由模型生成墙面、地面、湿润度、天空和反射探针。[export.py](export.py) 计算顶点光照可见性，打包局部网格、实例变换和地面高度。文件为 gzip 封装的二进制数据，浏览器自行解压。[pack-c4.mjs](../pack-c4.mjs) 生成两档几何，并将每档 6 张贴图打成一个文件。精细档保留原始 Cycles JPEG，流畅档使用缩小的 WebP。首屏并行取回该档几何和贴图，预览图库单独按需获取。
- [frame.js](../../src/c4/frame.js) 根据 [frames.json](../../src/frames.json) 做坐标变换。[runtime.js](../../src/c4/runtime.js) 管理载入和远近切换。[district.js](../../src/c4/district.js) 只把核心网格移回主场景，同时隐藏对应原楼。视点距院中心约 147 米以内进入近景，超过约 167 米再退出，避免边界反复切换。
- [roof-snow.js](../../src/c4/roof-snow.js) 根据五组车棚面板生成带圆边的积雪。棚沿边界同时传给 [court.frag](../../src/c4/court.frag) 作为地面的遮雪范围。积雪、轮迹、鞋印和湿度分布为示意。院内首次切到雪暮时额外读取 [footprints.mjs](../footprints.mjs) 生成的灰度图，和操场共用同一份资源。
- [walk.js](../../src/c4/walk.js) 从精细档或流畅档的实际铺地三角面计算脚底高度，覆盖门前抬高的路面与检查井。东门接上 [route.js](../../src/route.js)。[check.mjs](check.mjs) 校验两档几何、视点和高程、资源摘要及发布副本。客户端按 5 进入车棚前的地面机位。

车棚、院门和临院窗列参考了不同季节的外观。19、20 舍外立面延续原模型窗位，补了进深、低窗护栏、窗扇、雨水管和墙脚。端墙两列窗及背立面开间尚无完整实拍，尺寸、紧固件、管路、地面修补和绿化均为近似。南侧背景根据公开地图轮廓和院内视线估算，地图的楼层和高度字段有矛盾。庭院外的临时背景只用于院内视线，未作为全校的测量依据。未收录个人实拍照片。

## 材质来源

[Poly Haven](https://polyhaven.com/license) 按 CC0 提供以下环境与表面材质。具体下载地址、文件名和 SHA-256 见 [textures.json](textures.json)。

- [Kloofendal 48d Partly Cloudy Pure Sky](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky)
- [Painted Plaster Wall](https://polyhaven.com/a/painted_plaster_wall)
- [Concrete Floor Worn 001](https://polyhaven.com/a/concrete_floor_worn_001)、[Concrete Floor Worn 02](https://polyhaven.com/a/concrete_floor_worn_02)、[Concrete Floor 03](https://polyhaven.com/a/concrete_floor_03)
- [Asphalt 02](https://polyhaven.com/a/asphalt_02)

地图 © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)，地形参见[全校工程的数据来源](../../README.md#数据与参考)。
