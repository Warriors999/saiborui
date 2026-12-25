# Changelog

## [Unreleased — V3 feature preview]

- Protect manual storyboard edits during script auto-fix/undo; require confirmation for explicit resync; reject stale audit responses and retain newer manual edits.
- Stop automatic unqualified price relocation. Flag complete yuan amounts for human review while preserving attribution, comparisons and uncertainty; recalculate the fixed-fixture benchmark with the stricter check.

- Added Shot IR normalization and offline production ZIP compilation for video prompts, motion scene specs and SRT subtitles.
- Added platform JSON import, optional read-only Douyin CLI / YouTube API sync and explicit approval for telemetry-derived rules. Bilibili supports JSON import only.
- Studio 3.1.0, CLI and MCP share the new V3 capabilities; package version remains 2.0.0 pending a formal release.
- Added missing core requests dependency; documented and pinned the resvg CLI requirement in CI for full Excel lighting export.
- Verified 101 automated tests and zero-key desktop Studio and offline exports on Linux/Python 3.12. See [V3 verification](docs/V3_READINESS.md).

## [2.0.0] - 2026-12-18

### Major Architectural Refactor ("One Core, Three Surfaces")
- **Positioning & De-personalization**: Transformed Saiborui into an universal **Agent-Native Short-Video Content Engineering Engine** with a dual-layer YAML pack architecture (`L0 Universal Audio-Visual Core` + `L1 4 Universal Content Archetypes`: `review_commercial`, `deep_explainer`, `tutorial_guide`, `story_opinion` + `L2 Domain Overlays`), removing all hardcoded single-creator branding.
- **Rust-Core Hybrid Retrieval (`LanceDB` + `BM25` + `RRF`)**: Replaced `ChromaDB`, `PyTorch`/`sentence-transformers`, and unused `llama-index` dependencies with prebuilt Rust-backed `LanceDB` hybrid search and a 3-mode `Embedder` (`OpenAI-compatible Cloud API`, `FastEmbed ONNX + Rust tokenizers`, and zero-download `Lexical+BM25`), eliminating Windows C++ Build Tools errors and shrinking install footprint by >85%.
- **Interactive Local Web Workbench (`saiborui studio`)**: Added a FastAPI single-page studio featuring zero-key Demo Mode, live 5-dimension quality radar, hybrid RAG chunk inspection, storyboard preview, and 1-click `.docx` / 10-column `.xlsx` export.
- **MCP Server & Agent Skill (`saiborui mcp` & `skills/saiborui/SKILL.md`)**: Added standard Model Context Protocol server compatible with MCP Python SDK v2/v1 so Claude Code, Codex, and Cursor can invoke Saiborui tools natively.
- **Guardrail Bugfixes & Reproducible Eval Benchmark (`saiborui eval`)**: Fixed v1 self-contradictions in post-generation filler injection and sentence-rhythm splitting, added CJK word-segmented selling-point verification and 12th fake-casual check, added `benchmarks/run_eval.py`, and expanded automated test suite to 66 passing tests.

## [1.0.0] - 2026-06-12
- Initial RAG script generation, 10-column storyboard Excel formatting, competitive video breakdown pipeline, and daily topic scoring CLI.
