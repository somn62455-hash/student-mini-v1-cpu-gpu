# GPU-only progress upload (2026-12-17, updated)

This folder is the GitHub-uploaded curated snapshot of the GPU-only `student-mini-v1-cpu-gpu` work package (`D:\gpup3\gpup3-r1`). Files >10 MB are omitted here and listed in `OMITTED_LARGE_FILES.json` and `MANIFEST.full.sha256`; the complete local package remains at `D:\gpup3\gpup3-r1`.

## Included results (all backed by files in this folder)
- GPU RTL candidate `GPU-P3-R1-pow2-fastpath`: 1000/1000 PASS, P3 geomean **1.897127x** (total cycles 98,464,821 -> 43,653,220), all-1000 geomean **1.270084x**; ablation: inline only 1.003x, fast-path only 1.902x, full 1.897x.
- GPU routed-netlist gate replay: **2000/2000 records complete** (1000 questions x baseline/candidate), 0 mismatched cycles, 0 races; baseline 182,766,672 checked cycles vs candidate 124,024,840, window ratio 0.6786 (P3 0.4496, P2 0.9389, P1 0.9690). See `04_gate/gpu_gate_full_summary.json` and `04_gate/p3_gate_full_summary.json`.
- Physical signoff (hardware unchanged, reused and rechecked): full-chip STA setup WNS +0.090 ns, hold WNS +0.178 ns, TNS 0; top + 4 blocks DRC 0, antenna 0; block instance area 15.98877 mm2; hardware identity matches packaged design. See `05_physical_signoff/`.
- Power/energy (P3-MINI-01 seeds 1-10, routed netlist + SPEF + SAIF): baseline mean 1262.535 mW / 2.7130 mJ; candidate 1263.956 mW (+0.113%) / 1.3019 mJ (-52.01%). See `06_power/power_summary_10seed.json`.
- GPU NanoChat mapped-RTL sessions on the matched 57-cycle cut boundary `01_design/boundary_final_cut` (12 frozen questions, 81 tokens + open question): tokens bit-exact vs golden; candidate E2E slower by **0.525%** (D.4=0, reported honestly); TTFT +0.630%, TPOT +0.429%. Candidate E2E total 146,399,331 -> 147,171,894 cycles. See `07_nano/nano_summary.json`.
- **Nano routed-netlist token reproduction (A3.5): PASS for 3 representative full sessions.** Root cause of the earlier failure was resolved in the evidence chain: old `gatesim` had same-edge macro write-before-read order (cycle 91701 `0xbaadf00d` poison), fixed in `gatesim_fast_macrofix` (read old word before write, matching Verilog nonblocking semantics); and the previous `boundary_icache3` RTL used upstream 17-cycle FDIV/FSQRT while the frozen netlist was built with the package 57-cycle sign-cut FDIV/FSQRT (+ 3-cycle signed33 multiplier + hold-idle RAM wrapper + 3-stage icache). The reconstructed matched boundary `01_design/boundary_final_cut` (project-banked SHA-256 `e3f0b9a2...`) reproduces GPU P3 candidate ordinal 660 cycles/output/port-trace bytes exactly (`04_gate/matched_boundary_control.json`). On the matched RTL, 13/13 candidate Nano RTL sessions match golden tokens; full gate replay with `gatesim_fast_macrofix` on the frozen routed netlist passes for **你好呀** (7,418,871 checked cycles), **嗨** (5,959,337 cycles), **早上好** (7,405,487 cycles), all 0 mismatched cycles, 0 races. See `07_nano/nano_gate_summary.json`, `07_nano/gate_sessions_matched/`, `07_nano/diagnostics/root_cause.json`; old failure evidence remains under `07_nano/gate_hello_*`. Other 10 RTL sessions' tokens are verified; their port traces >10 MB are omitted from this GitHub snapshot but present in the local package.

## Scope and remaining coverage limits
Project scope is GPU-only (CPU optimization/gate/Nano out of scope). Remaining limits are stated honestly: only P3-MINI-01 seeds 1-10 power was measured (other 990 GPU questions' power not measured); memory-traffic counters cover 17/1000 RTL records only; baseline full RTL local rerun remains package + 20 local controls; Nano gate replays cover 3 representative sessions (all 13 RTL sessions complete).

## Large files omitted from GitHub
51 files > 10 MB (4258325164 bytes, ~4.26 GB) are listed with SHA-256/bytes in `OMITTED_LARGE_FILES.json` and in `MANIFEST.full.sha256`. The local full package remains `D:\gpup3\gpup3-r1`.

## Verify
From this folder (stdlib Python 3):
```bash
python3 10_scripts/verify_all.py
```
Expected: PASS (1000 RTL records, gate_records 20 frozen P3-MINI-01 summary, gpu_gate_records 2000, gpu_gate_matched_pairs 1000, matched boundary/Nano gate checks pass; omitted >10 MB files are skipped as documented in `OMITTED_LARGE_FILES.json`).
