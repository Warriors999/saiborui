import asyncio
import json
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from click.testing import CliRunner
from fastapi.testclient import TestClient

from rag_system.cli import cli
from rag_system.mcp_server import create_mcp_server
from rag_system.production import build_bundle, compile_production
from rag_system.studio.app import EXPORT_DIR, create_studio_app

BOARD = {"shots": [{"visual": "产品特写", "voiceover": "原文"}, {"visual": "价格卡"}]}


def test_reproducible_zip():
    data = build_bundle(compile_production(BOARD))
    assert data == build_bundle(compile_production(BOARD))
    with ZipFile(BytesIO(data)) as archive:
        assert archive.namelist() == ["production_ir.json", "video_prompts.json",
                                       "vibe_motion_scenes.json", "subtitles.srt"]
        assert all(i.date_time == (2026, 1, 1, 0, 0, 0) for i in archive.infolist())
        assert "原文".encode() in archive.read("production_ir.json")
        assert len(json.loads(archive.read("video_prompts.json"))) == 1
        assert len(json.loads(archive.read("vibe_motion_scenes.json"))) == 1
        srt = archive.read("subtitles.srt")
        assert srt.startswith(b"\xef\xbb\xbf") and b"\n" not in srt.replace(b"\r\n", b"")


def test_rest_matches_compiler():
    client = TestClient(create_studio_app())
    meta = client.get("/api/meta").json()
    assert (meta["version"], meta["studio_version"], meta["production_schema_version"]) == (
        "2.0.0", "3.1.0", "1.0.0")
    payload = {"storyboard": BOARD, "aspect_ratio": "16:9"}
    result = compile_production(**payload)
    assert client.post("/api/production/preview", json=payload).json() == result.model_dump()
    response = client.post("/api/production/bundle", json=dict(payload, filename="分镜.zip"))
    assert response.headers["content-type"] == "application/zip"
    assert "filename*=UTF-8''%" in response.headers["content-disposition"]
    assert response.content == build_bundle(result)


def test_rest_rejects_bad_pairs():
    client = TestClient(create_studio_app())
    row = {"asset_type": "talking_head", "target_engine": "kling"}
    for endpoint in ("preview", "bundle"):
        response = client.post("/api/production/" + endpoint, json={"storyboard": {"shots": [row]}})
        assert response.status_code == 422


def test_cli_matches_compiler():
    with TemporaryDirectory() as folder:
        src, dest = Path(folder) / "input.json", Path(folder) / "out.zip"
        src.write_text(json.dumps(BOARD), encoding="utf-8-sig")
        run = CliRunner().invoke(cli, ["compile-bundle", str(src), "-o", str(dest), "--aspect-ratio", "16:9"])
        assert run.exit_code == 0 and "shot_count" in run.output, run.output
        assert dest.read_bytes() == build_bundle(compile_production(BOARD, aspect_ratio="16:9"))


def test_mcp_rejects_path_traversal():
    server = create_mcp_server()
    try:
        result = asyncio.run(server.call_tool("compile_production_bundle",
                                              {"storyboard": BOARD, "output_dir": "../outside"}))
    except Exception as exc:
        assert isinstance(exc.__cause__ or exc, ValueError)
        assert "output_dir" in str(exc.__cause__ or exc)
    else:
        assert result.isError


def test_mcp_matches_compiler():
    server = create_mcp_server()
    result = asyncio.run(server.call_tool("compile_production_bundle", {"storyboard": BOARD}))
    content = result.content if hasattr(result, "content") else result[0]
    info = json.loads(content[0].text)
    path = Path(info["bundle_path"])
    assert path.parent == EXPORT_DIR.resolve()
    try:
        assert info["shot_count"] == 2 and info["subtitle_cues"] == 1
        assert path.read_bytes() == build_bundle(compile_production(BOARD))
    finally:
        path.unlink()
