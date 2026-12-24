"""Evidence is per observation. Rule identity is per recommendation and category."""
from decimal import Decimal
from hashlib import sha256
import json
import re
from uuid import uuid4

from rag_system.production import normalize_production_ir
from .models import Diagnosis, DiagnosticFinding, PublishMetrics, RuleCandidate

CUES = re.compile("实测|数据|真假|对比|广告|恰饭|智商税|虚标|proof|benchmark|sponsored", re.I)


def fingerprint(code, category, description):
    return sha256(json.dumps([code, category, description]).encode()).hexdigest()


def diagnose(metrics: PublishMetrics, storyboard: dict | None = None, *,
             retention_3s_threshold: float = 0.45, completion_baseline: float = 0.25,
             min_views: int = 200) -> Diagnosis:
    shots = normalize_production_ir(storyboard).shots if storyboard is not None else []
    category = (metrics.category or "").strip()
    result = Diagnosis(analysis_id=uuid4().hex, platform=metrics.platform, title=metrics.title,
                       category=category, is_demo=metrics.is_demo, findings=[], candidates=[])
    if metrics.is_demo:
        result.warnings.append("示例复盘数据仅用于演练，不会自动污染真实规则库")

    def record(code, strength, title, detail, recommendation="", matched=(), severity="medium",
               kind="extracted_rule"):
        result.findings.append(DiagnosticFinding(
            code=code, severity=severity, evidence_strength=strength, title=title,
            detail=detail, matched_shot_ids=list(matched)))
        if recommendation:
            fp = fingerprint(code, category, recommendation)
            candidate_id = sha256(json.dumps([fp, detail, list(matched), metrics.platform,
                                               metrics.video_id, metrics.title]).encode()).hexdigest()[:24]
            result.candidates.append(RuleCandidate(
                candidate_id=candidate_id, diagnostic_code=code, kind=kind, rule_name=title,
                description=recommendation, applicable_categories=[category] if category else [],
                evidence=detail + (" · " + ", ".join(matched) if matched else ""),
                fingerprint=fp, persistable=not metrics.is_demo))

    if metrics.views < min_views:
        record("insufficient_sample", "insufficient_evidence", "样本不足",
               f"播放量 {metrics.views}，低于 {min_views}，暂不判断开场和完播表现。", severity="info")
    else:
        if metrics.retention_3s is not None and metrics.retention_3s < retention_3s_threshold:
            record("hook_weak", "heuristic", "开场吸引力偏弱",
                   f"前三秒留存 {metrics.retention_3s:.1%}，低于参考值 {retention_3s_threshold:.1%}。",
                   "避免先铺陈背景，前三秒先展示结果或提出具体问题。",
                   [s.shot_id for s in shots if s.start_ms < 3000 and s.end_ms > 0],
                   "high", "anti_pattern")
        if metrics.completion_rate is not None and metrics.completion_rate < completion_baseline:
            record("pacing_drop", "video_level_hypothesis", "全片节奏待验证",
                   f"完播率 {metrics.completion_rate:.1%}，低于参考值 {completion_baseline:.1%}。",
                   "尝试删减重复铺垫，把核心结论提前，再比较完播率。")

    for prev, point in zip(metrics.retention_curve, metrics.retention_curve[1:]):
        if Decimal(str(prev["rate"])) - Decimal(str(point["rate"])) >= Decimal("0.12"):
            ms = round(point["sec"] * 1000)
            matched = [s.shot_id for s in shots if s.start_ms <= ms < s.end_ms]
            record("retention_drop", "localized_observation", "局部留存陡降",
                   f'{prev["sec"]:g} 到 {point["sec"]:g} 秒，留存从 {prev["rate"]:.1%} 降到 {point["rate"]:.1%}。',
                   "复查掉点处的转场和信息密度，尝试拆分长镜头后对照留存。", matched)
    count = sum(bool(CUES.search(comment)) for comment in metrics.comments)
    if count >= 2:
        record("comment_proof_gap", "comment_derived_hypothesis", "观众可能需要更多证据",
               f"{count} 条评论提及实测、对比或可信度。", "在关键结论旁展示测试条件、对照结果和数据来源。")
    return result
