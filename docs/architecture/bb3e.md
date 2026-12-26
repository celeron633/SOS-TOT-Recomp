# BB3E 版本与覆盖率

## 可用的美版备份

Windows x64 实测。原始文件为 `rom/Story of Seasons Trio of Towns (Usa) Decrypted.3ds`。与下方失败样本同尺寸、同产品码、同 Program ID。两份文件不能仅凭文件名或长度区分。

| 文件 | 字节数 | SHA-256 |
| --- | ---: | --- |
| 旧备份 | 754,999,296 | `10b27937f8df614fcc010f92fc1beeae309ee175225dff3f6e030f30ebdd3e43` |
| 解压后 code.bin | 5,713,920 | `586e845436ee778270c87b66015c0004511ecee2f7976009e89e8fe3a9a69e21` |

主分区 NoCrypto 未置位，但 ExHeader、ExeFS 头及 RomFS 头校验均匹配。分区 1、6、7 的 RomFS 头校验不匹配。验证范围仅限主程序提取和目录解析。ctrx 识别 BOKUJYO3，列出 9,929 个 RomFS 文件，未发现 CRO、CRS、CRR。

| 段 | 起点 | 字节数 |
| --- | --- | --- |
| .text | 0x00100000 | 0x496F74 |
| .rodata | 0x00597000 | 0xB8570 |
| .data | 0x00650000 | 0x22130 |

BSS 大小 0x245EC4，栈大小 0x20000。recomp analyze 发现 28,432 个函数，含 28,153 个 ARM 和 279 个 Thumb。入口直接调用链发现 1,238 个，其余来自指针与空隙扫描。按地址去重后 .text 覆盖 4,624,596 / 4,812,660 字节（96.1%，含 39,154 个常量或表字），未覆盖 188,064 字节。

解析出 911 个跳转表，834 处间接跳转。Undecodable、TargetOutsideText、ModeConflict 均为 0。生成代码中的 911 处 recomp_unhandled 均为跳转表索引检查。以上均为静态统计，无法推算实际回退次数。

## 最初的失败样本

Windows x64 实测，检查 `rom/Story of Seasons Trio of Towns (USA).cci`。NCSD 分区 0 的 NCCH 标识为 `CTR-P-BB3E`，Program ID 为 `000400000019F500`。日版样本另见[BB3J](bb3j.md)。

| 文件 | 字节数 | SHA-256 |
| --- | ---: | --- |
| 本次 CCI | 754,999,296 | `61f1ee95f2a9f09262550bec905f1d9d082e8bcef8d76a70e21603bff82f885e` |
| 解压后 code.bin | 未取得 | 待测 |

这份 CCI 的散列仅用于复现本次失败。不要把它写入发行版白名单。

### 主分区

分区 0 占文件区间 `[0x4000, 0x2A5B7000)`。下表使用文件绝对偏移，将指定范围的 SHA-256 与 NCCH 头中记录的值比较。

| 区域 | 起点 | 校验长度 | 结果 |
| --- | ---: | ---: | --- |
| ExHeader | 0x4200 | 0x400 | 不符 |
| ExeFS 头 | 0x6E00 | 0x200 | 不符 |
| RomFS 头 | 0x31B000 | 0x200 | 不符，未见 IVFC |

NCCH 的 NoCrypto 位已置位。KEY 的 ctrx 接受该标记，写出 1,024 字节的 exheader.bin，随后报告 ExeFS 文件范围越界，退出码 1，未生成 code.bin。单独留下的 exheader.bin 无法用作程序布局依据。

### 对照与结论

分区 1、6、7 的 RomFS 头分别位于 `0x2A5B8000`、`0x2A755000`、`0x2AD35000`，三处均有 IVFC 且头部散列匹配。最后一个分区的末端 `0x2D006000` 等于文件长度。没有分区尾部缺失的迹象。其他分区的 IVFC 不能证明游戏资源可读。

当前文件的主分区内容与头部声明不一致。仅凭这些结果无法区分导出处理异常和数据损坏。保留原件，另取同一张美版卡带的可直接读取的基础版 CCI，按[检查步骤](../build/README.md)复测。
