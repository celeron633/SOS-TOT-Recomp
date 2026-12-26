# Repository Guidelines

## 项目结构

- `src/` 是 C++20 宿主，入口在 `src/app/main.cpp`。窗口与 OSD 在 `frontend/`，渲染在 `video/`，系统服务在 `hle/`，线程调度在 `kernel/`。
- `include/` 定义宿主和模块共用的 ABI。修改后同时重建宿主与模块。BB3E 和 BB3J 分别生成 `sos_tot_usa.dll`、`sos_tot_jpn.dll`，Linux 生成同名 .so，保留独立模块与存档目录。新增版本时同步检查 `scripts/regions.py`、`src/game/trio.cpp` 和 CMake 的模块测试。
- `tools/ctrx/` 提取程序，`tools/recomp/` 生成 C17 代码，`module/` 编译模块。改生成逻辑时修改源代码并重新生成，避免直接编辑 `build/game/`。
- `tools/installer/` 是 Windows 和 Linux 共用的安装器。安装器和 OSD 默认英语，保留简体中文切换。更新说明时同步英文 `README.md` 和中文 `README.zh-CN.md`，详细文档遵循 [docs/AGENTS.md](docs/AGENTS.md)。

## 构建与测试

在 Windows x64 或 Linux x86_64 的项目根目录用 Python 3.12 或更高版本运行。Linux 命令使用 python3，构建和回放位于 build/linux/。工具默认缓存在 `build/tools/`。命令和适用范围见[构建说明](docs/build/README.md)。

- `python scripts/build.py host` 构建宿主。新增宿主源文件后同步更新 `src/CMakeLists.txt`。
- `python scripts/build.py --rom "D:/Games/Trio of Towns.3ds"` 从单个镜像构建。两版镜像放在 `rom/` 时运行 `python scripts/build.py`。模块构建自动运行对应的 CTest。
- 修改渲染、输入或调度后按[测试记录](docs/testing/README.md)回放相关场景。自动试玩设置 `SDL_AUDIO_DRIVER=dummy`、`KEY3DS_HIDDEN=1`，为每次测试在 `build/run/` 下隔离设置和存档。不要修改系统音量、真实存档或用户正在运行的游戏。
- 安装器测试使用合成输入，运行 `python -m unittest discover -s tests/installer`。本地有两份镜像时另可运行 `python scripts/check_install.py`。构建单文件安装器使用 `python scripts/build.py installer`。

## 发布与数据边界

- `rom/` 是本地输入，`local/` 仅放分析和参考资料。编译、测试与日志统一使用 `build/`。不提交镜像、生成代码、模块、存档、配置、日志和临时截图。README 插图放在 `assets/screenshots/`，提交前检查个人信息。
- GitHub Actions 只构建无需镜像的安装器。Windows ZIP 仅包含 `SOS-TOT-Setup.exe`，Linux tar.gz 仅包含权限为 0755 的 `SOS-TOT-Setup`。禁止把 `scripts/build.py package` 产生的个人便携包或整个输出目录用作公开附件。
- 发布工作流和本地打包逻辑应一起测试。记录实测平台及未验证范围，区分本地验收与 GitHub 托管运行结果。

## 代码与提交

使用四空格缩进，函数和变量采用 `snake_case`，类型采用 `PascalCase`。沿用各模块的既有风格和 `.gitattributes`。提交采用 Conventional Commits，标题用类型、可选范围和中文摘要，空一行后用一句话说明本次变化。

~~~text
ci(release): 自动构建 Windows 安装器

校验安装包内容，并为已有 Release 补充缺失的附件。
~~~
