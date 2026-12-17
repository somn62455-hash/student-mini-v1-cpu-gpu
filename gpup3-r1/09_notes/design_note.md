# GPU-P3-R1-pow2-fastpath 设计与等价性说明

## 父版本与本改动

- 父版本：发布包 `student-mini-v1-cpu-gpu` 的基线 GPU P3 内核（`integration/vortex/platform_full.cu` SHA-256 `a782df1ff5c418c2fbf7170f6841413a3228fe33498b943b62eeb6765684d62a`）。
- 候选只改动一个文件：`integration/vortex/platform_full.cu`，候选 SHA-256 `b488ef7144fd986027108049bb3b0b9e0c2af285954c6215be3c41498d7a55a4`。
- 硬件边界（Vortex 核 + 四个象限的布线后网表、DEF、SPEF、SDC、宏划分与宏模型）未改动；候选不新增、不修改任何 RTL 或物理输入。`project-banked.v` 使用与基线控制运行完全相同的重建映射结果（SHA-256 `f3f4b81739053f04ddb72aae82251473926a6dd7bc90a29df438e96a7a07356a`，含 icache LATENCY=3 的基线切分），候选与基线只差编译进 GPU 的内核源码。

## 基线 P3 内核的数值热点

`software/student_mini_scalar.c` 中 P3 路径对每个激活专家、每个输出维度 j（16 个）执行：

1. `course_int32_scale_to_q5_11(gate_dot, input_scale*gate_scale, &g)` 与 `up` 同理；
2. `course_silu_q11(g)` 查表；
3. `course_q22_requantize_int8((int64_t)silu * u, intermediate_scale, &q)`；
4. 16 路 down 点积，最后 `course_bf16_rne_bits`。

在 GPU 编译路径中，这四个数值原语由 `platform_full.cu` 定义，基线用 `noinline, optnone` 禁止内联和优化。对有效 P3 用例，缩放因子（golden 中只出现 2 的幂：1.0、2^-6、2^-16、2^16；非法缩放因子会提前返回）的 FP32 尾数为 0，即解码后的 24 位 `significand == 0x800000 = 2^23`。基线仍然：

- 每次函数调用走完整 ABI/栈帧（P3 每个中间维至少 3 次数值原语调用）；
- 执行 64 位符号-幅值变换函数调用；
- 在 `gpu_round_even_u64` 中通过逐位移位循环求除数 2 的幂的移位量，再做一次 64 位余数比较。

## 候选改动

1. 将数值辅助函数（含 `gpu_round_even_u64`、`course_gpu_int32_scale_to_q5_11`、`course_gpu_q22_requantize_int8` 等）强制内联；
2. 新增 `gpu_round_even_pow2_u64(numerator, shift)`：对 2 的幂除数 `2^shift` 直接做移位、取余数、比较半值并按“正好一半取偶”递增，不需要循环；
3. `course_gpu_int32_scale_to_q5_11`：当 `significand == 2^23` 时走精确闭式
   `scaled = round_even(magnitude * 2^(exponent-116))`，正移位直接左移，负移位调用 `gpu_round_even_pow2_u64`，再按原规则对 INT16 饱和；
4. `course_gpu_q22_requantize_int8`：当 `significand == 2^23` 时，保留原溢出检查与移位得到 `numerator`，随后用 `gpu_round_even_pow2_u64(numerator, 23)` 替代通用 `gpu_round_even_u64(numerator, significand)`；
5. 非 2 的幂尾数与非法/越界缩放因子继续走原通用分支，输出语义与错误码不变。

## 等价性论证

设 `magnitude = |value|`，`significand = 2^23`，FP32 指数解码为 `exponent`。

- Q5.11 原式：`product = magnitude * 2^23`，`shift = exponent - 139`，`scaled = round_even(product * 2^shift)`（`shift<0` 时为 `round_even(product, 2^-shift)`）。由于 `2^23 * 2^(exponent-139) = 2^(exponent-116)`，这正是候选的闭式，移位量范围在合法缩放因子下为 `[-5, 27]`，中间结果不超过 58 位，仍在 `uint64_t` 内。
- Q22→INT8 原式：`shift = 128 - exponent`；若 `shift >= 0` 先检查 `magnitude > UINT64_MAX >> shift` 并左移，否则右移，再计算 `round_even(numerator, 2^23)`。候选只把最后的除数 `2^23` 用移位-半值比较实现，输入与饱和规则完全相同。
- 主机的 17,456,000 组差分测试（`test_fastpaths.cpp`，包括全部 2^-16..2^16 的 2 的幂、边界值、随机 FP32 缩放因子、非法输入与大量 INT16×INT16 乘积）中，候选与父函数/输出逐位一致，0 个差异。

## 复杂度与预期效果

- 硬件、时钟、输入、seed、golden 与编译选项不变；改动只减少 GPU 内核的指令数、函数调用和寄存器/栈访问。
- 样例 P3-MINI-01 seed 1 实测：基线与候选指令数 18,856 → 8,410（-55.4%），周期 211,720 → 99,866（2.120×），输出位与 baseline/golden 一致。
- 全 1000 题和分类汇总见 `08_report/` 与 `03_rtl/` 的原始记录。

## 消融后的修正结论（2026-12-15/16）

对 P3 330 条做逐项关闭对照：

| 变体 | P3 几何平均 | P3 总周期 | P3 总指令 |
|---|---:|---:|---:|
| 基线 | 1.000× | 98,464,821 | 8,910,929 |
| 仅内联（无快速路径） | 1.003× | 98,321,520 | 8,872,449 |
| 仅快速路径（不内联） | 1.902× | 43,446,730 | 3,770,118 |
| 完整候选（内联+快速路径） | 1.897× | 43,653,220 | 3,786,808 |

收益几乎全部来自 2 的幂快速路径；强制内联在 P3 上没有正收益，完整候选比仅快速路径少 0.25% 且多 16,690 条指令。后续清理可去掉 `always_inline` 改动，只保留快速路径。

## GPU NanoChat RTL 实测（2026-12-16）

在同一映射 Vortex RTL（映射 physical-core 边界 + OpenRAM 行为模型，10 ns 时钟）上，用候选/基线的 `platform_full.cu` 分别构建 `native_nano` 设备投影，跑 12 道冻结 GPU NanoChat 题（81 token）和开放题“根号5等于几？”。协议与原始数据见 `07_nano/measurement_protocol.json`、`07_nano/nano_summary.json` 与 `07_nano/transcripts/`。

- 正确性：基线 12/12、候选 12/12 token 逐位等于 host golden；候选与基线每一步 hidden/logits 逐位相同；TTFT 预填充变体首 token 与首步状态全部匹配。
- 硬件周期（MPM PERF，墙钟不算）：E2E 总周期 144,053,549（基线）→ 144,823,524（候选），候选慢 0.532%（12 题均慢 0.448–0.580%）；TTFT 均值 5,269,287 → 5,302,945 周期（慢 0.639%）；TPOT 均值 1,140,312 → 1,145,246 周期/token（慢 0.433%）。
- 原因：Nano 的模型缩放因子绝大多数不是 2 的幂，P3 快速路径分支几乎不命中；强制内联把通用分支复制到多个调用点，总指令数 13,302,241 → 13,338,849（+0.238%），周期 +0.532%，与消融结论“强制内联无正收益”一致。按评分表 D.4 主指标为整次会话 E2E，本候选未变快，计 0 分，并在 D.5 如实报告。
- 开放题：冻结 11,344 参数模型对“根号5等于几？”输出 `我无法获知实时天气。`（11 token 与 host 参考一致）；该题首 3 个字符不在 106 字符词表内（UNK），输出为答非所问而非编造事实。候选 RTL 的 12 题 token 已验证；布线后网表上的 Nano token 复现尚未执行（A3.5 HOLD）。
