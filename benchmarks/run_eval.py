"""Reproducible Quality Evaluation Benchmark: Raw LLM Baseline vs. Guardrail Auto-Fix vs. Full Saiborui v2 Engine.

Run directly:
    py -3.12 benchmarks/run_eval.py
or via CLI:
    py -3.12 -m rag_system eval
"""

from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from rag_system.engine import DEMO_PRESETS, audit_and_refine_script, run_content_pipeline

# Representative raw LLM outputs exhibiting real-world unguarded LLM failure modes
# (AI connectors, e-commerce clichés, spec parades, inline price numbers, fake-casual fillers)
BENCHMARK_CASES: list[dict[str, Any]] = [
    {
        "case_id": "eval_01_hardware_review",
        "archetype": "review_commercial",
        "domain": "tech_digital",
        "category": "keyboard",
        "product_name": DEMO_PRESETS["review_commercial"]["product_name"],
        "key_points": DEMO_PRESETS["review_commercial"]["key_points"],
        "duration_minutes": 1.0,
        "raw_llm_baseline": (
            "封面：最强磁轴键盘震撼上市\n"
            "简介：全方位解析这款颠覆想象的键盘\n"
            "家人们谁懂啊，有一说一今天给大家带来一款全新升级、震撼上市的全网第一磁轴键盘，售价只要399元！\n"
            "首先，它采用了先进的霍尔传感器技术，配备了全铝机身，为用户带来前所未有的体验与极致体验。\n"
            "此外，在日常使用的同时，这一设计标志着国产外设的至关重要突破，真就绝了，闭眼入包不后悔！\n"
            "总而言之，综上所述，这款键盘非常出色，完美无缺，不容错过！"
        ),
    },
    {
        "case_id": "eval_02_business_explainer",
        "archetype": "deep_explainer",
        "domain": "business_finance",
        "category": "business_finance",
        "product_name": DEMO_PRESETS["deep_explainer"]["product_name"],
        "key_points": DEMO_PRESETS["deep_explainer"]["key_points"],
        "duration_minutes": 1.0,
        "raw_llm_baseline": (
            "封面：咖啡行业深度探讨\n"
            "简介：全面赋能商业认知\n"
            "值得注意的是，近年来咖啡市场价格战愈演愈烈，9.9元美式成为了行业至关重要的现象。\n"
            "首先，头部品牌不仅拥有庞大的门店规模，更是在供应链端实现了全方位的一站式布局。\n"
            "此外，通过深入探讨其商业模式，我们可以清晰看到规模效应凸显了品牌护城河，彰显了非凡实力。\n"
            "综上所述，总而言之，这种颠覆性的商业战略为用户带来了极致性价比，值得所有企业学习。"
        ),
    },
    {
        "case_id": "eval_03_workflow_tutorial",
        "archetype": "tutorial_guide",
        "domain": "tech_digital",
        "category": "ai_software",
        "product_name": DEMO_PRESETS["tutorial_guide"]["product_name"],
        "key_points": DEMO_PRESETS["tutorial_guide"]["key_points"],
        "duration_minutes": 1.0,
        "raw_llm_baseline": (
            "封面：AI知识库完美教程\n"
            "简介：一站式赋能知识管理\n"
            "大家好，今天我们来深入探讨一下如何搭建一套完美的AI知识库系统，懂的都懂这非常重要。\n"
            "首先，该系统采用了先进的向量数据库架构，配备了全方位检索模块，能够100%解决所有问题。\n"
            "此外，在配置系统的同时，你还需要注意参数的合理性，这一点至关重要，你品你细品。\n"
            "总而言之，按照以上方向努力就能获得极致体验，好家伙真就绝了，赶紧去试试！"
        ),
    },
    {
        "case_id": "eval_04_founder_story_ip",
        "archetype": "story_opinion",
        "domain": "business_finance",
        "category": "startup_review",
        "product_name": DEMO_PRESETS["story_opinion"]["product_name"],
        "key_points": DEMO_PRESETS["story_opinion"]["key_points"],
        "duration_minutes": 1.0,
        "raw_llm_baseline": (
            "封面：AI创业的颠覆性思考\n"
            "简介：赋能个人成长的至关重要认知\n"
            "有一说一，在AI浪潮席卷全球的今天，独立开发者面临着前所未有的体验与挑战。\n"
            "首先，我们不仅要拥抱最新技术，更是在认知层面实现全方位升级，这一趋势标志着新时代的到来。\n"
            "此外，值得注意的是，只有匠心打造产品、重新定义用户体验，才能在竞争中完爆和吊打所有对手。\n"
            "综上所述，认知决定高度，只要坚持长期主义就一定能稳赚不赔，兄弟们闭眼冲！"
        ),
    },
]


def run_benchmark(output_path: Path | None = None) -> tuple[Path, dict[str, Any]]:
    rows: list[dict[str, Any]] = []

    for case in BENCHMARK_CASES:
        kp = case["key_points"]
        dur = case["duration_minutes"]

        # 1. Raw unguarded LLM baseline
        base_res = audit_and_refine_script(
            case["raw_llm_baseline"],
            key_points=kp,
            duration_minutes=dur,
            auto_fix=False,
        )

        # 2. Guardrail programmatic auto-fix ONLY on raw LLM output (0 API tokens)
        autofix_res = audit_and_refine_script(
            case["raw_llm_baseline"],
            key_points=kp,
            duration_minutes=dur,
            auto_fix=True,
        )

        # 3. Full Saiborui v2 Engine (Archetype laws + Hybrid LanceDB RAG + 5-layer quality gate)
        engine_res = run_content_pipeline(
            product_name=case["product_name"],
            key_points=kp,
            archetype_id=case["archetype"],
            domain_id=case["domain"],
            category=case["category"],
            duration_minutes=dur,
            demo_mode=True,
            auto_fix=True,
        )

        rows.append(
            {
                "case_id": case["case_id"],
                "archetype": case["archetype"],
                "product_name": case["product_name"],
                "baseline_score": base_res["quality"]["overall_score"],
                "baseline_passed_checks": f"{base_res['quality']['passed_checks']}/{base_res['quality']['total_checks']}",
                "baseline_gate": base_res["quality"]["passed"],
                "guardrail_only_score": autofix_res["quality"]["overall_score"],
                "guardrail_only_checks": f"{autofix_res['quality']['passed_checks']}/{autofix_res['quality']['total_checks']}",
                "saiborui_score": engine_res["quality"]["overall_score"],
                "saiborui_passed_checks": f"{engine_res['quality']['passed_checks']}/{engine_res['quality']['total_checks']}",
                "saiborui_gate": engine_res["quality"]["passed"],
                "retrieved_kb_chunks": len(engine_res["retrieved_chunks"]),
            }
        )

    n = len(rows)
    summary = {
        "evaluated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_cases": n,
        "baseline_avg_score": round(sum(r["baseline_score"] for r in rows) / n, 1),
        "guardrail_only_avg_score": round(sum(r["guardrail_only_score"] for r in rows) / n, 1),
        "saiborui_avg_score": round(sum(r["saiborui_score"] for r in rows) / n, 1),
        "baseline_pass_rate": round(sum(1 for r in rows if r["baseline_gate"]) / n, 2),
        "saiborui_pass_rate": round(sum(1 for r in rows if r["saiborui_gate"]) / n, 2),
        "cases": rows,
    }

    target_md = output_path or (PROJECT_ROOT / "benchmarks" / "LATEST_EVAL_REPORT.md")
    target_md.parent.mkdir(parents=True, exist_ok=True)
    target_json = target_md.with_suffix(".json")
    target_json.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    md_lines = [
        "# 赛博瑞（Saiborui v2）确定性质控与全链路评测基准报告",
        "",
        f"- **评测时间**：`{summary['evaluated_at']}`",
        "- **评测范围**：四大全行业视频创作母体（测评种草 / 深度商业科普 / 实操教程 / 观点叙事）",
        "- **审计维度**：12 项确定性口播工程检查（禁用词、电商软广味、参数流水账、口播价格分离、恶意拉踩、虚假口头禅、口语化密度、态度密度、长短句呼吸感、核心要点覆盖、信息增量、语速时长匹配）",
        "",
        "- **范围说明**：固定的 4 个代表性低质稿与离线预设对照，不请求实时 LLM；规则得分仅适用于这 4 个样例。价格归属待人工确认的稿件保留原金额，不因自动删除数字获得质检绿灯。",
        "",
        "## 一、总体量化对比",
        "",
        "| 管线阶段 | 平均综合质控分 (0-100) | 12 项全绿达标率 | 说明 |",
        "| :--- | :---: | :---: | :--- |",
        f"| **1. 裸大模型直出基线 (Raw LLM)** | `{summary['baseline_avg_score']}` | `{summary['baseline_pass_rate']:.0%}` | 普遍存在 AI 连接词、电商详情页腔调、廉价口头禅与长句憋气问题 |",
        f"| **2. 仅过赛博瑞零 Token 规则护栏** | `{summary['guardrail_only_avg_score']}` | `--` | 不调大模型，仅靠后置确定性过滤与结构精修即可显著抬升合规与节奏基线 |",
        f"| **3. 赛博瑞 v2 完整引擎 (RAG + 母体法则 + 质控)** | **`{summary['saiborui_avg_score']}`** | **`{summary['saiborui_pass_rate']:.0%}`** | 混合检索注入领域方法论 + 创作母体硬约束 + 确定性审计闭环 |",
        "",
        "## 二、分母体明细结果",
        "",
        "| 用例 ID | 创作母体 | 主题 | 裸模型基线分 (通过项) | 零 Token 护栏精修分 | 赛博瑞 v2 终稿分 (通过项) | 混合检索命中切片 |",
        "| :--- | :--- | :--- | :---: | :---: | :---: | :---: |",
    ]
    for r in rows:
        md_lines.append(
            f"| `{r['case_id']}` | `{r['archetype']}` | {r['product_name']} | "
            f"`{r['baseline_score']}` ({r['baseline_passed_checks']}) | "
            f"`{r['guardrail_only_score']}` ({r['guardrail_only_checks']}) | "
            f"**`{r['saiborui_score']}`** (**{r['saiborui_passed_checks']}**) | "
            f"{r['retrieved_kb_chunks']} 条 |"
        )

    md_lines.extend(
        [
            "",
            "## 三、复现方式",
            "",
            "```bash",
            "py -3.12 -m rag_system eval",
            "# 或直接运行",
            "py -3.12 benchmarks/run_eval.py",
            "```",
            "",
        ]
    )

    target_md.write_text("\n".join(md_lines), encoding="utf-8")
    return target_md, summary


if __name__ == "__main__":
    path, info = run_benchmark()
    print(f"Benchmark report generated: {path}")
    print(
        f"Baseline Avg: {info['baseline_avg_score']} -> "
        f"Guardrail AutoFix Avg: {info['guardrail_only_avg_score']} -> "
        f"Saiborui v2 Avg: {info['saiborui_avg_score']}"
    )
