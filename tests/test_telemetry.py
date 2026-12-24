from unittest.mock import patch

from rag_system.connectors import PublishMetrics, analyze_telemetry, diagnose
from rag_system.connectors.service import DEMO_SAMPLE
from rag_system.production import compile_production, infer_route


def test_unit1_alias_and_blank_layers():
    row = dict(visual="  ", visual_description="对比", huazi=None, on_screen_text="标题")
    result = compile_production({"shots": [row, dict(huazi=" ", voiceover="口播", asset_type="motion_graphic"),
                                           dict(huazi=" ", voiceover=" ", visual=" ", asset_type="motion_graphic")]})
    assert infer_route(row)[0] == "motion_graphic"
    assert infer_route({"voiceover": " "})[0] == "b_roll_video"
    assert result.ir.shots[0].huazi == "标题"
    assert result.motion_scenes[1].layers[0]["text"] == "口播"
    assert not result.motion_scenes[2].layers and "missing motion text" in result.warnings[0]


def test_evidence_and_boundary_shot():
    metrics = PublishMetrics(**{**DEMO_SAMPLE, "retention_curve": [{"sec": 1, "rate": .7}, {"sec": 3, "rate": .58}]})
    result = diagnose(metrics, {"shots": [{"duration": 1}, {"duration": 2}, {"duration": 2}]})
    hook, pacing, drop, comments = result.findings
    assert hook.matched_shot_ids == ["sh_0001", "sh_0002"]
    assert not pacing.matched_shot_ids and pacing.evidence_strength == "video_level_hypothesis"
    assert drop.matched_shot_ids == ["sh_0003"] and drop.evidence_strength == "localized_observation"
    assert comments.code == "comment_proof_gap"
    assert result.warnings and all(not c.persistable for c in result.candidates)


def test_minimum_sample_and_thresholds():
    metrics = PublishMetrics(platform="douyin", title="x", views=199, completion_rate=.2,
                             retention_3s=.1, comments=["proof 实测 数据"])
    assert [f.code for f in diagnose(metrics).findings] == ["insufficient_sample"]
    metrics.views, metrics.retention_3s, metrics.completion_rate = 200, .45, .25
    assert not diagnose(metrics).findings
    metrics.comments.append("BENCHMARK")
    assert diagnose(metrics).findings[0].code == "comment_proof_gap"


def test_llm_failure_keeps_deterministic_candidates():
    before = analyze_telemetry(DEMO_SAMPLE)
    with patch("rag_system.connectors.service._enrich", side_effect=RuntimeError("secret")):
        after = analyze_telemetry(DEMO_SAMPLE, use_llm=True)
    assert before.candidates == after.candidates and before.analysis_id != after.analysis_id
    assert len(after.warnings) == 2 and "secret" not in str(after)
