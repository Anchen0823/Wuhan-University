# 珞珈山 · 地面与俯瞰

[返回校园介绍](../README.md)　·　[从星湖看雪暮](https://anchen0823.github.io/Wuhan-University/#xinghu/walk)　·　[从竹园操场开始游览](https://anchen0823.github.io/Wuhan-University/#zhuyuan/walk)

[![博望亭与桥沿灯带的倒影](xinghu-walk-winter.jpg)](https://anchen0823.github.io/Wuhan-University/#xinghu/walk)

表中前三种视角链接到 1920 × 1080 的 Blender Cycles 渲染图，最后一栏在浏览器里打开对应机位。网页保留相机位置与朝向，竖屏时会重新取景，材质和光照也会有差异。

| 地点 | 俯瞰图 | 地面图 | 特写图 | 三维游览 |
| --- | --- | --- | --- | --- |
| 星湖与九曲桥 | [全貌](xinghu.jpg) | [湖畔](xinghu-walk-winter.jpg) | [博望亭](xinghu-detail-winter.jpg) | [全貌](https://anchen0823.github.io/Wuhan-University/#xinghu) · [地面](https://anchen0823.github.io/Wuhan-University/#xinghu/walk) · [特写](https://anchen0823.github.io/Wuhan-University/#xinghu/detail) |
| 竹园坡亭 | [全貌](grove.jpg) | [竹林小径](grove-walk-winter.jpg) | [林间石阶](grove-detail-winter.jpg) | [全貌](https://anchen0823.github.io/Wuhan-University/#grove) · [地面](https://anchen0823.github.io/Wuhan-University/#grove/walk) · [特写](https://anchen0823.github.io/Wuhan-University/#grove/detail) |
| 星湖石径 | [全貌](stonegarden.jpg) | [雪中汀步](stonegarden-walk-winter.jpg) | [林下石桌](stonegarden-detail-winter.jpg) | [全貌](https://anchen0823.github.io/Wuhan-University/#stonegarden) · [地面](https://anchen0823.github.io/Wuhan-University/#stonegarden/walk) · [特写](https://anchen0823.github.io/Wuhan-University/#stonegarden/detail) |
| 星湖路 | [全貌](lake-road.jpg) | [沿街商铺](lake-road-walk-winter.jpg) | [林荫步道](lake-road-detail-winter.jpg) | [全貌](https://anchen0823.github.io/Wuhan-University/#lake-road) · [地面](https://anchen0823.github.io/Wuhan-University/#lake-road/walk) · [特写](https://anchen0823.github.io/Wuhan-University/#lake-road/detail) |
| 星湖路咖啡店 | [全貌](coffee.jpg) | [店前坐凳](coffee-walk-winter.jpg) | [店外平台](coffee-detail-winter.jpg) | [全貌](https://anchen0823.github.io/Wuhan-University/#coffee) · [地面](https://anchen0823.github.io/Wuhan-University/#coffee/walk) · [特写](https://anchen0823.github.io/Wuhan-University/#coffee/detail) |
| 竹园操场 | [全貌](zhuyuan.jpg) | [南看台](zhuyuan-walk.jpg) | [主席台](zhuyuan-detail.jpg) | [全貌](https://anchen0823.github.io/Wuhan-University/#zhuyuan) · [地面](https://anchen0823.github.io/Wuhan-University/#zhuyuan/walk) · [特写](https://anchen0823.github.io/Wuhan-University/#zhuyuan/detail) |
| 信息学部图书馆 | [全貌](it-library.jpg) | [馆前广场](it-library-walk.jpg) | — | [全貌](https://anchen0823.github.io/Wuhan-University/#it-library) · [地面](https://anchen0823.github.io/Wuhan-University/#it-library/walk) |
| 计算机学院 | [全貌](cs.jpg) | [桂园广场](cs-walk.jpg) | — | [全貌](https://anchen0823.github.io/Wuhan-University/#cs) · [地面](https://anchen0823.github.io/Wuhan-University/#cs/walk) |
| 卓尔体育馆 | [全貌](zall.jpg) | [北门宽阶](zall-walk.jpg) | — | [全貌](https://anchen0823.github.io/Wuhan-University/#zall) · [地面](https://anchen0823.github.io/Wuhan-University/#zall/walk) |
| 振华楼 | [全貌](zhenhua.jpg) | [石板广场](zhenhua-walk.jpg) | — | [全貌](https://anchen0823.github.io/Wuhan-University/#zhenhua) · [地面](https://anchen0823.github.io/Wuhan-University/#zhenhua/walk) |
| 雷军科技楼 | [全貌](lei.jpg) | [东门前庭](lei-walk.jpg) | [书形雕塑](lei-detail.jpg) | [全貌](https://anchen0823.github.io/Wuhan-University/#lei) · [地面](https://anchen0823.github.io/Wuhan-University/#lei/walk) · [特写](https://anchen0823.github.io/Wuhan-University/#lei/detail) |

星湖一带的五张俯瞰图为春日，地面和特写共十张为雪暮。网页中可以按 `T` 切换季节，按 `V` 切换机位。

![从桂园广场看计算机学院和两翼](cs.jpg)

## 用 Blender 重新渲染

在项目根目录运行以下命令。默认使用 CPU，保存在 `renders/`，会覆盖同名图片。

```sh
blender -b Wuhan-University.blend --python-exit-code 1 -P model/render.py -- zhuyuan-walk lei-detail
blender -b Wuhan-University.blend --python-exit-code 1 -P model/render.py -- --winter xinghu-walk coffee-detail
```

将命令末尾的两个名字换成机位名。机位名取自相应图片的文件名，省略 `.jpg` 和 `-winter`。加 `--winter` 渲染雪暮并在输出文件名末尾加上 `-winter`。省略所有机位名时，按选定的光照渲染全部 29 个机位。

支持对应设备时，可在 `--` 后加 `--device OPTIX`、`--device CUDA`、`--device HIP` 或 `--device METAL`。加 `--proof` 则生成 1120 × 630 的预览，输出到 `output/proofs/`。
