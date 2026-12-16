# 自评摘要（按评分清单口径，仅为如实盘点，不是评阅人打分）

## D 优化（CPU P3，本次唯一改动平台）

| 检查点 | 满分 | 本次可达 | 证据 / 缺口 |
|---|---:|---:|---|
| D.1 CPU 算子变快 | 3 | 3 | 1000 题逐题几何平均 1.4155×（重建基线），对冻结包 1.5073×；P3 逐题几何平均 2.3614×；证据 `speedup_v1.json`、`raw/` |
| D.1 GPU | 3 | 0 | 未改 GPU |
| D.2 CPU 有效晋升 | 2 | 2（附条件） | 优化后 RTL 1000/1000 逐位全对；最终 6_final.v 全量门级 90,682,397 cycles 重放 0 mismatch；最终独立 STA setup WNS +0.021784 ns、hold +0.202363 ns、DRC 0、天线 0。**条件/缺口**：没有另建优化前布线后网表做同条件提速对照；且完整平台 PDN 电源网审计因 VSS 孤立岛 PSM-0069 为 FAIL/HOLD（D.2 表列三项已满足，但平台完整审计未通过，见 `06-physical-status.md`、`07-physical-final.md`）。若评阅人把 PDN 审计算作签核门槛，则本项应降为 0/1 |
| D.2 GPU | 2 | 0 | 未改 GPU |
| D.3 CPU 说清原因 | 2 | 2 | 关闭 T1、关闭 T2、全开与基线 2×2 对照 + 指令/ibus/dbus 计数器，`evidence/04-ablation.md` |
| D.3 GPU | 2 | 0 | 未改 GPU |
| D.4 CPU 小模型变快 | 2 | 2 | 整次会话 4,816,724→3,695,186 cycles（快 23.3%），首 token、每 token、整会话全部写出，`evidence/05-nanochat.md`（RTL；布线后门级 Nano 未测） |
| D.4 GPU | 2 | 0 | 未改 GPU |
| D.5 CPU 代价报全 | 1 | 1 | 已报代码体积/ROM words、ibus/dbus 流量、变慢题 0 个、物理面积 10.409 mm²、门级 SAIF 功耗 P1/P2/P3 158.04/159.89/174.48 mW 与每窗能量、注释覆盖率、宏内部动态未计、PDN 失败、Nano 门级 HOLD、基线物理网表缺失；无漏报 |
| D.5 GPU | 1 | 0 | 未改 GPU |
| **D 合计（CPU+GPU）** | 20 | **12/20（附 D.2 PDN 条件）** | GPU 侧 10 分未做；CPU 侧除 D.2 附 PDN 失败/基线物理网表缺失条件外均完成 |

## 其他部分与本次改动的关系

- A1 数值合同（INT8/INT32/Q5.11/Q1.15/BF16-RNE、饱和、RNE、合法范围）：保持，
  6,000,000 组随机边界差分 + 1000 题逐位 RTL 通过，证据 `03-rtl-results.md`。
- A2：四处中的三处有 CPU 实测——优化前 RTL 1000/1000、优化后 RTL 1000/1000、
  优化后布线后网表 `6_final.v` 全量 1000 题 DFI trace 重放 0 mismatch；
  **缺优化前布线后网表**（按清单系数 ×0.85）；GPU 未做。
- A3/A4：未改变 Nano 模型/测试/golden；Nano token 在重建 RTL 上一致；
  **A3.5 布线后网表 Nano 复现未做（HOLD）**，GPU Nano/加速器不在范围；
  证据/脚本在 `evidence/`、`work_phys/final_dfi2/`，原始包未改。
- B1 模型与仿真对照：已补 B1.1 12 级逻辑努力手算 vs STA（2.435 vs 2.334 ns，
  +4.3%）、B1.2 Elmore 手算 vs SPEF/STA（半耦合 45.1 ps vs 77 ps，−41.4%）、
  B1.3 αCV²f 手算（P3 seed1 α=0.0710、C=2,667.69 pF → 61.3 mW）vs 报告
  switching 98.6 mW（−37.8%），B1.4 偏差数字解释，见 `07-physical-final.md` 第 6 节。
- B3.1 时序方程：见 `07-physical-final.md` 的 setup/hold 实际数值代入核对；
  B3.2 条件（10 ns、1.8 V、tt 25°C、SAIF 100 MHz）已写明。
- B 其余：报告保留预测/验证/取舍/条件/未完成声明（`REPORT.md`、`01-prediction.md`、
  `04-ablation.md`、`05-nanochat.md`）；物理实现边界差异已披露。
- C：报告给出原理、瓶颈、消融/控制变量、预测偏差与迁移分析，并新增物理关键路径
  LE/Elmore/αCV²f 偏差与适用范围讨论。

## 明确未完成/已知缺陷（不冒充完成）

1. **PDN VSS 物理连通失败（PSM-0069）**：`data_mem_quad2/quad3` 间 30.36 µm 宏间
   通道内孤立 VSS 岛；`final_report.tcl` 中止导致 `6_report.json` 不完整；
   最终时序/面积/功耗为独立复算。平台 `audit_platform_route.tcl` PDN 项 FAIL。
2. 优化前布线后物理网表未重建；无同条件布线后网表提速实测。
3. 最终 6_final.v 的 NanoChat 门级复验未测（物理 ROM 只含 opt1000 BIOS）。
4. 几何宏引脚审计 `audit_macro_pins.py` 因 OpenROAD 无 Python 绑定未运行。
5. 冻结包原始物理网表的直接替换复现：缺缺失的原始构建输入，无法完成。
