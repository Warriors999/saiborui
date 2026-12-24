from .models import ProductionShot, VideoPrompt


def compile_video_prompt(shot: ProductionShot, *, aspect_ratio: str) -> VideoPrompt:
    if shot.target_engine not in ("seedance", "kling"):
        raise ValueError("Video prompts require Seedance or Kling")
    product = shot.asset_type == "product_closeup"
    subject = shot.visual or ("产品主体" if product else "场景主体")
    action = shot.ai_hook_prompt or ("突出产品材质与细节" if product else "保持动作自然连贯")
    framing = shot.jingbie or ("特写" if product else "中景")
    camera = "，".join(filter(None, (shot.yunjing, shot.camera_setup))) or "固定机位"
    light = shot.lighting or "自然柔光"
    exclusions = ["水印", "额外文字", "主体变形"]
    seconds = (shot.end_ms - shot.start_ms) / 1000
    parts = [subject, action, framing, camera, light, *shot.continuity_tags,
             f"{seconds:g}s", aspect_ratio, "避免" + "、".join(exclusions)]
    return VideoPrompt(
        shot_id=shot.shot_id, target_engine=shot.target_engine, subject=subject,
        action=action, composition=framing, camera=camera, lighting=light,
        continuity=shot.continuity_tags, exclusions=exclusions, duration_sec=seconds,
        aspect_ratio=aspect_ratio, ai_hook_prompt=shot.ai_hook_prompt, prompt="；".join(parts),
    )
