# 珞珈山 · 地面与俯瞰

[返回校园介绍](../README.md)　·　[从竹园操场开始游览](https://anchen0823.github.io/Wuhan-University/#zhuyuan/walk)

![竹园操场东侧的四峰白篷与桁架](zhuyuan-detail.jpg)

下表前三种视角链接到 1920 × 1080 的 Blender Cycles 渲染图，最后一栏在浏览器里打开对应机位。网页保留相机位置与朝向，竖屏时会重新取景，材质和光照也会有差异。

| 地点 | 俯瞰图 | 地面图 | 特写图 | 三维游览 |
| --- | --- | --- | --- | --- |
| 竹园操场 | [全貌](zhuyuan.jpg) | [南看台](zhuyuan-walk.jpg) | [主席台](zhuyuan-detail.jpg) | [全貌](https://anchen0823.github.io/Wuhan-University/#zhuyuan) · [地面](https://anchen0823.github.io/Wuhan-University/#zhuyuan/walk) · [特写](https://anchen0823.github.io/Wuhan-University/#zhuyuan/detail) |
| 信息学部图书馆 | [全貌](it-library.jpg) | [馆前广场](it-library-walk.jpg) | — | [全貌](https://anchen0823.github.io/Wuhan-University/#it-library) · [地面](https://anchen0823.github.io/Wuhan-University/#it-library/walk) |
| 计算机学院 | [全貌](cs.jpg) | [桂园广场](cs-walk.jpg) | — | [全貌](https://anchen0823.github.io/Wuhan-University/#cs) · [地面](https://anchen0823.github.io/Wuhan-University/#cs/walk) |
| 卓尔体育馆 | [全貌](zall.jpg) | [北门宽阶](zall-walk.jpg) | — | [全貌](https://anchen0823.github.io/Wuhan-University/#zall) · [地面](https://anchen0823.github.io/Wuhan-University/#zall/walk) |
| 振华楼 | [全貌](zhenhua.jpg) | [石板广场](zhenhua-walk.jpg) | — | [全貌](https://anchen0823.github.io/Wuhan-University/#zhenhua) · [地面](https://anchen0823.github.io/Wuhan-University/#zhenhua/walk) |
| 雷军科技楼 | [全貌](lei.jpg) | [东门前庭](lei-walk.jpg) | [书形雕塑](lei-detail.jpg) | [全貌](https://anchen0823.github.io/Wuhan-University/#lei) · [地面](https://anchen0823.github.io/Wuhan-University/#lei/walk) · [特写](https://anchen0823.github.io/Wuhan-University/#lei/detail) |

![从桂园广场看计算机学院和两翼](cs.jpg)

## 用 Blender 重新渲染

在项目根目录运行以下命令。默认使用 CPU，保存在 `renders/`，会覆盖同名图片。

```sh
blender -b Wuhan-University.blend --python-exit-code 1 -P model/render.py -- zhuyuan-walk lei-detail
```

将示例末尾的两个名字换成其他图片的文件名，省略扩展名。省略所有图片名时渲染表中全部 14 张图。支持对应设备时，可在 `--` 后加 `--device OPTIX`、`--device CUDA`、`--device HIP` 或 `--device METAL`。加 `--proof` 则生成 1120 × 630 的预览，输出到 `output/proofs/`。
