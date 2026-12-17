#!/usr/bin/env python3
"""report.py — 把 bench 的 JSONL 变成一张可读的表（含分母对比）。

用法：python3 report.py [runs/xxx.jsonl]  → 打印 markdown 表并写 REPORT.md
"""
from __future__ import annotations

import json
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ORDER = ["full", "edge", "keyword", "summary", "dsh"]


def mean(xs):
    xs = [x for x in xs if isinstance(x, (int, float))]
    return round(st.mean(xs), 4) if xs else None


def main() -> int:
    p = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "last-run.jsonl"
    rows = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]
    by_arm = defaultdict(list)
    for r in rows:
        by_arm[r["arm"]].append(r)
    cases = sorted({r["case"] for r in rows})

    lines = [f"# 压缩验收台报告（{p.name}，{len(rows)} 个 cell）", ""]
    lines += ["## 1. 按臂汇总（同预算 ~35% 材料）", ""]
    hdr = "| 臂 | n | 留存率 | 答案分(词法) | 答案分(裁判) | 材料留存比 | 平均 prompt token | 相对 full 的 prompt token | 平均墙钟 ms |"
    lines += [hdr, "|---|---|---|---|---|---|---|---|---|"]
    full_tok = {c: None for c in cases}
    for r in by_arm.get("full", []):
        full_tok[r["case"]] = r["prompt_tokens"]
    for arm in ORDER:
        rs = by_arm.get(arm, [])
        if not rs:
            continue
        ratios = []
        for r in rs:
            ft = full_tok.get(r["case"])
            if ft and r["prompt_tokens"]:
                ratios.append(r["prompt_tokens"] / ft)
        lines.append(
            f"| {arm} | {len(rs)} | {mean([r['retention'] for r in rs])} | "
            f"{mean([r['answer_score'] for r in rs])} | {mean([r['judge_score'] for r in rs])} | "
            f"{mean([r['ctx_ratio'] for r in rs])} | {mean([r['prompt_tokens'] for r in rs])} | "
            f"{round(st.mean(ratios), 4) if ratios else '—'} | {mean([r['wall_ms'] for r in rs])} |")

    lines += ["", "## 2. 逐案例（留存率 / 答案分 / ctx 比）", "",
              "| 案例 | 臂 | 留存率 | 答案分 | 裁判分 | ctx 比 | prompt tokens |",
              "|---|---|---|---|---|---|---|"]
    for c in cases:
        for arm in ORDER:
            for r in by_arm.get(arm, []):
                if r["case"] == c:
                    lines.append(f"| {c} | {arm} | {r['retention']} | {r['answer_score']} | "
                                 f"{r['judge_score']} | {r['ctx_ratio']} | {r['prompt_tokens']} |")

    # 分母对比：材料级 vs 请求级
    lines += ["", "## 3. 分母对比（同一压缩，两种口径）", "",
              "| 案例 | 材料省下 | 请求 prompt token 省下（压缩臂 vs full） |",
              "|---|---|---|"]
    for c in cases:
        per = {r["arm"]: r for r in rows if r["case"] == c}
        if "full" not in per:
            continue
        ft = per["full"]["prompt_tokens"]
        for arm in ORDER:
            if arm == "full" or arm not in per:
                continue
            r = per[arm]
            mat_save = 1 - r["ctx_ratio"]
            req_save = (1 - r["prompt_tokens"] / ft) if (ft and r["prompt_tokens"]) else None
            lines.append(f"| {c} | {mat_save:.2%} | " +
                         (f"{req_save:.2%}" if req_save is not None else "—") + " |")

    out = ROOT / "REPORT.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nwrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
