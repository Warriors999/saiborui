from copy import deepcopy

from rag_system.engine import normalize_storyboard_for_export
from rag_system.generation.storyboard_generator import _fill_missing_durations
from rag_system.production import compile_production, infer_route, normalize_production_ir


def test_import_reorder_and_recompile():
    board = {"shots": [{"duration": "1.005s", "visual_description": "航拍"},
                       {"shot_id": "sh_0001", "duration": 2.5, "continuity_tags": ["白衣"]}]}
    original = deepcopy(board)
    ir = normalize_production_ir(board)
    assert board == original and ir.schema_version == "1.0.0"
    assert ir.shots[0].shot_id == "sh_0002" and ir.shots[0].visual == "航拍"
    assert ir.shots[1].start_ms == 1005 and ir.total_duration_ms == 3505
    rows = ir.model_dump()["shots"][::-1]
    rows[0].update(duration=1, compiled_prompt="stale", motion_spec="stale")
    updated = compile_production({"shots": rows}).ir
    assert updated.shots[1].shot_id == "sh_0002" and updated.shots[1].start_ms == 1000
    assert updated.shots[0].continuity_tags == ["白衣"]
    assert updated.shots[0].motion_spec is None and updated.shots[0].compiled_prompt != "stale"


def test_routes_and_overrides():
    assert infer_route({"voiceover": "你好", "huazi": "新品上市"}) == ("talking_head", "studio_live")
    assert infer_route({"visual": "航拍海岸"}) == ("b_roll_video", "seedance")
    assert infer_route({"visual": "产品特写"}) == ("product_closeup", "kling")
    for text in ("价格卡", "销量图表", "参数对比", "流程图"):
        assert infer_route({"huazi": text}) == ("motion_graphic", "vibe_motion")
    for asset in ("b_roll_video", "product_closeup"):
        for engine in ("seedance", "kling"):
            assert infer_route({"asset_type": asset, "target_engine": engine}) == (asset, engine)


def test_invalid_shots():
    for rows in ([], [None], [{"shot_id": "a"}] * 2, [{"duration": -1}], [{"duration": "NaN"}],
                 [{"asset_type": "unknown"}], [{"target_engine": "unknown"}],
                 [{"asset_type": "motion_graphic", "target_engine": "kling"}]):
        try:
            normalize_production_ir({"shots": rows})
        except ValueError:
            continue
        raise AssertionError(rows)


def test_v2_allowlist_and_numeric_duration():
    fields = dict(shot_id="custom", asset_type="product_closeup", target_engine="seedance",
                  continuity_tags=["红色"])
    rows = _fill_missing_durations([dict(fields, duration=3.0, start_ms=10), {"duration": "3s"}])
    assert [r["duration"] for r in rows] == [3.0, "3s"]
    shot = normalize_storyboard_for_export({"shots": rows})["shots"][0]
    assert fields.items() <= shot.items() and "start_ms" not in shot
