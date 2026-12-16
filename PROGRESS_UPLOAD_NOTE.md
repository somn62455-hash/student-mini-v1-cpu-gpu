# GitHub Upload Note (2026-12-16)

This commit adds the CPU P3 optimization, RTL/NanoChat verification, plan-2 physical re-signoff, gate-level 1000-case replay / 30-window SAIF power evidence, B1 hand calculations, and reproduction scripts.

## Large artifacts intentionally not committed
GitHub rejects files over 100 MB. The following final physical artifacts remain in the local workspace `work_phys/final_dfi2/` and are listed with SHA-256 in `work_phys/final_dfi2/SHA256SUMS.final`:
- `6_final.odb` (642.8 MB)
- `6_final.def` (261.5 MB)
- `6_final.spef` (184.3 MB)

All smaller final artifacts are included here (`6_final.v`, `6_final.sdc`, reports, logs, metrics, power/gatesim summaries, scripts).

## Current known limitations
See `work/evidence/07-physical-final.md`, `work/evidence/06-physical-status.md`, and `work/evidence/self_assessment.md` for full disclosures. In particular, at the time of this commit the final physical database still has the known PDN VSS floating-island audit failure (`PSM-0069`), and `6_report.json` is incomplete; NanoChat post-route gate-level verification is HOLD.
