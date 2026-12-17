"""Saiborui v2 CLI commands — Packs inspector, Hybrid Wiki Ingest, Web Studio, MCP Server, and Eval Benchmark."""

from __future__ import annotations

import webbrowser
from pathlib import Path

import click


def register_v2_commands(cli_group: click.Group) -> None:
    @cli_group.command("packs")
    @click.option("--json-out", is_flag=True, help="以 JSON 格式输出完整母体与领域挂载配置")
    def packs_cmd(json_out: bool):
        """查看四大全行业视频创作母体（Archetypes）、人设与领域挂载包（Domains）."""
        import json

        from rag_system.packs import get_pack_registry

        reg = get_pack_registry()
        summary = reg.to_summary_dict()
        if json_out:
            click.echo(json.dumps(summary, ensure_ascii=False, indent=2))
            return

        click.secho("\n=== 赛博瑞 v2 · 四大全行业视频创作母体 (L1 Archetypes) ===", fg="cyan", bold=True)
        for arch in summary["archetypes"]:
            click.secho(f"\n  [{arch['id']}] {arch['title']} ({arch['speaking_rate_cpm']} 字/分钟)", fg="green", bold=True)
            click.echo(f"    定位：{arch['subtitle']}")
            p_names = " / ".join(p["name"] for p in arch["personas"])
            click.echo(f"    内置人设：{p_names}（默认：{arch['default_persona']}）")

        click.secho("\n=== 可插拔领域知识挂载包 (L2 Domain Overlays) ===", fg="cyan", bold=True)
        for dom in summary["domains"]:
            cats = ", ".join(dom["categories"]) if dom["categories"] else "任意自定义品类"
            click.secho(f"  [{dom['id']}] {dom['title']}", fg="yellow", bold=True)
            click.echo(f"    说明：{dom['description']}")
            click.echo(f"    细分品类：{cats}")
        click.echo("\n提示：将自定义 .yaml 放入 packs/archetypes/ 或 packs/domains/ 即可零代码扩展新赛道。\n")

    @cli_group.command("ingest-wiki")
    @click.option("--dir", "wiki_dir", default=None, type=click.Path(exists=True, file_okay=False), help="知识库 Markdown 目录 (默认: wiki/)")
    @click.option("--reset", is_flag=True, help="重建当前维度的 LanceDB 索引表")
    def ingest_wiki_cmd(wiki_dir: str | None, reset: bool):
        """将 wiki/ 或自定义 Markdown 知识库灌入 Rust 内核 LanceDB 混合检索引擎."""
        from rag_system.config import PROJECT_ROOT
        from rag_system.embedding.embedder import Embedder
        from rag_system.retrieval.retriever import Retriever
        from rag_system.storage.vector_store import VectorStore

        embedder = Embedder()
        store = VectorStore()
        if reset:
            store.reset()
        retriever = Retriever(embedder, store)
        target_dir = Path(wiki_dir) if wiki_dir else (PROJECT_ROOT / "wiki")
        count = retriever.index_wiki_directory(target_dir)
        click.secho(
            f"[OK] 已将 {count} 条知识切片写入 LanceDB 混合检索引擎 (向量驱动: {embedder.provider_name}, 维度: {embedder.dimension})",
            fg="green",
        )

    @cli_group.command("studio")
    @click.option("--host", default="127.0.0.1", show_default=True, help="监听地址")
    @click.option("--port", default=8765, show_default=True, type=int, help="监听端口")
    @click.option("--no-open", is_flag=True, help="启动时不自动打开浏览器")
    def studio_cmd(host: str, port: int, no_open: bool):
        """启动 saiborui studio 本地交互式 Web 内容工程工作台."""
        import threading
        import uvicorn

        from rag_system.studio.app import create_studio_app

        url = f"http://{host}:{port}"
        click.secho(f"\n  赛博瑞 Studio 本地工作台启动中 -> {url}", fg="cyan", bold=True)
        click.echo("  支持：四大创作母体切换 / 混合知识检索 / 12 项确定性质控雷达 / Word & 10列灯位分镜 Excel 一键导出\n")

        if not no_open:
            threading.Timer(1.0, lambda: webbrowser.open(url)).start()

        app = create_studio_app()
        uvicorn.run(app, host=host, port=port, log_level="info")

    @cli_group.command("mcp")
    @click.option(
        "--transport",
        default="stdio",
        type=click.Choice(["stdio", "sse"]),
        show_default=True,
        help="MCP 传输协议 (默认 stdio 供 Claude Code / Codex / Cursor 直接挂载)",
    )
    def mcp_cmd(transport: str):
        """启动标准 MCP Server，向 AI Agent 暴露检索、写作、审计与 Excel 分镜交付工具."""
        from rag_system.mcp_server import run_mcp_server

        run_mcp_server(transport=transport)

    @cli_group.command("eval")
    @click.option("--output", "-o", default=None, type=click.Path(dir_okay=False), help="评测报告输出路径 (.md)")
    def eval_cmd(output: str | None):
        """运行四大创作母体自动化评测基准 (Bare LLM vs Saiborui Pipeline)."""
        from benchmarks.run_eval import run_benchmark

        report_path, summary = run_benchmark(output_path=Path(output) if output else None)
        click.secho(f"\n[OK] 自动化评测完成！报告已写入: {report_path}", fg="green", bold=True)
        click.echo(
            f"  裸模型基线平均分: {summary['baseline_avg_score']:.1f} (通过率 {summary['baseline_pass_rate']:.0%}) -> "
            f"赛博瑞引擎平均分: {summary['saiborui_avg_score']:.1f} (通过率 {summary['saiborui_pass_rate']:.0%})"
        )
