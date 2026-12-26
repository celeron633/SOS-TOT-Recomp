# 运行时架构

Windows 的 SOS-TOT.exe 和 Linux 的 SOS-TOT 各自加载一个地区模块。[版本检查](../../src/game/trio.cpp)核对程序 ID、代码长度及 SHA-256。两版 .text 长度及数据段位置不同，无法使用 KEY 的同布局合并方式。

| 版本 | Windows / Linux 模块 | 存档目录名 |
| --- | --- | --- |
| BB3E | sos_tot_usa.dll / sos_tot_usa.so | 000400000019f500 |
| BB3J | sos_tot_jpn.dll / sos_tot_jpn.so | 0004000000185300 |

构建时由 ctrx 提取程序，recomp 生成 C，[模块构建](../../module/CMakeLists.txt)分别链接。运行时从用户镜像映射程序段并读取 RomFS。宿主从 0x00100000 进入主线程，间接调用未命中交给 ARM/Thumb 解释器。SDL3 与 Vulkan 输出双屏。

## 游戏适配

- 美版启动会打开类型 5 的第二个资源视图。未安装更新时，[文件服务](../../src/hle/fs.cpp)仅对 BB3E 的 SELF_NCCH 请求回退到基础 RomFS。未验证更新包。
- [间接调用分发](../../src/cpu/dispatch.cpp)每个宿主线程每 1,024 次间接调用检查一次抢占。MOFLEX 工作线程在循环中可能长时间不发系统调用，此时已就绪的高优先级线程也能继续执行。解码仍由原程序完成，[Y2R](../../src/hle/y2r.cpp)将视频帧转换成 RGB。默认构建保留片头播放器。仅显式启用 SOS_SKIP_INTRO 时才使用[跳过脚本](../../scripts/intro.py)。
- [区域配置](../../src/hle/cfg.cpp)按程序 ID 选择日本或美国配置。界面文字来自镜像。
- [存档](../../src/hle/save_store.cpp)按文件名、长度及内容校验多文件归档，保留提交和恢复机制。两版分别位于宿主旁的 data/state/games/ 下。实际存档重读待验证。
