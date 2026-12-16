# 物理后端重签核状态（2026-12-16 PDN 修复后最终更新）

> 修复后最终物理/门级/功耗详细数据、复现链与限制见 **`07-physical-final.md`**、
> `final_dfi2_pdnfix/` 与 `../../work_phys/final_dfi2_pdnfix/`。修复前快照保留在
> `final_dfi2/` 与 `../../work_phys/final_dfi2/`，仅作历史证据，不再作为最终签核结论。

## 1. 冻结包基线（只属于原实现，不能继承）

- 原包 CPU 顶层：10 ns，setup WNS **+0.0648086 ns**，hold WNS **+0.325232 ns**，
  DRC 0，天线 0；37 个宏、74/74 电源引脚、2,134/2,154 宏信号引脚几何接触
  （`../student-mini-v1-cpu-gpu/physical/cpu/top/completion.json`）。
- 25 个 ROM bank 硬化分块各自通过。
- 优化后固件 ROM 为 10,882 words（重建基线 10,440；冻结原镜像 12,558），
  且原包缺少 25-bank 映射边界、顶层综合输入和完整构建目录；因此不能把冻结
  基线数字贴到优化后版本上。

## 2. 优化后方案 2（从重建 SoC 从零物理实现）最终状态

**已实测完成（最终变体 `hierflat_dfi2`，10 ns，tt 25°C 1.8V）：**

| 项目 | 结果 | 证据 |
|---|---|---|
| Setup WNS/TNS | **+0.021784 ns / 0.0** | `../../work_phys/final_dfi2_pdnfix/final_metrics.log`、`final_metrics.json` |
| Hold WNS | **+0.202363 ns** | 同上、`final_hold_path.log` |
| DRC | **0**（`5_route_drc.rpt` 0 字节） | `final_dfi2_pdnfix/reports/5_route_drc.rpt` |
| 天线 | **0**（`drt_antennas.log` 0 字节，`check_antennas=0`） | `final_dfi2_pdnfix/reports/drt_antennas.log`、`audit_route.log` |
| PDN/电源网 | **VDD PASS / VSS PASS**（PSM-0040；VDD worst IR drop 0.0224112 V/1.25%，VSS worst IR drop 0.0229665 V/1.28%）；13 个仅布线 obstruction 已删除 | `final_dfi2_pdnfix/audit_route.log`、`logs/6_report.json`、`logs/6_report.log` |
| ORFS 6_report | **完整生成**（73 项指标，errors=0，warnings=0） | `final_dfi2_pdnfix/logs/6_report.json`、`logs/6_report.log` |
| 宏/引脚连线 | 13 macro、26/26 电源连接、5,473 信号引脚、0 unrouted | `final_dfi2_pdnfix/audit_route.log` |
| 面积 | 10,409,348 µm²（10.409 mm²）设计面积（13 宏 9.387 mm² + 逻辑等 1.022 mm²）；fill 1,405,575 个/11.015 mm² | `final_metrics.log` |
| 门级 1000 题 | 最终 `6_final.v`（PDN 修复前后 SHA 同为 `59b3d70f...`）全量 DFI trace 90,682,397 cycles 重放、0 mismatch（布线前 `merged_dfi` 同 trace 也 0 mismatch）；详见 `07-physical-final.md` | `../../work_phys/final_dfi2_pdnfix/verilator_final_report.json`、WSL `work_gate/verilator_final_report.json` |
| 门级功耗/能耗 | 30 个 SAIF 窗口经最终 6_final.v gatesim + OpenROAD `report_power` 实测，并已针对修复后 ODB/SPEF 重算（结果一致）；详见 `07-physical-final.md` | `final_dfi2_pdnfix/power_summary.json`、`work_gate/dfi_gate_out/` |

**PDN 修复记录：** 修复脚本 `../scripts/pdnfix_final.tcl` 在 ORFS final
阶段加载 `6_1_fill.odb` 后执行（`PRE_FINAL_REPORT_TCL`）：删除 13 个仅用于布线的
met3 macro-hull routing obstruction，并在 VSS 上新增 met4 条带
`x=4807.58–4809.18 µm, y=1677.0–1687.0 µm`，把 `data_mem_quad2/quad3` 间
30.36 µm 通道内孤立的 VSS met4 短段（原 y=1686.16–1741.04 µm）接到下方已连
met5 VSS 主网的 VSS 段（y=1610.00–1681.20 µm）。修复后 `6_report` 完整通过，
`audit_platform_route.tcl` 输出 VDD/VSS 均 PASS、天线 0。修复前快照保存在
`final_dfi2/`（含 533 B 旧 6_report.json 与旧审计日志），不删除。

**未完成/限制（不冒充 PASS）：**

1. **几何宏引脚审计未运行**：`audit_macro_pins.py` 需要 `openroad -python`，
   本地干净构建无 Python 绑定；只跑了 Tcl `audit_platform_route.tcl` 的
   非空 wire/unrouted 检查（13 宏、26/26 电源连接、5,473 信号引脚 0 unrouted）。
2. **NanoChat 布线后门级复验未测/HOLD**：物理网表 ROM 是 opt1000 的
   10,882-word BIOS，不含 NanoChat 代码；NanoChat 结果仅来自重建 RTL。
3. **物理实现边界不同**：方案 2 重建的 VexRiscv profile 与冻结包不同
   （`f74417c8...` vs `1ee38dc4...`）；25 个 ROM bank 扁平化进顶层（13 个
   SRAM 宏黑盒 vs 冻结 37 宏）；SRAM 物理视图为 1 µm 栅格化 OBS 的
   `_raster_pdn.lef`（13 个 met3 阻塞框用于布线阶段，已在最终 ODB/final hook
   中删除），不是原宏 GDS 的 LVS 等价版图。冻结基线数字仍只属于冻结包。
4. **DFI 输出寄存器边界**：保留原流程的 169-bit / 1-cycle DFI output cut 与
   3 路 read alignment；DFI co-sim 1000 条 payload 0 差异，但逐记录周期偏移
   min −13 / max +155 / mean +37.288 cycles（`raw/opt1000_dfi_cosim/summary.json`）。
5. **布线后网表相对基线的提速**：未另建优化前物理网表做同条件门级对照，
   因此只有优化后物理网表的正确性/时序/DRC/天线/PDN/功耗实测与 RTL 前后提速，
   不能声称已实测“布线后网表提速”。

## 3. 物理流程、收敛与复现

- 工具：ORFS `aabf2a39`，OpenROAD 干净构建 `90e29809`（`/home/soclab/.local/bin/openroad`，
  无 Python 绑定），Yosys 0.52，Verilator 5.032；详见 `versions.json`。
- 物理树：6100×3600 die，density 0.15；`detail_route_fresh.tcl`（4 线程，
  jemalloc）初始 0 DRC 但天线 908 nets；经 antenna rounds 1–9、`antfix1..6`、
  `tfix1..8`（时序/保持/天线局部 ECO，不修改 RTL/时钟 10 ns）后最终
  `antfix6`：DRC 0、天线 0、setup +0.021784 ns、hold +0.202363 ns。
- 最终阶段修复：`do-6_report` 通过 `PRE_FINAL_REPORT_TCL=work/scripts/pdnfix_final.tcl`
  重跑（wall 7:46.93），生成完整 `6_report.json`（4,016 B，73 键）、新
  `6_final.odb/.def/.spef`（`6_final.v`、`6_final.sdc` 哈希不变）和全 PASS 审计。
- 关键产物：大产物复制到 `../../work_phys/final_dfi2_pdnfix/`（`6_final.*`、
  `final_metrics.log/json`、`final_hold_path.log`、`audit_route.log`、
  `logs/6_report.json/log`、`reports/5_route_drc.rpt`、`reports/drt_antennas.log`、
  `power_summary.json`、`SHA256SUMS.final` 等）；小证据在 `final_dfi2_pdnfix/`；
  原始 WSL 路径见 `07-physical-final.md`。原始工作包未修改。
