# NanoChat CPU 会话（P3 整次会话指标）

> 补充（2026-12-16）：12 道冻结题逐 token 全对齐 + 3 道开放问题的真实 RTL 运行记录、
> 回答原文和原因解释见 **`08-nanochat-12q.md`**（A3 补测；A3.5 布线后门级仍 HOLD）。

- 测试问题："你好呀"（镜像目录 `local-image-ed5a`，`image.bin` SHA-256
  `4db433925cc2ba45974dbe54b5332d55754b96b2740051b0e9b642685c72dd78`，
  prompt tokens `[1,2,23,52,37,3]`，由包内 `build/student-mini/selected-native-image/ed5a...`
  复制；本地清单仅过滤了包内不存在的 `native-quality/*` 绑定文件，镜像字节未改）。
- 同一 ROM 同时运行 1000 条 baseline 记录与原生 Nano 会话（`combined_mini_bios_v2`），
  基线/优化均从同一工具链重建；RTL 为 VexRiscv_Full_4k（`csrPluginConfig=all`）。
- 计时由固件 `mcycle` 计数器采集，单位为硬件周期，不是仿真墙钟时间。

| 指标 | 重建基线 | 优化后 | 提速 |
|---|---:|---:|---:|
| 生成 token | `[23, 52, 109, 4]` | `[23, 52, 109, 4]` | token 逐项一致 |
| 首个 token 时间（cycles） | 2,617,086 | 1,950,259 | 1.342×（快 25.5%） |
| 第一个 token 之后每 token 平均 cycles（后 3 个） | 733,142 | 581,558 | 1.261× |
| **整次会话时间（cycles，P3 主指标）** | **4,816,724** | **3,695,186** | **1.304×（快 23.3%）** |
| 整次会话指令数 | 2,738,471 | 2,465,407 | -10.0% |
| 整次会话 ibus 字节 | 1,546,336 | 439,040 | -71.6% |
| 整次会话 dbus 字节 | 705,990 | 583,526 | -17.3% |
| P3 expert 算子累计 cycles（`STUDENT_NATIVE_OPERATOR op=3`） | 883,065 | 287,840 | 3.068× |
| P3 调用次数 | 18 | 18 | 相同 |
| 会话计数（p1/p2/p3） | 1/3/18，4 tokens | 1/3/18，4 tokens | 相同 |

## 归因

- 整次会话节省 1,121,538 cycles；其中 P3 expert 直接节省 595,225 cycles
  （占 53.1%），其余主要来自代码布局/体积变化导致的指令总线流量下降
  （ibus 省 1,107,296 字节）。两个来源都来自本次固件改动，且在同一 RTL、
  同一输入、同一时钟下测得；不把指令总线收益伪称成 P3 算术本身。
- P3 改动不仅优化了 `student_mini_scalar.c` 的 P3 分支，也把同样的位精确
  Q5.11/Q22/BF16 快速路径应用到 `student_mini_native_nano.c` 的
  `mini_native_scalar_expert`（50,000 组随机差分 0 差异），所以 Nano 中
  18 次 P3 expert 调用直接受益。

原始记录：`raw/base_combined/console.log`、`raw/opt_combined/console.log`；
解析结果：`base_nano.json`、`opt_nano.json`。基线/优化 combined 运行的
1000 条 `STUDENT_CPU` 记录同样在各自 `completion.json` 中标记
`target_run_complete=true`。
