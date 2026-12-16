#!/usr/bin/env bash
set -e
ev=/mnt/d/student-mini-v1-cpu-gpu/work/evidence
cd "$ev"
find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS
cat > 00-INDEX.md <<'EOF'
# 证据索引（work/evidence）

| 文件/目录 | 内容 |
|---|---|
| `../REPORT.md` | 总报告（摘要/基线/优化/预测/消融/Nano/代价/物理最终/B1 手算/C 解释） |
| `../REPRODUCE.md` | 复现与一键校验说明（RTL 1000/消融、Nano 12 题、物理/PDN 修复） |
| `01-prediction.md` | 改动前预测（在首次优化 RTL 运行前写入） |
| `03-rtl-results.md` | 重建环境披露、正确性、1000 题 RTL 周期结果 |
| `04-ablation.md` | T1/T2 逐个关闭消融与计数器解释 |
| `05-nanochat.md` | NanoChat 首 token/每 token/整会话 cycles |
| `06-physical-status.md` | 最终物理重签核状态摘要与限制（PDN 修复后 VDD/VSS PASS、完整 6_report；Nano 门级 HOLD 等） |
| `07-physical-final.md` | 最终物理/门级/功耗实测、PDN 修复与 B1 手算、DFI 边界披露与偏差 |
| `08-nanochat-12q.md` | NanoChat 12 道冻结题逐 token 对齐 + 3 道开放题 RTL 原文、原因解释与 A3 证据 |
| `09-report-supplements.md` | B2.3 方案速度/面积/功耗/代价对比、C1 换格式/舍入实验、C3 排除其他解释对照、C4 迁移预测 |
| `format_alt_experiment.log`, `format_alt_experiment.c` | 100 万组边界样本上 RNE vs half-up/截断的 Q5.11/Q22/BF16 不一致率实验 |
| `nano12/` | Nano-only RTL 测试 SoC 的构建/运行证据：results.json、逐题 console/result 日志、自定义 prompt 容量镜像头/manifest、bios.bin、sim.v 与脚本 |
| `final_dfi2_pdnfix/` | **PDN 修复后最终小证据**：complete 6_report.json/log（73 指标 errors=0）、final_metrics/hold、audit VDD/VSS PASS、DRC/天线 0 报告、power_summary、门级/gatesim 记录（6_final.v 哈希未变）、修复与验证脚本 |
| `final_dfi2/` | 修复前历史快照（旧 6_report 533 B、旧 PDN FAIL 审计/测试日志、旧 final_metrics/功耗/门级记录），仅历史对照 |
| `self_assessment.md` | 按评分表口径的如实自评 |
| `versions.json` | 工具版本、关键源码 SHA-256、profile SHA-256、最终物理哈希 |
| `opt_software.patch` | 原包 vs 优化后三个 C 源文件的 unified diff |
| `reconstruction.patch` | 原包 vs 本次重建 Makefile/脚本的 diff |
| `source/` | 优化后最终三个 C 源文件 |
| `base_1000.json`, `opt1_1000.json` | 重建基线/优化后 1000 题 RTL 解析汇总（逐题 cycles、逐位检查） |
| `speedup_v1.json` | 逐题加速比、几何平均、最差题、变慢题清单 |
| `abl_t1_1000.json`, `abl_t2_1000.json` | 消融变体解析汇总 |
| `base_nano.json`, `opt_nano.json` | NanoChat 解析汇总（cycles/tokens/operator cycles） |
| `raw/base_rtl1000/`, `raw/opt_rtl1000/` | 原始 RTL 运行 console/completion/inputs/elf/bin/ROM/sim.v |
| `raw/abl_t1/`, `raw/abl_t2/` | 消融变体原始 console/completion/elf/bin/ROM |
| `raw/base_combined/`, `raw/opt_combined/` | 含 Nano 会话的 combined-v2 原始 console/completion/build.log |
| `raw/opt1000_cosim/`, `raw/opt1000_dfi_cosim/` | 普通与 DFI-boundary 优化固件 co-sim 原始 console/summary/trace |
| `SHA256SUMS` | 本目录所有证据文件 SHA-256 |
EOF
wc -l SHA256SUMS
