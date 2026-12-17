# GPU 门级回放运行手册（GPU-only）

## 目标记录
- RTL 基线/候选：1000 题 RTL 基线（包内 + 本地抽检）与 1000 条候选 RTL 记录已完成。
- 布线后网表：需要 GPU 1000 题 × 基线/候选 = 2000 条 `gatesim.json` 记录（P1 330 题、P2 340 题、P3 330 题）。
- 其中 P3-MINI-01 seeds 1–10（ordinal 660–669）基线/候选共 20 条已冻结进 `04_gate/gate_replay_summary.json` 与 `06_power/power_summary_10seed.json`。

## 端口轨迹（RTL 活动）
- 已全部生成：ordinal 0–999 基线/候选各 1000 条 `port-trace.txt`（含 P3 670–989、P1/P2 0–659 与 990–999）。最近一次核验：baseline_total=1000、candidate_total=1000。
- 生成命令模板（在对应仓库根目录执行；`--shards N --shard k` 分片）：
  `python3 scripts/run_student_mini_gpu_activity_trace.py run --work <activity-work> --shards 2 --shard <k> --ordinals $(seq 0 659)`
  以及 `--ordinals $(seq 990 999)`。
- 日志：`04_gate/logs/activity_*`。

## 门级回放
- 引擎：原始 `04_gate/engine/gatesim`（SHA-256 `c4cb0595…`）保留，用于冻结的 660–669 记录；其余记录使用 `04_gate/engine/gatesim_fast`（源码 `10_scripts/gatesim_fast.cpp`，SHA-256 记录在 `04_gate/gate_engine_equivalence.json`）。优化内容为纯时钟树锥折叠（30,906 个 buffer/inverter、14,090 个叶时钟网，无数据输入，对扇出闭合）、边沿活跃组/宏事件预计算、时钟网 SAIF 解析统计、仅更新变化输入位、输出比较跳过 qualify 关闭位；若结构前提不满足自动回退原行为。等价性验证：ordinal 770 基线完整生产回放（30,044 检查周期）与 ordinal 0 基线 3000 周期截断回放的 `gatesim.json` 和 `window.saif` 与原始引擎字节一致，完整 770 回放 94.48 s → 11.05 s。
- P3 其余题（ordinal 670–989）：`bash /mnt/d/gpup3/scripts/run_p3_gate_batch4.sh 4 > 04_gate/logs/p3_batch4_main.log 2>&1`。脚本可断点续跑（已有 `gatesim.json` 的 ordinal 跳过，未完成目录重跑）。
- P1/P2（ordinal 0–659、990–999）：`bash /mnt/d/gpup3/scripts/run_p12_gate_batch4.sh 4 > 04_gate/logs/p12_batch4_main.log 2>&1`；`rtl-work` 使用 activity work（其 `runs/<ordinal>-c0/record.json` 含 RTL 周期/指令）。
- 自动衔接：后台 watcher 等待 `p3_batch4_main.log` 出现 `P3_GATE_BATCH_DONE` 后自动启动 P1/P2 批（输出 `04_gate/logs/p12_batch4_main.log`）。
- 当前快照（2026-12-16T16:23:18Z）：**GPU 门级全量完成**：1000 题 × 基线/候选 = **2000/2000 条**（基线 1000 条检查 182,766,672 周期、候选 1000 条检查 124,024,840 周期，全部 0 不一致、0 races，窗口周期比 0.6786；分算子 P3 0.4496、P2 0.9389、P1 0.9690；见 `04_gate/gpu_gate_full_summary.json`、`04_gate/gate_progress.json`）。其中 P3 全量 660 条另见 `p3_gate_full_summary.json`。两条零字节 gatesim.json（基线 301、候选 307，磁盘故障期间写入失败）已删除重跑通过。
- 磁盘保护：P1/P2 批处理使用 `--discard-saif`，每条回放后删除 `window.saif`，只保留 `gatesim.json`/`gatesim.log` 证据；冻结的 660–669 共 20 条 SAIF 保留。WSL ext4 内部曾因 1249 个非冻结 window.saif 占用约 178 GB 触发 I/O 错误，清理后 gpup3 目录约 3.9 GB；如需再次生成完整 SAIF，应先确认宿主 D 盘空间并用批处理外的方式分批生成/归档。
- 轨迹完整性：基线/候选各 1000 条 `port-trace.txt` 均 `record.json complete=true`。候选最初有 44 条因宿主 teardown 崩溃（输出/轨迹尾部缺 `E`）导致 `complete=false`，已删除重跑并全部通过；门级批处理失败后重跑前必须先检查 `record.json.complete`。
- 监控：
  - `04_gate/gate_progress.json`（由 `10_scripts/summarize_gate_progress.py` 生成，含逐 ordinal、算子汇总、轨迹就绪数、UTC 时间）；
  - 当前运行 `ps -eo pid,pcpu,etime,args | grep -E 'engine/gatesim|run_gate_replay'`；
  - 每个记录：`04_gate/replay_{baseline,candidate}/<ordinal>-c0/{gatesim.json,window.saif,gatesim.log}`。
- 校验要求：每条必须有 `checked_cycles > 0`、`mismatched_cycles == 0`、`races == 0`；若有失败保留原始日志并单独分析，不删除失败证据。
- 并发经验：当前主机（4 核 8 线程 i9-13900H WSL，另有宿主负载）上 4 个 gatesim + 轨迹生成并行可行；轨迹生成结束后 4 个 gatesim 可获得更多 CPU。
- 完成后：把所有完整记录合并进 `gate_replay_summary.json`、刷新 `MANIFEST.sha256`、运行 `10_scripts/verify_all.py`，并更新报告 D.2/A2 覆盖说明。不要在批处理运行中把活动目录写进最终清单；`make_manifest.py` 当前只冻结 ordinal 660–669 的 P3-MINI-01 门级证据，背景批记录由 `gate_progress.json` 跟踪。
