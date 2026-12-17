"""Comprehensive v2 architecture tests: LanceDB Hybrid RAG, Content Packs, Guardrails, Studio API, and MCP Server."""

from __future__ import annotations

import asyncio
import sys
import tempfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


def test_pack_registry_loads_four_universal_archetypes():
    from rag_system.packs import get_pack_registry

    reg = get_pack_registry()
    expected = {"review_commercial", "deep_explainer", "tutorial_guide", "story_opinion"}
    assert expected.issubset(set(reg.archetypes.keys()))
    assert len(reg.domains) >= 4

    # Legacy alias backward compatibility
    review_pack = reg.get_archetype(persona_hint="折腾到吐")
    assert review_pack.id == "review_commercial"
    assert review_pack.resolve_persona("折腾到吐").name == "硬核实测派"


def test_lancedb_hybrid_vector_and_bm25_search():
    from rag_system.embedding.embedder import Embedder
    from rag_system.retrieval.retriever import Retriever
    from rag_system.storage.vector_store import VectorStore, make_chunk_id

    emb = Embedder(provider="lexical")
    with tempfile.TemporaryDirectory() as tmpdir:
        store = VectorStore(persist_dir=tmpdir)
        docs = [
            ("RT 0.02mm 磁轴键盘急停实测，全铝 CNC 机身无空腔音", "keyboard"),
            ("9.9元平价咖啡连锁的门店租金摊薄与烘焙供应链拆解", "business_finance"),
            ("三步配置本地 LanceDB 混合检索并挂载 MCP 服务", "ai_software"),
        ]
        vecs = emb.embed_documents([d[0] for d in docs])
        records = [
            {
                "id": make_chunk_id("unit_test", i),
                "embedding": vecs[i],
                "document": docs[i][0],
                "metadata": {
                    "source_file": f"test_{i}.md",
                    "category": docs[i][1],
                    "persona": "universal",
                    "product_name": f"prod_{i}",
                    "is_final": "true",
                    "chunk_index": str(i),
                },
            }
            for i in range(len(docs))
        ]
        inserted = store.upsert_chunks(records)
        assert inserted == 3
        assert store.count(dim=emb.dimension) == 3

        # Idempotent re-upsert does not duplicate rows
        store.upsert_chunks(records)
        assert store.count(dim=emb.dimension) == 3

        retriever = Retriever(embedder=emb, store=store)
        hits = retriever.retrieve("RT 0.02mm 磁轴急停", top_k=2, auto_seed_wiki=False)
        assert len(hits) >= 1
        assert "0.02mm" in hits[0].document


def test_guardrail_autofix_improves_ai_cliche_draft():
    from rag_system.engine import audit_and_refine_script

    bad_draft = (
        "封面：全网第一键盘\n"
        "简介：极致体验\n"
        "家人们谁懂啊，有一说一这款产品全新升级震撼上市，售价只要399元！\n"
        "此外，它采用了顶级传感器，为用户带来前所未有的体验，真就绝了，闭眼入包不后悔！"
    )
    before = audit_and_refine_script(bad_draft, key_points="传感器", duration_minutes=0.5, auto_fix=False)
    after = audit_and_refine_script(bad_draft, key_points="传感器", duration_minutes=0.5, auto_fix=True)
    assert after["quality"]["overall_score"] > before["quality"]["overall_score"]
    assert "有一说一" not in after["script"]
    assert "全网第一" not in after["script"]


def test_deliverable_export_docx_and_10col_xlsx():
    from openpyxl import load_workbook

    from rag_system.engine import DEMO_PRESETS, export_deliverable_files

    preset = DEMO_PRESETS["review_commercial"]
    with tempfile.TemporaryDirectory() as tmpdir:
        out = export_deliverable_files(
            script_text=preset["demo_script"],
            product_name=preset["product_name"],
            archetype_id="review_commercial",
            persona=preset["persona"],
            key_points=preset["key_points"],
            output_dir=Path(tmpdir),
        )
        docx_p = Path(out["docx_path"])
        xlsx_p = Path(out["xlsx_path"])
        assert docx_p.exists() and docx_p.stat().st_size > 1000
        assert xlsx_p.exists() and xlsx_p.stat().st_size > 2000

        wb = load_workbook(xlsx_p)
        assert "分镜脚本" in wb.sheetnames


def test_studio_fastapi_endpoints():
    from fastapi.testclient import TestClient

    from rag_system.studio.app import create_studio_app

    client = TestClient(create_studio_app())
    assert client.get("/").status_code == 200

    meta = client.get("/api/meta")
    assert meta.status_code == 200
    assert meta.json()["version"] == "2.0.0"

    search_res = client.post("/api/search", json={"query": "剪辑节奏 钩子", "top_k": 3})
    assert search_res.status_code == 200
    assert search_res.json()["count"] >= 1


def test_mcp_server_registers_core_tools():
    from rag_system.mcp_server import create_mcp_server

    mcp = create_mcp_server()
    tools = asyncio.run(mcp.list_tools())
    names = {t.name for t in tools}
    expected = {
        "list_content_packs",
        "search_knowledge",
        "generate_video_script",
        "audit_video_script",
        "export_video_deliverables",
        "record_creator_feedback",
    }
    assert expected.issubset(names)


def test_eval_benchmark_runs_and_improves_over_baseline():
    from benchmarks.run_eval import run_benchmark

    with tempfile.TemporaryDirectory() as tmpdir:
        report_md = Path(tmpdir) / "eval.md"
        _, summary = run_benchmark(output_path=report_md)
        assert report_md.exists()
        assert summary["saiborui_avg_score"] > summary["guardrail_only_avg_score"] > summary["baseline_avg_score"]
        assert summary["saiborui_pass_rate"] == 1.0
