"""Production shot interchange schema, version 1."""
from typing import Any, Literal

from pydantic import BaseModel, Field

SCHEMA_VERSION = "1.0.0"
AssetType = Literal["talking_head", "b_roll_video", "product_closeup", "motion_graphic"]
TargetEngine = Literal["studio_live", "seedance", "kling", "vibe_motion"]


class VideoPrompt(BaseModel):
    shot_id: str
    target_engine: Literal["seedance", "kling"]
    subject: str
    action: str
    composition: str
    camera: str
    lighting: str
    continuity: list[str]
    exclusions: list[str]
    duration_sec: float
    aspect_ratio: str
    ai_hook_prompt: str
    prompt: str


class MotionScene(BaseModel):
    shot_id: str
    start_ms: int
    end_ms: int
    template: Literal["kinetic_text", "comparison", "price_card"]
    layers: list[dict[str, Any]]
    keyframes: list[dict[str, Any]]


class ProductionShot(BaseModel):
    shot_id: str = Field(min_length=1)
    shot_number: int
    asset_type: AssetType
    target_engine: TargetEngine
    continuity_tags: list[str] = Field(default_factory=list)
    duration: float = Field(gt=0)
    jingbie: str = ""
    yunjing: str = ""
    visual: str = ""
    ai_hook_prompt: str = ""
    voiceover: str = ""
    huazi: str = ""
    audio: str = ""
    lighting: str = ""
    notes: str = ""
    camera_setup: str = ""
    transition: str = ""
    start_ms: int
    end_ms: int
    compiled_prompt: VideoPrompt | None = None
    motion_spec: MotionScene | None = None


class ProductionIR(BaseModel):
    schema_version: Literal["1.0.0"] = SCHEMA_VERSION
    aspect_ratio: str = Field(pattern=r"^[1-9][0-9]*:[1-9][0-9]*$")
    metadata: dict[str, Any] = Field(default_factory=dict)
    shots: list[ProductionShot]
    total_duration_ms: int


class ProductionResult(BaseModel):
    ir: ProductionIR
    video_prompts: list[VideoPrompt]
    motion_scenes: list[MotionScene]
    subtitles: str
    warnings: list[str]
    stats: dict[str, int]
