import json
import os
from pathlib import Path
import sys
from unittest import TestCase
from unittest.mock import patch

from rag_system.connectors import ConnectorUnavailableError, PublishMetrics, sync_platform_metrics
from rag_system.connectors.bilibili import BilibiliAdapter
from rag_system.connectors.douyin import DouyinAdapter
from rag_system.connectors.youtube import YouTubeAdapter

raises = TestCase().assertRaises


def test_json_exports():
    dy = DouyinAdapter().parse({"data": {"desc": "投稿", "statistics": {"play_count": 32, "digg_count": 0}}})
    assert (dy.views, dy.likes) == (32, 0)
    yt = YouTubeAdapter().parse({"items": [{"snippet": {"title": "test"}, "id": "abc",
                                          "statistics": {"viewCount": "12", "commentCount": "3"}}]})
    assert (yt.video_id, yt.views, yt.comment_count, yt.completion_rate) == ("abc", 12, 3, None)
    bb = BilibiliAdapter().parse({"data": {"title": "test", "bvid": "BV123", "stat": {"view": 30, "reply": 1},
                                          "analytics": {"finish_rate": .3}}})
    assert (bb.views, bb.comment_count, bb.completion_rate) == (30, 1, .3)
    assert YouTubeAdapter().parse(dict(title="x", views=3)).views == 3


def test_metric_ranges():
    for invalid in [dict(views=-1), dict(retention_3s=1.1), dict(completion_rate=-.1),
                    dict(retention_curve=[{"sec": -1, "rate": 0}]), dict(video_id="abc\n")]:
        with raises(ValueError):
            PublishMetrics(**{"platform": "douyin", "title": "x", "views": 1, **invalid})


def test_missing_configuration_and_invalid_ids():
    with patch.dict(os.environ, {"YOUTUBE_API_KEY": "", "SAIBORUI_DOUYIN_CLI_PATH": ""}):
        for platform in ("douyin", "youtube", "bilibili"):
            with raises(ConnectorUnavailableError):
                sync_platform_metrics(platform, "abc")
            for bad in ["ab", "abc\n", "a;bc", "a" * 81, "../abc"]:
                with raises(ValueError):
                    sync_platform_metrics(platform, bad)


def test_cli_allowlist_timeout_and_redaction():
    with patch.dict(os.environ, SAIBORUI_DOUYIN_CLI_PATH=sys.executable), patch("subprocess.run") as run:
        os.environ.pop("SAIBORUI_DOUYIN_CLI_ARGS_TEMPLATE", None)
        run.return_value.returncode = 0
        run.return_value.stdout = '{"title":"ok","views":200}'
        run.return_value.stderr = ""
        assert DouyinAdapter().fetch("abc").views == 200
        assert run.call_args.args[0] == [str(Path(sys.executable).resolve()), "video", "stats", "--id", "abc", "--json"]
        assert run.call_args.kwargs["shell"] is False and run.call_args.kwargs["timeout"] == 15
        run.return_value.stderr = "secret" * 200000
        with raises(ConnectorUnavailableError) as error:
            DouyinAdapter().fetch("abc")
        assert "secret" not in str(error.exception)
        os.environ["SAIBORUI_DOUYIN_CLI_ARGS_TEMPLATE"] = "video {video_id} --exec"
        with raises(ConnectorUnavailableError):
            DouyinAdapter().fetch("abc")
        assert run.call_count == 2


def test_youtube_stream():
    with patch.dict(os.environ, YOUTUBE_API_KEY="private"), patch("requests.get") as get:
        response = get.return_value.__enter__.return_value
        response.iter_content.return_value = [json.dumps({"items": [{"title": "x", "views": 20}]}).encode()]
        assert YouTubeAdapter().fetch("abc").views == 20
        assert "private" not in get.call_args.args[0]
        response.iter_content.return_value = [b"x" * 1048577]
        with raises(ConnectorUnavailableError):
            YouTubeAdapter().fetch("abc")
