from rag_system.production import compile_production


def test_video_structured_fields():
    for engine in ("seedance", "kling"):
        row = dict(asset_type="product_closeup", target_engine=engine, visual="镜头",
                   ai_hook_prompt="跟随水滴", duration="2.125s", lighting="柔光",
                   jingbie="近景", yunjing="推", continuity_tags=["蓝色"])
        result = compile_production({"shots": [row]}, aspect_ratio="16:9")
        prompt, = result.video_prompts
        assert prompt == result.ir.shots[0].compiled_prompt
        assert prompt.ai_hook_prompt == "跟随水滴" and prompt.target_engine == engine
        assert prompt.duration_sec == 2.125 and prompt.aspect_ratio == "16:9"
        assert prompt.camera == "推" and prompt.continuity == ["蓝色"]
        assert prompt.exclusions and "跟随水滴" in prompt.prompt


def test_motion_templates_grounded():
    for text, template in [("价格卡", "price_card"), ("对比", "comparison"), ("标题", "kinetic_text")]:
        row = {"asset_type": "motion_graphic", "huazi": text}
        result = compile_production({"shots": [row]})
        scene, = result.motion_scenes
        assert scene == result.ir.shots[0].motion_spec
        assert scene.template == template and scene.keyframes
        assert [layer["text"] for layer in scene.layers] == [text]
        assert not result.video_prompts


def test_motion_keeps_spoken_price():
    row = {"visual": "价格卡", "huazi": "优惠", "voiceover": "现价 29 元"}
    scene, = compile_production({"shots": [row]}).motion_scenes
    assert [layer["text"] for layer in scene.layers] == ["优惠", "价格卡", "现价 29 元"]


def test_subtitle_gap_and_rollover():
    rows = [{"voiceover": "一\r\n二", "duration": "0.125s"},
            {"voiceover": "  ", "duration": 3599.875}, {"voiceover": "三", "duration": 1}]
    result = compile_production({"shots": rows})
    assert result.subtitles == ("1\n00:00:00,000 --> 00:00:00,125\n一\n二\n\n"
                                "2\n01:00:00,000 --> 01:00:01,000\n三\n")
    assert result.stats["subtitle_cues"] == 2


def test_no_timeline_drift():
    result = compile_production({"shots": [{"duration": "0.333s"}] * 1000})
    assert result.ir.shots[-1].end_ms == 333000 and not result.subtitles
