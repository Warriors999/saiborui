# Saiborui v2 · Agent-Native Short-Video Content Engineering Engine

[中文文档](README.md) | **English** | [Technical Portfolio](docs/PORTFOLIO.md) | [Eval Benchmark](benchmarks/LATEST_EVAL_REPORT.md)

**Saiborui v2** is an open-source **Agent-Native Content Engineering Engine** for short-form video creators and AI teams (TikTok / Douyin / Bilibili / YouTube Shorts / Reels).

Instead of another thin prompt wrapper, Saiborui pairs a deterministic **Python + Rust-backed Core Engine** with **three ergonomic surfaces**:
1. **`saiborui studio` (Local Web Workbench)**: FastAPI single-page studio with zero-key Demo Mode, 4 universal video archetypes, live 5-dimension quality radar, and 1-click `.docx` teleprompter + 10-column `.xlsx` shooting storyboard export.
2. **`saiborui mcp` (Standard MCP Server + Agent Skill)**: Mount directly into **Claude Code, OpenAI Codex, Cursor, or Antigravity** so coding/writing agents can query hybrid domain knowledge, enforce 12 deterministic anti-AI-cliché checks, and export production Excel storyboards.
3. **`saiborui` CLI**: Scriptable automation for topic scoring, batch auditing, knowledge ingestion, and reproducible evaluation benchmarks.

---

## Key Highlights in v2.0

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

---

## 10-Second Installation

Requires **Python 3.12+**. Prebuilt binary wheels install in ~10 seconds without C++ compilers:

```bash
git clone https://github.com/Warriors999/saiborui.git
cd saiborui
pip install -r requirements.txt
cp .env.example .env  # Optional: add DeepSeek / OpenAI / SiliconFlow API key
```

---

## Quick Start

### 1. Launch Interactive Web Studio
```bash
python -m rag_system studio
```
Opens `http://127.0.0.1:8765` (works out of the box even without an API key via built-in cross-industry presets and deterministic auditing).

### 2. Connect to Claude Code / Codex via MCP
```json
{
  "mcpServers": {
    "saiborui": {
      "command": "python",
      "args": ["-m", "rag_system", "mcp"]
    }
  }
}
```

### 3. Run Tests & Reproducible Benchmark
```bash
python tests/run_all.py        # 66/66 tests passing
python -m rag_system eval      # Reproduces Raw LLM (29.8) -> Guardrail (55.5) -> Saiborui v2 (100.0)
```

---

## License

Released under the [MIT License](LICENSE).
