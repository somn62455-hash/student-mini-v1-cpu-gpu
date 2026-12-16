# GitHub Upload Note (2026-12-16, updated)

This repository contains the CPU P3 optimization, RTL/NanoChat verification, plan-2 physical re-signoff, gate-level 1000-case replay, 30-window SAIF power evidence, B1 hand calculations, and reproduction scripts.

## Update in this commit (2026-12-16)
- Fixed the PDN VSS floating-island audit failure via `work/scripts/pdnfix_final.tcl` (delete 13 route-only met3 obstructions + add met4 VSS bridge), re-ran ORFS `6_report` successfully (73 metrics, errors=0, warnings=0); platform audit now reports PDN VDD PASS / VSS PASS, antenna 0, DRC 0; independent STA setup +0.021784 ns / hold +0.202363 ns; 30-window SAIF power re-run consistent.
- Added NanoChat 12 frozen CPU questions (12/12 token-exact on rebuilt optimized RTL test SoC) plus 3 open questions and model-behavior explanation (`work/evidence/08-nanochat-12q.md`, `work/evidence/nano12/`). A3 CPU claimed 4/5; post-route NanoChat gate-level replay remains HOLD.
- Added `work/REPRODUCE.md`, one-command verification `work/scripts/verify_deliverables.py` (15/15 PASS), and seeds/input_sha256 metadata in RTL result JSONs.
- Pre-fix physical evidence snapshot remains in `work/evidence/final_dfi2/` and `work_phys/final_dfi2/` for history.

## Large artifacts intentionally not committed
GitHub rejects files over 100 MB. The following post-fix final physical artifacts remain in the local workspace `work_phys/final_dfi2_pdnfix/` with SHA-256 in `work_phys/final_dfi2_pdnfix/SHA256SUMS.all`:
- `6_final.odb` (642.8 MB)
- `6_final.def` (261.5 MB)
- `6_final.spef` (184.3 MB)

All smaller final artifacts are included (`6_final.v`, `6_final.sdc`, complete `6_report.json/log`, reports, metrics, power/gatesim summaries, scripts).

## Current known limitations
See `work/evidence/06-physical-status.md`, `07-physical-final.md`, `08-nanochat-12q.md`, and `self_assessment.md`. Remaining HOLD/conditions: NanoChat post-route gate-level replay (A3.5), no pre-optimization post-route netlist speed comparison (A2 ×0.85), geometric macro-pin audit not run; physical implementation is the reconstructed plan-2 13-macro flat/DFI-boundary flow, not the frozen 37-macro baseline.
