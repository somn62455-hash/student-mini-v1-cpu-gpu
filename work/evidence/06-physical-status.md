# 物理后端重签核状态（2026-12-16 最终更新）

> 最终物理/门级/功耗详细数据、复现链与限制见 **`07-physical-final.md`** 及
> `../work_phys/final_dfi2/`。本文件只保留状态摘要，避免与旧版 HOLD 叙述混淆。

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
| Setup WNS/TNS | **+0.021784 ns / 0.0** | `../work_phys/final_dfi2/final_metrics.log`、`final_metrics.json` |
| Hold WNS | **+0.202363 ns** | 同上 |
| DRC | **0**（报告 0 字节） | `reports/5_route_drc.rpt`、`../work_phys/final_dfi2/reports/5_route_drc.rpt` |
| 天线 | **0**（报告 0 字节，`check_antennas=0`） | `reports/drt_antennas.log`、`audit_route.log` |
| 宏/引脚连线 | 13 macro、26/26 电源连接、5,473 信号引脚、0 unrouted | `audit_route.log` |
| 面积 | 10,409,348 µm²（10.409 mm²）设计面积（13 宏 9.387 mm² + 逻辑等 1.022 mm²）；fill 1,405,575 个/11.015 mm² | `final_metrics.log` |
| 门级 1000 题 | 最终 `6_final.v` 全量 DFI trace 90,682,397 cycles 重放、0 mismatch（布线前 `merged_dfi` 同 trace 也 0 mismatch）；详见 `07-physical-final.md` | `../work_phys/final_dfi2/`、WSL `work_gate/verilator_final_report.json` |
| 门级功耗/能耗 | 30 个 SAIF 窗口经最终 6_final.v gatesim + OpenROAD `report_power` 实测；详见 `07-physical-final.md` | `../work_phys/final_dfi2/`、`work_gate/dfi_gate_out/` |

**未完成/限制（不冒充 PASS）：**

1. **PDN 物理连通的 VSS 审计 FAIL / HOLD**：ORFS `final_report.tcl` 在生成
   `6_final.v/.sdc/.def/.odb/.spef` 后，于 IR-drop 连通检查报
   **PSM-0069（VSS）** 中止，`logs/6_report.json` 只是 533 字节不完整文件；
   最终时序/面积来自独立复算。VSS 失败位置在 `data_mem_quad2` 与
   `data_mem_quad3` 之间 30.36 µm 宏间通道（x≈4794.6–4820.8，y≈1686–1741 µm）：
   该通道内标准单元/tap/filler 的 VSS 行条带没有 met4 VSS 条带接入，形成
   孤立 VSS 岛（216 个 filler 及 tap/逻辑 VGND 警告；删除仅用于布线的 13 个
   obstructions 后 VDD 检查通过，VSS 仍 PSM-0069）。未修复；完整平台电源网
   审计应记 **FAIL/HOLD**。D.2 清单明文三项（时序裕量≥0、DRC=0、天线=0）
   已实测满足，但平台 `audit_platform_route.tcl` 的 PDN 项为 FAIL。
2. **几何宏引脚审计未运行**：`audit_macro_pins.py` 需要 `openroad -python`，
   本地干净构建无 Python 绑定；只跑了 Tcl `audit_platform_route.tcl` 的
   非空 wire/unrouted 检查。
3. **NanoChat 布线后门级复验未测/HOLD**：物理网表 ROM 是 opt1000 的
   10,882-word BIOS，不含 NanoChat 代码；NanoChat 结果仅来自重建 RTL。
4. **物理实现边界不同**：方案 2 重建的 VexRiscv profile 与冻结包不同
   （`f74417c8...` vs `1ee38dc4...`）；25 个 ROM bank 扁平化进顶层（13 个
   SRAM 宏黑盒 vs 冻结 37 宏）；SRAM 物理视图为 1 µm 栅格化 OBS 的
   `_raster_pdn.lef` 加 13 个 met3 保守阻塞框，不是原宏 GDS 的 LVS 等价版图。
   冻结基线数字仍只属于冻结包。
5. **DFI 输出寄存器边界**：保留原流程的 169-bit / 1-cycle DFI output cut 与
   3 路 read alignment；DFI co-sim 1000 条 payload 0 差异，但逐记录周期偏移
   min −13 / max +155 / mean +37.288 cycles（`raw/opt1000_dfi_cosim/summary.json`）。
6. **布线后网表相对基线的提速**：未另建优化前物理网表做同条件门级对照，
   因此只有优化后物理网表的正确性/时序/DRC/天线/功耗实测与 RTL 前后提速，
   不能声称已实测“布线后网表提速”。

## 3. 物理流程、收敛与复现

- 工具：ORFS `aabf2a39`，OpenROAD 干净构建 `90e29809`（`/home/soclab/.local/bin/openroad`，
  无 Python 绑定），Yosys 0.52，Verilator 5.032；详见 `versions.json`。
- 物理树：6100×3600 die，density 0.15；`detail_route_fresh.tcl`（4 线程，
  jemalloc）初始 0 DRC 但天线 908 nets；经 antenna rounds 1–9、`antfix1..6`、
  `tfix1..8`（时序/保持/天线局部 ECO，不修改 RTL/时钟 10 ns）后最终
  `antfix6`：DRC 0、天线 0、setup +0.021784 ns、hold +0.202363 ns。
- 关键产物已复制到 `../work_phys/final_dfi2/`：`6_final.v/.sdc/.def/.odb/.spef`、
  `final_metrics.log/json`、`final_selected_paths.log`、`audit_route.log`、
  `test_pdn_clean.log`、`finish.log`、`reports/`、`logs/`；原始 WSL 路径见
  `07-physical-final.md`。原始工作包未修改。
