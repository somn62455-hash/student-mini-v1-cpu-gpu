# CPU P3 RTL 实测结果（重建环境，2026-12-15）

## 1. 环境与基线重建说明（必须披露）

原工作包不包含完整构建目录、25 个 ROM bank 的 RTL 内容、3 个 BIOS 目标文件
(`nano_control_smoke.o`, `nano_session.o`, `cpu_operator_b0.o`) 及生成的
VexRiscv 4k 配置。为得到可运行的 RTL 证据，本工作在独立目录重建了固件与 SoC：

- 工具：GCC 14.2.0 `riscv64-unknown-elf-gcc`，Verilator 5.032，Yosys 0.52，
  LiteX 2024.12 + litedata/pythondata 依赖，JVM 1.8 运行的 pythondata VexRiscv
  SpinalHDL 生成器。
- VexRiscv 配置：`--iCacheSize=4096 --dCacheSize=4096 --csrPluginConfig=all`，
  生成文件 SHA-256 `f74417c861b32b918c1eb7347bb6465f2aec49b63f44aeac54cf33953a44bae1`
  （与原包 profile SHA `1ee38dc4...` 不同；`small` 配置下 mcycle/minstret 不可读，
  所以使用 `all` 暴露架构计数器）。
- 原包缺失的 3 个 BIOS smoke 目标从本地 Makefile `OBJECTS` 移除；缺失的
  `shared/rtl/{exp_q15_q6,silu_q11_q6}.mem` 由 `numeric_luts.h` 生成；
  Makefile 的 `VPATH` 指向 `$(COURSE_ROOT)/software` 与
  `$(COURSE_ROOT)/integration/litex/bios`。
- 因此重建基线 RTL 的周期数不等于冻结包记录（例如 P3-MINI-01 seed1：
  重建 52,815 cycles vs 冻结记录 54,219 cycles），差异来源是 profile 与
  缺失冷启动代码。**所有优化前后对照均使用同一重建基线、同一工具链与同一输入。**

输入镜像由 `scripts/export_student_mini_input.py` 从冻结
`data/golden/vectors.jsonl` 生成：1000 条 × 1936 字节，`inputs.bin` SHA-256
`baafeaeb6b75e03a6df72a6841d043140154d74bfcbede6011eaf69948c83bf6`。

## 2. 功能正确性

- 主机差分测试：原始/优化 `student_mini_execute` 对全部 1000 条输入逐位比较，
  0 差异；P3 helper 随机测试 600 万组（scale 边界、正负值、half-even 边界），
  0 差异；Nano `mini_native_scalar_expert` 与原始实现随机 50,000 组，0 差异。
- 优化后 RTL 全量：1000/1000 记录 PASS，`bit_mismatches=0`，`status_mismatches=0`
  （含 P1 330、P2 340、P3 330；含所有预期错误状态、RNE/饱和/BF16 边界）。
- 原始基线重建 RTL 全量：1000/1000 PASS，同样 0 差异。

原始日志与运行产物：`raw/base_rtl1000/`、`raw/opt_rtl1000/`
（`console.log`, `completion.json`, `inputs.json`, `bios.elf`, `bios.bin`,
`sim_rom.init`, `sim.v`）。

## 3. RTL 周期结果（mcycle），重建基线 vs 优化后

| 算子 | 记录数 | 基线平均 cycles | 优化后平均 cycles | 逐题几何平均加速 | 基线平均 instructions | 优化后平均 instructions |
|---|---:|---:|---:|---:|---:|---:|
| P1 | 330 | 23,770.37 | 22,063.76 | 1.1007× | 12,589.8 | 12,580.4 |
| P2 | 340 | 37,058.49 | 34,536.62 | 1.0995× | 19,772.0 | 19,776.4 |
| P3 | 330 | 76,792.91 | 26,321.94 | **2.3614×** | 37,125.3 | 11,987.1 |
| **全部 1000 题** | 1000 | — | — | **1.4155×** | — | — |

- 逐题最差加速比：1.0182×，**没有变慢超过 5% 的题**（实际上 1000 题全部更快）。
- P3 单题最大加速 4.306×，最小 1.116×（错误/极小用例受固定开销影响）。
- 对照冻结包记录：P3 平均 77,619.48 → 26,321.94 cycles（2.949×），
  1000 题几何平均 1.507×（P1 1.170×、P2 1.210×、P3 2.435×）。
- P1/P2 的加速来自代码体积/布局变化降低总线读取（`ibus_bytes` 下降），
  并非单独修改 P1/P2 算法；P1/P2 的指令数几乎不变，这一点在报告中如实说明。

汇总文件：`speedup_v1.json`（由 `compare_logs.py` 生成，输入为上述两个
`console.log`）。最终按评分口径的逐题几何平均（重建基线）= 1.4155。

## 4. 物理签核状态

见 `05-physical-status.md`（当前仍在准备真实物理流程，未完成的签核不会冒充 PASS）。
