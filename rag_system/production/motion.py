from .models import MotionScene, ProductionShot
from .routing import COMPARE, PRICE


def compile_motion_scene(shot: ProductionShot) -> MotionScene:
    if shot.target_engine != "vibe_motion":
        raise ValueError("Motion scenes require Vibe Motion")
    cue = " ".join((shot.visual, shot.huazi, shot.ai_hook_prompt))
    template = "price_card" if PRICE.search(cue) else "comparison" if COMPARE.search(cue) else "kinetic_text"
    # Keep source text verbatim, including any prices. Keyframe times are scene-relative.
    texts = [next((s for s in (shot.huazi, shot.voiceover, shot.visual) if s.strip()), "")]
    if template != "kinetic_text":
        for source in (shot.visual, shot.voiceover):
            if source.strip() and source not in texts:
                texts.append(source)
    return MotionScene(
        shot_id=shot.shot_id, start_ms=shot.start_ms, end_ms=shot.end_ms, template=template,
        layers=[{"type": "text", "text": text} for text in texts if text.strip()],
        keyframes=[{"time_ms": 0, "opacity": 0},
                   {"time_ms": min(240, shot.end_ms - shot.start_ms), "opacity": 1}],
    )
