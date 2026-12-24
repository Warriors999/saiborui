"""Offline production export."""
import json
from pathlib import Path

import click

from rag_system.production import build_bundle, compile_production


def register_v3_commands(cli: click.Group) -> None:
    @cli.command("compile-bundle")
    @click.argument("storyboard_json", type=click.Path(exists=True, dir_okay=False, path_type=Path))
    @click.option("-o", "--output", required=True, type=click.Path(dir_okay=False, path_type=Path))
    @click.option("--aspect-ratio", default="9:16", show_default=True)
    def compile_bundle(storyboard_json: Path, output: Path, aspect_ratio: str) -> None:
        """Compile a storyboard JSON file into a production ZIP."""
        try:
            if output.resolve() == storyboard_json.resolve():
                raise ValueError("Output must differ from input")
            board = json.loads(storyboard_json.read_text(encoding="utf-8-sig"))
            result = compile_production(board, aspect_ratio=aspect_ratio)
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_bytes(build_bundle(result))
        except (OSError, ValueError) as exc:
            raise click.ClickException(str(exc)) from exc
        click.echo(f"{output} {json.dumps(result.stats)}")

    @cli.command("telemetry")
    @click.option("--input", "source", type=click.Path(exists=True, dir_okay=False, path_type=Path))
    @click.option("--storyboard", type=click.Path(exists=True, dir_okay=False, path_type=Path))
    @click.option("--platform", type=click.Choice(["douyin", "youtube", "bilibili"]))
    @click.option("--video-id")
    @click.option("--category", help="Category for imported or synced metrics.")
    @click.option("--llm", is_flag=True)
    @click.option("--commit", is_flag=True)
    @click.option("--accept", multiple=True, metavar="CODE")
    @click.option("--json", "as_json", is_flag=True)
    def telemetry(source, storyboard, platform, video_id, category, llm, commit, accept, as_json):
        """Analyze a JSON export or sync a platform video. Commit only explicitly accepted codes."""
        from rag_system.connectors import (ConnectorUnavailableError, analyze_telemetry,
                                           commit_candidates, sync_platform_metrics)

        if bool(source) == bool(video_id) or (video_id and not platform):
            raise click.UsageError("Use --input or --platform with --video-id")
        if commit != bool(accept):
            raise click.UsageError("Use --commit together with --accept CODE")
        try:
            if source:
                metrics = json.loads(source.read_text(encoding="utf-8-sig"))
                if not isinstance(metrics, dict):
                    raise ValueError("Expected a JSON object")
                if platform:
                    metrics["platform"] = platform
            else:
                metrics = sync_platform_metrics(platform, video_id).model_dump()
            if category:
                metrics["category"] = category
            board = json.loads(storyboard.read_text(encoding="utf-8-sig")) if storyboard else None
            result = analyze_telemetry(metrics, storyboard=board, use_llm=llm)
            payload = result.model_dump()
            if commit:
                if set(accept) - {c.diagnostic_code for c in result.candidates}:
                    raise ValueError("Unknown diagnostic code")
                ids = [c.candidate_id for c in result.candidates if c.diagnostic_code in accept]
                payload["commit"] = commit_candidates(result.analysis_id, ids).model_dump()
        except (OSError, ValueError, ConnectorUnavailableError) as exc:
            raise click.ClickException(str(exc)) from exc
        if as_json:
            click.echo(json.dumps(payload, ensure_ascii=False))
        else:
            click.echo(result.title)
            for finding in result.findings:
                click.echo(f"{finding.code}  {finding.title}  {finding.detail}  {', '.join(finding.matched_shot_ids)}")
            for candidate in result.candidates:
                click.echo(f"{candidate.diagnostic_code}  {candidate.description}")
            for message in [*result.warnings, result.llm_notes]:
                if message:
                    click.echo(message)
            if commit:
                click.echo(json.dumps(payload["commit"], ensure_ascii=False))
