# SOS-TOT-Recomp

[English](README.md) · **简体中文**

通过静态重编译，将 Nintendo 3DS《牧场物语 三个村庄的重要伙伴》（Story of Seasons: Trio of Towns）移植到 Windows 和 Linux PC。构建工具将卡带镜像中的 ARM 和 Thumb 代码编译成本机游戏模块。美版和日版各用一个模块，共用负责双屏显示、输入、音频和存档的 C++ 运行时。

**当前进度**　Windows x64 和 Vulkan 环境下，两版均已完整播放片头并进入标题画面，也已验证新游戏难度选择。BB3J 汉化版已成功读取已有的 Citra 存档并进入蔚斯镇。WSL2 Debian 13 x86_64 使用软件 Vulkan，已验证两版均能完整播放片头并进入标题画面。完整通关、本项目新建存档后退出并重新读档仍待验证。

## 游戏截图

| 美版标题画面 | 美版难度选择 | BB3J 汉化版 · 蔚斯镇 |
| :---: | :---: | :---: |
| [![上屏显示游戏标题，下屏提示点击开始](assets/screenshots/title.png)](assets/screenshots/title.png) | [![新手与老手两种游戏难度](assets/screenshots/difficulty.png)](assets/screenshots/difficulty.png) | [![读档后进入蔚斯镇集市，下屏显示城镇地图](assets/screenshots/westown.png)](assets/screenshots/westown.png) |

## 快速开始

需要 Windows x64 或 Linux x86_64、支持 Vulkan 的显卡驱动，以及自己导出的已解密卡带镜像（`.cci` 或 `.3ds`）。请使用未叠加更新的基础版。启动时会核对 Title ID 和解压后的程序散列。点击下表中的版本可查看实测指纹。

| 卡带版本 | 实测游戏语言 | 游戏模块 | 存档目录名 |
| --- | --- | --- | --- |
| [美版 · CTR-P-BB3E](docs/architecture/bb3e.md) | 英语 | `sos_tot_usa.dll` | `000400000019f500` |
| [日版 · CTR-P-BB3J](docs/architecture/bb3j.md) | 简体中文汉化版 | `sos_tot_jpn.dll` | `0004000000185300` |

原版日文镜像尚未验证。安装器和游戏内设置菜单默认使用英语，均可手动切换到简体中文。游戏文本由镜像决定。

### Linux x86_64

解压 `SOS-TOT-Setup-xxxxx-linux-x86_64.tar.gz`，在图形环境下运行 `./SOS-TOT-Setup`。安装器使用系统 Clang、CMake 3.24 以上版本和 Ninja 编译模块。默认目录为 `~/Games/SOS-TOT-USA` 和 `~/Games/SOS-TOT-JPN`。进入安装目录后运行 `./SOS-TOT`。

从源码构建时，安装 Python 3.12+、Rust 1.88+、Cargo 和 [Linux 开发依赖](docs/build/README.md#linux-x86_64)。在项目根目录执行以下命令，把示例路径换成自己的镜像。

~~~sh
python3 scripts/build.py --rom "$HOME/Games/Trio of Towns.3ds"
./build/linux/bin/SOS-TOT
~~~

Linux 模块为 `build/linux/bin/modules/sos_tot_usa.so` 或 `sos_tot_jpn.so`。请保留原镜像。两版都已构建且镜像都在 `rom/` 时，可运行 `python3 Play.py usa` 或 `python3 Play.py jpn`。

### 使用 Windows 安装器

从 GitHub Release 或 [Launcher 工作流](.github/workflows/launcher.yml)下载并解压 `SOS-TOT-Setup-xxxxx-win64.zip`。文件名中的五位字符是源代码提交哈希的前五位。公开 ZIP 仅包含安装器。

打开 `SOS-TOT-Setup.exe`，选择卡带镜像和安装位置，点击 **Install game（安装游戏）**。首次安装会联网下载编译工具。安装器将镜像复制到游戏目录，并只编译对应地区的模块。无需另装 Python 或 Rust。

美版默认安装到 `%USERPROFILE%\Games\SOS-TOT-USA`，日版默认安装到 `%USERPROFILE%\Games\SOS-TOT-JPN`。两版请分目录安装。更新时选择同版镜像和原安装目录，安装器会保留 `data/`。

如需自行制作安装器，请使用 Python 3.12 或更高版本，在项目根目录运行 `python scripts/build.py installer`。此步骤无需镜像，输出文件为 `build/package/SOS-TOT-Setup.exe`。

### 在 Windows 上从源码构建并启动

安装 Python 3.12 或更高版本后，在项目根目录打开 PowerShell，执行以下命令。把示例路径替换为自己的镜像路径，只需一份镜像即可构建对应版本。

~~~powershell
python scripts/build.py --rom "D:/Games/Trio of Towns.3ds"
.\build\bin\SOS-TOT.exe
~~~

首次构建会将依赖下载到 `build/tools/`。游戏运行时还会从镜像读取资源，请保留原文件。若要指定其他镜像，请先构建对应模块，再运行 `python Play.py --rom "D:/Games/Trio of Towns.3ds"`。

如果两版镜像都放在 `rom/` 下，可运行 `python scripts/build.py` 一次构建两个模块。之后双击 [Play-usa.cmd](Play-usa.cmd) 启动美版，或双击 [Play-jpn.cmd](Play-jpn.cmd) 启动日版。

### 打包公开安装器

运行 `python scripts/build.py release`，无需卡带镜像。脚本会构建并校验安装器，输出 `build/package/SOS-TOT-Setup-win64.zip`。在 Linux 上执行 `python3 scripts/build.py release`，生成 `build/package/SOS-TOT-Setup-linux-x86_64.tar.gz`。自动构建和补传已有版本的步骤见[发布说明](docs/build/README.md#github-actions-与-release)。

### 打包个人便携版

~~~powershell
python scripts/build.py package --rom "D:/Games/Trio of Towns.3ds"
~~~

完整解压 `build/package/` 下对应地区的 ZIP，双击包内的 `SOS-TOT.exe`。Linux 下可执行 `python3 scripts/build.py package --region jpn`，美版将 `jpn` 替换为 `usa`。压缩包位于 `build/linux/package/`。**便携包包含个人卡带镜像和游戏模块，请勿分发。** 已有存档和设置不会打包。

## 默认操作

| 3DS 按键或功能 | 键盘 / 鼠标 |
| --- | --- |
| 十字键 / 滑动摇杆 | 方向键 / WASD |
| A / B / X / Y | K / J / I / U |
| L / R · ZL / ZR | Q / E · 1 / 3 |
| Start / Select | Enter / Backspace |
| 触摸屏 | 鼠标左键点击下屏 |
| 切换全屏 | F11 |
| 游戏内设置 | Esc |
| 截图和诊断 | F12 |

片头播放时点击下屏或按 K 即可跳过。按 Esc 打开设置菜单，Q / E 切换选项卡，方向键选择和调整，Enter 确认。S 保存，D 放弃未保存的修改，Esc 保存并关闭菜单。

## 设置与存档

以下路径均相对于可执行文件所在目录。源码构建时 Windows 使用 `build/bin/`，Linux 使用 `build/linux/bin/`。

- `data/settings.json` 保存显示和输入设置。内部分辨率默认为 2×。直接启动程序时，`game.rom` 优先于构建时写入 `rom.path` 的路径。
- `data/state/games/<Title ID>/save/` 存放游戏存档。美版和日版的目录名见上表。迁移存档前请备份整个 `data/` 目录。
- `captures/` 保存按 F12 抓取的截图和诊断日志。

## 自检与开发

在项目根目录运行 `python scripts/build.py verify --region usa`，可重新生成美版代码并与现有构建结果比较。运行 `python scripts/check_video.py jpn` 可静音回放日版片头，测试数据单独写入 `build/run/video/`。Linux 使用 `python3`，测试输出位于 `build/linux/run/video/`。两条命令都从 `rom/` 查找镜像，地区参数可换为 `usa` 或 `jpn`。

运行时找不到已重编译的函数入口时，会回退到 ARM11 解释器，并在 `data/arm-misses.tsv` 记录地址。

[构建说明](docs/build/README.md) · [运行时架构](docs/architecture/README.md) · [开发指南](docs/development/README.md) · [测试记录](docs/testing/README.md) · [文档首页](docs/README.md)

## 许可与致谢

本项目基于 [KEY-3DS-Recomp](https://github.com/celeron633/KEY-3DS-Recomp) 移植，后者派生自 [Clockwork](https://github.com/watchmakerers/clockwork/tree/118cdcaee63d2f79b1ee36e2908eb8911e776f04)。项目代码采用 [GPL-3.0-only](LICENSE) 许可。上游版权与许可条款见[第三方声明](licenses/third-party.txt)。游戏美术和截图的权利归各自权利人所有。
