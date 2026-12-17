"""Compatibility shim — consolidated into `rag_system.topics.topic_daily` in Saiborui v2.

Eliminates ~1,050 lines of duplicate multi-platform topic scraping & HTML rendering logic.
"""

from __future__ import annotations

from rag_system.topics.topic_daily import DailyBrief, TopicCandidate, run_topic_daily


def run_daily_pipeline(persona: str = "硬核实测派", category_focus: str = "tech", top_n: int = 15):
    """Backward-compatible wrapper delegating to the unified topic_daily pipeline."""
    return run_topic_daily(persona=persona, category_focus=category_focus, top_n=top_n)


__all__ = ["DailyBrief", "TopicCandidate", "run_daily_pipeline", "run_topic_daily"]
