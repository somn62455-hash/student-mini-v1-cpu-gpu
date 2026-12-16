# 优化后物理重签核与门级复验（2026-12-16，方案 2 重建流程）

> 本文件为 2026-12-16 PDN 修复后的最终记录；修复前快照保留在
> `final_dfi2/` 与 `../../work_phys/final_dfi2/`（不再作为最终签核结论）。

## 1. 结果摘要

| 项目 | 实测值 | 证据 |
|---|---|---|
| 变体/时钟 | `hierflat_dfi2`，10 ns（`create_clock -period 10.0000`） | `../../work_phys/final_dfi2_pdnfix/6_final.sdc`、`logs/6_report.log` |
| Setup 裕量 | **WNS +0.021784 ns，TNS 0.0 ns**（最终 6_final.odb + 6_final.spef，tt 25°C 1.8V） | `../../work_phys/final_dfi2_pdnfix/final_metrics.log`、`final_metrics.json` |
| Hold 裕量 | **WNS +0.202363 ns** | 同上、`final_hold_path.log` |
| 详细布线 DRC | **0**（`5_route_drc.rpt` 为 0 字节；DRT 末轮 `Number of violations = 0`） | `reports/5_route_drc.rpt`、`../../work_phys/antfix6.log` |
| 天线 | **0 net / 0 pin**（`drt_antennas.log` 为 0 字节；最终 `check_antennas` 0） | `reports/drt_antennas.log`、`audit_route.log` |
| PDN/电源网审计 | **VDD PASS / VSS PASS**（PSM-0040；VDD worst IR drop 0.0224112 V/1.25%，VSS worst IR drop 0.0229665 V/1.28%） | `../../work_phys/final_dfi2_pdnfix/audit_route.log`、`logs/6_report.json`、`logs/6_report.log` |
| ORFS 6_report | **完整生成**（4,016 B、73 项指标，errors=0，warnings=0） | `../../work_phys/final_dfi2_pdnfix/logs/6_report.json`、`logs/6_report.log` |
| 面积 | 设计面积 **10,409,348 µm²（10.409 mm²）**，利用率 48%；其中 13 个 SRAM 宏 9,387,421.64 µm²（9.387 mm²），其余逻辑/时钟/tap/天线/修复缓冲 1,021,926.36 µm²；另填充单元 1,405,575 个/11,014,966.73 µm² | `final_metrics.log`、`final_metrics.json` |
| 单元统计 | 功能单元 88,812 个（时序 7,168、多输入组合 59,976、时钟缓冲 1,934、时序修复缓冲 18,470、普通缓冲 78、反相器 874、时钟反相器 312）+ 13 SRAM 宏；天线二极管 5,983、tap 160,912、fill 1,405,575 | 同上 |
| 布线规模 | 总线长 **14,819,231 µm**（met1 7,648,198 / met2 4,326,508 / met3 2,142,216 / met4 605,166 / met5 97,142），via **895,338** | `../../work_phys/antfix6.log` |
| 6_final 产物 | `6_final.v/.sdc/.def/.odb/.spef` 均已生成并复制到 `../../work_phys/final_dfi2_pdnfix/` | `../../work_phys/final_dfi2_pdnfix/` |

**时序方程代入核对（B3.1）：**

- Setup（最差 `tag_mem.0.0.storage.storage/dout1[94]` →
  `VexRiscv.dBus_cmd_payload_address[22]$_DFFE_PP_/DE`）：
  required = 13.126（capture 10.000 + clock latency 3.126）− 0.274（library setup）
  = **12.852 ns**；arrival = 8.508（launch falling edge 5.000 + latency 3.508）
  + **4.322 ns** 数据径 = **12.830 ns**；slack = 12.852 − 12.830 = **+0.022 ns**。
- Hold（最差 `accelerator_shell.accel_cmd_desc_addr_o[8]$_DFFE_PP0P_/Q` →
  `litex_descriptor_engine.address_q[8]$_DFFE_PP0P_/D`）：
  arrival = 3.3692（clock latency）+ 0.3720（dfrtp Q）+ 0.1545（mux2_2）
  + 0.0001（wire）= **3.8958 ns**；required = 3.7239（clock latency）+ (−0.0305)
  （library hold）= **3.6934 ns**；slack = 3.8958 − 3.6934 = **+0.2024 ns**。
  与 `final_metrics.log` 的 WNS +0.021784 / hold +0.202363 一致
  （数字四舍五入到 ps）。

**PDN 修复记录与必须同时阅读的限制披露：**

1. **PDN VSS 孤立岛已修复（2026-12-16）**：修复前 ORFS `final_report.tcl` 在写出
   `6_final.v/.sdc/.def/.odb/.spef` 后于 VSS 连通检查报 **PSM-0069**，`6_report.json`
   仅 533 B 不完整；该修复前快照保留在 `../../work_phys/final_dfi2/` 与
   `final_dfi2/`（历史对照，不删除）。
   修复脚本 `../scripts/pdnfix_final.tcl` 作为 `PRE_FINAL_REPORT_TCL`
   在加载 `6_1_fill.odb` 后执行：
   - 删除 13 个仅用于布线阶段的宏区 met3 routing obstruction；
   - 在 VSS 上新增 met4 条带 `x=4807.58–4809.18 µm`、`y=1677.0–1687.0 µm`，
     把 `data_mem_quad2/quad3` 间 30.36 µm 通道内孤立的 VSS met4 短段
     （原 y=1686.16–1741.04 µm）桥接到下方已连 met5 VSS 主网的 VSS 段
     （y=1610.00–1681.20 µm）。
   修复后重跑 `do-6_report`（退出码 0，wall 7:46.93）：`6_report.json` 完整
   （4,016 B、73 键，errors=0/warnings=0），日志显示
   `[INFO PSM-0040] All shapes on net VDD are connected.` 与 VSS 同样通过，
   `Deleted 0 routing obstructions`；最终 `audit_platform_route.tcl` 输出
   `PLATFORM_AUDIT_MACROS macros=13 supply_ok=26 supply_bad=0 signals=5473 unrouted=0`、
   `PLATFORM_AUDIT_PDN net=VDD status=PASS`、`net=VSS status=PASS`、
   `PLATFORM_AUDIT_ANTENNA nets=0`、`PLATFORM_AUDIT_COMPLETE`。
2. 修复后 `6_final.odb/.def/.spef` 哈希更新（`6_final.v` 哈希
   `59b3d70f...` 与 `6_final.sdc` 哈希 `27c0ce33...` 均未变，信号布线/逻辑/
   时序未改）；独立 STA 与 hold 数值不变；新 SPEF 总电容 2,667.685174 pF
   （较修复前 +0.000016 pF），30 个 SAIF 功耗窗口重算结果与修复前一致。
   新哈希见 `versions.json` 与 `../../work_phys/final_dfi2_pdnfix/SHA256SUMS.final`。
3. 几何宏引脚审计脚本 `audit_macro_pins.py` 需要 `openroad -python`，本次本地
   OpenROAD 构建关闭了 Python 绑定，无法运行；已运行 Tcl 版
   `audit_platform_route.tcl`：13 宏、26/26 电源引脚连接、5,473/5,473 信号引脚
   有非空 wire、0 unrouted，宏观连通/布线存在性通过；逐几何接触审计未测/HOLD。
4. NanoChat 布线后门级复验、优化前布线后物理网表同条件提速对照仍为
   **未测/HOLD**（见第 4 节与 `06-physical-status.md`）。

## 2. 物理实现边界（与冻结包基线的差异，不能混用数字）

- 原始工作包（`D:\student-mini-v1-cpu-gpu\student-mini-v1-cpu-gpu`）未改动；冻结包
  CPU 顶层签核（setup +0.0648086 ns、hold +0.325232 ns、DRC0、天线0、37 宏）
  仅属于原固件/原网表/原宏边界，**没有继承**到本表。
- 本次是用户确认的方案 2：从重建 SoC 重新综合/布局布线。为降低 25 个
  ROM bank 硬宏方案的路由拥塞和内存/时间开销，把 25 个 ROM bank 逻辑并入
  顶层（扁平化为标准单元；13 个 SRAM 宏为黑盒）。因此宏数量为 **13** 而非
  冻结基线的 37，面积/线长/功耗也与冻结基线不是同一实现边界。
- SRAM 物理视图使用 ORFS 自带 `sky130_sram_1rw1r_128x256_8` 经 1 µm 栅格化
  OBS 的 `_raster_pdn.lef`（vdd/gnd 改为 met3 全宽条带）；布线阶段加了 13 个
  宏 met3 保守布线阻塞框以消除栅格 OBS 条纹间 DRC 遗留（`antfix1` 已验证阻塞后的
  DRT DRC0），最终 `pdnfix_final.tcl` 在写 final ODB 前删除这 13 个阻塞框。
  这是 LEF 抽象重建视图，不是原 OpenRAM 宏 GDS 的 LVS 等价版图。
- 为收敛 10 ns 时序，保持冻结流程的 DFI 输出寄存器边界（169 bit，1 cycle）
  与 3 路 read-valid alignment；DFI co-sim 1000 条记录的 payload
  （status/primitive/bits/selected）与原优化 RTL **0 差异**，但每记录周期
  有偏移（min −13、max +155、mean +37.288 cycles，`raw/opt1000_dfi_cosim/summary.json`）。
  因此门级重放用 DFI trace 的预期输出比对；物理网表逐周期数与纯 RTL 周期数
  不是同一口径。
- 本地工具链：ORFS `aabf2a39`，OpenROAD 干净构建 `90e29809`（关闭 Python/
  测试/LTO，含本地 spdlog/fmt v12 修复；无 Python 绑定），Yosys 0.52，
  Verilator 5.032；完整版本/输入 SHA 见 `versions.json`。

## 3. 优化后时序/物理收敛链（实测记录）

1. 重建网表 `merged_dfi` 合并 25 个预综合 ROM bank 与 CPU 顶层（77,043 std cells + 13 macros），
   6100×3600 die，density 0.15；floorplan/place/CTS/GRT 通过。
2. `detail_route_fresh.tcl`（4 线程，jemalloc）：0 DRC（`5_route_drc.rpt` 0 字节），
   线长 14,815,938 µm，初始终点天线 908 nets/1,061 pins。
3. 天线修复轮次（`antenna_round.tcl` + 独立 OpenROAD 进程，DRC0 才接收）：
   round1 908→75（1,624 diodes）、round2 75→16、round3 16→6、round4 6→5、
   round5 5→2、round6 2→2（默认/jumper/diode/upsize 均 2，split 8，停滞）；
   `antfix1` 对 2 个长 met5 违例负载插 buf_8 后天线 0；
   之后 `post_route_eco` pass1 及手工时序 ECO 期间重新布线产生天线违例，
   round7 24→6、round8 6→1、round9 1→1（时钟网 `clknet_leaf_6_sys_clk`），
   `antfix2` 将时钟延迟缓冲改为 buf_16 后 `check_antennas=0`；
   后续 `tfix8` 重新布线产生 1 个违例，`antfix3`→`antfix4`→`antfix5`→`antfix6`
   用逐级缓冲/最终一个 diode 修复后，最终 `antfix6`：**DRC 0、天线 0**。
4. 时序修复（从 `eco1` 数据库开始，独立脚本逐步验证，非修改 RTL）：
   - `tfix1`：`_16445_`/`net29316` 插缓冲链、`builder_grant` 插 buf16：
     WNS −0.631→−0.192 ns；
   - `tfix2`：换 `_26803_/_26804_/wire43423/_2958_` 及 `net27877` 三级缓冲：
     WNS −0.192→−0.167 ns；
   - `tfix4`（从 tfix2）：大负载缓冲换大驱动 + `data_mem_quad0/clk0` 插
     `clkdlybuf4s25_1`：WNS −0.167→−0.053 ns，hold −0.019 ns；
   - `tfix5`：时钟缓冲换 `clkdlybuf4s15_1`、`_34684_` mux2_8→mux2_4、
     `_26794_ nor4_4` 替换为 `nor2_4+nor2_4+and2_4` 等价复合门：
     WNS −0.053→−0.016 ns，hold +0.084 ns；
   - `tfix6`：`_26801_` mux2i_4、`_26815_ nor4_4` 同样复合化：WNS +0.0027 ns；
   - `antfix2` 后 `tfix8`：`place39837/39842/38466/29905/27940` 及
     `_3338_/_3334_` 驱动调整：WNS +0.0223 ns、hold +0.202 ns、DRC0；
   - `antfix3..6` 仅修天线/局部网络，最终 `antfix6` 独立 STA：
     **WNS +0.021784 ns、TNS 0、hold +0.202363 ns、DRC0、天线0**。
5. PDN 修复与最终签核：`pdnfix_final.tcl`（`PRE_FINAL_REPORT_TCL`）删除 13 个
   met3 obstruction 并增加 met4 VSS 桥接条带（x=4807.58–4809.18 µm，
   y=1677.0–1687.0 µm）；`do-6_report`（wall 7:46.93）完整通过，VDD/VSS 均
   PSM-0040，`audit_platform_route.tcl` 的 VDD/VSS 均 PASS、天线 0，独立 STA
   setup +0.021784 ns / hold +0.202363 ns 不变。

原始中间数据库与日志保留在 WSL `results/.../hierflat_dfi2/` 与
`reports/.../hierflat_dfi2/`（`tfix1..8`、`antfix1..6`、`5_2_route.before-*` 等）；
修复前最终快照保留在 `../../work_phys/final_dfi2/` 与 `final_dfi2/`。

## 4. 门级复验（最终 6_final.v）

- **布线前门级对照**（`merged_dfi.v`，DFI trace，Verilator 5.032）：
  完整 trace **90,682,397 cycles，checked 90,682,396，0 mismatch**
  （wall 1:04:37，`raw/opt1000_dfi_cosim/` 之外保存在
  `../../work_phys/final_dfi2/`/WSL `work_gate/verilator_pre_report.json`）。
- **最终 6_final.v 编译**：gatesim program 108,883 nets、98,244 elements、
  7,168 flops、13 macros、88,825 instances、0 undriven；Verilator 模型 247 种 cell、
  140-bit 输入/180-bit 输出，短 trace **30,000 cycles / 0 mismatch**。
- **最终 6_final.v 全量 1000 题重放**：**90,682,397 cycles，checked
  90,682,396，mismatched_cycles=0，first_mismatch_cycle=-1，events 1,297,551**
  （WI=140/ WO=180；wall 1:22:28，max RSS 7,932 KB；`verilator_final_report.json`、
  `verilator_final.time`；30 个窗口 state 在 `work_gate/states_dfi/`）。
  布线前 `merged_dfi` 门级模型同 trace 也是 0 mismatch（elapsed 1:04:37）。
  这说明优化后固件在最终布线后网表上的 1000 条 DFI 输出逐周期与 DFI trace
  完全一致；逐记录周期数口径见第 2 节 DFI 边界披露。
- **最终 6_final.v gatesim 30 个 SAIF 功率窗口**：30/30 窗口全部通过，
  **每窗 checked_cycles = 窗口周期数，mismatched_cycles=0**；
  P1 10 窗 13,124–13,799 cycles、P2 10 窗 12,932–13,752 cycles、
  P3 10 窗 20,266–21,138 cycles；SAIF 注释 318,517/324,500 pins
  （**98.156%**，未注释 5,983 个为 antenna diode 的 DIODE pin）；0 mismatch。
  证据 `work_gate/dfi_gate_out/gatesim_windows.json`、`run_gate_windows.log`。
- **NanoChat 布线后门级复验**：**未测/HOLD**。物理网表 ROM 是 opt1000 的
  10,882-word BIOS 镜像，不含 NanoChat 代码；NanoChat 结果来自重建 RTL 同题
  （token `[23,52,109,4]`，会话 4,816,724→3,695,186 cycles，+23.3%），
  不能把 RTL Nano 结果冒充门级复验。

## 5. 功耗、能耗与面积代价

- 最终 6_final.odb + 6_final.spef + 30 个门级 SAIF 窗口（最终 6_final.v
  gatesim 生成；OpenROAD `report_power -format json`，1.8V/25°C/10 ns）：

| 算子（10 窗均值） | 总功耗 (mW) | 动态 (mW) | 漏电 (mW) | 每窗能量 (µJ) | 单窗范围 cycles |
|---|---:|---:|---:|---:|---:|
| P1 | 158.040 | 157.522 | 0.519 | 21.214 | 13,124–13,799 |
| P2 | 159.890 | 159.371 | 0.519 | 21.226 | 12,932–13,752 |
| P3 | 174.476 | 173.957 | 0.519 | 35.786 | 20,266–21,138 |

  最小注释覆盖率 98.156%。P3 seed1 单窗：175.478 mW（internal 76.4 mW、
  switching 98.6 mW、leakage 0.519 mW；报告组 Clock 58.0 mW、Combinational
  82.7 mW、Sequential 34.2 mW、Macro 0.519 mW 漏电），持续 204.71 µs，
  能量 35.92 µJ。
- **PDN 修复后重算确认**：已用修复后 `6_final.odb/sdc/spef`（新 SPEF 总电容
  2,667.685174 pF，较修复前 +0.000016 pF）对同一 30 个门级 SAIF 窗口重跑
  `run_gate_power_flat.py`；P1/P2/P3 均值与修复前一致（P2 仅
  7×10⁻⁷ mW 量级显示差异，来自 SPEF 末位变化），结果写于新
  `evidence/final_dfi2_pdnfix/power_summary.json`。
- **重要披露**：SRAM 宏 liberty 的 `internal_power` 组（6 组）在
  `run_gate_power_flat.py` 中被剔除，**宏泄漏与引脚电容保留，宏内部动态功耗
  未计入上表**（`power_summary.json` 的 `macro_power_note`）；因此上表是门级
  标准单元/时钟/互连动态 + 全网漏电的实测值，不包含 SRAM 内部动态功耗。
  向量无关 `report_power`（`final_metrics.log`）总 0.563 W，其中宏内部 0.466 W
  （基于 liberty 默认活动/库内部功耗，不是工作负载实测），仅作对照，不能替代
  SAIF 窗口功耗。
- 面积/单元代价已在第 1 节和 `final_metrics.json` 列出；与冻结包原 CPU 顶层
  8.915 mm² 不能直接比较（37 宏硬边界 vs 13 宏扁平重建；原宏 GDS/LEF 不同）。

## 6. B1 模型与仿真对照（手算 vs 工具）

### B1.1 关键路径逻辑努力逐级估算 vs STA

取最终最差 setup 路径（`tag_mem.0.0.storage.storage/dout1[94]` →
`VexRiscv.dBus_cmd_payload_address[22]$_DFFE_PP_/DE`，slack +0.0218 ns）
第 11–22 级的 12 个单元。逻辑努力模型：`d_i ≈ τ (g_i h_i + p_i)`，
取 τ=20 ps；`h_i = C_load/C_in`，`C_load` 取自 STA 报告输出节点 Cap 列
（含 wire+pin），`C_in` 取自 sky130_fd_sc_hd tt 1.8V 25°C liberty 对应输入引脚；
g/p 取经典逻辑努力近似（缓冲器 g=1,p=2；反相器 1,1；nand2 4/3,2；nand4 2,4；
a21oi/o21ai 2,2.5 等）。STA 逐级 cell delay 取路径报告输出行列，wire delay
取下一级输入引脚行列。

| 级 | 单元 | 输入脚 | C_in (pF) | C_load (pF) | h | g | p | LE 估算 (ns) | STA cell (ns) | STA wire (ns) |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 11 | buf_12 | A | 0.009187 | 0.020 | 2.18 | 1 | 2 | 0.084 | 0.155 | 0.000 |
| 12 | buf_16 | A | 0.013639 | 0.058 | 4.25 | 1 | 2 | 0.125 | 0.139 | 0.001 |
| 13 | a21oi_4 | A1 | 0.008571 | 0.017 | 1.98 | 2 | 2.5 | 0.129 | 0.172 | 0.004 |
| 14 | buf_12 | A | 0.009187 | 0.124 | 13.50 | 1 | 2 | 0.310 | 0.223 | 0.001 |
| 15 | buf_16 | A | 0.013639 | 0.203 | 14.88 | 1 | 2 | 0.338 | 0.230 | 0.007 |
| 16 | o21ai_4 | B1 | 0.008692 | 0.017 | 1.96 | 2 | 2.5 | 0.128 | 0.116 | 0.050 |
| 17 | nand2_8 | A | 0.016933 | 0.015 | 0.89 | 4/3 | 2 | 0.064 | 0.087 | 0.001 |
| 18 | buf_16 | A | 0.013639 | 0.164 | 12.02 | 1 | 2 | 0.280 | 0.178 | 0.000 |
| 19 | buf_16 | A | 0.013639 | 0.246 | 18.04 | 1 | 2 | 0.401 | 0.278 | 0.077 |
| 20 | buf_16 | A | 0.013639 | 0.237 | 17.38 | 1 | 2 | 0.388 | 0.285 | 0.043 |
| 21 | buf_12 | A | 0.009187 | 0.020 | 2.18 | 1 | 2 | 0.084 | 0.148 | 0.034 |
| 22 | buf_12 | A | 0.009187 | 0.030 | 3.27 | 1 | 2 | 0.105 | 0.104 | 0.001 |
| **合计** | | | | | | | | **2.435** | **2.115** | **0.219** |

STA 合计（cell+wire）= **2.334 ns**，逻辑努力估算 **2.435 ns**，偏差
**+0.101 ns（+4.3%）**；分级偏差来源见 B1.4。

### B1.2 长连线 Elmore 手算 vs 抽取连线延时

取最终 SPEF 网 `net28737`（驱动 `place28738/X` buf_16 → 负载
`place28736/A` buf_16，STA 该输入脚 wire delay=0.077 ns）：
SPEF `*D_NET` 总电容 **0.144403 pF**（其中 grounded 电容 0.04166 pF，
耦合电容 0.10274 pF），RES 树 23 段。按 SPEF CAP/RES 网络以
`T_E = Σ_k R_k · C_down,k` 计算到 `*134082:A`（place28736/A）的 Elmore 延时：
- 仅 grounded 电容：18.6 ps；
- 将每个耦合电容 50% 分到两端节点：**45.1 ps**。

与 STA 抽取 wire delay **77 ps** 相比，半耦合 Elmore 低估 31.9 ps（−41.4%），
grounded-only 低估 58.4 ps（−75.8%）。原因：SPEF 耦合电容占比 71%，
STA 采用含 Miller/串扰等效的耦合处理与驱动端非线性输出电阻/输入 slew；
手算 Elmore 仅用线性集中 RC 近似，低估了耦合线和驱动电阻对延时的贡献。

### B1.3 功耗手算 αCV²f vs 功耗报告

翻转率来源：最终 6_final.v gatesim 的 SAIF 窗口（`window_toggles` 为窗口内全部
net 的逻辑翻转总次数，含 0→1 与 1→0）；电容来自最终 6_final.spef 的
`*D_NET` 总电容之和（90,843 条有寄生网，**2,667.685174 pF**，较 PDN 修复前
+0.000016 pF）；V=1.8 V，f=100 MHz；取 P3 seed1 窗口（20,471 cycles、
316,323,318 toggles、108,883 gatesim nets）：

- 平均每 net 每 cycle 翻转次数 = 316,323,318 / (108,883 × 20,471) = **0.1419**，
  折合 0→1 活动因子 α ≈ **0.0710**；
- `P_sw,hand = α C V² f = 0.0710 × 2.66769e-9 × 1.8² × 1e8 = 61.3 mW`；
- 同一窗口 OpenROAD 报告：**switching 98.6 mW，internal 76.4 mW，
  leakage 0.519 mW，total 175.5 mW**（P1/P2 seed1 的 α 分别为 0.0588/0.0630，
  手算 switching 50.8/54.4 mW，报告 switching 80.5/87.0 mW）。

手算 αCV²f 覆盖了报告 switching 的 62.2%（低估 37.3 mW，−37.8%），累计覆盖
总功耗 34.9%。差异原因（B1.4）：(a) 全局平均 α 把高活动/大电容时钟网
（报告 Clock 组 58.0 mW，其中 switching 27.6 mW，时钟每周期翻转接近 2 次）
与普通网混在一起，均匀 α 低估时钟网贡献；(b) SPEF 总电容把耦合电容按一次
计入，OpenSTA 功耗对耦合/Miller 与引脚内部功耗处理不同；(c) 单元 internal
76.4 mW 与漏电不属于 αCV²f 的净电容充放电项。若只按 90,843 条有 SPEF 的网
归一化，α=0.0850、手算 switching=73.5 mW（覆盖报告 74.5%，仍低估 25.5%），
与时钟/耦合解释一致。上表 30 窗均值的全部门级动态+漏电数字来自实际 SAIF，
宏内部动态未计（披露见第 5 节）。

### B1.4 偏差解释（数字汇总）

- B1.1：LE 总偏差 +4.3%。大负载缓冲级（14/15/18/19/20）LE 估算偏高 15%–58%，
  因为这些单元输出大电容/长线且 lib 延迟表同时受输入 slew、输出 slew 影响，
  固定 g/p 与 τ 不能逐级贴合；小负载/慢 slew 级（11/21/22）LE 偏低（−23%～−43%），
  因为前级长线造成的输入 slew 0.11–0.26 ns 未进入理想阶跃 LE 模型。
  整段总和互相抵消到 +4.3%。
- B1.2：Elmore 半耦合 45.1 ps vs STA 77 ps（−41.4%）；耦合电容 0.1027 pF
  占总电容 0.1444 pF 的 71%，线性半耦合分配不足以表达 Miller/串扰和驱动 slew，
  且 STA 的 wire delay 还含接收端等效输入加载。
- B1.3 的偏差与修正见下节（由最终门级 SAIF 功耗报告回填）。

## 7. 证据文件

- 修复后最终物理报告/日志：`../../work_phys/final_dfi2_pdnfix/`（6_final.v/.sdc/
  .def/.odb/.spef、final_metrics.log/json、final_hold_path.log、audit_route.log、
  logs/6_report.json/log（完整）、reports/、power_summary.json、
  SHA256SUMS.final 等）；小证据在 `final_dfi2_pdnfix/`。
- 修复前快照（仅历史对照，不删除）：`../../work_phys/final_dfi2/`、`final_dfi2/`
  （含 533 B 旧 `logs/6_report.json`、旧 `audit_route.log`、旧 `test_pdn_clean.log`）。
- 修复脚本与预检脚本：`../scripts/pdnfix_final.tcl`、
  `run_pdnfix_6report.sh`、`run_pdnfix_validate.sh`、`run_power_pdnfix.sh`、
  `collect_final_metrics_pdnfix.py`、`b1_3_calc_pdnfix.py`，以及
  `work_scripts/pdnfix_test.tcl`、`check_bridge_region.py`（副本在
  `final_dfi2_pdnfix/scripts/`）。
- 原始 DRC/天线报告：`reports/5_route_drc.rpt`（0 字节）、`reports/drt_antennas.log`
  （0 字节）；布线/ECO/天线日志在 WSL `work_phys/{tfix*,antfix*,antenna_dfi2*}`。
- 元数据/哈希：`versions.json`、`SHA256SUMS`。
