# 武汉大学三维校园 · Windows 本地版

项目把全校、写实庭院和导览嵌入一个 x64 Windows 程序。Windows Forms 提供应用窗口，WebView2 负责 Three.js 和 WebGL 2。客户端通过 WebResourceRequested 读取程序集资源，未命中的请求直接返回 404。无需监听端口、部署服务器或启动外部浏览器。

## 使用

打开 `客户端/武汉大学.exe`，保留随附的使用说明与许可。需要 Windows x64、[.NET 8 桌面运行时](https://dotnet.microsoft.com/download/dotnet/8.0) 和 [Microsoft Edge WebView2 运行时](https://developer.microsoft.com/microsoft-edge/webview2/)。程序未做代码签名。日常游览无需构建工具。

首次启动默认精细档，从国软 C4 的 20 舍院内出发。点击画质按钮切换流畅档。按 `F11` 切换全屏，`Ctrl+S` 保存到可执行文件旁的「截图」目录。使用右侧链环收藏机位、复制视角码或粘贴并前往。设置和收藏保存在当前用户的 `%LOCALAPPDATA%\WuhanCampus\WebView2` 配置中。更多操作见[使用说明](使用说明.txt)。

## 构建

在 Windows 上安装 Node.js 22.12 以上版本和 .NET 8 SDK。以下命令从仓库根目录执行。初次构建从 npm 与 NuGet 还原锁定的依赖。

```powershell
npm.cmd ci
npm.cmd run client
```

已有本项目依赖时可用 `npm.cmd run client:offline`。脚本构建渲染层，运行庭院网格、相机与高程检查，发布单文件应用，并附上第三方许可。覆盖旧版前请关闭已在运行的客户端。生效中的截图与收藏不会被构建覆盖。

- [build.mjs](build.mjs) 把前端输出放到 `output/desktop/site/`，用 `output/nuget` 缓存依赖，程序最终输出到 `客户端/`。这些目录不入库。
- [Program.cs](Program.cs) 管理窗口、内嵌资源、全屏、剪贴板写入和 PNG 保存。[desktop.js](../src/desktop.js) 管理本机机位与画质选择。
- [庭院构建](../model/c4/README.md) 包含 Blender 重建流程。改动已有模型或脚本后，需要重新导出对应的运行资源再构建客户端。
- `docs/` 保留既有网页快照，客户端构建流程不会部署到 Pages。

## 验证

在仓库根目录执行以下命令。验证模式使用独立配置，打开实际 WebView2 渲染表面，完成后关闭。结果与截图位于 `output/desktop/verification/`。

```powershell
$app = (Resolve-Path -LiteralPath '客户端/武汉大学.exe').Path
$run = Start-Process -FilePath $app -WorkingDirectory (Get-Location).Path -ArgumentList '--verify' -WindowStyle Hidden -PassThru -Wait
if ($run.ExitCode -ne 0) { throw '请检查 output/desktop/verification/error.txt' }
Get-Content -LiteralPath 'output/desktop/verification/client.json' -Encoding UTF8
```

记录包括启动耗时、显卡、首屏资源、缺失请求、截图、四个路线点和短时行走采样。采样统计提交到画布的绘制次数，实际显示帧率受设备、分辨率和刷新率限制。
