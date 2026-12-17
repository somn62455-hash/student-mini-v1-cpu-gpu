# gpup3-r1：GPU P3 算子优化与物理签核复核证据包

本目录是 `student-mini-v1-cpu-gpu` 基线上针对 **GPU P3 算子与 GPU 物理后端签核**的优化证据包（项目范围 **GPU-only**；CPU 优化、CPU 门级、CPU Nano 不在范围内）。候选名为 `GPU-P3-R1-pow2-fastpath`，只修改了软件内核源码 `integration/vortex/platform_full.cu`；Vortex 硬件、冻结物理网表、DEF/SPEF/SDC 和分区均未改动。说明：GPU P3/P1/P2 的 1000 RTL/2000 门级记录使用重建边界 `01_design/boundary_icache3`；Nano 路径使用按包内时序切分脚本重建的匹配边界 `01_design/boundary_final_cut`（57-cycle sign-cut FDIV/FSQRT + 3-cycle signed33 multiplier + hold-idle RAM wrapper + 3-stage icache），且新边界对 GPU P3 ordinal 660 复现出完全相同的周期/输出/端口轨迹字节（`04_gate/matched_boundary_control.json`）。

## 结果速览

- GPU RTL 正确性：候选 1000/1000 PASS，逐位等于冻结 golden。
- GPU P3 收益（330 条）：几何平均 **1.897×**，总周期 98,464,821 → 43,653,220，无 >5% 回退。
- 全 1000 题几何平均：**1.270×**（P1 1.029×、P2 1.055× 为附带收益）。
- 消融：仅内联 1.003×，仅 2 的幂快速路径 1.902×，完整候选 1.897×；收益来自快速路径，强制内联无收益。
- 布线后门级回放：P3-MINI-01 seeds 1–10（每 seed 基线与候选各 1 条，共 20 条）全部 0 不一致、0 races；基线检查 2,148,886 周期、候选 1,030,036 周期，周期比约 0.479。
- 物理签核（复用并复核）：全芯片 STA setup WNS +0.090 ns、hold WNS +0.178 ns、TNS 0；顶层+四块 DRC 0、天线 0；硬件身份逐项一致；块实例面积 15.98877 mm²（不变）。
- 功耗/能耗（P3-MINI-01 seeds 1–10，布线后网表+SPEF+SAIF）：基线均值 1262.535 mW / 2.7130 mJ；候选均值 1263.956 mW（+0.113%）/ **1.3019 mJ（−52.01%）**；每 seed 1,485,139 引脚标注、0 未标注。
- GPU NanoChat 匹配 RTL 会话（12 冻结题 81 token + 开放题）：基线与候选 token 全部逐位等于 golden，候选/基线 hidden/logits 全同；整次会话 E2E 总周期 146,399,331 → 147,171,894（候选 **慢 0.525%**），TTFT 均值 5,346,332 → 5,379,996（慢 0.630%），TPOT 均值 1,159,910 → 1,164,888 周期/token（慢 0.429%）。D.4 实测未变快，按 0 分，代价如实报告；开放题“根号5等于几？”输出 `我无法获知实时天气。`（答非所问，未编造事实）。
- **Nano 布线后网表 token 复现（A3.5）**：在匹配边界下 13/13 候选 RTL 会话 token 与 golden 一致；冻结布线后网表用 `gatesim_fast_macrofix` 完整回放 3 个代表会话（`你好呀` 7,418,871 周期、`嗨` 5,959,337 周期、`早上好` 7,405,487 周期），全部 0 不一致、0 races，token 与 RTL/golden 相同（`07_nano/nano_gate_summary.json`、`07_nano/gate_sessions_matched/`）。旧 17-cycle 边界失败已定位为映射 RTL 与冻结网表 FDIV 结构不一致及旧引擎宏读写顺序问题，详见 `07_nano/diagnostics/root_cause.json` 与报告 A3.5。

## 目录

```
00_baseline_freeze/   基线事实、verify_release 原始输出、环境版本
01_design/            候选 patch、boundary/boundary_icache3（GPU 记录）、boundary_final_cut（Nano 匹配边界）、逻辑计划与映射日志
03_rtl/               candidate_full（1000 条 RTL 记录）、varA/varB 消融、ablation_summary.json
04_gate/              gatesim 程序 summary、基线/候选门级回放与 window.saif、gate_replay_summary.json
05_physical_signoff/  物理签核复核 JSON、源码树 diff
06_power/             OpenSTA 脚本、宏 Liberty、逐 seed 功耗报告与 power_summary_10seed.json
07_nano/              NanoChat RTL 测量协议、nano_summary.json、逐次结果与 transcript、gate_sessions_matched 门级证据、旧边界归档与失败诊断、开放题输入镜像
07_verify/            独立 RTL 校验输出
08_report/            report.md（含 B1 手算、C 部分、D 部分、未完成清单）
09_notes/             design_note.md
10_scripts/           可复跑的辅助脚本与 verify_all.py
MANIFEST.sha256      包内全部文件 SHA-256
```

## 校验

```bash
# 在解压目录的 10_scripts 下运行（仅需 Python 3 标准库）
python3 10_scripts/verify_all.py
```

它核对 MANIFEST、1000 条 RTL 记录的逐位 golden 与提速汇总、门级回放摘要与 gatesim.json、功耗汇总与 power.json、消融汇总、Nano RTL 汇总与 transcript SHA、匹配边界与 Nano 门级回放摘要、物理签核和基线 verify_release 输出的一致性。

## 完成情况与覆盖边界（如实列明）

- GPU P3 门级全量完成：330 题 × 基线/候选 = **660/660 条**全部 0 不一致、0 races（基线检查 99,569,330 周期、候选 44,766,500 周期，窗口周期比 0.4496，见 `04_gate/p3_gate_full_summary.json`）。
- GPU 门级全量完成：GPU 1000 题 × 基线/候选 = **2000/2000 条**全部 0 不一致、0 races（基线检查 182,766,672 周期、候选 124,024,840 周期，窗口周期比 0.6786；P3 0.4496、P2 0.9389、P1 0.9690，见 `04_gate/gpu_gate_full_summary.json`、`04_gate/gate_progress.json`）。P1/P2 端口轨迹 1000/1000 全部就绪（候选轨迹 teardown 崩溃的 44 条已重新生成并通过 `complete=true` 检查）。`gatesim_fast` 经字节级等价验证（完整 770 回放 94.48 s → 11.05 s，JSON/SAIF 字节一致；`04_gate/gate_engine_equivalence.json`）；P1/P2 使用 `--discard-saif` 只保留 gatesim.json/gatesim.log（冻结 660–669 的 20 条 SAIF 保留），运行手册见 `09_notes/gate_runbook.md`。
- **A3.5 GPU Nano 布线后网表 token 复现已完成（代表会话）**：早期“你好呀”失败已定位并修复验证链问题：① 旧 `gatesim` 引擎同沿宏读写先写后读，导致 cycle 91701 的 `0xbaadf00d` poison，修正引擎 `gatesim_fast_macrofix` 后旧边界首个外部分歧推到 cycle 123372；② 旧 `boundary_icache3` 使用上游 17-cycle FDIV/FSQRT，与冻结网表的 57-cycle sign-cut FDIV/FSQRT 不一致（内部 FPU 在 RTL cyc 28007 / gate k 28008 已分叉），不是候选内核问题。按包内时序切分脚本重建匹配边界 `01_design/boundary_final_cut` 后，13/13 候选 RTL 会话 token 全对，冻结网表用 `gatesim_fast_macrofix` 完整回放 `你好呀`、`嗨`、`早上好` 3 个代表会话全部 0 不一致、0 races（`07_nano/nano_gate_summary.json`、`07_nano/gate_sessions_matched/`）；其余 10 题已完成 RTL token 检验、未全部跑门级回放；旧失败证据保留在 `07_nano/gate_hello_summary.json`、`07_nano/gate_hello_results/`、`07_nano/gate_hello_fixed/`。GPU 其余 990 题功耗/访存流量未全量采集（如实写明未测）；CPU 门级/CPU Nano/CPU 优化均为范围外。
- P3-MINI-01 seeds 1–10 门级与功耗已完成；GPU 其余 990 题的功耗未测（如实写明未测）。
- GPU NanoChat 的 12 冻结题 + 开放题匹配 RTL 会话已完成；**候选在整次会话 E2E 上慢 0.525%，D.4 得 0**；**Nano 布线后网表 token 复现已用 3 个代表会话验证通过（A3.5 PASS）**，其余 10 题 RTL token 已验证、门级回放未全跑（如实列明）。
- 访存流量仅 17/1000 条 RTL 记录带 memory counters、未全量采集（如实写明）。
- 宏 Liberty 为重建的 clean-room 模型（0.002 pF 引脚电容、无 internal_power/访问能量），非原始 OpenRAM Liberty；基线 seed 1 实测与包内 10-seed 均值仅差 −0.11%。
- 实际 Verilator 为 5.050（锁定记录 5.040）；OpenROAD 未完成本机构建，功耗用 OpenSTA 3.1.0 的 `report_power/read_saif` 完成。
- 不包含 GDS（与基线一致）。
