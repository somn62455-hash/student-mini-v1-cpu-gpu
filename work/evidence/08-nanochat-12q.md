# NanoChat 12 道冻结题与开放问题 RTL 复验（2026-12-16，A3 补充）

## 1. 运行方式与边界

- 目标：在**重建的优化后 VexRiscv RTL**（`VexRiscv_Full_4k`，`csrPluginConfig=all`）上跑齐
  `data/nano/sessions.json` 的 12 道 CPU 冻结题，并补跑开放问题，取得逐题 token、
  回答原文和 cycles；全部使用模型权重/词表原镜像，未改模型、未引入 golden 查表。
- 现有 `combined_mini_bios_v2` 的 prompt 段编译容量只有 6 token（仅够“你好呀”等
  短问题）。为了覆盖 12 道题（最长 prompt 13 token），新建了隔离的 **Nano-only**
  测试 SoC：
  - 模型镜像权重、tokenizer、各段偏移与 `local-image-ed5a/image.bin` 字节一致；
  - 仅把 prompt 段（offset 15424）容量从 24 B 扩为 64 B（16 个 uint32 token），
    generated tokens 仍从 offset 15488 开始，其他段不变；
  - 固件复用 `combined_mini_bios_v2/student_mini_native_session_v2.c` 的运行时
    prompt 长度扫描逻辑（按 ASSISTANT token=3 定界），并链接优化后的
    `student_mini_native_nano.c` / `operator_scalar.c`；
  - 该测试 SoC 只执行 Nano 会话，不改变模型数值、训练/推理算法、时钟（10 ns/1 MHz
    仿真 sys_clk 同现有课程模型）或测试输入。
- 构建与原始记录：`scripts/nano12_build_v2.py`、`run_nano12_build.sh`、
  `build_driver.log`、`image/student_mini_native_image.h`、`image/manifest.json`、
  `image/bios.bin`、`image/sim.v`。
- 每题运行：重新生成对应 prompt token 的 SDRAM 初始化文件，独立运行 `Vsim`
  subset（同一编译好的 `Vsim`/firmware，只改 SDRAM 中模型镜像的 prompt 段）；
  进度与结果在 `results.json`、`logs/qXX_*.console.log`、`logs/qXX_*.result.json`。

## 2. 12 道冻结题结果（与 sessions.json 逐 token 对比）

**12/12 PASS：状态均为 0，生成 token 序列逐项一致，解码文本与 `expected_text` 一致。**

| idx | question | 生成 tokens | 解码文本 | 期望匹配 | cycles |
|---:|---|---|---|---|---:|
| 0 | 你好呀 | `[23,52,109,4]` | 你好！ | PASS | 3,708,881 |
| 1 | 早上好 | `[23,52,109,4]` | 你好！ | PASS | 3,697,850 |
| 2 | 嗨 | `[23,52,109,4]` | 你好！ | PASS | 3,009,865 |
| 3 | 你叫什么 | `[67,73,58,30,68,8,4]` | 我是小助手。 | PASS | 6,026,408 |
| 4 | 你是谁呀 | `[67,73,58,30,68,8,4]` | 我是小助手。 | PASS | 6,024,241 |
| 5 | 介绍自己 | `[67,73,58,30,68,8,4]` | 我是小助手。 | PASS | 6,027,110 |
| 6 | 今天天气怎么样？ | `[67,69,84,97,90,56,71,51,82,8,4]` | 我无法获知实时天气。 | PASS | 10,836,872 |
| 7 | 今天会下雨吗？ | `[67,69,84,97,90,56,71,51,82,8,4]` | 我无法获知实时天气。 | PASS | 10,344,891 |
| 8 | 现在冷不冷？ | `[67,69,84,97,90,56,71,51,82,8,4]` | 我无法获知实时天气。 | PASS | 9,866,678 |
| 9 | 一加一等于几？ | `[92,16,15,8,4]` | 等于二。 | PASS | 5,780,628 |
| 10 | 1+1是多少？ | `[92,16,15,8,4]` | 等于二。 | PASS | 5,779,544 |
| 11 | 一加一？ | `[92,16,15,8,4]` | 等于二。 | PASS | 4,676,209 |

原始期望来自 `data/nano/sessions.json`（CPU sessions）；比较时同时比较 token 序列
长度/顺序/每个 token ID（不是只比文本）。`results.json` 中 `frozen=12`、
`all_match=true`；控制台原始 `STUDENT_NATIVE_TOKEN` 行在 `logs/q*_frozen*.console.log`。

## 3. 开放问题结果（RTL 实际输出）

| idx | question | 生成 tokens | 回答原文 | cycles | 评估 |
|---:|---|---|---|---:|---|
| 14 | 你好吗？ | `[23,52,109,4]` | 你好！ | 4,046,596 | 合理问候语 |
| 13 | 今天北京天气怎么样？ | `[67,69,84,97,90,56,71,51,82,8,4]` | 我无法获知实时天气。 | 11,808,011 | 如实说无法获知实时天气，未编造天气事实 |
| 12 | 根号2等于几？ | `[67,69,84,97,90,56,71,51,82,8,4]` | 我无法获知实时天气。 | 10,362,029 | 未编造数值；超出词表字符（根/号→UNK 5）触发拒答模板，回答措辞落在天气模板而非“根号/数学”，属答非所问而非编造事实 |

## 4. 为什么模型这样回答（A3.4 解释）

依据 `data/nano/model-card.json` 与训练输入 `inputs.json`：
- 模型结构冻结为 1 层、hidden=16、1 head、vocab=256（字符级 tokenizer，
  special=PAD/BOS/USER/ASSISTANT/EOS/UNK=0..5，实际使用 112 个 token ID），
  上下文 32、最多生成 12 tokens；模型卡记录总参数 11,344（字符级小模型）。
- 训练集 718 条，严格限定在 4 个固定领域：greeting 178 条、identity 180 条、
  weather 180 条、arithmetic 180 条；每个领域都是少量模板答案：
  - greeting 训练样例回答“你好！”；
  - identity 回答“我是小助手。”；
  - weather 回答“我无法获知实时天气。”（模型没有实时天气数据源）；
  - arithmetic 训练只覆盖 1+1 等基础式，回答“等于二。”。
- 因此冻结 12 题的输出是上述 4 个已学模板的复现；`今天天气怎么样？` 本身虽只在
  test 集（不在 train/validation 精确重复），但模型学到的是 weather 领域模板，
  所以仍输出“我无法获知实时天气。”而不是编造天气。
- `根号2等于几？` 的“根”“号”不在 106 个有效字符词表中（映射为 UNK=5），且训练
  没有一般数学推理，模型未能区分数学/天气领域，回落到已学拒答模板“我无法获知
  实时天气。”；它没有编造数字答案，但措辞不准确，报告如实保留原始输出。

## 5. 评分对应关系

| 检查点 | 当前证据 | 结论 |
|---|---|---|
| A3.1 12 道冻结题 CPU | 本文件第 2 节 12/12 逐 token PASS；`logs/` 原始 console | 1/1 |
| A3.2 开放问题 CPU | “今天北京天气怎么样？”如实说“我无法获知实时天气。” | 1/1 |
| A3.3 不编造 CPU | 开放天气题如实拒答；“根号2”未编造数值（答非所问已在第 4 节解释） | 1/1 |
| A3.4 讲清原因 CPU | 第 4 节按词表/训练领域/模型卡解释四类模板及 UNK 回落 | 1/1 |
| A3.5 真实执行 CPU | RTL 已执行 12+3 题；**最终布线后网表 6_final.v 仍不含 NanoChat ROM，未测/HOLD** | 0/1 |
| GPU A3 | 未做 | 0/5 |

注：本次是隔离的 Nano-only RTL 测试 SoC（仅 prompt 段容量扩为 16 tokens），不是
最终 `6_final.v`（后者仍是 opt1000 1000 题 BIOS）；A3.5 的布线后网表复现仍需另建
NanoChat ROM 物理变体，当前如实保留 HOLD。
