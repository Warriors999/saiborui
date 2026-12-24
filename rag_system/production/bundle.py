import json
from io import BytesIO
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from .models import ProductionResult
from .motion import compile_motion_scene
from .normalize import normalize_production_ir
from .subtitles import render_srt
from .video import compile_video_prompt


def compile_production(storyboard: dict, *, aspect_ratio: str = "9:16") -> ProductionResult:
    ir = normalize_production_ir(storyboard, aspect_ratio=aspect_ratio)
    videos, scenes, warnings = [], [], []
    for shot in ir.shots:
        if shot.target_engine in ("seedance", "kling"):
            shot.compiled_prompt = compile_video_prompt(shot, aspect_ratio=aspect_ratio)
            videos.append(shot.compiled_prompt)
        elif shot.target_engine == "vibe_motion":
            shot.motion_spec = compile_motion_scene(shot)
            scenes.append(shot.motion_spec)
            if not shot.motion_spec.layers:
                warnings.append(f"{shot.shot_id}: missing motion text")
    stats = {
        "shot_count": len(ir.shots), "video_prompt_count": len(videos),
        "motion_scene_count": len(scenes), "total_duration_ms": ir.total_duration_ms,
        "subtitle_cues": sum(bool(s.voiceover.strip()) for s in ir.shots),
    }
    return ProductionResult(ir=ir, video_prompts=videos, motion_scenes=scenes,
                            subtitles=render_srt(ir), warnings=warnings, stats=stats)


def build_bundle(result: ProductionResult) -> bytes:
    def encode(value: object) -> bytes:
        return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False).encode()

    members = {
        "production_ir.json": encode(result.ir.model_dump(mode="json")),
        "video_prompts.json": encode([v.model_dump() for v in result.video_prompts]),
        "vibe_motion_scenes.json": encode([s.model_dump() for s in result.motion_scenes]),
        "subtitles.srt": result.subtitles.replace("\n", "\r\n").encode("utf-8-sig"),
    }
    buffer = BytesIO()
    with ZipFile(buffer, "w") as archive:
        for name, data in members.items():
            info = ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            info.create_system = 3
            archive.writestr(info, data, compress_type=ZIP_DEFLATED)
    return buffer.getvalue()
