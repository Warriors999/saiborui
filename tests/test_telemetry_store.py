from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from rag_system.connectors.service import (AnalysisExpiredError, DEMO_SAMPLE,
                                           analyze_telemetry, commit_candidates)
from rag_system.topics.rules_store import TopicRulesStore

raises = TestCase().assertRaises
REAL = dict(platform="douyin", title="x", views=500, category="gpu", retention_3s=.2, completion_rate=.2)


def test_atomic_failure_and_malformed_store():
    with TemporaryDirectory() as root:
        path = Path(root) / "rules.json"
        store = TopicRulesStore(path)
        store.add_checklist_item("keep")
        original = path.read_bytes()
        with patch("rag_system.topics.rules_store.os.replace", side_effect=OSError):
            with raises(OSError):
                store.apply_candidates([analyze_telemetry(REAL).candidates[0].model_dump()])
        assert path.read_bytes() == original and list(Path(root).iterdir()) == [path]
        assert not store.get_production_guidance("gpu")
        for broken in ["{", "[]", '{"anti_patterns":{}}', '{"extracted_rules":[null]}']:
            path.write_text(broken)
            with raises(ValueError):
                TopicRulesStore(path)
            assert path.read_text() == broken


def test_scope_dedup_and_legacy():
    with TemporaryDirectory() as root:
        store = TopicRulesStore(Path(root) / "rules.json")
        store.add_rule({"rule_name": "legacy", "applicable_categories": "ALL"})
        store.add_anti_pattern("legacy")
        result = analyze_telemetry(REAL)
        ids = [c.candidate_id for c in result.candidates]
        assert commit_candidates(result.analysis_id, ids, store=store).committed_count == 2
        assert commit_candidates(result.analysis_id, ids, store=store).skipped_duplicate_count == 2
        assert len(store.get_production_guidance("gpu")) == 3
        assert len(store.get_production_guidance("mouse")) == 1
        assert store.get_anti_patterns() == ["legacy"]
        assert commit_candidates(result.analysis_id, ids, store=store, category_override="mouse").committed_count == 2
        assert len(store.get_production_guidance("mouse", limit=1)) == 1
        changed = dict(result.candidates[0].model_dump(), kind="extracted_rule")
        assert store.apply_candidates([changed])["skipped_duplicate_count"] == 1


def test_parallel_commits():
    with TemporaryDirectory() as root:
        path = Path(root) / "rules.json"
        result = analyze_telemetry(REAL)
        def save(index):
            return commit_candidates(result.analysis_id, [result.candidates[index % 2].candidate_id],
                                     store=TopicRulesStore(path)).committed_count
        with ThreadPoolExecutor(max_workers=4) as pool:
            assert sum(pool.map(save, range(8))) == 2
        assert len(TopicRulesStore(path).get_production_guidance("gpu")) == 2


def test_demo_category_and_session_guards():
    with TemporaryDirectory() as root:
        store = TopicRulesStore(Path(root) / "rules.json")
        for metrics in [DEMO_SAMPLE, dict(REAL, category=" "), dict(REAL, category="ALL")]:
            result = analyze_telemetry(metrics)
            result.is_demo = False
            result.category = "gpu"
            result.candidates[0].persistable = True
            with raises(ValueError):
                commit_candidates(result.analysis_id, [result.candidates[0].candidate_id], store=store)
        with patch("rag_system.connectors.service.monotonic", return_value=float("inf")):
            with raises(AnalysisExpiredError):
                commit_candidates(result.analysis_id, ["unknown"], store=store)
        assert not store.path.exists()
