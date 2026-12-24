from .base import ConnectorUnavailableError, metrics, unpack, validate_id
from .models import PublishMetrics


class BilibiliAdapter:
    def capabilities(self):
        return {"platform": "bilibili", "available": False, "mode": "JSON"}

    def fetch(self, video_id: str) -> PublishMetrics:
        validate_id(video_id)
        raise ConnectorUnavailableError("哔哩哔哩仅支持 JSON 导入")

    def parse(self, payload: dict) -> PublishMetrics:
        data = unpack(unpack(payload, "data"), "stat")
        data = unpack(unpack(data, "stats"), "analytics")
        return metrics("bilibili", data, {
            "video_id": ("bvid", "aid"), "views": ("view", "play"), "likes": ("like",),
            "comment_count": ("reply",), "duration_sec": ("duration",),
            "completion_rate": ("finish_rate",), "avg_watch_sec": ("avg_watch_time",),
        })
