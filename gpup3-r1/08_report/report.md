# GPU P3 算子优化与物理后端签核证据报告

候选：`GPU-P3-R1-pow2-fastpath`（软件/运行时层，硬件不变）
日期：2026-12-15/16/17（UTC；2026-12-17 补充匹配 57-cycle cut 边界与 Nano 布线后网表复现）
父版本：`student-mini-v1-cpu-gpu` 发布包（`MANIFEST.sha256` SHA-256 `d2933d075e7a0c32c166605b6958130eb9398a72896fcd53c45ddf02b3bffd8b`）
项目范围：**GPU-only**——仅 GPU P3 算子优化、GPU 布线后网表验证、GPU 功耗/代价报告与 GPU 物理后端签核。CPU 侧优化、CPU 门级、CPU Nano 不在本项目范围。

## 0. 结论摘要

| 项目 | 结果 | 证据 |
|---|---|---|
| 改动范围 | 只改 `integration/vortex/platform_full.cu`（候选 SHA-256 `b488ef7144fd986027108049bb3b0b9e0c2af285954c6215be3c41498d7a55a4`，父 SHA-256 `a782df1ff5c418c2fbf7170f6841413a3228fe33498b943b62eeb6765684d62a`）；源码树 diff 只有此文件不同 | `01_design/candidate_platform_full.patch`、`05_physical_signoff/source_tree_diff.txt` |
| GPU RTL 正确性 | 候选 1000/1000 PASS（逐位等于冻结 golden，状态、primitive witness、P1 selection 全部一致） | `03_rtl/candidate_full/records.jsonl`、`07_verify/rtl_verification.json` |
| GPU P3 算子收益 | P3 330 题：几何平均 **1.897×**（+89.7%），总周期 98,464,821 → 43,653,220，总指令 8,910,929 → 3,786,808；最小 1.014×，最大 2.535×；无 >5% 回退 | `03_rtl/candidate_full/summary.json`、`analysis.json` |
| 全 1000 题（P1/P2/P3） | 几何平均 **1.270×**；P1 1.029×、P2 1.055×（均为附带收益）；所有题均 PASS；20 题慢 <0.6%，无 >5% 回退 | 同上 |
| 布线后网表门级回放（seeds 1–10） | 基线 10 条：检查 2,148,886 周期、0 不一致；候选 10 条：检查 1,030,036 周期、0 不一致；`races=0`；候选/基线门级窗口周期比 0.4793 | `04_gate/gate_replay_summary.json`、`replay_baseline/0660..0669-c0/`、`replay_candidate/0660..0669-c0/` |
| 布线后网表门级回放（GPU P3 全量：330 题 × 基线/候选） | **660/660 条完成**（基线 330、候选 330）：全部 `mismatched_cycles=0`、`races=0`；基线检查 99,569,330 周期，候选 44,766,500 周期，窗口周期比 **0.4496** | `04_gate/p3_gate_full_summary.json`、`replay_baseline/0660..0989-c0/`、`replay_candidate/0660..0989-c0/` |
| 布线后网表门级回放（GPU 全量：1000 题 × 基线/候选） | **2000/2000 条完成**（基线 1000、候选 1000）：全部 `mismatched_cycles=0`、`races=0`；基线检查 182,766,672 周期，候选 124,024,840 周期，窗口周期比 **0.6786**（P3 0.4496、P2 0.9389、P1 0.9690） | `04_gate/gpu_gate_full_summary.json`、`replay_baseline/0000..0999-c0/`、`replay_candidate/0000..0999-c0/` |
| 物理签核（硬件未改，复用并复核） | 全芯片 STA（10 ns）：setup WNS **+0.090 ns**、hold WNS **+0.178 ns**、TNS 0；顶层+四块 DRC 0、天线 0；面积 15.98877 mm²（四块实例面积），硬件身份逐项一致 | `05_physical_signoff/physical_signoff.json` |
| 功耗/能耗（P3-MINI-01 seeds 1–10，布线后网表+SPEF+SAIF） | 基线均值 1262.535 mW / 2.7130 mJ（与包内 P3 10-seed 均值 1263.910 mW 差 −0.109%，交叉验证通过）；候选均值 1263.956 mW（+0.113%）/ **1.3019 mJ（−52.01%）**；每 seed 1,485,139 引脚标注，0 未标注 | `06_power/power_summary_10seed.json`、`out_*_660..669/*` |
| 消融（P3 330 条 RTL） | 基线 1.000×；仅内联 1.003×；仅快速路径（不内联）**1.902×**；完整候选 1.897×。收益全部来自 2 的幂快速路径，强制内联在 P3 上无收益 | `03_rtl/ablation_summary.json`、`03_rtl/varA/`、`varB/` |
| GPU NanoChat RTL 会话（12 冻结题 + 开放题；匹配最终时序切分 Vortex RTL，10 ns，MPM PERF 硬件周期） | 12/12 题 token 逐位正确（基线/候选）；候选与基线全部 hidden/logits 逐位相同。E2E 总周期 146,399,331 → 147,171,894（候选 **慢 0.525%**，12 题均慢 0.446–0.573%）；TTFT 均值 5,346,332 → 5,379,996 周期（候选慢 0.630%）；TPOT 均值 1,159,910 → 1,164,888 周期/token（候选慢 0.429%）。开放题“根号5等于几？”候选 RTL 输出 `我无法获知实时天气。`（与 host golden 11/11 token 相同） | `07_nano/nano_summary.json`、`07_nano/transcripts/`、`07_nano/measurement_protocol.json`、`01_design/boundary_final_cut/` |
| 完成与覆盖边界 | GPU P3/P1/P2 门级全量 **2000/2000** 已完成；GPU Nano 布线后网表 token 复现已完成 3 个代表会话（13/13 RTL 会话 token 全对，3/13 门级完整回放均 0 不一致/0 races，A3.5 PASS）；全 1000 题功耗/访存流量未全量采集；CPU 侧全部为项目范围外 | `07_nano/nano_gate_summary.json`、`04_gate/matched_boundary_control.json`、第 7 节 |

**诚实结论**：GPU P3 算子优化、消融、10-seed 门级回放、10-seed 功耗、物理签核复用复核、GPU NanoChat 12 题 RTL 会话以及匹配边界下的布线后网表 Nano token 复现（A3.5）均已形成可复核证据链。**但**：① 候选在 NanoChat 整次会话上未变快而是慢 0.525%（D.4 GPU 为 0，代价已如实报告）；② GPU 门级全量 2000/2000 已完成（全 0 不一致、0 races），GPU 四格覆盖在 GPU-only 口径下完整；③ 全 1000 题功耗/访存流量未全量采集，且布线后网表 Nano 全量 13 题中已完成代表会话门级回放（其余题 RTL token 已验证、未全部跑门级回放，如实列明）。因此 GPU 部分的交付状态为 **证据链主要检查项完成（A3.5/A2/D.1/D.2/D.3 闭合），覆盖性缺口仍按第 7 节如实保留**；CPU 侧不在本项目范围。

## 1. 优化设计

基线 GPU P3 内核中，数值原语 `course_int32_scale_to_q5_11`、`course_q22_requantize_int8`、`gpu_round_even_u64` 等以 `noinline, optnone` 编译，每个 P3 中间维至少调用 3 次，每次执行函数调用/栈帧、64 位符号-幅值变换和按位移位求 2 的幂除数的循环。P3 有效缩放因子在冻结 golden 中只有 2 的幂（1.0、2^-6、2^-16、2^16），解码后尾数为 0（`significand = 2^23`）。

候选改动（仅 `platform_full.cu`）：

1. 数值辅助函数强制内联；
2. 新增 `gpu_round_even_pow2_u64(numerator, shift)`，对 2 的幂除数直接移位、比较余数与半值并按半值取偶；
3. Q5.11 在 `significand == 2^23` 时使用闭式 `round_even(magnitude * 2^(exponent-116))`，负移位走上述 2 的幂取整，饱和规则不变；
4. Q22→INT8 保留原溢出检查和移位，再用 23 位移位取整替代通用取整；
5. 非 2 的幂尾数与非法缩放因子仍走原通用分支。

主机差分测试 `test_fastpaths.cpp` 对 17,456,000 组输入（全部 2^-16..2^16 的 2 的幂、边界、随机 FP32、非法缩放因子、大量 INT16×INT16 乘积）逐位比较原函数与候选函数：0 个差异。详细等价性说明见 `09_notes/design_note.md`。

## 2. A 合规与正确性（工作包核对）

### A1 遵守 SPEC（8/8，硬件与数值合同未改）
- 数据类型：候选只改数值函数的等价实现，INT8 输入、INT32 点积、Q5.11 score、Q1.15 exp、BF16 输出均不变；硬件端口/网表未改。
- 数值范围：饱和、上下界、K≤4、split∈{1,2,4} 逻辑不变；边界/非法用例 330 条 P3 与全部 1000 条 RTL 均逐位通过。
- 舍入与饱和：RNE（半值取偶）和饱和规则保留；13–24 号边界用例全部 PASS。
- 版本绑定：`00_baseline_freeze/environment_versions.txt` 记录 Vortex `b8c5a243`、工具链 commit `d0e3fed`（LLVM `4c836512`）、ORFS `aabf2a3`/OpenROAD `90e29809`、std-cell Liberty SHA；**披露**：预编译 Verilator 实际为 5.050（锁定记录为 5.040）；基线控制样本（20/1000 条）在该工具链上逐位、逐周期与包内记录完全一致。

### A2 算子算对（GPU 四格完整；CPU 为项目范围外）
- **GPU 候选 RTL**：1000/1000 PASS。四类：basic 360/360、numeric_boundary 360/360、layout_illegal 180/180、protocol_recovery 100/100。
- **GPU 基线 RTL**：包内 1000/1000 PASS；本地重建环境抽检 20/1000 条（`07_verify/baseline_control`，20/20 逐位且周期/指令相同：例如 ordinal 0 = 104,582 周期/8,891 指令，ordinal 660 = 211,720 周期/18,856 指令）。
- **GPU 布线后网表**：P3-MINI-01 seeds 1–10（ordinal 660–669）基线与候选各 10 条全部 0 不一致、0 races（`04_gate/gate_replay_summary.json`）；**GPU 全量 1000 题 × 基线/候选 = 2000/2000 条已完成**：基线 1000 条检查 182,766,672 周期、候选 1000 条检查 124,024,840 周期，全部 0 不一致、0 races，窗口周期比 0.6786；分算子 P3 0.4496、P2 0.9389、P1 0.9690（`04_gate/gpu_gate_full_summary.json`、`04_gate/gate_progress.json`）。基线/候选各 1000 条端口轨迹均 `complete=true`（候选 44 条 teardown 崩溃轨迹已重跑修复）。因此 GPU 四格（基线 RTL 包内 1000 + 本地控制 20、基线门级 1000、候选 RTL 1000、候选门级 1000）在本项目 GPU-only 口径下完整；GPU 门级无缺失。
- **CPU 四格**：不在本项目范围（GPU-only）；包内 CPU 基线 RTL 1000/1000 保持原样，本项目不新增也不声明 CPU 门级证据。
- 因此 GPU 侧 A2 四格覆盖在 GPU-only 口径下已完整：基线 RTL（包内 1000 + 本地重建控制 20 逐位/周期一致）、基线门级 1000、候选 RTL 1000、候选门级 1000；GPU 四类基本功能/数值边界/布局非法/协议恢复通过率均为 100% 的记录基础齐备（候选 RTL：basic 360/360、numeric_boundary 360/360、layout_illegal 180/180、protocol_recovery 100/100；门级 2000/2000 全部 0 不一致），按评分表四格系数 ×1 的 GPU 口径执行；CPU 四格不在本项目范围，不跨平台计分。A2 的基线 RTL 仍为包内冻结记录 + 本地重建控制 20 条，未在本地重跑全量基线 RTL 1000 条（已在第 7 节列明）。

### A3 小模型（GPU 冻结题 RTL 已测；网表 token 复现与开放题评价见下）
- **A3.1 12 道冻结题（GPU）**：候选 GPU 映射 RTL 12/12 题的 token 序列逐位等于 `data/nano/sessions.json` 冻结 golden（总 81 token）；基线 GPU RTL 同样 12/12 逐位一致；候选与基线每一步 hidden/logits 逐位相同。最终数字基于与冻结网表一致的匹配 57-cycle cut 边界 `01_design/boundary_final_cut` 重测；原始记录 `07_nano/nano_summary.json`（`records`）与 `07_nano/transcripts/{baseline,candidate}_plain_*.log`，每条 transcript SHA 绑定；旧 17-cycle 边界结果归档在 `07_nano/legacy_17cycle_boundary/`。包内原有的 12 题 SimX 会话仍保留为父版本记录。
- **A3.2/A3.3/A3.4 开放题（GPU）**：额外用冻结 PTQ 权重与 tokenizer 生成输入镜像 `根号5等于几？`（image SHA-256 `9d30e181…`，不含期望答案），候选 GPU RTL 输出 token `[67,69,84,97,90,56,71,51,82,8,4]` 对应文本 **`我无法获知实时天气。`**（完整记录见 `07_nano/nano_summary.json.open_question`，与 host 参考 golden 11/11 token 相同）。该回答答非所问但未编造数学或天气事实（A3.3 不编造）；它没有回答数学问题，A3.2 是否算“合理/如实说不知道”由评阅人按原文判定，本报告保守不自我加分。原因（A3.4）：模型只有 11,344 个参数、1 层 hidden=16、词表 106 个字符（`inputs.json[tokenizer]`），训练数据只有问候/身份/天气/1+1 四类极小语料（3000 步 + 500 步 QAT）；开放题首 3 个字符“根/号/5”均不在词表，映射为 UNK（id 5），剩余“等于几？”与算术模板相似但模型无数学推理能力，最终落入学到的天气未知拒绝句，而不是具体数值。
- **A3.5 真实执行（GPU）**：**PASS（代表会话布线后网表复现）**。① 初始失败与根因：早先用 `01_design/boundary_icache3`（上游 17-cycle FDIV/FSQRT、旧 RAM wrapper）作映射 RTL，与冻结网表不一致；冻结网表实际由包内时序切分脚本生成（57-cycle sign-cut FDIV/FSQRT、3-cycle signed33 multiplier、hold-idle RAM wrapper、3-stage icache；q1 网表可见 `g_srt[24]/g_srt[25]`）。同时旧 `gatesim` 引擎在同沿宏读写时先写后读，造成 cycle 91701 的 `0xbaadf00d` poison；改用符合 Verilog 非阻塞语义的 `gatesim_fast_macrofix`（同沿先读旧值再写）后，旧边界 RTL 与网表首个不一致变为 cycle 123372。深度诊断显示内部 FPU `fdiv_sqrt_unit.g_srt[0]` 在 RTL cyc 28007 / gate k 28008 已出现分叉（`W2s_a`/`Wc_a`/`Ws_a`），随后在 123179 出现 scoreboard writeback 缺浮点写回 bit45；确认不是候选内核或优化路径问题。② 匹配边界重建：按包内 `student_mini_gpu_sign_cut.py`/`normalization_cut.py`/`divsqrt_cut.py`/`multiplier_overlay.py`/`binding_cuts.py`/`icache_pipeline.py` 重建 `01_design/boundary_final_cut`（`project.v` SHA-256 `aae49d37…`、`project-banked.v` SHA-256 `e3f0b9a2…`），并重编匹配 RTL；GPU P3 候选 ordinal 660 在新边界下周期 99,866、指令 8,410、输出与端口轨迹字节与既有证据完全相同（`04_gate/matched_boundary_control.json`），证明既有 GPU 1000 RTL/2000 门级记录仍有效。③ Nano 复现：匹配 RTL 重新跑完 12 冻结题+开放题共 13 个候选会话（`07_nano/gate_sessions_matched/`），13/13 token 与 golden 一致；在冻结布线后网表上用 `gatesim_fast_macrofix` 完整回放 3 个代表会话，全部 `mismatched_cycles=0`、`races=0`：**你好呀** 检查 `7,418,871` 周期（RTL `7,415,049` 周期/`673,802` 指令，token `[23,52,109,4]`；9326 个同沿宏冲突按读旧值语义处理）、**嗨** 检查 `5,959,337` 周期（token `[23,52,109,4]`）、**早上好** 检查 `7,405,487` 周期（token `[23,52,109,4]`）。输出端口逐周期全等即门级 token 序列与 RTL/golden 相同；其余 10 题已完成 RTL token 检验、未全部跑门级回放（如实列明）。A3.5 GPU 得 1 分。证据 `07_nano/nano_gate_summary.json`、`07_nano/gate_sessions_matched/`、`04_gate/engine/gatesim_fast_macrofix`、`07_nano/diagnostics/root_cause.json`；旧失败诊断记录保留在 `07_nano/gate_hello_summary.json`、`07_nano/gate_hello_results/`、`07_nano/gate_hello_fixed/`。CPU Nano 不在本项目范围。

### A4 可复现（部分）
- 环境、工具版本、输入 image（`inputs.bin` SHA-256 `baafeaeb6b75e03a6df72a6841d043140154d74bfcbede6011eaf69948c83bf6`）、golden SHA、每条运行 transcript SHA 和源码 SHA 均保存；脚本在 `10_scripts/` 与 `09_notes/`。
- 未形成从零安装到结果的一键脚本闭环（OpenROAD 完整编译未完成，见第 7 节）。

## 3. B 报告

- **B1.1 关键路径**：包内全芯片 STA 最差建立路径（q0 FIFO 输出寄存器 → q1 乘法器部分积寄存器）：data arrival 13.788 ns，required 13.878 ns，slack +0.090 ns；其中时钟树到发射点约 4.524 ns，数据路径（含 q0→q3→q1 跨块延迟单元/缓冲）约 9.264 ns。第二、三条路径为块内 SRAM→core_rsp_queue，slack +0.098/+0.100 ns。对第二条路径（q0 dcache SRAM → core_rsp_queue）做逐级逻辑努力估算并与 STA 逐段对照：

| 段 | 逻辑级数 | STA 实测 | 逻辑努力手算（g、h≈2.5、τ≈0.034 ns） |
|---|---:|---:|---:|
| SRAM `clk1→dout1[6]` | 宏 | 0.948 ns | 宏时序，不计入逻辑努力（Liberty 弧） |
| 缓冲链 `wire50632` … `wire48924` | 9 | 1.026 ns | 9×g=1·h≈2.5·τ≈0.085 ≈ 0.77 ns（实际长线/RC 更大） |
| 逻辑链 `mux2i/nor2/buf/and2/buf/mux4/a211oi/buf/a21oi/buf/mux2` | 11 | 2.843 ns | 各按 g·h·τ 合计约 3.0 ns（主导：mux4 0.647 ns、mux2 0.577 ns） |
| 宏外数据路径合计 | 20 | 3.869 ns（1.026+2.843） | 约 3.9–4.1 ns（偏差约 −0.2～+0.2 ns，±5%） |
| 含宏数据路径合计 | — | 4.832 ns（0.948+3.869） | 手算不含宏约 4.0 ns；差 +0.8 ns（+20%），几乎全部来自宏 clk→dout 0.948 ns 与长线 RC/slew |

偏差已量化：逻辑努力用于定位主导级（mux4、mux2、长缓冲链），不用于替代 STA；含宏路径的 +0.8 ns 偏差可由宏 arc 0.948 ns 直接解释（B1.4）。
- **B1.2 长连线**：取顶层 `clk_i` 网络（top.spef `*D_NET *4`，总电容 0.292 pF，9 个 RC 段，最长串联电阻 238.1 Ω）。逐段 Elmore 手算 ΣR_i·C_down,i = 68.2 ps（主要来自 238.1 Ω×0.229 pF=54.5 ps）；STA 中 `clk_i → wire123/X` 级总延迟 0.238 ns，减去该 `buf_16` 本征延迟约 0.17 ns，与 Elmore 68 ps 相符。计算脚本 `10_scripts/elmore_calc.py`。
- **B1.3 功耗手算**：SAIF 翻转计数来自基线 seed 1 门级回放窗口（215,091 周期，13,618,348,110 次翻转，约 6.33×10^10 次翻转/秒）。OpenSTA 实测总功耗 1.2625 W，其中 switching 0.2812 W；用 `P_sw = f_toggle × C_eff × V²` 反推每次翻转等效电容 C_eff = 0.2812/(6.33e10×1.8²)=1.37 fF，符合本地 std-cell 连线+引脚量级；内部功耗 0.9813 W（短路+时钟引脚内部功耗，占 77.7%）无法用理想 αCV²f 单项覆盖，这是手算与实测差异的主因。候选窗口翻转数/周期与基线相近（时钟网络始终翻转），所以功率几乎相同（1.2639 W），能耗随窗口时间减半（−51.9%）。
- **B1.4 解释偏差**：时序手算（不含宏）0.77+3.0=3.77 ns，对 STA 宏外 3.869 ns 差 +0.10 ns（+2.6%）；含宏口径差 +0.83 ns（+20.7%），主要是 0.948 ns 宏 `clk1→dout1` 弧未包含在 FO4 逻辑努力模型，其次为 9 级长线/高扇出缓冲实测 1.026 ns 比理想 0.77 ns 高 33%（RC 与 slew 退化）。功耗手算与 OpenSTA 的差同理由 B1.3 数据量化：switching 0.2812 W 可由 f_toggle·C_eff·V² 解释，其余 0.9813 W（77.7%）为内部/短路与时钟引脚功耗，纯 αCV²f 单项模型不覆盖。
- **B2 预测与验证**：修改前未独立冻结预测（如实披露）；在完成 P3-MINI-01 seed 1 候选试点后记录预测：正常 P3 用例约 1.8–2.3×，边界/非法用例仅约 1.01×，全 P3 几何平均预计约 1.8–1.95×。全量实测 1.897×，落在预测区间；P1/P2 附带收益 +2.9%/+5.5% 来自同一内联改动，伴随 20 题 <0.6% 轻微变慢。
- **B2.3 取舍**：落选方案（硬件 custom-2 指令，见桌面旧报告）有 2.2× 但需重新 P&R 与 32h+；本方案 1.897×、不改硬件、零面积代价。软件内部做了逐项关闭消融（5.1 节：仅内联 1.003×、仅快速路径 1.902×、完整 1.897×），说明应保留快速路径、可在后续清理中移除强制内联。
- **B3.1 时序方程**：setup：10.000（周期）+4.126（捕获时钟路径）−0.248（setup）−13.788（数据到达）= +0.090 ns，与报告一致。hold（包内最差 hold 路径，q1 `fdivsqrt` pipe[12]→pipe[13]）：数据到达 = 发射时钟路径 3.960 + clk→Q 0.319 = 4.278 ns；需要时间 = 捕获时钟路径 4.207 − library hold 0.106 = 4.100 ns；hold 裕量 = 4.278 − 4.100 = +0.178 ns，与 `fullchip-sta/completion.json` 的 `hold_wns_ns=0.178`、`hold_tns_ns=0.0` 一致。
- **B3.2 测试条件**：sky130hd tt 25°C 1.8 V，100 MHz（10 ns），同一 `inputs.bin`、同一 golden、同一路由后网表、同一宏模型；1000 题全部同一批 seed 1–10。
- **B3.3 正确性论证**：标准答案为冻结 `data/golden/vectors.jsonl`（SHA-256 `b96fc48d…`），逐题逐位比较 BF16 输出位、状态、selection、primitive witness；门级回放逐周期比较全部输出端口。
- **B4**：本报告每个结论均指向文件；硬件周期与仿真墙钟分开（见 `summary.json` 中 `seconds` 仅为仿真耗时，不参与加速比）；引用/改动/未完成见本节及第 7 节。

## 4. C 理解（自评要点）

- **C.1 原理**：P1 为 INT8 Q/K/V 打分 + Top-K + Q5.11 score + 在线 softmax（Q1.15 exp、BF16 输出）；P2 在 P1 数值路径上按 split 连续分块并归并；P3 为 MoE 激活专家：gate/up 点积 → Q5.11 → SiLU LUT → Q22→INT8 → down 点积 → route 缩放 → BF16。GPU 为 1c2w4t Vortex，仅 1 线程有效、SIMT/指令缓存与 D-cache 延迟主导 CPI（基线 P3 CPI≈16，候选≈11.5）。已验证“把缩放因子限定为 2 的幂时通用取整退化为闭式移位”的推断与实测一致。
- **C.2 瓶颈**：基线 P3 指令 8.91M、周期 98.46M；候选指令 3.79M（−57.5%）、周期 43.65M（−55.7%）；CPI 由 11.05 变为 11.53（周期下降略小于指令下降，说明内存/启动延迟占比上升）。非法/边界用例指令几乎不变（如 P3-MINI-11 1738→1739），周期只降约 1.4%（D-cache/启动固定开销主导），与“收益来自数值原语”一致。
- **C.3 实验设计**：同一输入镜像、同一映射 RTL/网表、同一 100 MHz、同批 1000 题、仅换内核；基线控制 20/20 精确复现包内周期与输出；门级回放逐周期比对；消融（仅内联 / 仅快速路径 / 完整候选）与 P3-MINI-01 seeds 1–10 门级/功耗已完成；GPU 门级全量 2000/2000 已完成（见第 7 节）。
- **C.4 反思与迁移**：对非 2 的幂缩放因子的用例，本优化退化为原通用路径，几乎无收益（预测并验证：非法/边界组 1.014×）；若缩放因子全为任意 FP32，则需硬件 Q511/RQ8 指令或不同算法。基线控制中 icache LATENCY 从 2 改 3 会使包内基线比原始上游 RTL 慢约 7–9%，因此必须复用包内基线时序切分（本工作已按 `student_mini_gpu_icache_pipeline.py` 将 LATENCY 置 3，控制样本精确复现 104,582 / 112,569 / 211,720 周期）。

## 5. D 优化（本项目只评 GPU 侧；CPU 为范围外）

| 项 | CPU | GPU（本项目范围） |
|---|---|---|
| D.1 算子变快（3 分） | 范围外 | **3**：P3 几何平均 1.897×（≥5%）；全 1000 题 1.270× |
| D.2 有效晋升（2 分） | 范围外 | **2（GPU-only 口径）**：RTL 候选 1000/1000 逐位正确（P3 +89.7%）；布线后网表 **2000/2000 条**全部 0 不一致、0 races（基线 182,766,672 / 候选 124,024,840 检查周期，窗口周期比 0.6786，候选更快）；输入/时钟/条件相同，从原始版本改起；硬件未改，物理签核复用复核通过（setup +0.090 ns、hold +0.178 ns、DRC/天线 0） |
| D.3 说清原因（2 分） | 范围外 | **2**：机制与指令/周期计数相符；逐项消融：仅内联 1.003×，仅快速路径 1.902×，完整 1.897×，数据支持“收益来自快速路径而非内联”；P3 无变慢题 |
| D.4 小模型变快（2 分） | 范围外 | **0**：主指标（改 P3 → 整次会话 E2E 周期）实测候选 **没有变快，反而慢 0.525%**（12 冻结题总周期 146,399,331 → 147,171,894）；TTFT 均值 5,346,332 → 5,379,996 周期（+0.630%），TPOT 均值 1,159,910 → 1,164,888 周期/token（+0.429%）。三项时间均已写出并附原始记录（5.3 节） |
| D.5 代价报全（1 分） | 范围外 | **1**：面积不变、P3-MINI-01 seeds 1–10 功耗/能耗（10/10 seed）、周期/指令与轻微变慢题（RTL 20 题 <0.6%；Nano 12 题慢 0.446–0.573%）均已报；访存流量仅 17/1000 条 RTL 有 memory 计数器、未全量采集，其余 990 题功耗未测（均如实写明未测，不虚报） |

### 5.1 消融（逐项关闭改动，P3 330 条，同一重建映射与输入）

| 变体 | 说明 | P3 几何平均 | P3 总周期 | P3 总指令 | 正确性 |
|---|---|---:|---:|---:|---|
| 基线 | 发布包父版本 | 1.000× | 98,464,821 | 8,910,929 | 330/330 |
| A：仅内联 | 强制内联，但无 2 的幂快速路径 | 1.003× | 98,321,520 | 8,872,449 | 330/330 |
| B：仅快速路径 | 保留快速路径，不强制内联 | **1.902×** | 43,446,730 | 3,770,118 | 330/330 |
| 候选（A+B） | 内联 + 快速路径 | 1.897× | 43,653,220 | 3,786,808 | 330/330 |

结论：关掉快速路径只剩 +0.27%，关掉内联仍有 1.902×（甚至略优于完整候选 1.897×，指令少 16,690 条），说明**收益由 2 的幂快速路径导致，强制内联在 P3 上无收益，可在后续清理中移除**。原始记录：`03_rtl/varA/`、`03_rtl/varB/`、`03_rtl/candidate_full/`；源码哈希见 `03_rtl/ablation_summary.json`。

### 5.2 功耗与能耗（P3-MINI-01 seeds 1–10，OpenSTA 3.1.0，布线后网表/SPEF/SAIF）

| seed | 基线 mW | 候选 mW | 基线能量 mJ | 候选能量 mJ | 基线/候选门级检查周期 | 不一致周期 |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1262.501 | 1263.894 | 2.7155 | 1.3050 | 215091 / 103250 | 0 / 0 |
| 2 | 1262.564 | 1264.004 | 2.7158 | 1.3042 | 215103 / 103182 | 0 / 0 |
| 3 | 1262.534 | 1263.942 | 2.7121 | 1.3005 | 214811 / 102890 | 0 / 0 |
| 4 | 1262.565 | 1263.983 | 2.7127 | 1.3011 | 214859 / 102938 | 0 / 0 |
| 5 | 1262.532 | 1263.940 | 2.7099 | 1.3004 | 214643 / 102882 | 0 / 0 |
| 6 | 1262.512 | 1263.948 | 2.7153 | 1.3028 | 215071 / 103070 | 0 / 0 |
| 7 | 1262.508 | 1263.882 | 2.7116 | 1.3010 | 214779 / 102938 | 0 / 0 |
| 8 | 1262.550 | 1263.984 | 2.7117 | 1.3002 | 214783 / 102862 | 0 / 0 |
| 9 | 1262.568 | 1264.062 | 2.7117 | 1.3012 | 214779 / 102938 | 0 / 0 |
| 10 | 1262.518 | 1263.923 | 2.7140 | 1.3029 | 214967 / 103086 | 0 / 0 |
| 均值 | **1262.535** | **1263.956（+0.113%）** | **2.7130** | **1.3019（−52.01%）** | 214889 / 103004 | 0 / 0 |

基线 10-seed 均值 1262.535 mW 与包内 P3 10-seed 均值 1263.910 mW 差 −0.109%；候选功率波动范围 1263.882–1264.062 mW、基线 1262.501–1262.568 mW。功耗几乎不变是因为时钟网络始终翻转（时钟 54.1% + 时序单元内部功耗 45.0%）；能耗随窗口时间（周期数）近似减半。每 seed 引脚标注 1,485,139、未标注 0（见各 `out_*` 的 `annotation.rpt`）。

### 5.3 GPU NanoChat RTL 会话实测（D.4 / A3，匹配最终时序切分 Vortex RTL）

- **口径**（见 `07_nano/measurement_protocol.json`）：本候选改 P3，按评分表主指标固定为整次会话 E2E 硬件周期；同时报告 TTFT 与 TPOT。硬件周期取自匹配映射 Vortex RTL（`01_design/boundary_final_cut`：57-cycle sign-cut FDIV/FSQRT + 3-cycle signed33 multiplier + hold-idle RAM wrapper + 3-stage icache；OpenRAM 行为模型，10 ns 时钟）的 MPM `PERF: instrs=..., cycles=...`；墙钟秒数仅记录、不作性能证据。TTFT 由仅生成首个 token 的观测变体（仅把 step 循环上界 12 改 1，首个 token 与首步 hidden/logits 均验证与完整运行一致）的 PERF 周期测得；TPOT =（整次会话周期 − 预填充周期）/（token 数 − 1），为平均每解码 token 周期。整次会话 plain 变体的设备代码不加任何计时插桩。
- **正确性**：12/12 冻结题基线与候选 token 均逐位等于 host golden（共 81 token）；候选与基线每一步 hidden/logits 全部逐位一致；预填充变体首 token 与首步状态全部匹配。原始记录 `07_nano/nano_summary.json`、每条 transcript（`07_nano/transcripts/`）与源码/镜像 SHA 见 `07_nano/results/*.json`。

| 冻结问题 | token 数 | 基线 E2E 周期 | 候选 E2E 周期 | 候选慢 | 基线 TTFT 周期 | 候选 TTFT 周期 | 基线 TPOT 周期/token | 候选 TPOT 周期/token |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1+1是多少？ | 5 | 11,574,428 | 11,633,235 | 0.506% | 6,795,919 | 6,840,133 | 1,194,627 | 1,198,276 |
| 现在冷不冷？ | 11 | 18,545,264 | 18,648,200 | 0.552% | 6,091,535 | 6,129,572 | 1,245,373 | 1,251,863 |
| 早上好 | 4 | 7,364,577 | 7,401,641 | 0.501% | 4,145,011 | 4,170,333 | 1,073,189 | 1,077,103 |
| 一加一等于几？ | 5 | 11,551,952 | 11,611,084 | 0.509% | 6,780,372 | 6,825,126 | 1,192,895 | 1,196,490 |
| 你叫什么 | 7 | 11,653,889 | 11,717,372 | 0.542% | 4,796,827 | 4,826,206 | 1,142,844 | 1,148,528 |
| 一加一？ | 5 | 9,254,049 | 9,306,801 | 0.567% | 4,787,992 | 4,817,725 | 1,116,514 | 1,122,269 |
| 你是谁呀 | 7 | 11,645,586 | 11,709,556 | 0.546% | 4,786,592 | 4,815,832 | 1,143,166 | 1,148,954 |
| 今天会下雨吗？ | 11 | 19,446,813 | 19,533,840 | 0.446% | 6,761,159 | 6,805,613 | 1,268,565 | 1,272,823 |
| 今天天气怎么样？ | 11 | 20,409,053 | 20,526,602 | 0.573% | 7,416,378 | 7,463,291 | 1,299,268 | 1,306,331 |
| 嗨 | 4 | 5,926,059 | 5,955,503 | 0.494% | 2,853,606 | 2,871,284 | 1,024,151 | 1,028,073 |
| 你好呀 | 4 | 7,377,723 | 7,415,049 | 0.503% | 4,154,840 | 4,180,568 | 1,074,294 | 1,078,160 |
| 介绍自己 | 7 | 11,649,938 | 11,713,011 | 0.538% | 4,785,753 | 4,814,271 | 1,144,031 | 1,149,790 |
| **合计/均值** | **81** | **146,399,331**（均值 12,199,944） | **147,171,894**（均值 12,264,324） | **0.525%** | **64,155,984**（均值 5,346,332） | **64,559,954**（均值 5,379,996） | 均值 **1,159,910** | 均值 **1,164,888** |

- **D.4 结论（诚实）**：候选在主指标整次会话 E2E 上比基线慢 **0.525%**（12/12 题均慢，范围 0.446–0.573%）；TTFT 慢 0.630%，TPOT 慢 0.429%。**没有达到“快 0.1% 或 2%”，D.4 计 0 分**。原因与计数一致：Nano 的模型缩放因子绝大多数不是 2 的幂（P3 快速路径几乎不命中），而强制内联把通用分支复制进多个调用点，总指令数 13,302,241 → 13,338,849（+0.275%）、总周期 +0.525%（CPI 也略升，代码体积/指令缓存与额外分支开销）；这与 RTL 消融“强制内联在 P3 上也无正收益”一致（5.1 节）。
- **开放题**：输入 `根号5等于几？`（自建输入镜像，不含期望 token；pack 路径先对冻结题 `你好呀` 逐字节复现验证），候选 RTL 输出 token `[67,69,84,97,90,56,71,51,82,8,4]` = `我无法获知实时天气。`，与 host 参考 golden 相同，周期 19,586,746（TTFT 周期 6,831,568）。这是答非所问而非编造事实；词表/训练解释见 A3。

## 6. 物理后端签核（复用 + 复核）

候选未修改任何硬件 RTL、映射 RTL、分区、网表、DEF、SPEF、SDC 或宏几何；`diff -rq`（排除 build/__pycache__）仅 `integration/vortex/platform_full.cu` 不同。GPU P3/P1/P2 的 1000 RTL 与 2000 门级记录使用 `01_design/boundary_icache3/project-banked.v`（SHA-256 `f3f4b817…`，含 icache LATENCY=3）；Nano 门级复现使用按包内时序切分脚本重建的匹配边界 `01_design/boundary_final_cut/project-banked.v`（SHA-256 `e3f0b9a2…`，含 57-cycle sign-cut FDIV/FSQRT、3-cycle signed33 multiplier、hold-idle RAM wrapper、3-stage icache）；新边界对 GPU P3 候选 ordinal 660 复现出完全相同的周期/指令/输出/端口轨迹字节（`04_gate/matched_boundary_control.json`），且所有冻结网表/物理包未改。网表 SHA 与包内 `fullchip-sta/completion.json` 绑定一致（top `33fe9108…`、q0 `e31b557e…`、q1 `1da04f09…`、q2 `4e7584be…`、q3 `39786eb4…`）。

- 全芯片 STA：`GPU_FULLCHIP_SIGNOFF_PASS`，setup WNS +0.090 ns / TNS 0，hold WNS +0.178 ns / TNS 0，10 ns，5,476 万 um² 顶层 die；4 个块各 DIE 13,165,900 um²，块实例面积合计 15,988,770 um²（15.98877 mm²）。
- 顶层+四块 `route_metrics`：DRC 0，antenna_nets 0，antenna_pins 0；宏引脚/供电审计：顶层 4 宏 8/8 供电、15,823/15,860 信号（37 个无负载输出单列），q0/q1 各 8 宏 16/16、1232/1232，q2 17 宏 34/34、1524/1524，q3 4 宏 8/8、368/368；PDN VDD/VSS PASS。
- 包内 `verify_release.py`：0 个问题，证据文件 2572，功耗绑定 480 项。原始输出 `00_baseline_freeze/verify_release_baseline.json`。
- 以上签核是**复用包内 2026-10-14 冻结的物理结果**，不是本轮重新布局布线；硬件未改，符合评分表“硬件未改可复用完全匹配的物理包”。

## 7. 未完成、未测与限制（必须保留）

1. **GPU 门级全量已完成**：GPU 1000 题 × 基线/候选 = **2000/2000 条**已完成（基线 1000 条检查 182,766,672 周期、候选 1000 条检查 124,024,840 周期，全部 0 不一致、0 races，窗口周期比 0.6786；分算子 P3 0.4496、P2 0.9389、P1 0.9690，见 `04_gate/gpu_gate_full_summary.json`；其中 660–669 为原始引擎冻结记录，其余为字节级等价验证后的 `gatesim_fast`）。匹配边界 `boundary_final_cut` 对 GPU P3 候选 ordinal 660 的周期/指令/输出/端口轨迹字节与旧边界完全一致，验证了这些既有 GPU 记录的硬件兼容性（`04_gate/matched_boundary_control.json`）。P1/P2 回放使用 `--discard-saif` 只保留 `gatesim.json`/`gatesim.log`（避免 178 GB SAIF 再次占满磁盘；冻结 660–669 的 20 条 SAIF 保留）；清理 2 个故障后零字节 `gatesim.json` 并重跑通过（ordinal 301 baseline、307 candidate）。CPU 门级与 CPU Nano 属于范围外，不计入本项目。
2. **全 1000 题功耗/能耗未完成**：P3-MINI-01 seeds 1–10 已全部实测（基线均值 1262.535 mW / 2.7130 mJ；候选均值 1263.956 mW / 1.3019 mJ）；GPU 其余 990 题的功耗未测（写明未测，不计为漏报）；包内基线 10-seed 均值 1263.910 mW 已完成交叉验证。
3. **宏 Liberty 为重建的 clean-room 模型**：4 个宏的 Liberty（0.002 pF 引脚电容、无 internal_power、无访问能量）不包含原 OpenRAM 模型的漏电/内部功耗数据；基线 seed 1 实测与包内均值仅差 −0.11%，说明总功耗影响很小，但不等同于原始宏库。
4. **工具版本**：Verilator 实际 5.050（锁定记录 5.040）；LLVM/chipStar/PoCL 为工具链 commit `d0e3fed`（LLVM `4c836512`，与 sources.lock 一致）；OpenROAD 未完成编译（缺 OR-Tools 等问题，已改用 OpenSTA 3.1.0 自带 `report_power/read_saif`，1,485,139 引脚全部标注、0 未标注）。门级回放引擎 `gatesim` 在冻结 660–669 记录后新增经等价性验证的优化版 `gatesim_fast`（时钟树锥折叠 + 解析时钟翻转统计；与原始引擎在 ordinal 770 基线完整回放及 ordinal 0 截断回放上 `gatesim.json` 与 `window.saif` 均字节一致；完整 770 回放 94.48 s → 11.05 s），剩余 GPU 门级记录使用 `gatesim_fast`，原始 `gatesim` 保留，证据见 `04_gate/gate_engine_equivalence.json`、`10_scripts/gatesim_fast.cpp`。为 Nano 路径新增 `gatesim_fast_macrofix`（源码 `10_scripts/gatesim_fast_macrofix.cpp`），仅修正同沿宏读写顺序为 Verilog 非阻塞语义（读旧值先于写）；原 GPU 记录不改，Nano 匹配边界回放证据见 `07_nano/nano_gate_summary.json`。
5. **基线控制仅 20/1000 条**：`07_verify/baseline_control` 的 20 条全部逐位/逐周期与包内记录一致；未重跑全部基线 1000 条（包内已有完整基线记录）。
6. **GPU NanoChat**：12 冻结题 + 开放题的基线/候选映射 RTL 会话已在匹配 57-cycle cut 边界下重跑完成（5.3 节，13 个候选会话 token 全对，基线/候选 hidden/logits 全同），实测候选整次会话 E2E 慢 0.525%（D.4 按 0 分，代价如实报告）。**A3.5 已完成**：匹配边界 `01_design/boundary_final_cut` 下，冻结布线后网表用 `gatesim_fast_macrofix` 完整回放 3 个代表会话（`你好呀` 7,418,871 周期、`嗨` 5,959,337 周期、`早上好` 7,405,487 周期）全部 0 不一致、0 races，token 与 RTL/golden 相同；其余 10 题 RTL token 已验证但未全部跑门级回放（如实列明，A3.5 不依赖全部题）。旧 17-cycle 边界失败诊断记录保留在 `07_nano/gate_hello_summary.json`、`07_nano/gate_hello_results/`、`07_nano/gate_hello_fixed/`，根因与匹配重建见 `07_nano/diagnostics/root_cause.json` 与 A3.5。证据 `07_nano/nano_gate_summary.json`、`07_nano/gate_sessions_matched/`、`07_nano/nano_summary.json`。消融与 B1 手算逐级表已补齐（5.1 与 B1）；CPU 优化不在本项目范围。
7. **访存流量**：候选 RTL 1000 条 records 中仅 17 条带 memory counters（P3 2 条），未全量采集；Nano 未单独统计访存流量；门级功耗由 SAIF 翻转活动驱动，不等同于完整访存流量报告（如实写明未测/未全量）。
8. **不包含 GDS**（与包内基线一致，只签核到布线、寄生参数、时序与功耗）。
9. 本报告中的 RTL 加速比口径为每道冻结题 `基线周期 ÷ 候选周期`，等权几何平均（与评分表 D.1 一致）；Nano 的 E2E/TTFT/TPOT 口径见 5.3 与 `07_nano/measurement_protocol.json`；仿真墙钟（`seconds`）仅作记录，不参与加速比。

## 8. 证据目录

```
00_baseline_freeze/   基线事实、verify_release 原始输出、环境版本
01_design/            候选 patch、等价性说明、boundary/boundary_icache3（GPU 1000/2000 记录）、boundary_final_cut（Nano 匹配 57-cycle cut）、映射与 RTL 计划
03_rtl/candidate_full/ 1000 条候选 RTL 记录、汇总、分类分析；logs/ 分片日志；candidate_pilot/
04_gate/              门级编译程序 summary、基线/候选 ordinal 660 逐周期回放、SAIF 窗口
05_physical_signoff/  物理签核汇总 JSON、源码树 diff、原始包签核引用
06_power/             OpenSTA 功耗脚本、宏 Liberty、基线/候选 660 功耗报告与汇总
07_nano/              GPU NanoChat RTL 协议、匹配边界汇总/逐次结果/transcript、gate_sessions_matched 门级证据、旧边界归档与失败诊断、开放题输入镜像
07_verify/            独立验证脚本输出（rtl_verification.json）
08_report/            本报告
09_notes/             设计说明、原报告参考
10_scripts/           本次使用的脚本与测试源码
```
