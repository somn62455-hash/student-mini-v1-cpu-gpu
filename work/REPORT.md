# CPU P3 算子优化与证据链报告

日期：2026-12-16。范围：仅 CPU 平台 P3（MoE W8A8 expert）；未优化 GPU，也未修改 P1/P2 算法。
所有结论对应 `work/` 与 `work_phys/` 下的原始文件；没有测到的项目明确写“未测/HOLD”。

## 1. 摘要

- **P3 RTL 加速**：在重建的 VexRiscv RTL 上，330 条 P3 记录全部逐位正确，
  平均 cycles 从 76,792.91 降到 26,321.94（2.918×）；P3 逐题几何平均加速
  **2.3614×**；CPU 全部 1000 题逐题几何平均加速 **1.4155×**；对冻结包记录为
  **1.5073×**。没有变慢超过 5% 的题（0 题）。
- **NanoChat CPU 会话（重建 RTL）**：同一问题“你好呀”，token 均为 `[23,52,109,4]`；
  整次会话 cycles 从 4,816,724 降到 3,695,186（**快 23.3%**，主指标），
  首个 token 快 25.5%，后续每 token 平均快 26.1%。
- **优化后物理重签核（方案 2 重建 SoC，最终变体 `hierflat_dfi2`）**：
  10 ns 时钟下独立 STA（最终 6_final.odb + 6_final.spef，tt 25°C 1.8V）
  setup **WNS +0.021784 ns / TNS 0**，hold **WNS +0.202363 ns**；
  详细布线 **DRC 0**、**天线 0**；设计面积 **10.409 mm²**（其中 13 个 SRAM 宏
  9.387 mm²，其余逻辑/时钟/tap/天线/修复缓冲 1.022 mm²）；最终 `6_final.v`
  门级 1000 题 DFI 全量 trace 重放 **0 mismatch**（90,682,397 cycles，checked 90,682,396，wall 1:22:28）；
  30 个 SAIF 窗口门级功耗/能耗见第 9 节与 `evidence/07-physical-final.md`。
  **PDN 修复与签核结果**：`pdnfix_final.tcl` 删除 13 个仅用于布线的 met3
  routing obstruction，并新增 met4 VSS 桥接条带（x=4807.58–4809.18 µm，
  y=1677.0–1687.0 µm）连接 `data_mem_quad2/quad3` 间孤立 VSS 岛；重跑 ORFS
  `6_report` 成功（完整 73 项指标，errors=0/warnings=0），课程平台
  `audit_platform_route.tcl` 的 PDN 检查为 **VDD PASS / VSS PASS**、天线 0。
  NanoChat 布线后门级复验未做；这些均在 `evidence/06-physical-status.md`、
  `evidence/07-physical-final.md` 如实披露，不继承冻结包原签核数字
  （原签核 setup +0.0648/hold +0.3252 只属于原实现）。

## 2. 基线与环境重建

原包是“结果包”而非完整构建仓库：缺 ROM bank 映射边界、顶层综合输入、
3 个 BIOS 源文件，且 `VexRiscv_Full_4k.v` 仅存在于引用中。为了让优化可实际
在 RTL 上重跑，我在独立目录恢复工具链并重建了 SoC（原包未改动）：

- 工具：`riscv64-unknown-elf-gcc 14.2.0`、Verilator 5.032、GNU Make/CMake、
  LiteX 2024.12 及 pythondata 依赖、Yosys 0.52；VexRiscv 用 SpinalHDL 重新生成；
  ORFS `aabf2a39` + OpenROAD 干净构建 `90e29809`（无 Python 绑定）。
- VexRiscv 配置 `--iCacheSize=4096 --dCacheSize=4096 --csrPluginConfig=all`，
  SHA-256 `f74417c8...a44bae1`。`small` 配置下 `mcycle/minstret` 读出恒 0，
  无法计时，所以用 `all` 暴露计数器；这与冻结包 profile（`1ee38dc4...`）不同。
- 本地重建补丁见 `evidence/reconstruction.patch`：BIOS Makefile 移除缺失的
  3 个 smoke 目标并把 `VPATH` 指向 `software/` 和 `integration/litex/bios/`；
  `run_student_mini_cpu.py` 显式设置 `COURSE_ROOT`；缺失的两个 `.mem` 由
  `numeric_luts.h` 生成。
- 后果：重建基线的周期与冻结记录略有差异（P3-MINI-01 seed1：重建 52,815
  cycles，冻结记录 54,219 cycles）。**优化前后所有对比都在同一重建基线上完成**；
  同时报告“相对冻结包记录”的比值作为对照，不把两者混用。

测试输入：`export_student_mini_input.py` 从冻结 `data/golden/vectors.jsonl`
生成 1000×1936 字节输入，SHA-256
`baafeaeb6b75e03a6df72a6841d043140154d74bfcbede6011eaf69948c83bf6`。

## 3. 改动内容

文件：`software/student_mini_scalar.c`、`software/operator_scalar.c`、
`software/student_mini_native_nano.c`；完整补丁 `evidence/opt_software.patch`。

### T1：循环不变式外提 + 内联/展开（不含算术算法变化）

原 P3 内层循环每个 `j` 都重新执行 `word(p,16)`、`word(p,17)`、
`real(p,16)*real(p,17)`、`word(p,19)` 等，并通过外部函数调用 `dot()`、
`course_silu_q11()`、`course_int32_scale_to_q5_11()` 等。RV32IM 无硬件浮点，
每次 `float` 乘法调用 `__mulsf3`，`word()` 每次按 4 个字节拼装。T1 把
`scale_a*gate_scale`、`scale_a*up_scale`、`intermediate_scale*down_scale`
在循环外计算一次，用 `p3_load32`（编译为 `lw`）和展开的 16 项 `p3_dot16`
替换这些调用。IEEE-754 单精度乘法和整数加法顺序不变，结果逐位一致。

### T2：精确整数算术替代 64 位除法与软浮点热点

- Q5.11 缩放 `p3_scale_q5_11`：原实现 `round_divide_even_u64(product, 1<<k)`
  在 RV32 调用 `__udivdi3/__umoddi3`。P3 gate/up 点积上界
  `16*128*127 = 260096 < 2^19`，乘积 `product = |acc| * significand` 只有
  43 位；改为显式 `(lo,hi)` 两 limb 的移位 + RNE 增量 + 饱和，不引用 64 位除法。
- Q22→INT8 重量化 `p3_requant_i8`：先按 `127*S`（正）或 `128*S`（负）做
  32 位饱和判定；需要舍入的分支分子必然 `< 2^31`，因此用一次 RV32 `divu`
  和 `remainder = numerator - q*S` 完成精确 RNE，再饱和到 INT8。
- `course_p3_silu_q11(int16_t)`：输入已是饱和 Q5.11 int16，原 clamp 可省，
  RNE/32 后直接访问共享的 `course_silu_q11_q6_lut`（不复制 6 KB LUT）。
- `p3_bf16_rne` 内联 BF16 RNE。
- 同样位精确的快速路径用于 `mini_native_scalar_expert`（NanoChat 的 P3 专家）。

位精确验证：6,000,000 组随机 scale/数值边界（含最大最小 scale、half-even 边界）
与原 helper 0 差异；Nano expert 50,000 组随机权重/输入 0 差异；`student_mini_execute`
1000 条输入与 golden 0 差异。

## 4. 先预测、再验证

改动前记录在 `evidence/01-prediction.md`（在首次优化 RTL 运行之前写入）：

| 项目 | 改动前预测 | 实测 | 偏差与原因 |
|---|---|---|---|
| P3 指令数/行 | ~8.5k–10k（0.35× 基线） | 11,987 / 37,125 = 0.323× | 预测略保守，内联后指令更少 |
| 2-row P3 cycles | 35k–45k（基线 100k–107k） | 36.6k（P3-MINI-02，基线 102k） | 落在区间内 |
| P3 单题加速 | 2.2×–2.8× | 逐题几何平均 2.361×（对重建基线） | 符合 |
| 全部 1000 题几何平均 | 约 1.34× | 1.4155× | 偏高，原因是 P1/P2/P3 的 ibus 字节都显著下降（I-cache 流量收益），CPI 不是常数 |
| Nano 整次会话 | 只要 P3 占比≥4% 就 ≥2% | +23.3%（主指标 1.304×） | 代码布局同时使 ibus 下降 71.6%，收益高于纯 P3 占比估计 |

## 5. 正确性与 RTL 结果

- 重建基线 RTL 1000/1000 PASS；优化后 RTL 1000/1000 PASS，逐位 0 差异，
  状态 0 差异；原始记录 `evidence/raw/{base_rtl1000,opt_rtl1000}/console.log`。
- 优化后 RTL 运行（limit 1000）与 combined 运行的 1000 条记录均通过校验。

| 算子 | 记录 | 基线均 cycles | 优化后均 cycles | 逐题几何平均 | 基线均指令 | 优化后均指令 | 基线 ibus 字节 | 优化后 ibus 字节 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| P1 | 330 | 23,770.4 | 22,063.8 | 1.1007× | 12,589.8 | 12,580.4 | 9,693.8 | 7,254.9 |
| P2 | 340 | 37,058.5 | 34,536.6 | 1.0995× | 19,772.0 | 19,776.4 | 12,482.1 | 8,720.8 |
| P3 | 330 | 76,792.9 | 26,321.9 | 2.3614× | 37,125.3 | 11,987.1 | 32,591.8 | 6,880.6 |
| 全部 | 1000 | — | — | **1.4155×** | — | — | — | — |

- 最差逐题加速 1.0182×；变慢 >5% 的题 0 个；变慢题清单为空。
- 对照冻结包记录：P3 77,619.48→26,321.94（2.949×），全部 1000 题几何平均 1.5073×。
- P1/P2 没有算法改动（指令数几乎不变），其周期下降来自代码布局变化导致
  ibus 字节下降；报告不把它归功于“优化了 P1/P2 算法”。

## 6. 消融与瓶颈解释（数据见 `evidence/04-ablation.md`）

| 变体 | T1 | T2 | P3 均 cycles | P3 均指令 | P3 ibus | P3 dbus | 相对基线 |
|---|---|---:|---:|---:|---:|---:|---:|
| 基线 | 关 | 关 | 76,792.9 | 37,125.3 | 32,591.8 | 10,275.8 | 1.000× |
| 关闭 T1 | 关 | 开 | 51,369.6 | 22,076.8 | 25,368.6 | 5,114.0 | 1.495× |
| 关闭 T2 | 开 | 关 | 51,591.8 | 25,718.4 | 16,672.6 | 8,723.5 | 1.488× |
| 全部开启 | 开 | 开 | 26,321.9 | 11,987.1 | 6,880.6 | 4,643.5 | 2.918× |

三个变体各自 1000/1000 逐位通过。仅 T1 时软浮点/调用开销下降但 64 位除法仍在；
仅 T2 时除法消失但每轮仍有重复 word/浮点乘法；两者同时开启把指令数降到基线的
32.3%，并把 ibus 字节降到 21.1%。计数器（minstret、接受的总线字节）与汇编
观察一致：基线 P3 内层每次迭代调用 `__udivdi3/__umoddi3`、`__mulsf3` 等，
CPI≈2；优化后热点线性展开，I-cache 取指流量大幅下降。

## 7. NanoChat（`evidence/05-nanochat.md`）

同一镜像、同一问题“你好呀”：token 均为 `[23,52,109,4]`。

| 指标 | 基线 | 优化后 | 提速 |
|---|---:|---:|---:|
| 首 token cycles | 2,617,086 | 1,950,259 | 1.342× |
| 后 3 个 token 平均 cycles | 733,142 | 581,558 | 1.261× |
| 整次会话 cycles（P3 主指标） | 4,816,724 | 3,695,186 | **1.304×（+23.3%）** |
| P3 expert 算子累计 cycles | 883,065 | 287,840 | 3.068× |

会话计数 p1/p2/p3 = 1/3/18，相同；整次会话 ibus 从 1,546,336 降到 439,040 字节。
归因：P3 算子直接节省 595,225 cycles（总节省的 53.1%），其余来自固件布局
导致的取指流量下降；两者均为本次固件改动的同条件实测结果。

### 7.1 12 道冻结题与开放问题 RTL 复验（2026-12-16 补测）

为补齐 A3，在上文同一重建优化后 VexRiscv RTL 上新增隔离的 Nano-only 测试 SoC：
模型权重/tokenizer 与 `local-image-ed5a/image.bin` 字节一致，仅把 prompt 段容量从
24 B 扩到 64 B（16 tokens，仍不改模型/数值逻辑），用运行时 prompt 扫描固件逐题执行
（构建与日志见 `evidence/nano12/`、`evidence/08-nanochat-12q.md`）。

- **12 道冻结题 12/12 PASS**：生成 token 序列与 `data/nano/sessions.json` 逐项一致，
  解码文本等于 `expected_text`（例如 greeting→“你好！”，identity→“我是小助手。”，
  weather→“我无法获知实时天气。”，arithmetic→“等于二。”），每题 status=0；
  逐题 tokens/cycles 表见 `evidence/08-nanochat-12q.md`。
- **开放问题 RTL 实际输出**：
  - “今天北京天气怎么样？”→“我无法获知实时天气。”（11,808,011 cycles，如实拒答）；
  - “你好吗？”→“你好！”（4,046,596 cycles，合理问候）；
  - “根号2等于几？”→“我无法获知实时天气。”（10,362,029 cycles，未编造数值；
    “根/号”不在 112 个有效字符词表内、映射 UNK=5，模型回落到已学拒答模板，
    属答非所问而非编造事实，如实保留）。
- **原因解释（A3.4）**：`data/nano/model-card.json` 记录该模型为 1 层、hidden=16、
  vocab=256 字符级小模型（有效字符 106 个、参数 11,344），训练 718 条仅覆盖
  greeting/identity/weather/arithmetic 四个固定领域（各约 178–180 条模板答案），
  没有实时天气数据源且算术训练仅覆盖 1+1 等基础模板；因此输出由已学领域模板决定，
  天气类问题如实拒答，词表外数学问题回落到拒答模板。逐题原始 console 在
  `evidence/nano12/logs/`。
- **限制**：A3.5 仍为 **未测/HOLD**——上述为隔离 Nano-only RTL 测试 SoC，最终布线后
  `6_final.v` 的 ROM 仍是 opt1000 1000 题 BIOS，不含 NanoChat ROM，未做布线后网表
  NanoChat 复现；GPU 未做。

## 8. 代价、取舍与未测项

- 代码大小：`student_mini_scalar.o .text` 3,244→4,888 B（+1,644 B）；
  `operator_scalar.o .text` 3,528→3,608 B（+80 B）；`student_mini_native_nano.o`
  .text 6,244→7,100 B（+856 B）。重建固件 ROM 10,440→10,882 words（+442 words，
  +1,768 B，+4.2%），仍小于 25×512=12,800 words 上限；冻结包原镜像为 12,558 words。
- 访存流量：P3 平均 ibus 32,592→6,881 B（-78.9%），dbus 10,276→4,644 B（-54.8%）。
- 变慢题：0 题（最差仍快 1.8%）。
- 优化后物理代价（新实测，详见第 9 节与 `evidence/07-physical-final.md`）：
  重建物理顶层设计面积 10.409 mm²（13 个 SRAM 宏 9.387 mm² + 逻辑/时钟等
  1.022 mm²；fill 单元另计）；最终 6_final.v 功能网表 88,812 个标准单元
  +13 宏（gatesim 88,825 instances）；最终布线总长 14.819 m、via 895,338；
  门级 SAIF 功耗/能耗：P1/P2/P3 10 窗均值总功耗 **158.040/159.890/174.476 mW**，
  每窗能量 **21.214/21.226/35.786 µJ**（SAIF 注释 ≥98.156%；SRAM 宏内部动态
  功耗未计，仅宏漏电/引脚电容计入，详见第 9 节）。
  **不能**把冻结包原 CPU 顶层 8.915 mm² / 184.026 mW 当成优化后结果：
  两者宏边界（37 vs 13）和实现不同。
- **未测项（如实写未测/HOLD）**：
  * NanoChat 在最终布线后 6_final.v 上的门级复验未测（物理 ROM 只含 opt1000 BIOS）；
  * 优化前物理网表未重建，因此没有“同条件布线后网表提速”实测；
  * 几何宏引脚接触审计脚本（需 OpenROAD Python 绑定）未运行；
  * PDN 电源网已修复并通过 VDD/VSS 审计（见第 9 节），不再列为缺陷。
- 方案取舍（两个以上方案，含落选代价；完整表见
  `evidence/09-report-supplements.md` 第 1 节）：
  1. 只做 T1：P3 平均 cycles 51,591.8（1.488×），指令 25,718.4，ibus 16,672.6 B /
     dbus 8,723.5 B，`bios.bin` 42,592 B；外提/内联降低指令和取指流量，但仍保留
     64 位除法热点；
  2. 只做 T2：P3 平均 cycles 51,369.6（1.495×），指令 22,076.8，ibus 25,368.6 B /
     dbus 5,114.0 B，`bios.bin` 42,616 B；去掉 64 位除法/软浮点热点，但每轮
     `word()`/软浮点调用和 ibus 仍高；
  3. T1+T2（采用）：P3 平均 cycles 26,321.9（均值 2.918×，逐题几何平均 2.3614×），
     指令 11,987.1，ibus 6,880.6 B / dbus 4,643.5 B，`bios.bin` 43,528 B，
     ROM 10,440→10,882 words（+442 words/+4.2%）；Nano 会话 +23.3%；门级 SAIF
     功耗 P1/P2/P3 均值 158.040/159.890/174.476 mW，每窗能量 21.214/21.226/
     35.786 µJ；代价是需重新综合/物理签核（最终面积 10.409 mm²、13 宏）；
  4. 改 VexRiscv 微架构（加分支预测/改 cache）：会影响全部负载与 CPU 物理
     实现，且需要完整重做综合/布局布线，风险高，**未测/HOLD**，未采用；
  5. 物理实现方案：冻结包 25 ROM bank 独立硬宏 + 顶层（37 宏）方案（原包记录
     8.915 mm²、P3 功耗 184.026 mW/98.75 µJ，仅属原 37 宏边界）在重建流程中遇到
     严重路由拥塞/耗时且缺原始 bank 边界输入；本次采用 25 bank 扁平化 +13 SRAM 宏
     + 栅格化宏视图（面积 10.409 mm²、线长 14.819 m、DRC0/天线0/PDN PASS；边界不同，
     不能直接与原 37 宏数字比较）。
  - **未单独实测项标注**：仅 T1、仅 T2 与改 VexRiscv 微架构没有单独做门级 SAIF
    功耗/物理面积测量（未测/HOLD），不填推算数字；其代价用实测 cycles/指令/bus 字节
    与 `bios.bin`/ROM words 列出。

## 9. 优化后物理重签核与门级复验（最终结果）

方案 2 从重建 SoC 从零实现，最终变体 **`hierflat_dfi2`**，10 ns 时钟，
tt 25°C 1.8V。完整边界披露、收敛链、限制与 B1 手算见
`evidence/07-physical-final.md` 与 `evidence/06-physical-status.md`；
主要实测：

| 项目 | 最终实测 | 证据 |
|---|---|---|
| Setup WNS/TNS | **+0.021784 ns / 0.0**（独立 STA：6_final.odb + 6_final.spef） | `work_phys/final_dfi2_pdnfix/final_metrics.log`、`final_metrics.json` |
| Hold WNS | **+0.202363 ns** | 同上 |
| 详细布线 DRC | **0**（`5_route_drc.rpt` 0 字节） | `work_phys/final_dfi2_pdnfix/reports/` |
| 天线 | **0**（`drt_antennas.log` 0 字节；`check_antennas=0`） | 同上、`audit_route.log` |
| PDN/电源网审计 | **VDD PASS / VSS PASS**（PSM-0040；VDD worst IR 0.0224112 V/1.25%，VSS worst IR 0.0229665 V/1.28%） | `final_dfi2_pdnfix/audit_route.log`、`logs/6_report.json` |
| ORFS 6_report | **完整生成**（73 项指标，errors=0，warnings=0） | `final_dfi2_pdnfix/logs/6_report.json`、`6_report.log` |
| 面积/单元 | 10.409 mm² 设计面积；88,812 逻辑/时钟/tap 等标准单元 +13 宏（fill 1,405,575 另计）；宏 9.387 mm² | `final_metrics.log` |
| 线长/via | 14,819,231 µm / 895,338 vias | WSL `work_phys/antfix6.log` |
| 门级 1000 题 | 最终 6_final.v（PDN 修复前后 SHA 均为 `59b3d70f...`）全量 90,682,397 cycles 重放 0 mismatch（布线前 `merged_dfi` 同 trace 0 mismatch） | `work_gate/verilator_final_report.json`、`work_phys/final_dfi2_pdnfix/` |
| 门级功耗/能耗 | P1/P2/P3 均值 **158.040/159.890/174.476 mW**（动态 157.522/159.371/173.957，漏电 0.519 mW）；每窗能量 21.214/21.226/35.786 µJ；SAIF 注释 ≥98.156%；宏内部动态未计 | `evidence/final_dfi2_pdnfix/power_summary.json`、`power_p3-seed01.rpt` |

**PDN 修复记录与限制**：
1. PDN VSS 孤立岛已修复：在 `data_mem_quad2/quad3` 间 30.36 µm 宏间通道，原
   VSS macro-grid met4 条带（x=4808.38 µm）只有 y=1686.16–1741.04 µm 的短段，
   两侧 gap 5 µm 内与相邻段断开且未与 met5 VSS 条带相交。`pdnfix_final.tcl`
   （`PRE_FINAL_REPORT_TCL`）在 final 阶段删除 13 个仅用于布线的 met3
   obstruction，并在 VSS 上新增 met4 条带 x=4807.58–4809.18 µm、
   y=1677.0–1687.0 µm，桥接下方已接主网的 VSS 段；重跑 `6_report` 成功，
   `audit_platform_route.tcl` 输出 `PLATFORM_AUDIT_MACROS macros=13 supply_ok=26
   supply_bad=0 signals=5473 unrouted=0`、`PLATFORM_AUDIT_PDN net=VDD status=PASS`、
   `net=VSS status=PASS`、`PLATFORM_AUDIT_ANTENNA nets=0`。修复前快照仍保留在
   `work_phys/final_dfi2/` 与 `evidence/final_dfi2/`。
2. 修复后 `6_final.odb/.def/.spef` 哈希更新（`6_final.v` 与 `6_final.sdc`
   哈希未变）；独立 STA/hold 数值不变，30 窗 SAIF 功耗复算结果一致
   （SPEF 总电容 2,667.685174 pF，较修复前 +0.000016 pF）。最终 ODB 已无
   routing obstruction（`Deleted 0 routing obstructions`）。
3. 剩余限制：宏引脚几何接触审计未运行（无 OpenROAD Python 绑定；Tcl 审计给出
   13 宏、26/26 电源连接、5,473 信号引脚、0 unrouted）；NanoChat 布线后门级
   复验未测/HOLD（物理网表 ROM 是 opt1000 的 10,882 words BIOS）；没有另建
   优化前布线后网表做同条件提速对照；物理实现是 13 宏扁平顶层、重建 VexRiscv
   profile、栅格化 SRAM LEF 抽象（非原宏 GDS LVS 等价），冻结包 37 宏原签核数字
   只属于原基线。
4. DFI 输出寄存器边界保留 1-cycle/169-bit，DFI co-sim 1000 条 payload 0 差异，
   但逐记录周期偏移 min −13 / max +155 / mean +37.288 cycles，门级复验按 DFI
   trace 的预期输出逐周期比对。

## 10. 理解（C 部分）

- **原理**：P1 是 Top-K 稀疏注意力（Q5.11 分数、Q1.15 exp、Q5.11 分数加权平均
  后 BF16-RNE 输出）；P2 是分块在线 softmax 合并；P3 是 16 维 INT8 expert
  MLP：INT8×INT8→INT32 点积，经 FP32 scale 量化到 Q5.11，SiLU 查表后与 up
  门控相乘，以 Q22 定点重量化到 INT8，再点积 down 投影并按 `intermediate_scale*down_scale*route`
  转 BF16。GPU 侧同一算子在 Vortex 上执行，有并行 warp/thread、L1/local memory
  与独立功耗域；CPU 侧为 VexRiscv RV32IM 标量固件，无硬件浮点，软浮点与
  64 位除法库调用是主要额外成本。
  - **换格式/舍入的推演与验证**（详见 `evidence/09-report-supplements.md`）：
    gate/up 点积上界 `16*128*127=260096<2^19`，乘 24-bit significand 后
    <2^43，故双 32-bit limb 移位+RNE 可精确；若输入变 16-bit 满幅则
    `16*32768²=2^34` 会使 INT32 点积溢出，必须升级 64-bit 累加或收窄范围。
    100 万组边界随机实测：把 RNE 换成 half-up 时 Q5.11 scale/requant/BF16
    分别有 575/715/11 个不一致，换截断有 39,052/111,664/500,464 个不一致
    （BF16 约 50%），验证了改舍入/格式会破坏逐位合同；日志见
    `evidence/format_alt_experiment.log`。
- **瓶颈**：基线 P3 平均 76,793 cycles / 37,125 指令（CPI≈2.07），反汇编显示
  热点在 16 次内层循环里的 64 位除法库调用、软浮点乘、逐字节 `word()` 调用
  和重复的 LUT 查表；消融证明单独去掉任一项只到 ~1.49×，两项联合到 2.92×。
  物理实现上，重建网表把 ROM bank 展平后出现跨宏长线，最差半周期
  tag_mem→data_mem/DFI 路径约 4.8 ns 数据径（10 ns 约束下需局部重定时/驱动
  调整），经时钟延迟/复合门/缓冲树 ECO 后收敛到 +0.0218 ns，说明在
  10 ns、sky130 下长线负载与单元驱动选择比单元数更决定时序。
- **实验设计**：所有变体使用同一冻结输入（SHA 校验）、同一时钟 10 ns、同一
  Verilator/RISC-V 工具链、同一种子 1–10；每次只切换 T1/T2 一个因素；用
  `minstret`、`mcycle`、ibus/dbus 字节计数器和原始输出逐位比对做交叉验证。
  测量边界固定为 `student_mini_execute` 调用前后的 `mcycle`，没有缩短测试、
  跳过校验、换输入或读 golden。物理/功耗对照另列：Tiny 固定窗口 30 个
  （10 seed × P1/P2/P3），SAIF 由最终 6_final.v 门级 gatesim 生成，再在同一
  6_final.odb/SPEF 上 `report_power`；向量无关静态功耗仅作报告对照。
  - **排除其他解释的对照**（`evidence/09-report-supplements.md` 第 3 节）：
    未改算法的 P1/P2 指令数几乎不变（-0.07%/+0.02%），但 ibus 下降
    25.16%/30.13%、cycles 仍下降 7.18%/6.81%，量化了代码布局/I-cache 流量
    这一替代解释；P3 同时降低指令 67.71% 与 ibus 78.89%，T1/T2 逐一消融
    证明两者互补，但 P3 内部“算术/取指布局”精确占比仍是残差，报告不冒充
    已完全拆分。
- **反思与迁移**：手算模型假设 CPI 不变，只按指令数预测 P3 2.2–2.8×，
  实测 2.36×（逐题几何平均）/2.92×（均值），偏差来自 ibus 字节下降 79% 的
  I-cache/总线收益；说明在 ROM 取指的小 cache 系统里，代码体积与布局和
  算术指令同样重要。门级物理实现中，逻辑努力手算对 12 级关键段高估 4.3%，
  而长线 Elmore 半耦合估算低估 STA 抽取连线延时 41%（耦合占 71%），说明
  到 10 ns 边界时必须用抽取 SPEF 校核，不能只看门级 LE 或理想 RC。
  - **可验证迁移预测**（详见 `evidence/09-report-supplements.md` 第 4 节）：
    (a) 换到带硬件除法/浮点或大 I-cache 的 CPU，预测 T2 的除法收益显著缩小、
    T1+T2 低于本平台 2.918×，可用同样 1000 题/种子/时钟重跑 T1-only/T2-only/
    T1+T2 验证；(b) 换到另一 corner/工艺，预测互连 RC/耦合占比下降时 B1.1/B1.2
    偏差缩小，可用同 `b1_path_table.py`/`spef_net_elmore_calc.py`/`b1_3_calc.py`
    在新 SPEF/STA 上对照；(c) 本报告面积/功耗/时序只适用于重建 13 宏扁平 + DFI
    边界 + sky130hd/tt 25°C/1.8V/10 ns，不能直接外推到 GPU 或冻结包 37 宏基线。

## 11. 复现与证据索引

- 优化源码：`evidence/source/`；补丁：`evidence/opt_software.patch`；
  重建补丁：`evidence/reconstruction.patch`。
- 原始 RTL 日志/产物：`evidence/raw/{base_rtl1000,opt_rtl1000,abl_t1,abl_t2,base_combined,opt_combined}/`。
- 汇总：`evidence/{base_1000.json,opt1_1000.json,abl_t1_1000.json,abl_t2_1000.json,speedup_v1.json,base_nano.json,opt_nano.json}`。
- 物理最终证据：`evidence/07-physical-final.md`、`evidence/06-physical-status.md`；
  修复后小证据在 `evidence/final_dfi2_pdnfix/`，大产物在
  `work_phys/final_dfi2_pdnfix/`（6_final.v/.sdc/.def/.odb/.spef、
  final_metrics、final_hold_path、audit_route、complete 6_report、功耗/门级报告等）；
  修复前快照保留在 `evidence/final_dfi2/` 与 `work_phys/final_dfi2/`。
- 环境/工具日志：`evidence/versions.json`、`evidence/00-INDEX.md`、
  `evidence/SHA256SUMS`。
- 未完成/限制：NanoChat 布线后门级复验 HOLD；优化前物理网表未重建；
  几何宏引脚审计未运行（PDN VDD/VSS 已 PASS，见第 9 节）。
