from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class CurvePoint(BaseModel):
    sec: float = Field(ge=0, allow_inf_nan=False)
    rate: float = Field(ge=0, le=1)


class PublishMetrics(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)
    platform: Literal["douyin", "youtube", "bilibili"]
    title: str
    views: int = Field(ge=0)
    video_id: str | None = Field(None, pattern=r"^[A-Za-z0-9_-]{3,80}$")
    retention_3s: float | None = Field(None, ge=0, le=1)
    completion_rate: float | None = Field(None, ge=0, le=1)
    avg_watch_sec: float | None = Field(None, ge=0)
    duration_sec: float | None = Field(None, ge=0)
    likes: int | None = Field(None, ge=0)
    comment_count: int | None = Field(None, ge=0)
    comments: list[str] = []
    category: str | None = None
    published_at: str | None = None
    observed_at: str | None = None
    retention_curve: list[dict] = []
    is_demo: bool = False

    @field_validator("retention_curve")
    @classmethod
    def validate_curve(cls, points):
        curve = [CurvePoint.model_validate(p).model_dump() for p in points]
        if any(b["sec"] <= a["sec"] for a, b in zip(curve, curve[1:])):
            raise ValueError("Curve timestamps must increase")
        return curve


class DiagnosticFinding(BaseModel):
    code: str
    severity: Literal["high", "medium", "low", "info"]
    evidence_strength: Literal["localized_observation", "heuristic", "video_level_hypothesis",
                               "comment_derived_hypothesis", "insufficient_evidence"]
    title: str
    detail: str
    matched_shot_ids: list[str] = []


class RuleCandidate(BaseModel):
    candidate_id: str
    diagnostic_code: str
    kind: Literal["extracted_rule", "anti_pattern"]
    rule_name: str
    description: str
    formula: str = ""
    applicable_categories: list[str] = []
    evidence: str
    fingerprint: str
    persistable: bool = True


class Diagnosis(BaseModel):
    analysis_id: str
    platform: str
    title: str
    category: str
    is_demo: bool
    findings: list[DiagnosticFinding]
    candidates: list[RuleCandidate]
    llm_notes: str | None = None
    warnings: list[str] = []


class CommitResult(BaseModel):
    committed_count: int
    skipped_duplicate_count: int
    rejected_count: int
    committed_ids: list[str]
    skipped_ids: list[str]
    rejected_reasons: list[str]
    total_rules: int
