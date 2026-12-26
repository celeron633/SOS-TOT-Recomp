# 构建、启动和按键

Windows 11 x64，PowerShell，工作目录为项目根目录。已实测两条 Python 启动命令及增量构建。Linux 命令使用 Bash，详见下节。

## Windows 试玩

双击根目录下 Play-usa.cmd 或 Play-jpn.cmd。也可以在终端分别执行以下命令。

~~~powershell
python Play.py usa
python Play.py jpn
~~~

[启动器](../../Play.py)按卡带头和程序 ID 从 rom/ 筛选可读取的镜像。同一区域有多个候选时优先匹配已知的整盘散列。也可用 python Play.py --rom "镜像路径" 显式指定。直接打开 build/bin/SOS-TOT.exe 默认读取 rom.path 指向的美版备份。也可将镜像拖到 EXE 上，宿主会根据程序 ID 和解压代码指纹选择模块。

K 确认，J 返回，WASD 对应摇杆，方向键对应十字键，Enter 对应 Start，Esc 打开设置，F12 抓取画面和诊断。设置和存档位于 build/bin/data/，截图位于 build/bin/captures/。

## Windows 安装器

[安装器源码](../../tools/installer/app.py)和游戏 OSD 默认使用英语，均可手动切换到简体中文。已有的 OSD 语言设置会保留，游戏内文字由镜像决定。横幅采用[任天堂游戏页面](https://www.nintendo.com/en-gb/Games/Nintendo-3DS-games/Story-of-Seasons-Trio-of-Towns-1248829.html)的[宣传图](https://www.nintendo.com/eu/media/images/10_share_images/games_15/nintendo_3ds_25/H2x1_3DS_StoryOfSeasonsTrioOfTowns.jpg)。

运行 build/package/SOS-TOT-Setup.exe，选择已解密的 .cci 或 .3ds 基础版。安装器内置宿主、ctrx 和 recomp，首次安装需联网下载校验 LLVM-MinGW、CMake 和 Ninja，缓存在 %LOCALAPPDATA%/SOS-TOT-Setup/build/tools/。无需预装 Python 和 Rust。每次安装一版，自动生成对应模块。默认使用以下独立目录。

| 样本 | 安装位置 | 桌面快捷方式 |
| --- | --- | --- |
| BB3E 美版 | ~/Games/SOS-TOT-USA | SOS-TOT-USA.lnk |
| BB3J 日版 ID，实测中文 | ~/Games/SOS-TOT-JPN | SOS-TOT-JPN.lnk |

手动选择输出位置时使用独立空目录，或已有的同版安装目录。更新保留 data/。开发目录中的存档不会自动复制到新安装目录，存档位置见[运行时架构](../architecture/README.md)。安装器不含 ROM、游戏模块、设置、截图或个人存档。

## Linux x86_64

已在 WSL2 Debian 13 x86_64 上构建。运行需要图形会话、Vulkan 驱动、Fontconfig、FreeType 和 OpenSSL 3。WSL 使用 WSLg。以下命令从项目根目录执行。

### 图形安装器

下载并解压 `SOS-TOT-Setup-xxxxx-linux-x86_64.tar.gz`，运行 `./SOS-TOT-Setup`。安装器自带宿主、SDL3、ctrx 和 recomp，编译地区模块使用系统 Clang、CMake 3.24+、Ninja 和链接器。缺少依赖时，Debian 或 Ubuntu 可执行以下命令。

~~~sh
sudo apt install build-essential clang cmake ninja-build libxcb-cursor0 libxkbcommon-x11-0 libxcb-icccm4 libxcb-keysyms1
~~~

默认安装位置与 Windows 使用相同的地区子目录名。进入安装目录运行 `./SOS-TOT`，保留旁边的 libSDL3.so.0、modules/ 和镜像。桌面入口为 SOS-TOT-USA.desktop 或 SOS-TOT-JPN.desktop。

### 源码构建

准备 Python 3.12+、Rust 1.88+、Cargo 和以下开发包。Debian 13 若使用发行版 Rust，请先确认 rustc 版本。项目会从固定版本源码构建 SDL3，首次在 WSL 的 Windows 挂载盘上构建可能较慢。

~~~sh
sudo apt install build-essential clang cmake ninja-build pkg-config python3 python3-venv \
  libssl-dev libfontconfig-dev libfreetype-dev fonts-dejavu-core libx11-dev libxext-dev \
  libxrandr-dev libxcursor-dev libxi-dev libxfixes-dev libxss-dev libxtst-dev libwayland-dev \
  libxkbcommon-dev libpulse-dev libasound2-dev libgl-dev libegl-dev libdrm-dev libgbm-dev libdecor-0-dev
python3 scripts/build.py --rom "$HOME/Games/Trio of Towns.3ds"
./build/linux/bin/SOS-TOT
~~~

两份镜像都在 rom/ 时，直接执行 `python3 scripts/build.py`。按地区启动用 `python3 Play.py usa` 或 `python3 Play.py jpn`。生成代码、模块、设置和测试分别放在 build/linux/game/、build/linux/bin/modules/、build/linux/bin/data/ 和 build/linux/run/。与 Windows 的对应目录隔离。

`python3 scripts/build.py installer` 生成单文件安装器，`python3 scripts/build.py release` 额外生成 build/package/SOS-TOT-Setup-linux-x86_64.tar.gz。使用 `python3 scripts/build.py package --region jpn` 制作的私用归档位于 build/linux/package/，包含卡带和地区模块。

## Windows 源码构建

Windows x64，Python 3.12 以上，在项目根目录运行。依赖默认准备到 build/tools/，可用 SOS_TOOLS 指定依赖缓存。Rust 工具由本项目源码构建，输出到 build/tools/release/。宿主及模块在 build/bin/ 下。默认保留片头播放。

| 命令 | 用途 |
| --- | --- |
| `python scripts/build.py` | 构建宿主和两版模块，已有生成代码时复用 |
| `python scripts/build.py --region jpn` | 仅构建宿主与日版模块，美版用 usa |
| `python scripts/build.py --rom "镜像路径"` | 自动识别单份镜像，校验并构建，更新 rom.path |
| `python scripts/build.py host` | 无镜像构建宿主 |
| `python scripts/build.py module --region usa` | 构建美版模块并执行接口测试 |
| `python scripts/build.py verify` | 重新生成两版 C 代码并与本地基线比较 |
| `python scripts/build.py installer` | 构建无镜像安装器并自检，使用独立打包环境或 SOS_FREEZE_PYTHON |
| `python scripts/build.py release` | 构建并验证公开安装器 ZIP，无需镜像 |
| `python scripts/build.py package --region jpn` | 生成含个人镜像和模块的私用 ZIP，不用于分发 |

[分区检查脚本](../../scripts/check_bb3e.py)支持两版。用 python scripts/check_bb3e.py 加镜像路径执行。返回 0 表示主分区三个头部散列匹配，1 表示不匹配，2 表示输入错误或结构不受支持。

本机已使用已缓存的依赖和现有 PySide6 打包环境验证无镜像宿主构建、双版代码再生成、安装器打包和单文件自检。[安装流程测试](../../scripts/check_install.py)在临时目录分别从两份本地镜像编译模块，核对设置保留与跨区拒绝。未实测空缓存联网下载和私用 ZIP。

## GitHub Actions 与 Release

[Launcher 工作流](../../.github/workflows/launcher.yml)在 Windows x64 和 Ubuntu 24.04 x86_64 上使用 Python 3.13。每次构建先用合成数据测试安装流程，再编译宿主和 Rust 工具，制作单文件安装器，执行内容检查和界面自检。构建任务只有仓库读取权限。

| 触发条件 | 结果 |
| --- | --- |
| 推送到 master 或 main、向这两个分支提交 PR、推送 v* 标签 | 生成 Actions 构件，不创建 Release |
| 在 GitHub 发布正式版或预发布版 | 构建发布提交，将校验过的 ZIP 附加到该 Release |
| Actions → Launcher → Run workflow，留空 release_tag | 只构建选定分支或标签 |
| 手动运行并填写已有 Release 的 release_tag | 检出对应标签，重新构建并补传附件。目标标签需包含本工作流和 release 命令 |

CI 使用实际检出提交的前五位哈希，文件名为 `SOS-TOT-Setup-xxxxx-win64.zip` 和 `SOS-TOT-Setup-xxxxx-linux-x86_64.tar.gz`。Actions 摘要中记录 SHA-256。只有附件任务具有写入权限，它在 Ubuntu 上复查文件名、散列、归档文件清单和 Linux 执行权限，保留 Release 中的同名附件。手动补传较早的标签时，缺少 Linux 工具链的版本只生成 Windows 安装包。

### 本地验收

在 Windows x64 的项目根目录执行以下命令。Linux 请用 python3 代替 python，并用 `sha256sum build/package/SOS-TOT-Setup-linux-x86_64.tar.gz` 校验。第一条不依赖镜像或 Qt，第二条需要完整构建环境。

~~~powershell
python -m unittest discover -s tests/installer -v
python scripts/build.py release
Get-FileHash build/package/SOS-TOT-Setup-win64.zip -Algorithm SHA256
~~~

[公开打包脚本](../../scripts/release.py)在 Windows 只写入 `SOS-TOT-Setup.exe`，在 Linux 只写入权限为 0755 的 `SOS-TOT-Setup`，写完后比对包内外文件的 SHA-256。公开 ZIP 与 [package 命令](../../scripts/package.py)生成的私用 ZIP 可能位于同一目录。手动发布时只选择公开的安装器归档，私用包包含镜像和本机游戏模块。
