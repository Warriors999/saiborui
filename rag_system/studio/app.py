"""FastAPI backend for `saiborui studio` — Local Interactive Content Engineering Workbench."""

from __future__ import annotations

from pathlib import Path
from urllib.parse import quote
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from rag_system import __version__
from rag_system.connectors import (
    ConnectorUnavailableError, analyze_telemetry, commit_candidates,
    get_connectors_status, sync_platform_metrics,
)
from rag_system.connectors.service import AnalysisExpiredError, DEMO_SAMPLE
from rag_system.topics.rules_store import TopicRulesStore
from rag_system.production import SCHEMA_VERSION, ProductionResult, build_bundle, compile_production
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
from rag_system.topics.topic_daily import SEED_TOPICS

STATIC_DIR = Path(__file__).parent / "static"
EXPORT_DIR = PROJECT_ROOT / "output" / "studio_exports"


def _enrich_seed_topic(topic: dict[str, Any]) -> dict[str, Any]:
    """Enrich a SEED_TOPICS entry with group, archetype_id, domain_id, category, and 3 starter key_points."""
    title = str(topic.get("title", "")).strip()
    source = str(topic.get("source", "")).strip()
    summary = str(topic.get("summary", "")).strip()
    combined = f"{title} {source} {summary}"

    # Default classification
    group = "硬件数码"
    archetype_id = "review_commercial"
    domain_id = "tech_digital"
    category = "keyboard"
    key_points: list[str] = []

    if any(k in combined for k in ("创业", "财经", "自媒体", "泡沫", "公司")):
        group = "商业观点"
        domain_id = "business_finance"
        if "自媒体" in combined:
            archetype_id = "story_opinion"
            category = "startup_review"
            key_points = [
                "平台流量见顶后单人创作者的真实变现账本",
                "高客单垂直内容与泛流量博主的ROI差距",
                "一个人跑通选题-制作-变现闭环的三个关键动作",
            ]
        else:
            archetype_id = "deep_explainer"
            category = "business_finance"
            key_points = [
                "纯套壳AI产品烧钱获客却留不住复购的账本真相",
                "算力成本与客户付费意愿之间的剪刀差",
                "能穿越周期的AI团队都在死磕哪一层行业壁垒",
            ]
    elif any(k in combined for k in ("桌面", "生活方式", "二手", "捡漏")):
        group = "生活方式"
        domain_id = "consumer_lifestyle"
        if "桌面" in combined:
            archetype_id = "story_opinion"
            category = "lifestyle_goods"
            key_points = [
                "从杂乱桌面到顺手工作台的真实花费与踩坑复盘",
                "理线收纳、灯光色温与显示器高度对久坐效率的影响",
                "不同预算下最值得先升级的三个桌面核心件",
            ]
        else:
            archetype_id = "tutorial_guide"
            category = "lifestyle_goods"
            key_points = [
                "二手数码验机必查的三项硬指标与暗病排查法",
                "哪些品类贬值到位闭眼可淘、哪些千万别碰二手",
                "砍价话术与平台验货交易避坑全流程",
            ]
    elif any(k in combined for k in ("DeepSeek", "Agent", "Apple Intelligence", "大模型", "AI社区")):
        group = "AI与软件"
        domain_id = "tech_digital"
        category = "ai_software"
        if "Agent" in combined:
            archetype_id = "tutorial_guide"
            key_points = [
                "2026年普通人可立刻落地的三类AI Agent高频变现场景",
                "把重复业务拆成可自动执行工作流的实操步骤",
                "算清API消耗与人工交付成本，避开伪自动化陷阱",
            ]
        elif "Apple Intelligence" in combined:
            archetype_id = "review_commercial"
            key_points = [
                "苹果中文版AI在日常总结、改写与跨App调用上的真实速度",
                "端侧隐私优势与国产旗舰大模型在中文理解上的直观差距",
                "现阶段老机型值不值得为了AI功能专门换机",
            ]
        else:
            archetype_id = "deep_explainer"
            key_points = [
                "开源模型推理成本断崖式下降对闭源巨头的直接冲击",
                "长文本逻辑与代码实测表现到底追平了多少",
                "开发者与中小团队如何第一时间低成本接入新模型",
            ]
    else:
        group = "硬件数码"
        domain_id = "tech_digital"
        if "磁轴" in combined or "键盘" in combined:
            archetype_id = "review_commercial"
            category = "keyboard"
            key_points = [
                "500元与1500元磁轴在急停精度与断触稳定性上的实测差距",
                "全铝壳体声学填充与网页驱动体验的隐性溢价",
                "不同FPS玩家预算档位怎么选才不交智商税",
            ]
        elif "RTX" in combined or "显卡" in combined:
            archetype_id = "review_commercial"
            category = "gpu"
            key_points = [
                "2K/4K高画质游戏原生帧率与DLSS插帧真实延迟实测",
                "满载功耗、散热噪音与每帧价格账单对比40系",
                "40系老用户和装机党现阶段的理性升级边界",
            ]
        elif "鼠标" in combined:
            archetype_id = "review_commercial"
            category = "mouse"
            key_points = [
                "54g以下轻量化模具重心平衡与抓握/趴握贴合度实测",
                "微动确认感、涂层抗打油与高回报率下的真实续航",
                "四款热门卷王横评后的不同手型精准推荐清单",
            ]
        elif "显示器" in combined:
            archetype_id = "tutorial_guide"
            category = "monitor"
            key_points = [
                "OLED像素级控光与Mini-LED高亮HDR在暗室和白天观感对比",
                "文字彩边、烧屏顾虑与光晕控制等日常办公实测短板",
                "游戏党与剪辑办公党各自分别该怎么选面板",
            ]
        elif "耳机" in combined or "TWS" in combined:
            archetype_id = "review_commercial"
            category = "headphone"
            key_points = [
                "地铁通勤主动降噪深度与耳压舒适度的长时间佩戴实测",
                "人声分离度、低延迟游戏模式与户外通话抗风噪对比",
                "千元档各家旗舰的真实长板与明显劝退点",
            ]
        else:
            archetype_id = "tutorial_guide"
            category = "keyboard"
            key_points = [
                "618前外设与显示器核心品类的历史低价锚点梳理",
                "哪些新款属于真升级、哪些只是换壳清库存",
                "按预算优先级排好的蹲点凑单避坑清单",
            ]

    return {
        "title": title,
        "source": source,
        "summary": summary,
        "group": group,
        "archetype_id": archetype_id,
        "domain_id": domain_id,
        "category": category,
        "key_points": key_points,
    }


def _build_enriched_seed_topics() -> list[dict[str, Any]]:
    return [_enrich_seed_topic(t) for t in SEED_TOPICS]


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


class SyncRequest(BaseModel, extra="forbid"):
    platform: str
    video_id: str


class AnalyzeRequest(BaseModel, extra="forbid"):
    metrics: dict[str, Any]
    storyboard: dict[str, Any] | None = None
    use_llm: bool = False


class CommitRequest(BaseModel, extra="forbid"):
    analysis_id: str
    candidate_ids: list[str]
    category_override: str = ""


class ProductionRequest(BaseModel):
    category: str = ""
    storyboard: dict[str, Any]
    aspect_ratio: str = "9:16"
    filename: str | None = None


class ExportRequest(BaseModel):
    script_text: str = Field(..., min_length=1)
    product_name: str = Field(..., min_length=1)
    archetype_id: str = "review_commercial"
    persona: str = ""
    key_points: str = ""
    storyboard: dict[str, Any] | None = None


def create_studio_app() -> FastAPI:
    app = FastAPI(
        title="Saiborui Studio",
        description="赛博瑞 v2 本地短视频内容工程工作台",
        version=__version__,
    )

    if STATIC_DIR.exists():
        app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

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
            "production_schema_version": SCHEMA_VERSION,
            "studio_version": "3.1.0",
            "llm_configured": bool(DEEPSEEK_API_KEY),
            "llm_model": DEEPSEEK_MODEL,
            "embedding_provider": emb.provider_name,
            "embedding_dim": emb.dimension,
            "kb_chunks": store.count(dim=emb.dimension),
            "packs": reg.to_summary_dict(),
            "demo_presets": DEMO_PRESETS,
            "seed_topics": _build_enriched_seed_topics(),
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

    @app.get("/api/connectors")
    def connectors():
        return {"connectors": get_connectors_status(), "demo_sample": DEMO_SAMPLE}

    @app.post("/api/telemetry/sync")
    def telemetry_sync(req: SyncRequest):
        try:
            return sync_platform_metrics(req.platform, req.video_id)
        except ConnectorUnavailableError as exc:
            raise HTTPException(503, str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc

    @app.post("/api/telemetry/analyze")
    def telemetry_analyze(req: AnalyzeRequest):
        try:
            return analyze_telemetry(req.metrics, storyboard=req.storyboard, use_llm=req.use_llm)
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc

    @app.post("/api/telemetry/commit")
    def telemetry_commit(req: CommitRequest):
        try:
            return commit_candidates(req.analysis_id, req.candidate_ids, category_override=req.category_override)
        except AnalysisExpiredError as exc:
            raise HTTPException(409, str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc

    def compile_request(req: ProductionRequest) -> ProductionResult:
        try:
            return compile_production(req.storyboard, aspect_ratio=req.aspect_ratio)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    @app.post("/api/production/preview")
    def production_preview(req: ProductionRequest):
        result = compile_request(req)
        category = req.category or req.storyboard.get("category") or result.ir.metadata.get("category")
        try:
            guidance = TopicRulesStore().get_production_guidance(str(category or ""))
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc
        # Legacy clients compare the entire unscoped preview to the offline compiler.
        if not guidance and not category and "category" not in req.model_fields_set:
            return result.model_dump()
        return {**result.model_dump(), "guidance": guidance}

    @app.post("/api/production/bundle")
    def production_bundle(req: ProductionRequest) -> StreamingResponse:
        data = build_bundle(compile_request(req))
        name = Path(req.filename or "production.zip").name or "production.zip"
        if not name.lower().endswith(".zip"):
            name += ".zip"
        headers = {"Content-Disposition": f"attachment; filename*=UTF-8''{quote(name, safe='')}"}
        return StreamingResponse(
            (data[i:i + 65536] for i in range(0, len(data), 65536)),
            media_type="application/zip", headers=headers,
        )

    @app.post("/api/export")
    def api_export(req: ExportRequest) -> dict[str, Any]:
        exported = export_deliverable_files(
            script_text=req.script_text,
            product_name=req.product_name,
            archetype_id=req.archetype_id,
            persona=req.persona,
            key_points=req.key_points,
            output_dir=EXPORT_DIR,
            storyboard_override=req.storyboard,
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
