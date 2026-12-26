# KEY 源码对照

对照本机相邻仓库 KEY-3DS-Recomp，HEAD 为 `1b52d77`。以下保留初始源码检查记录。实际移植结果见[运行时架构](../architecture/README.md)。

| KEY 文件 | 观察 | BB3E 的处理 |
| --- | --- | --- |
| tools/ctrx/src/main.rs、tools/recomp/src/image.rs | 前者提取程序并列出动态模块，后者从段表读地址与尺寸 | 先用现成二进制验证，无需先移植宿主 |
| scripts/generate.py、src/game/be4e.cpp、src/app/main.cpp | 生成与启动两次校验，按游戏 ID 加载模块 | 新增 BB3E 版本定义，保留两端检查 |
| src/cpu/dispatch.cpp、src/cpu/interpreter/ | 查表失败时交给解释器 | 记录未命中目标和模式，检查是否落在程序段内 |
| src/platform/windows/alias.inc、src/platform/linux/alias.inc | BE4E 命名涉及堆别名映射 | 先验证内存布局和映射请求，再决定是否修改 |
| src/hle/cfg.cpp、src/hle/cecd.cpp | 美版配置和空邮箱行为 | 按实际请求核对返回值和事件 |
| src/video/pica.cpp | 双屏绘制统计考虑了 BE4E 共用 240×400 表面的情况 | 对照上下屏传输和截图，避免仅据统计判断黑屏 |
| src/hle/save_store.cpp、src/hle/fs.cpp | 摘要固定读取 save/savedata.dat 的 0x32000 字节，恢复和存在性检查也依赖该路径 | 先观察真实文件集合与提交顺序，再适配事务和恢复 |

KEY 的 [BE4E 文档](../../../KEY-3DS-Recomp/docs/architecture/be4e.md)记录了 39,940 个函数，其中 18 个 Thumb，指令覆盖率 94.07%，另有 4.40% 的常量和表。该结果只能说明 KEY 的样本表现。BB3E 同口径合计覆盖率约 96.1%，低于 BE4E 的 98.47%。Thumb 函数从 18 个增至 279 个。优先记录 Thumb 间接调用和跨模式返回，不能仅凭函数总量较小判断移植更容易。
