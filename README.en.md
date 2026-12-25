# Saiborui · Agent-Native Short-Video Content Engineering Engine

[中文文档](README.md) | **English** | [Technical Portfolio](docs/PORTFOLIO.md) | [Eval Benchmark](benchmarks/LATEST_EVAL_REPORT.md) | [V3 Verification](docs/V3_READINESS.md)

**Community link:** [LINUX DO](https://linux.do/)

> Current master: V3 feature preview (Studio 3.1.0, production schema 1.0.0). The Python package still reports 2.0.0; no new official release tag is implied.

**Saiborui** is an open-source **Agent-Native Content Engineering Engine** for short-form video creators and AI teams (TikTok / Douyin / Bilibili / YouTube Shorts / Reels).

Instead of another thin prompt wrapper, Saiborui pairs a deterministic **Python + Rust-backed Core Engine** with **three ergonomic surfaces**:
1. **`saiborui studio` (Local Web Workbench)**: FastAPI single-page studio with zero-key Demo Mode, 4 universal video archetypes, live 5-dimension quality radar, and 1-click `.docx` teleprompter + 10-column `.xlsx` shooting storyboard export.
2. **`saiborui mcp` (Standard MCP Server + Agent Skill)**: Mount directly into **Claude Code, OpenAI Codex, Cursor, or Antigravity** so coding/writing agents can query hybrid domain knowledge, enforce 12 deterministic anti-AI-cliché checks, and export production Excel storyboards.
3. **`saiborui` CLI**: Scriptable automation for topic scoring, batch auditing, knowledge ingestion, and reproducible evaluation benchmarks.

---

## Core architecture and V3 additions

- **4 Universal Video Archetypes × Pluggable Domain Overlays**:
  - `review_commercial` (Product Reviews & Commercial Conversion)
  - `deep_explainer` (Deep Business, Finance & Tech Explainers)
  - `tutorial_guide` (Actionable Tutorials & Pitfall Guides)
  - `story_opinion` (Founder Storytelling & Personal IP Commentary)
  - Extend to any vertical industry by dropping a single `.yaml` file into `packs/domains/`.
- **Rust-Core Hybrid RAG (`LanceDB` + `Okapi BM25` + `RRF`)**:
  - Removed heavyweight `ChromaDB` (no Windows C++ Build Tools needed!), `PyTorch` (saved 2.5 GB), and unused `llama-index`.
  - Dual-provider embeddings: Cloud OpenAI-compatible API (`BAAI/bge-m3`), Offline ONNX + Rust tokenizers (`FastEmbed`), and an instant zero-download Lexical+BM25 hybrid fallback.
- **12 Deterministic Audio-Visual Quality Gates**:
  - Audits speaking-rate duration (`265–290 chars/min`), AI cliché connectors, e-commerce fluff, Ad-Law superlatives, fake-casual fillers, long/short breathing rhythm, selling-point coverage, and voiceover-vs-callout separation.
- **Production Office Deliverables**:
  - Renders clean `.docx` scripts and Morandi-styled 10-column A4 landscape `.xlsx` storyboards with 3-point lighting specifications and template column adaptation (`--format-ref`).

- **Production Shot IR:** normalizes shot data and routes live-action, Seedance/Kling video prompts, and Vibe Motion scene specifications. Exports a ZIP containing IR, video prompts, motion scene specs and SRT subtitles; it does not call video models or render a finished video.
- **Publish telemetry:** imports platform metrics from JSON; Douyin CLI and YouTube API require separate configuration for read-only sync, while Bilibili is JSON-only. Candidates require explicit acceptance to persist; demo data cannot be committed.
- **Three surfaces:** Studio, CLI, and MCP share the production compiler and telemetry analysis.

---

## Installation and zero-key demo

Requires **Python 3.12+** and Git. Use a virtual environment. Installation time depends on your network. The full Excel lighting-diagram export requires the separate [resvg CLI](https://github.com/linebender/resvg/releases) and a CJK font (e.g. Noto Sans CJK SC); competitor video shot analysis requires ffmpeg. No PyTorch is required for the core.

```bash
git clone https://github.com/Warriors999/saiborui.git
cd saiborui
python -m venv .venv
source .venv/bin/activate   # macOS / Linux
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -e .
```

Download the matching prebuilt resvg program from its official releases, extract it, add its directory to PATH, and verify `resvg --version`. The Linux verification used v0.46.0; no Rust toolchain was required.

No API key or .env file is required for the demo. Offline presets and deterministic processing support local search, audit, storyboard, production bundle and telemetry rehearsal, not live LLM generation. For live models or platform sync, configure your own credentials using `.env.example`; the provider may charge for usage.

---

## Quick Start

### 1. Launch Interactive Web Studio
```bash
python -m rag_system studio
```
Opens `http://127.0.0.1:8765` (local-only by default; pass `--no-open` to disable launching a browser). Load a preset or a draft, audit/refine it, export Office files with resvg installed, compile a production bundle, or try telemetry rehearsal.

### 2. Connect to Claude Code / Codex via MCP
Replace the command with the absolute path to the Python interpreter in your installed virtual environment. Eight tools include production bundle compilation and publish telemetry analysis.
```json
{
  "mcpServers": {
    "saiborui": {
      "command": "/absolute/path/to/saiborui/.venv/bin/python",
      "args": ["-m", "rag_system", "mcp"]
    }
  }
}
```

**Guardrail safety:** auto-fix preserves manually edited storyboards (including order, rows and shot voiceover). Explicit resync asks before replacing manual work. Written prices remain in their original context and are flagged for a human to verify ownership and move the complete qualified price into the appropriate on-screen callout. Stricter price detection and unresolved review flags lower the fixture baseline and guardrail-only scores; no facts are discarded to turn a check green.

### 3. Run Tests & Reproducible Benchmark
```bash
python tests/run_all.py        # 111/111 in verified zero-key environment with resvg
python -m rag_system eval      # Fixed fixture: 28.2 -> 50.0 -> 100.0
saiborui compile-bundle storyboard.json -o production.zip
saiborui telemetry --input metrics.json --json
```

The benchmark uses four predefined low-quality drafts and offline demo presets, not live model requests. Scores reflect 12 deterministic checks on that fixture set; 100.0 does not mean perfect general-purpose writing or real-world model superiority. See [verification details](docs/V3_READINESS.md).

---

## License

The public project source code is released under the [MIT License](LICENSE). Third-party dependencies, assets, model providers and platform services retain their own terms. Feedback and contributions are welcome via GitHub Issues.
