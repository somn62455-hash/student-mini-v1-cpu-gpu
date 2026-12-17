# GPU-only progress upload (2026-12-17)

This folder is the GitHub-uploaded snapshot of the GPU-only `student-mini-v1-cpu-gpu` work package (`D:\gpup3\gpup3-r1`).

## Included results (all backed by files in this folder)
- GPU RTL candidate `GPU-P3-R1-pow2-fastpath`: 1000/1000 PASS, P3 geomean **1.897127x** (total cycles 98,464,821 -> 43,653,220), all-1000 geomean **1.270084x**; ablation: inline only 1.003x, fast-path only 1.902x, full 1.897x.
- GPU routed-netlist gate replay: **2000/2000 records complete** (1000 questions x baseline/candidate), 0 mismatched cycles, 0 races; baseline 182,766,672 checked cycles vs candidate 124,024,840, window ratio 0.6786 (P3 0.4496, P2 0.9389, P1 0.9690). See `04_gate/gpu_gate_full_summary.json` and `04_gate/p3_gate_full_summary.json`.
- Physical signoff (hardware unchanged, reused and rechecked): full-chip STA setup WNS +0.090 ns, hold WNS +0.178 ns, TNS 0; top + 4 blocks DRC 0, antenna 0; block instance area 15.98877 mm2; hardware identity matches packaged design. See `05_physical_signoff/`.
- Power/energy (P3-MINI-01 seeds 1-10, routed netlist + SPEF + SAIF): baseline mean 1262.535 mW / 2.7130 mJ; candidate 1263.956 mW (+0.113%) / 1.3019 mJ (-52.01%). See `06_power/power_summary_10seed.json`.
- GPU NanoChat mapped-RTL sessions (12 frozen questions, 81 tokens + open question): tokens bit-exact vs golden; candidate E2E slower by 0.532% (D.4=0, reported honestly); TTFT +0.639%, TPOT +0.433%. See `07_nano/nano_summary.json`.
- Nano gate-level reproduction attempt (`你好呀`): candidate RTL trace 7,308,652 cycles; gate replay first mismatch at cycle 91701 in `mem_req_data_o` (175 bits, output bits 924..1243; actual write data words 22..31 are 0xbaadf00d poison), full fast replay 7,169,744 mismatched cycles, 0 races; original engine on truncated 92,000-cycle trace gives the same first mismatch (cycle 91701). Baseline RTL trace (7,267,832 cycles) also fails with the identical 175-bit mask at cycle 91418 (283-cycle offset), pointing to a deterministic RTL-vs-gate/model discrepancy on the Nano path rather than candidate source or fast-engine artifact. A3.5 gate-level token reproduction remains FAIL/HOLD. See `07_nano/gate_hello_summary.json`, `07_nano/gate_hello_results/` and `07_nano/gate_hello_base_results/`.

## Scope and HOLD
Project scope is GPU-only (CPU optimization/gate/Nano out of scope). Current HOLD items: GPU Nano gate-level token reproduction (A3.5; one question attempted and failed as above), full 1000-question power/memory-traffic not measured (explicitly stated as unmeasured), baseline RTL full local rerun remains package + 20 local controls.

## Large files omitted from GitHub
GitHub rejects files >100 MB and this upload drops 42 files >10 MB (~3.84 GB) for practical repository size; every omitted file is listed with SHA-256/bytes in `OMITTED_LARGE_FILES.json` and in `MANIFEST.full.sha256`. Omitted sets: 20 frozen-seed `window.saif` files, 4 SPEF files under `06_power/net`, gate-model netlists/program files, one boundary JSON, and large STA/batch logs. The full package remains in the local workspace `D:\gpup3\gpup3-r1`; MANIFEST.sha256 here is the curated manifest for the uploaded files, while MANIFEST.full.sha256 is the original full manifest.

## Verify
From this folder:
```bash
python3 10_scripts/verify_all.py
```
Expected: PASS (1000 RTL records, gate_records 20 frozen P3-MINI-01 summary, gpu_gate_records 2000, gpu_gate_matched_pairs 1000).
