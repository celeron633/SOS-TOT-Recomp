# 试玩与验收

## 模块加载

Windows 11 x64，RTX 3060，Vulkan。两个模块均通过 [CTest](../../scripts/check_module.c)。分别验证 ABI、表长、入口、地址排序和非空函数指针。

早期跳过片头构建中，Play.py 的两次回放使用独立测试目录 build/run/final/usa 和 build/run/final/jpn。两版均验证标题和难度选择。KEY3DS_PRESS 使用小写按键，回放序列为 `a@850,a@1150,a@1350,a@1480,a@1600,a@1740,a@1860`，KEY3DS_WINDOW_SCREENSHOT 从第 790 帧起每隔 240 帧采集一次，共 6 张。回放与用户试玩数据分开。

## 片头回放

Windows 11 x64，RTX 3060，Vulkan，SOS_SKIP_INTRO=OFF。两版均进入原程序的 400×240 视频转换流程。无按键回放中，两版各完成 4,544 次 Y2R 转换，随后显示对应语言的标题画面。截图见本机 build/run/video/full/ 下各地区的 view13.png。A 键提前结束回放也已通过。用户实测点击下屏可以跳过片头。片头验证不涵盖后续剧情。

从项目根目录执行 `python scripts/check_video.py usa` 或 `python scripts/check_video.py jpn`。脚本在 build/run/video/ 下新建独立的回放和存档目录。检查 Y2R 会话结束记录及截图变化，再查看截图确认画面内容和标题切换。附加 `--press-a` 可以单独验证 A 键跳过。

## Linux 验收

WSL2 Debian 13.7 x86_64，WSLg、X11、Mesa llvmpipe 软件 Vulkan，Python 3.13.5、Clang 19、CMake 3.31、Rust 1.99。所有回放静音，数据存放在 build/linux/run/video/。

- `python3 scripts/build.py module` 生成两个 .so 并执行 CTest。检查模块 ABI、地址表和地区函数数量。
- `python3 scripts/check_video.py usa --press-a` 和 `python3 scripts/check_video.py jpn --press-a` 均已验证片头跳过及对应语言的标题画面。回放以首个 Y2R 转换事件为起点，避免着色器编译耗时改变输入时机。脚本应生成 opening.png、movie.png 和 title.png，需检查截图内容。
- `python3 scripts/build.py release` 构建无镜像安装器。解压后运行 `QT_QPA_PLATFORM=offscreen ./SOS-TOT-Setup --self-test` 检查两种界面语言、资源和临时桌面入口。打包使用预装的 PySide6 和 PyInstaller。
- `python3 scripts/check_install.py` 在独立临时目录中完成美版和日版的本地编译安装，检查设置保留和跨地区覆盖拦截。
- 单独完整回放美版和 BB3J 汉化版，两版各完成 4,544 次 Y2R 转换并进入标题画面。美版在启动参数中设置 LP_NUM_THREADS=4，日版使用默认线程数。未验证同时运行多个实例。
- llvmpipe 上曾在片头期间发生 Vulkan 提交崩溃。仅在 Linux 的 llvmpipe 驱动上等待 LCD 传输完成后再交给前端。未验证 Linux 硬件 Vulkan 驱动和实际音频输出。

## 模拟器基准

旧备份直接复制为 .cci 后，Azahar 2124.1 报 Error 8。仅在测试副本 `build/run/backup/BB3E-plain.cci` 中将 0x118F 和 0x418F 从 00 改为 04，保留原始备份。随后观察到游戏窗口标题 STORY OF SEASONS。未独立确认菜单输入。静态分析及编译使用原始 .3ds。

### 最初的失败样本

Windows 11 x64，Azahar 2124.1，使用[本次美版 CCI](../architecture/bb3e.md)。从项目根目录用 PowerShell 实测，启动前关闭其他 Azahar 实例便于区分日志。

~~~powershell
$dir = 'D:\Program Files\azahar-windows-msvc'
$rom = (Resolve-Path 'rom/Story of Seasons Trio of Towns (USA).cci').Path
Start-Process -FilePath "$dir\azahar.exe" -WorkingDirectory $dir -ArgumentList ('"'+$rom+'"')
Get-Content "$env:APPDATA\Azahar\log\azahar_log.txt" -Tail 20 -Wait
~~~

本次识别 `000400000019F500`，随后报 `Failed to load ROM (Error 1)!`。未进入标题画面。日志另有更新内容路径缺失警告，不能据此判定必须安装更新。独立的 ctrx 测试在读取基础镜像时已失败。

## 同版对照场景

先在模拟器记录每一步的输入和双屏画面，再在重编译版本复测。除冷启动外均待完整验证。

| 场景 | 通过条件 |
| --- | --- |
| 冷启动（两版已通过） | 标题画面稳定，按键可进入菜单 |
| 新建角色 | 输入姓名、确认外观，完成开场对话 |
| 农场与切换地图 | 能移动、使用工具、进出建筑，双屏和声音持续更新 |
| 存档重读 | 记录日期、物品和位置，正常保存并退出进程，重新启动后与模拟器同场景的恢复规则一致 |
| 跨日 | 睡眠后日期和作物状态符合预期，再次保存并冷启动可读 |

## 体力槽缩放

用 BB3J 的第二个存档槽进入蔚斯镇北，检查上屏左上角。测试使用独立存档副本、SDL_AUDIO_DRIVER=dummy 和测试配置音量 0。宽屏关闭，内部分辨率 4 倍。对照 HUD 100%、80%、60% 三档，检查最后一颗心与底框是否同心、状态图标是否保持间距。

[GPU 缩放处理](../../src/video/gpu/gpu.cpp)按绘制批次识别图标。原来 32 像素宽的底框与前一批只重叠 12 像素，未满足 50% 条件。上方同一行图标已靠左上角缩放时，允许相邻批次重叠短边宽度的三分之一，纵向边界误差不超过一个原生像素。
