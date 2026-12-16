# 复现与结果校验说明

本文件给出从现有重建工作区重新运行/校验交付物的入口；原始冻结工作包
`D:\student-mini-v1-cpu-gpu\student-mini-v1-cpu-gpu` 未改动。工具版本和所有源码/输入
SHA-256 见 `evidence/versions.json`，证据索引见 `evidence/00-INDEX.md`，证据文件
完整性用 `evidence/SHA256SUMS` 校验。

## 1. 一键校验（约 10 秒）

在 WSL 中执行：

```bash
cd /mnt/d/student-mini-v1-cpu-gpu
python3 work/scripts/verify_deliverables.py
```

预期输出 `SUMMARY 15/15 PASS`：检查基线/优化 1000 题 0 mismatch、Nano 12 冻结题
逐 token 匹配、完整 ORFS `6_report.json`（errors/warnings=0）、PDN VDD/VSS PASS、
天线 0、DRC/天线报告为空、5 个 `6_final.*` SHA-256 与 `versions.json` 一致、setup/hold>0。

证据文件哈希校验：

```bash
cd /mnt/d/student-mini-v1-cpu-gpu/work/evidence
sha256sum -c SHA256SUMS
```

## 2. 环境与重建

- WSL2 Ubuntu、`riscv64-unknown-elf-gcc 14.2.0`、Verilator 5.032、Yosys 0.52、
  LiteX 2024.12 + pythondata-cpu-vexriscv、ORFS `aabf2a39`、本地 OpenROAD
  clean build `90e29809`（`/home/soclab/.local/bin/openroad`，无 Python 绑定）。
- VexRiscv profile：`VexRiscv_Full_4k`（`--iCacheSize=4096 --dCacheSize=4096
  --csrPluginConfig=all`），SHA-256 `f74417c8...a44bae1`。
- 原包缺失的 BIOS/Makefile/脚本绑定修复补丁：`evidence/reconstruction.patch`；
  优化源码补丁：`evidence/opt_software.patch`；优化后源文件：`evidence/source/`。
- 重建工具工作区：`/home/nay/cpup3/opt/sources`（CPU 固件/门级/物理流程），
  `work_scripts/` 保留各阶段实际运行脚本。

## 3. RTL 1000 题与消融

- 输入由冻结 `data/golden/vectors.jsonl` 导出为 `1000 x 1936 B`，
  SHA-256 `baafeaeb6b75e03a6df72a6841d043140154d74bfcbede6011eaf69948c83bf6`；
  结果 JSON 内 `seeds=[1..10]`、`input_sha256` 已写入（`base_1000.json`、
  `opt1_1000.json`、`abl_t1_1000.json`、`abl_t2_1000.json` 等）。
- 原始运行记录：`evidence/raw/{base_rtl1000,opt_rtl1000,abl_t1,abl_t2,
  base_combined,opt_combined}/`，含 `inputs.bin`、`inputs.json`、`console.log`、
  `completion.json`、`bios.bin/elf`、`sim_rom.init`。
- 解析与比较脚本：`work/tools/parse_cpu_log.py`、`check_results.py`、
  `work/scripts/speedup` 汇总见 `evidence/speedup_v1.json`。
- 在同一重建工具链上运行冻结包的 `scripts/run_student_mini_cpu.py`（需按
  `reconstruction.patch` 修补缺失绑定、设置 `STUDENT_MINI_*`/`COURSE_ROOT` 环境变量，
  并设置 10 ns 时钟），优化前/后固件分别在 `/home/nay/cpup3/opt/sources` 的
  parent/opt 源目录构建；原始命令与绑定哈希见各 `raw/.../completion.json`。
- 门级 1000 题全量 DFI trace 重放：`work/scripts/build_final_gate_verilator.sh`、
  `run_final_verilator.sh`（模型及 trace 在 `/home/nay/cpup3/work_gate/`），
  结果为 `verilator_final_report.json`（90,682,397 cycles，0 mismatch）。

## 4. NanoChat 12 冻结题 + 开放题（RTL）

在 `/home/nay/cpup3` 重建工作区执行：

```bash
bash work/scripts/run_nano12_build.sh
python3 work/scripts/nano12_run_questions.py --jobs 2
```

- `nano12_build_v2.py` 生成隔离 Nano-only 测试 SoC（prompt 段 16 token 容量，
  权重/tokenizer 与原镜像同一字节，运行时扫描 prompt 长度）。
- `nano12_run_questions.py` 为 12 道冻结题 + 3 道开放题生成各题 SDRAM init，
  运行 VexRiscv RTL `Vsim`，输出在 `/home/nay/cpup3/work_nano12/results.json`、
  `runs/q*/console.log`；副本见 `evidence/nano12/`。
- 12 道冻结题与 `data/nano/sessions.json` 逐 token 一致；详见 `08-nanochat-12q.md`。

## 5. 物理实现与 PDN 修复复现（WSL）

工作区 `/home/nay/cpup3`、ORFS `tools/orfs/flow`：

1. 布线/天线/时序 ECO 脚本保留在 `work_scripts/`：`run_dfi2_fresh_route.sh`、
   `run_antenna_rounds.py`、`run_eco_dfi2.py`、`tfix1..8.tcl`、`antfix1..6.tcl`；
   产生 `hierflat_dfi2/5_2_route.odb` 及中间数据库。
2. 最终装填/签核（含 PDN 修复）：`work/scripts/run_dfi2_finish.sh`（正常最终
   fill）与 `work/scripts/run_pdnfix_6report.sh`（带
   `PRE_FINAL_REPORT_TCL=work/scripts/pdnfix_final.tcl` 重跑 `do-6_report`）；
   成功标志：`6_report.json` 73 项指标 errors/warnings=0，VDD/VSS PSM-0040。
3. 平台审计与独立 STA：`work/scripts/run_pdnfix_validate.sh`，产物在
   `/home/nay/cpup3/work_phys/final_dfi2_pdnfix_work/`，副本在
   `evidence/final_dfi2_pdnfix/`。
4. 30 窗 SAIF 功耗（修复后 ODB/SPEF）：`work/scripts/run_power_pdnfix.sh`，
   结果 `evidence/final_dfi2_pdnfix/power_summary.json`。
5. 大产物（`6_final.odb/.def/.spef` 超过 GitHub 100 MB 限制）保存在
   `work_phys/final_dfi2_pdnfix/`，其 SHA-256 见 `SHA256SUMS.all`。

## 6. 已知未完成/条件

- 最终 `6_final.v` 的 NanoChat 布线后门级复验未测/HOLD（物理 ROM 是 opt1000 BIOS）。
- 优化前布线后物理网表未重建，A2 系数按 ×0.85 披露。
- 几何宏引脚审计 `audit_macro_pins.py` 需 OpenROAD Python 绑定，未运行。
- 重建物理实现为 13 宏扁平顶层 + DFI 边界，细节差异见 `06-physical-status.md`、
  `07-physical-final.md`。
