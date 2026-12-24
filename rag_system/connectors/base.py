import re
from typing import Protocol

from .models import PublishMetrics

MAX_BYTES = 1024 * 1024


class ConnectorUnavailableError(RuntimeError):
    pass


class PlatformAdapter(Protocol):
    def capabilities(self) -> dict: ...
    def fetch(self, video_id: str) -> PublishMetrics: ...
    def parse(self, payload: dict) -> PublishMetrics: ...


def validate_id(video_id):
    if not isinstance(video_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{3,80}", video_id):
        raise ValueError("无效的视频 ID")


def unpack(payload, key):
    if not isinstance(payload, dict) or not isinstance(payload.get(key, {}), dict):
        raise ValueError("Expected a JSON object")
    inner = payload.get(key, {})
    return {**payload, **inner, "is_demo": payload.get("is_demo") or inner.get("is_demo", False)}


def metrics(platform, data, aliases):
    values = {k: data[k] for k in PublishMetrics.model_fields if k in data}
    values["platform"] = platform
    for field, names in aliases.items():
        for key in names:
            if values.get(field) is None and data.get(key) is not None:
                values[field] = data[key]
    if isinstance(values.get("video_id"), int):
        values["video_id"] = str(values["video_id"])
    return PublishMetrics.model_validate(values)
