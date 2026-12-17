"""FastAPI backend for `saiborui studio` — Local Interactive Content Engineering Workbench."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel, Field

from rag_system import __version__
from rag_system.config import DEEPSEEK_API_KEY, DEEPSEEK_MODEL, PROJECT_ROOT
from rag_system.embedding.embedder import Embedder
from rag_system.engine import (
    DEMO_PRESETS,
    audit_and_refine_script,
    export_deliverable_files,
    run_content_pipeline,
    synthesize_storyboard_from_script,
)
from rag_system.packs import get_pack_registry
from rag_system.retrieval.retriever import Retriever
from rag_system.storage.vector_store import VectorStore

STATIC_DIR = Path(__file__).parent / "static"
EXPORT_DIR = PROJECT_ROOT / "output" / "studio_exports"


class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1)
    category: str = ""
    top_k: int = 5


class PipelineRequest(BaseModel):
    product_name: str = Field(..., min_length=1)
    key_points: str = ""
    archetype_id: str = "review_commercial"
    domain_id: str = "tech_digital"
    category: str = "other"
    persona: str = ""
    price: str = ""
    competitors: str = ""
    duration_minutes: float = 1.5
    demo_mode: bool = False
    auto_fix: bool = True


class AuditRequest(BaseModel):
    script_text: str = Field(..., min_length=1)
    product_name: str = "未命名项目"
    archetype_id: str = "review_commercial"
    persona: str = ""
    key_points: str = ""
    duration_minutes: float = 1.5
    auto_fix: bool = False


class ExportRequest(BaseModel):
    script_text: str = Field(..., min_length=1)
    product_name: str = Field(..., min_length=1)
    archetype_id: str = "review_commercial"
    persona: str = ""
    key_points: str = ""


def create_studio_app() -> FastAPI:
    app = FastAPI(
        title="Saiborui Studio",
        description="赛博瑞 v2 本地短视频内容工程工作台",
        version=__version__,
    )

    @app.get("/", response_class=HTMLResponse)
    def index() -> HTMLResponse:
        html_path = STATIC_DIR / "index.html"
        return HTMLResponse(html_path.read_text(encoding="utf-8"))

    @app.get("/api/meta")
    def get_meta() -> dict[str, Any]:
        reg = get_pack_registry()
        emb = Embedder()
        store = VectorStore()
        ret = Retriever(emb, store)
        ret.ensure_wiki_indexed()

        return {
            "version": __version__,
            "llm_configured": bool(DEEPSEEK_API_KEY),
            "llm_model": DEEPSEEK_MODEL,
            "embedding_provider": emb.provider_name,
            "embedding_dim": emb.dimension,
            "kb_chunks": store.count(dim=emb.dimension),
            "packs": reg.to_summary_dict(),
            "demo_presets": DEMO_PRESETS,
        }

    @app.post("/api/search")
    def api_search(req: SearchRequest) -> dict[str, Any]:
        ret = Retriever(Embedder(), VectorStore())
        chunks = ret.retrieve(
            query=req.query,
            top_k=max(1, min(12, req.top_k)),
            category=req.category or None,
        )
        return {
            "count": len(chunks),
            "chunks": [
                {
                    "score": c.score,
                    "source_file": c.source_file,
                    "category": c.category,
                    "snippet": c.document[:240],
                }
                for c in chunks
            ],
        }

    @app.post("/api/generate")
    def api_generate(req: PipelineRequest) -> dict[str, Any]:
        return run_content_pipeline(
            product_name=req.product_name,
            key_points=req.key_points,
            archetype_id=req.archetype_id,
            domain_id=req.domain_id,
            category=req.category,
            persona=req.persona,
            price=req.price,
            competitors=req.competitors,
            duration_minutes=req.duration_minutes,
            demo_mode=req.demo_mode,
            auto_fix=req.auto_fix,
        )

    @app.post("/api/audit")
    def api_audit(req: AuditRequest) -> dict[str, Any]:
        res = audit_and_refine_script(
            script_text=req.script_text,
            key_points=req.key_points,
            duration_minutes=req.duration_minutes,
            auto_fix=req.auto_fix,
        )
        storyboard = synthesize_storyboard_from_script(
            script_text=res["script"],
            product_name=req.product_name,
            archetype_id=req.archetype_id,
            persona=req.persona,
        )
        res["storyboard"] = storyboard
        return res

    @app.post("/api/export")
    def api_export(req: ExportRequest) -> dict[str, Any]:
        exported = export_deliverable_files(
            script_text=req.script_text,
            product_name=req.product_name,
            archetype_id=req.archetype_id,
            persona=req.persona,
            key_points=req.key_points,
            output_dir=EXPORT_DIR,
        )
        return {
            "docx_filename": exported["docx_filename"],
            "docx_url": f"/api/download/{exported['docx_filename']}",
            "xlsx_filename": exported["xlsx_filename"],
            "xlsx_url": f"/api/download/{exported['xlsx_filename']}",
            "storyboard": exported["storyboard"],
        }

    @app.get("/api/download/{filename}")
    def api_download(filename: str) -> FileResponse:
        safe_name = Path(filename).name
        target = (EXPORT_DIR / safe_name).resolve()
        if not target.exists() or target.parent != EXPORT_DIR.resolve():
            raise HTTPException(status_code=404, detail="Deliverable file not found")
        return FileResponse(path=target, filename=safe_name)

    return app
