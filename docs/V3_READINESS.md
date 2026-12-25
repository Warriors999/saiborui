# V3 开源体验验收 / V3 readiness

> 以下是原 V3 功能预览（86f24f9）的历史验收。最新修复候选的验收见 [手工分镜与价格上下文回归](V3_GUARDRAIL_HOTFIX.md)。

- 源码基线 / code baseline: [d1e4c25](https://github.com/Warriors999/saiborui/commit/d1e4c25bc3594c7391138baae0167d33bb089114), plus the dependency/documentation corrections in this update.
- 2026-12-25; Linux x86_64, Python 3.12.16, MCP SDK 2.4.1, LanceDB 0.42.1, resvg 0.46.0; clean virtual environment with no API credentials. Studio 3.1.0, production schema 1.0.0, Python package 2.0.0.
- Fresh installation initially failed because Studio imports requests through the YouTube adapter. Adding the missing core dependency resolved it. The lighting diagram export additionally requires the standalone resvg program and a suitable font; both are documented in README.

| 检查 / Check | 实测结果 / Observed |
|---|---|
| 自动测试 / automated suite | 101/101, 0 failed |
| 实际本地 Studio 启动 / local CLI launch | HTTP 200, no API key, lexical fallback, 589 indexed chunks |
| 四个创作母体 / four demo archetypes | 4/4 generated a draft, 12 checks and 8 shots each; five retrieved chunks each |
| Word & Excel export | Valid Office files; Excel included 2 embedded lighting diagram images in the tested sample |
| Production ZIP | production_ir.json, video_prompts.json, vibe_motion_scenes.json, subtitles.srt |
| Telemetry rehearsal | Demo candidates available; writing disabled |
| Desktop Chromium interaction | bad-draft audit, auto-fix, storyboard XLSX download, telemetry demo; no uncaught page errors |
| Fixed benchmark | 29.8 → 57.2 → 100.0; 4/4 passed the deterministic checks on the fixture set |

The benchmark does not request any live LLM or measure open-ended writing quality; the 100.0 score is only for four curated cases. Real video generation/rendering, platform sync, provider billing and Windows/macOS installation were not exercised. No API keys, real accounts or real platform metrics were used. License is MIT for project code; verify the rights of any third-party material before redistribution.

## Reproduce / 复现

Follow README installation, including resvg on PATH, then:

```bash
python tests/run_all.py
python -m rag_system eval
saiborui studio --no-open
```

Open http://127.0.0.1:8765, select a demo preset or inject a bad draft, audit/refine, export the storyboard (Excel includes lighting diagrams), and try the publishing telemetry demo. For zero-key testing, do not create .env and do not set external service keys.
