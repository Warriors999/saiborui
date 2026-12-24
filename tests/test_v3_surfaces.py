import asyncio
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from click.testing import CliRunner
from fastapi.testclient import TestClient

from rag_system.cli import cli
from rag_system.mcp_server import create_mcp_server
from rag_system.studio.app import create_studio_app

METRICS = dict(platform="youtube", title="<img>", views=400, completion_rate=.1, category="keyboard")


def test_rest_commit_and_preview():
    client = TestClient(create_studio_app())
    with TemporaryDirectory() as root, patch("rag_system.topics.rules_store.STORE_PATH", Path(root) / "rules.json"):
        response = client.post("/api/telemetry/analyze", json={"metrics": METRICS}).json()
        selection = dict(analysis_id=response["analysis_id"], candidate_ids=[response["candidates"][0]["candidate_id"]])
        assert client.post("/api/telemetry/commit", json=dict(selection, candidate_ids=["fake"])).status_code == 422
        assert client.post("/api/telemetry/commit", json=selection).json()["committed_count"] == 1
        board = {"storyboard": {"shots": [{"visual": "x"}]}}
        for category, count in [("keyboard", 1), ("mouse", 0)]:
            assert len(client.post("/api/production/preview", json=dict(board, category=category)).json()["guidance"]) == count


def test_rest_errors_and_demo():
    client = TestClient(create_studio_app())
    info = client.get("/api/connectors").json()
    assert len(info["connectors"]) == 3
    sync = dict(platform="bilibili", video_id="abc")
    for payload, code in [(sync, 503), (dict(sync, video_id="a b"), 422), (dict(sync, command="x"), 422)]:
        assert client.post("/api/telemetry/sync", json=payload).status_code == code
    result = client.post("/api/telemetry/analyze", json={"metrics": info["demo_sample"]}).json()
    selection = dict(analysis_id=result["analysis_id"], candidate_ids=[result["candidates"][0]["candidate_id"]])
    assert client.post("/api/telemetry/commit", json=selection).status_code == 422
    assert client.post("/api/telemetry/commit", json=dict(selection, analysis_id="missing")).status_code == 409


def test_cli_approval():
    with TemporaryDirectory() as root, patch("rag_system.topics.rules_store.STORE_PATH", Path(root) / "rules.json"):
        path = Path(root) / "metrics.json"
        path.write_text(json.dumps(METRICS))
        args = ["telemetry", "--input", str(path), "--json", "--commit"]
        assert CliRunner().invoke(cli, args).exit_code != 0
        result = CliRunner().invoke(cli, args + ["--accept", "pacing_drop"])
        assert result.exit_code == 0, result.output
        assert json.loads(result.output)["commit"]["committed_count"] == 1


def test_mcp_analyze_and_explicit_commit():
    server = create_mcp_server()
    def call(**kwargs):
        result = asyncio.run(server.call_tool("analyze_publish_telemetry", dict(metrics=METRICS, **kwargs)))
        content = result.content if hasattr(result, "content") else result[0]
        return json.loads(content[0].text)
    with TemporaryDirectory() as root, patch("rag_system.topics.rules_store.STORE_PATH", Path(root) / "rules.json"):
        initial = call()
        assert not list(Path(root).iterdir())
        approved = call(commit=True, accepted_candidate_ids=[initial["candidates"][0]["candidate_id"]])
        assert approved["commit"]["committed_count"] == 1


def test_studio_inventory():
    static = Path("rag_system/studio/static")
    js = (static / "app.js").read_text(encoding="utf8")
    html = (static / "index.html").read_text(encoding="utf8")
    assert "8 Tools" in js and "analyze_publish_telemetry" in js and "extractErrorMessage" in js
    assert all(name in html for name in ("telemetryModal", "btnOpenTelemetry", "productionGuidance"))
