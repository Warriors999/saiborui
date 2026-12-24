"""Standard Model Context Protocol (MCP) Server for Saiborui v2.

Allows Claude Code, OpenAI Codex, Cursor, Windsurf, and Antigravity agents to invoke
Saiborui's Rust-core LanceDB Hybrid RAG, 4 Universal Content Archetypes, 12-item deterministic
quality auditor, and .docx / 10-column .xlsx storyboard deliverables via tool calls.
"""

from __future__ import annotations

import json
from typing import Any

try:
    # MCP Python SDK v2.x
    from mcp.server.mcpserver import MCPServer
except ImportError:  # pragma: no cover
    # Fallback for MCP Python SDK v1.x
    from mcp.server.fastmcp import FastMCP as MCPServer  # type: ignore

from rag_system.embedding.embedder import Embedder
from rag_system.engine import (
    audit_and_refine_script,
    export_deliverable_files,
    run_content_pipeline,
)
from rag_system.packs import get_pack_registry
from rag_system.retrieval.retriever import Retriever
from rag_system.storage.vector_store import VectorStore
from rag_system.topics.learner import RuleLearner
from rag_system.topics.rules_store import TopicRulesStore


def create_mcp_server() -> MCPServer:
    mcp = MCPServer(
        "saiborui",
        instructions=(
            "赛博瑞 (Saiborui v2) 短视频内容工程引擎 MCP 服务。"
            "提供四大全行业视频创作母体（测评种草 / 深度商业科普 / 实操教程 / 观点叙事）、"
            "LanceDB 混合知识检索、12 项确定性口播去 AI 味审计与 10 列嵌灯位图 Excel 分镜表渲染。"
        ),
    )

    @mcp.tool()
    def list_content_packs() -> str:
        """列出赛博瑞内置的四大全行业视频创作母体（Archetypes）、人设列表与可插拔领域知识包（Domains）。"""
        summary = get_pack_registry().to_summary_dict()
        return json.dumps(summary, ensure_ascii=False, indent=2)

    @mcp.tool()
    def search_knowledge(query: str, category: str = "", top_k: int = 5) -> str:
        """调用 Rust 内核 LanceDB（向量语义 + BM25 关键词 + RRF 融合）检索短视频创作知识库与分镜方法论。"""
        retriever = Retriever(Embedder(), VectorStore())
        chunks = retriever.retrieve(
            query=query,
            top_k=max(1, min(15, top_k)),
            category=category or None,
        )
        payload = {
            "query": query,
            "count": len(chunks),
            "results": [
                {
                    "score": c.score,
                    "source_file": c.source_file,
                    "category": c.category,
                    "content": c.document,
                }
                for c in chunks
            ],
        }
        return json.dumps(payload, ensure_ascii=False, indent=2)

    @mcp.tool()
    def generate_video_script(
        product_name: str,
        key_points: str,
        archetype_id: str = "review_commercial",
        domain_id: str = "tech_digital",
        category: str = "other",
        persona: str = "",
        price: str = "",
        duration_minutes: float = 1.5,
    ) -> str:
        """按指定视频创作母体与领域知识库生成短视频口播初稿，并自动执行 5 层去 AI 味质控与分镜结构拆解。"""
        result = run_content_pipeline(
            product_name=product_name,
            key_points=key_points,
            archetype_id=archetype_id,
            domain_id=domain_id,
            category=category,
            persona=persona,
            price=price,
            duration_minutes=duration_minutes,
            auto_fix=True,
        )
        return json.dumps(result, ensure_ascii=False, indent=2)

    @mcp.tool()
    def audit_video_script(
        script_text: str,
        key_points: str = "",
        duration_minutes: float = 1.5,
        auto_fix: bool = True,
    ) -> str:
        """对任意短视频口播文稿运行 12 项确定性审计（去 AI 八股、电商软广味、口头禅填充、语速呼吸感、卖点覆盖率），返回 0-100 雷达分与精修稿。"""
        res = audit_and_refine_script(
            script_text=script_text,
            key_points=key_points,
            duration_minutes=duration_minutes,
            auto_fix=auto_fix,
        )
        return json.dumps(res, ensure_ascii=False, indent=2)

    @mcp.tool()
    def export_video_deliverables(
        script_text: str,
        product_name: str,
        archetype_id: str = "review_commercial",
        persona: str = "",
        key_points: str = "",
    ) -> str:
        """将定稿口播脚本一键渲染为排版好的 Word 文稿 (.docx) 与带机位布光方案的 10 列商单分镜表 (.xlsx)。"""
        exported = export_deliverable_files(
            script_text=script_text,
            product_name=product_name,
            archetype_id=archetype_id,
            persona=persona,
            key_points=key_points,
        )
        summary: dict[str, Any] = {
            "docx_path": exported["docx_path"],
            "xlsx_path": exported["xlsx_path"],
            "shot_count": exported["storyboard"]["metadata"]["shot_count"],
            "total_duration_sec": exported["storyboard"]["metadata"]["total_duration_sec"],
            "lighting_setup": exported["storyboard"]["metadata"]["lighting_setup"],
        }
        return json.dumps(summary, ensure_ascii=False, indent=2)

    @mcp.tool()
    def record_creator_feedback(
        topic_or_title: str,
        feedback: str,
        category: str = "general",
        rating: int = 3,
    ) -> str:
        """记录创作者审稿或选题反馈，沉淀到自进化规则库实现跨品类知识复利。"""
        store = TopicRulesStore()
        rule_id = None
        try:
            learner = RuleLearner(store=store)
            rule_id = learner.learn_from_feedback(
                topic_title=topic_or_title,
                category=category,
                feedback=feedback,
                rating=rating,
            )
        except Exception:
            # Offline / no-LLM deterministic rule persistence fallback
            rule_id = store.add_anti_pattern(f"[{category}] {topic_or_title}: {feedback}", source="mcp_feedback")

        return json.dumps(
            {
                "status": "recorded",
                "rule_id": rule_id,
                "total_rules": len(store.get_rules()),
            },
            ensure_ascii=False,
        )

    @mcp.tool()
    def compile_production_bundle(
        storyboard: dict[str, Any], aspect_ratio: str = "9:16", output_dir: str = ""
    ) -> str:
        """Compile offline and save a ZIP in studio_exports or a subdirectory."""
        from pathlib import Path
        from uuid import uuid4

        from rag_system.config import PROJECT_ROOT
        from rag_system.production import build_bundle, compile_production

        root = (PROJECT_ROOT / "output" / "studio_exports").resolve()
        directory = (root / Path(output_dir)).resolve()
        if not directory.is_relative_to(root):
            raise ValueError("output_dir must be inside output/studio_exports")
        result = compile_production(storyboard, aspect_ratio=aspect_ratio)
        data = build_bundle(result)
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / f"production_{uuid4().hex}.zip"
        with path.open("xb") as stream:
            stream.write(data)
        return json.dumps({"bundle_path": str(path), **result.stats,
                           "warnings": result.warnings}, ensure_ascii=False)

    @mcp.tool()
    def analyze_publish_telemetry(
        metrics: dict[str, Any], storyboard: dict[str, Any] | None = None,
        use_llm: bool = False, commit: bool = False,
        accepted_candidate_ids: list[str] | None = None,
    ) -> str:
        """Diagnose publishing metrics. Repeat with unchanged input and approved IDs to commit."""
        from rag_system.connectors import analyze_telemetry, commit_candidates

        result = analyze_telemetry(metrics, storyboard=storyboard, use_llm=use_llm)
        payload = result.model_dump()
        if commit:
            payload["commit"] = commit_candidates(result.analysis_id, accepted_candidate_ids or []).model_dump()
        return json.dumps(payload, ensure_ascii=False)

    return mcp


def run_mcp_server(transport: str = "stdio") -> None:
    server = create_mcp_server()
    server.run(transport=transport)  # type: ignore[arg-type]


if __name__ == "__main__":
    run_mcp_server()
