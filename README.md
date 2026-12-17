# Context Retention Bench

> **兄弟仓库（生产管线版）：**[aidless/compaction-retention-bench](https://github.com/aidless/compaction-retention-bench)
> 是同一批 5 案例 / 25 cells 一次性实验的另一份独立整理，额外包含生产 split-feed 真管线、修剪器消融、
> 重复性四轮与 `verify.py` 断言；本仓库停在一次性压缩臂。

> **Compress to 35% of the material. What does the agent still remember?**
>
> 上下文压缩省窗口，但省掉的会不会正是答案所需的那一句？本仓库把「压缩后还记得住吗」做成可复跑的两条线：**证据留存率**（gold 短语逐字还在不在）与 **答案分**（用压缩后的上下文答题，事实命中多少），并同时记录分母：材料 → 压缩后材料 → 请求 prompt token。

## 首轮结果（25 cells，5 案例 × 5 臂，同一压缩预算 ≈ 35% 材料）

| arm | evidence retention | answer score (lexical) | judge score | ctx ratio | prompt tokens (rel. to full) | wall ms |
|---|---|---|---|---|---|---|
| full（不压） | **1.000** | **0.933** | 1.000 | 1.000 | 2669（1.000） | 7,098 |
| edge（首尾截断） | 0.567 | 0.467 | 0.567 | 0.355 | 1011（0.389） | 5,620 |
| keyword（问句词命中行） | 0.763 | 0.583 | 0.650 | 0.247 | 749（0.307） | 7,450 |
| summary（分块 LLM 摘要） | 0.703 | 0.700 | 0.767 | 0.293 | 934（0.353） | 161,887 |
| **dsh**（复刻 DSH compaction 提示词） | **0.417** | **0.333** | 0.333 | 0.350 | 1070（0.427） | 94,691 |

数据：`runs/combined-20261216.jsonl`（20 + 5 cells）；表：`REPORT.md`。逐案例结果见 REPORT 第 2 节。
**dsh 臂在 c2/c3 留存为 0.000**：摘要只写「已读取、未修改、下一步确认目标」，数字一个没留。

> ⚠️ 读表前先看边界（不看完这五条就别引用）：
> 1. **n=5 案例、单次运行**：没有重复区间，差异只能当方向性信号，不能当显著性结论。
> 2. **summary 与 dsh 臂是不同的模型**（`CRB_MODEL` vs `CRB_SUMMARY_MODEL`，默认配置见下）；summary 臂 1214 在散文上必空回复，这是已知混杂。
> 3. **dsh 臂是「提示词复刻」**：把材料当对话正文 + DSH 0.3 的 `COMPACTION_INSTRUCTION`，不是完整 compaction 管线（没走 checkpoint/前缀缓存/归档）。
> 4. **案例来自本机工作区，不代表通用 agent 负载**；`c1`–`c5` 分别是代码、散文、YAML 配置、GitHub release JSON、pytest 失败日志。
> 5. 裁判分是同一网关模型的盲评，和答案分共用模型；两列一起看，不要只挑有利的一列。

## 用法

```bash
python3 bench.py --list          # 5 个案例与规模
python3 bench.py --selftest      # 9 条断言（含篡改 manifest 必红）
python3 bench.py --checkdata     # 数据冻结：manifest sha256 对不上即 exit 1
python3 bench.py --prove-red     # 反证：注入坏打分器/篡改 manifest，门必须红
python3 bench.py --run --out runs/$(date +%Y%m%dT%H%M).jsonl
python3 report.py runs/<file>.jsonl   # 生成 REPORT.md
```

环境变量（任意 OpenAI 兼容网关）：

| 变量 | 默认 | 说明 |
|---|---|---|
| `CRB_BASE_URL` | `http://127.0.0.1:3425/v1` | 网关地址，自动拼 `/chat/completions` |
| `CRB_API_KEY` | 空 | 有则加 `Authorization: Bearer …` |
| `CRB_MODEL` | `opendesign/deepseek-v4.1-flash-1214` | 答案臂与裁判 |
| `CRB_SUMMARY_MODEL` | `opencode-go/deepseek-v4.1-flash` | 摘要臂与 dsh 臂 |

依赖：Python 3.10+ 标准库，无第三方包。

## 协议

- **预算**：三个压缩臂与 dsh 臂共用 35% 字符上限（`BUDGET = 0.35`）。
- **留存率**：gold 证据短语逐字命中比例（大小写不敏感、空白归一）。
- **答案分**：给定压缩上下文让模型答 `task.md`，按每条事实的 must-token 全中计 1；裁判分为独立盲评。
- **成本分母**：每 cell 记录 `material_chars` / `ctx_chars` / `ctx_ratio`，以及答案请求的 `prompt_tokens`、`completion_tokens` 与墙钟。

## 数据卡片

| id | 材料 | 事实/证据数 | chars | sha16 |
|---|---|---|---|---|
| c1_code | 自写 compaction A/B 脚本 | 3 / 3 | 9,159 | `6eea44c3169ed97a` |
| c2_prose | AI 情报日报原稿 | 4 / 5 | 8,605 | `524fc1e3d7cb299b` |
| c3_config | DSH profile 配置（无密钥） | 3 / 3 | 12,906 | `a2782f3b0b6a22b1` |
| c4_json | anthropics/claude-code releases JSON | 3 / 3 | 6,785 | `00804551b4de90b8` |
| c5_log | pytest 真实失败日志 | 3 / 4 | 1,685 | `5cc167b7075dfcfd` |

## 路线（v0.2 → v1.0）

- **v0.2**：案例扩到 30–100（代码、配置、日志、JSON、长对话），公开采集脚本 + 人工 gold 复核。
- **v0.3**：长程轴——20 轮会话、8 次压缩后的关键事实留存；跨 session 记忆。
- **v1.0**：每季一版榜 + 厂商 7 天反驳窗口 + right-of-reply 机制。

## 许可

- 代码：MIT（`LICENSE`）
- 案例数据：CC BY 4.0（`DATA-LICENSE.md`）
