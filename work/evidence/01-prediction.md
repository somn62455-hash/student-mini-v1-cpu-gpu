# CPU P3 optimization prediction (recorded before any optimized RTL measurement)

Date: 2026-12-15 (UTC+8), before first RTL simulation of the optimized firmware.

## Parent baseline evidence (frozen package)

- `data/records/cpu.jsonl`, 330 P3 records: mean cycles = 77619.5 (range 1160..114942),
  mean CPI ~ 2.1 (e.g. P3-MINI-01 seed 1: 54219 cycles / 25385 instructions).
- `sources/software/student_mini_scalar.c` P3 branch calls per output row:
  16x (2 dot16 + 2 `course_int32_scale_to_q5_11` + 1 `course_silu_q11` +
  1 `course_q22_requantize_int8`) + 16x (1 dot16 + soft-float int->float + mul + BF16).
- RV32IM `-Os` object disassembly (GCC 14.2, no LTO) shows inside the 16-iteration
  gate/up loop: repeated `word(p,16..19)` byte assembly, `__mulsf3` scale products,
  two 64-bit `__udivdi3/__umoddi3`-based helpers, and `course_silu_q11` call.
  `student_mini_scalar.o .text = 3244 B`, `operator_scalar.o .text = 3528 B`.

## Planned changes and static prediction

T1 (hoist + inline): compute `scale_a*gate_scale`, `scale_a*up_scale` once per call,
inline word loads, dot16, RNE rounding and BF16 rounding. Removes 30 redundant
soft-float multiplies, ~90 `word()` calls and ~12 helper calls per row.

T2 (exact integer arithmetic):
- Q5.11 scaling: replace 64-bit division by explicit 32-bit limb shift/RNE; entry
  product is <2^19 * 2^24 = 2^43 (gate/up dot bound 16*128*127 = 260096).
- Q22->INT8 requantization: saturate against 127*S / 128*S before forming the
  shifted numerator; when rounding is required the numerator is < 2^31, so one
  RV32 `divu`/multiply-remainder replaces `__udivdi3/__umoddi3`.
- Inline Q5.11->Q6 RNE + shared LUT lookup (int16 input, no clamp needed).

Estimated dynamic instructions per P3 row (baseline ~25k for 1 row, ~50k for 2 rows):
- gate/up/requant loop: 16 x (~285) ~= 4.6k vs ~16k-18k baseline
- down/output loop: 16 x (~185) ~= 3.0k vs ~5k-6k baseline
- validation/setup ~= 1k
Predicted ~8.5k-10k instructions/row (~0.35x baseline). With unchanged CPI/cache
behaviour, predicted 2-row cycles ~= 35k-45k (vs 100k-107k), 1-row ~= 20k-25k
(vs 53k-56k), i.e. **P3 per-case speedup 2.2x-2.8x**.

Predicted whole-CPU geometric mean over 1000 tasks (P1/P2 unchanged at 1.0):
`G = (1.0 * 1.0 * S_p3)^(1/3) = S_p3^(1/3)`.
For S_p3 = 2.4, G ~= 1.34 (34% geometric-mean cycle reduction), above the 5%
threshold for D.1. P1/P2 risk: none functionally; possible small cycle shift if
firmware layout changes code/cache addresses (recorded separately).

NanoChat prediction: `mini_native_scalar_expert` uses the same gate/up/down
structure, `course_int32_scale_to_q5_11`, `course_silu_q11` and
`course_q22_requantize_int8`; P3 operator cycles are observed per session
(`STUDENT_NATIVE_OPERATOR op=3`). Predicted P3 share reduction >=2x, so whole
session cycles predicted faster by at least 2% if P3 accounts for >=4% of the
session; first-token, per-token and whole-session cycle times will all be
reported.
