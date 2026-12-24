import json
import os
from pathlib import Path
import subprocess

from .base import MAX_BYTES, ConnectorUnavailableError, metrics, unpack, validate_id
from .models import PublishMetrics

DEFAULT = "video stats --id {video_id} --json"
TOKENS = set(DEFAULT.split()) | {"--video-id", "get", "detail", "statistics", "--format", "json"}


def _command():
    path = Path(os.getenv("SAIBORUI_DOUYIN_CLI_PATH") or "").expanduser()
    args = os.getenv("SAIBORUI_DOUYIN_CLI_ARGS_TEMPLATE", DEFAULT).split()
    if not path.is_file() or path.resolve().suffix.lower() in {".bat", ".cmd"}:
        raise ConnectorUnavailableError("请配置抖音 CLI 可执行文件，或导入 JSON")
    if args.count("{video_id}") != 1 or not set(args) <= TOKENS:
        raise ConnectorUnavailableError("抖音 CLI 参数模板无效")
    return [str(path.resolve()), *args]


class DouyinAdapter:
    def capabilities(self):
        try:
            _command()
            available = True
        except (ConnectorUnavailableError, OSError, RuntimeError):
            available = False
        return {"platform": "douyin", "available": available, "mode": "CLI + JSON"}

    def fetch(self, video_id: str) -> PublishMetrics:
        validate_id(video_id)
        if video_id.startswith("-"):
            raise ValueError("视频 ID 不能作为命令选项")
        try:
            argv = [video_id if arg == "{video_id}" else arg for arg in _command()]
            result = subprocess.run(argv, shell=False, capture_output=True, text=True,
                                    encoding="utf-8", timeout=15)
            if result.returncode or len(result.stdout.encode()) + len(result.stderr.encode()) > MAX_BYTES:
                raise ConnectorUnavailableError("抖音 CLI 失败或输出过大")
            payload = json.loads(result.stdout)
            if not isinstance(payload, dict):
                raise ValueError("Expected a JSON object")
            return self.parse({**payload, "video_id": video_id})
        except (OSError, subprocess.SubprocessError, ValueError, TypeError):
            raise ConnectorUnavailableError("抖音 CLI 无响应或数据格式无效") from None

    def parse(self, payload: dict) -> PublishMetrics:
        data = unpack(unpack(payload, "data"), "aweme_detail")
        data = unpack(unpack(data, "statistics"), "stats")
        return metrics("douyin", data, {
            "title": ("desc",), "video_id": ("aweme_id", "item_id"),
            "views": ("play_count", "view_count"), "likes": ("digg_count", "like_count"),
            "completion_rate": ("finish_rate", "complete_rate"), "retention_3s": ("stay_3s_rate",),
            "avg_watch_sec": ("avg_watch_time",),
        })
