import json
import os

import requests

from .base import MAX_BYTES, ConnectorUnavailableError, metrics, unpack, validate_id
from .models import PublishMetrics


class YouTubeAdapter:
    def capabilities(self):
        return {"platform": "youtube", "available": bool(os.getenv("YOUTUBE_API_KEY", "").strip()),
                "mode": "API + JSON"}

    def fetch(self, video_id: str) -> PublishMetrics:
        validate_id(video_id)
        key = os.getenv("YOUTUBE_API_KEY", "").strip()
        if not key:
            raise ConnectorUnavailableError("请配置 YouTube API 密钥，或导入 JSON")
        try:
            with requests.get("https://www.googleapis.com/youtube/v3/videos",
                              params={"part": "statistics,snippet", "id": video_id},
                              headers={"X-Goog-Api-Key": key}, timeout=15, stream=True,
                              allow_redirects=False) as response:
                response.raise_for_status()
                raw = bytearray()
                for chunk in response.iter_content(16384):
                    if len(raw) + len(chunk) > MAX_BYTES:
                        raise ConnectorUnavailableError("YouTube 响应过大")
                    raw.extend(chunk)
                return self.parse(json.loads(raw))
        except (requests.RequestException, ValueError, TypeError):
            raise ConnectorUnavailableError("YouTube 无法读取该视频，请检查配置或导入 JSON") from None

    def parse(self, payload: dict) -> PublishMetrics:
        if isinstance(payload, dict) and "items" in payload:
            items = payload["items"]
            if not isinstance(items, list) or len(items) != 1:
                raise ValueError("请选择一条 YouTube 视频记录")
            payload = unpack({**payload, "item": items[0]}, "item")
        data = unpack(unpack(payload, "snippet"), "statistics")
        return metrics("youtube", data, {
            "video_id": ("id", "videoId"), "views": ("viewCount", "view_count"),
            "likes": ("likeCount", "like_count"), "comment_count": ("commentCount",),
            "published_at": ("publishedAt",),
        })
