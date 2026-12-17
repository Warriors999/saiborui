"""Archetype-aware short-video script generator (Saiborui v2).

Orchestrates Dual-Layer Content Packs (Archetypes x Domains), Karpathy Wiki distillation,
LanceDB Hybrid RAG chunks, and 5-layer deterministic post-filtering.
"""

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

from openai import OpenAI

from rag_system.config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, DEEPSEEK_MODEL, PROJECT_ROOT
from rag_system.generation.douyin_filter import filter_prohibited, reduce_filler_phrases, strip_huazi
from rag_system.generation.meme_engine import meme_opening_prompt, no_meme_opening_prompt, pick_best_meme
from rag_system.generation.prompts import (
    FRAMEWORK_HAMD,
    FRAMEWORK_HKRR,
    SCRIPT_SELF_CHECK_PROMPT,
    compose_prompts,
)
from rag_system.packs import get_pack_registry
from rag_system.retrieval.retriever import RetrievedChunk
from rag_system.utils import logger


class Generator:
    def __init__(self, api_key: str = "", base_url: str = "", model: str = ""):
        key = api_key or DEEPSEEK_API_KEY
        if not key:
            raise ValueError("LLM API key not configured. Set SAIBORUI_LLM_API_KEY or DEEPSEEK_API_KEY in .env")
        self.client = OpenAI(api_key=key, base_url=base_url or DEEPSEEK_BASE_URL)
        self.model = model or DEEPSEEK_MODEL

    def generate(
        self,
        product_name: str,
        category: str,
        key_points: str,
        persona: str = "",
        archetype: str = "",
        domain: str = "",
        price: str = "",
        competitors: str = "",
        duration_minutes: float = 2.0,
        script_format: str = "review",
        retrieved_chunks: list[RetrievedChunk] | None = None,
        temperature: float = 0.78,
        max_tokens: int = 4096,
        brief_context: str = "",
        cover_direction: str = "",
        analytics_context: str = "",
        mode: str = "normal",
        perspective_context: str = "",
    ) -> str:
        context = _format_context(retrieved_chunks or [])

        # Load compiled wiki knowledge for this category if available
        wiki_context = ""
        try:
            from rag_system.competitive.wiki_compiler import load_wiki_context

            wiki_context = load_wiki_context(category, product_features=key_points)
        except Exception as exc:
            logger.debug("Wiki context skipped for category=%s: %s", category, exc)

        format_instruction = _build_format_instruction(script_format)

        if mode == "experimental":
            temperature = max(temperature, 0.92)
            max_tokens = max(max_tokens, 6144)

        meme = pick_best_meme(category, product_name, key_points)
        if meme:
            opening_instruction = meme_opening_prompt(meme, product_name, persona or "创作者")
        else:
            opening_instruction = no_meme_opening_prompt(persona or "创作者")

        system, user, _target_chars, resolved_arch, resolved_dom, resolved_persona = compose_prompts(
            product_name=product_name,
            category=category,
            key_points=key_points,
            persona=persona,
            archetype_id=archetype,
            domain_id=domain,
            price=price,
            competitors=competitors,
            duration_minutes=duration_minutes * (1.25 if mode == "experimental" else 1.0),
            opening_instruction=opening_instruction,
            context=context,
        )

        if wiki_context:
            system += (
                f"\n\n## 竞品拆解沉淀方法论（{category}）\n"
                "请优先吸收以下经实践验证的叙事节奏与句式结构，同时严禁模仿廉价嚎叫式开头与填充口头禅：\n\n"
                f"{wiki_context}"
            )
        if cover_direction:
            system += "\n\n## 封面方向（封面前置 — 开场钩子须呼应封面承诺）\n" + cover_direction
        if perspective_context:
            system += "\n\n" + perspective_context
        if brief_context:
            system += "\n\n## Brief 结构化解析指引\n" + brief_context
        if analytics_context:
            system += "\n\n## 历史表现数据反哺\n" + analytics_context
        if format_instruction:
            system += "\n\n" + format_instruction

        system += "\n\n" + SCRIPT_SELF_CHECK_PROMPT

        logger.info(
            "Generating script: model=%s, archetype=%s, domain=%s, persona=%s, category=%s",
            self.model,
            resolved_arch,
            resolved_dom,
            resolved_persona,
            category,
        )

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        raw = response.choices[0].message.content or ""

        _auto_learn(product_name, category, resolved_persona, raw, wiki_context)

        # Deterministic post-processing guardrails (never re-inject forbidden filler phrases!)
        filtered, _ = filter_prohibited(raw)
        filtered2, _ = reduce_filler_phrases(filtered)
        cleaned, _ = strip_huazi(filtered2)

        arch_pack = get_pack_registry().get_archetype(resolved_arch)
        if arch_pack.audit_weights.get("require_reservation_boundary"):
            cleaned = _enforce_reservation(cleaned)
        cleaned = _enforce_opinion(cleaned)

        return cleaned


def _build_format_instruction(script_format: str) -> str:
    if script_format == "tierlist":
        return (
            "## 格式要求：梯度榜单体\n"
            "- 使用清晰梯度标签（夯 > T0 > 第一梯队 > 中规中矩 > 劝退）\n"
            "- 每个标的 1～2 句点透核心差异，单段不超过 45 字，保持短平快节奏"
        )
    if script_format == "comparison":
        return (
            "## 格式要求：双雄横评对比体\n"
            "- 全程围绕核心决策维度做 A vs B 正面对照，结尾按预算与人群给出明确分流建议"
        )
    if script_format == "hkrr":
        return FRAMEWORK_HKRR
    if script_format == "hamd":
        return FRAMEWORK_HAMD
    return ""


def _auto_learn(product: str, category: str, persona: str, script: str, wiki_used: str) -> None:
    wiki_had = "有" if wiki_used else "无"
    entry = (
        f"- {datetime.now().strftime('%Y-%m-%d %H:%M')} | generate | "
        f"{product} | {persona} | {category} | Wiki:{wiki_had} | {len(script)}字\n"
    )
    log_file = PROJECT_ROOT / "wiki" / "log.md"
    try:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        content = log_file.read_text(encoding="utf-8") if log_file.exists() else "# 操作日志\n\n"
        log_file.write_text(content + entry, encoding="utf-8")
    except OSError as exc:
        logger.debug("Wiki log write skipped: %s", exc)


def _format_context(chunks: list[RetrievedChunk]) -> str:
    if not chunks:
        return "（暂无同主题历史参考片段，将按创作母体规范直接构建）"

    parts = []
    for i, c in enumerate(chunks[:8], 1):
        meta = f"[来源: {c.source_file} | 风格: {c.persona or '通用'} | 品类: {c.category or '通用'}]"
        parts.append(f"--- 参考片段 {i} {meta} ---\n{c.document}")
    return "\n\n".join(parts)


def _enforce_reservation(text: str) -> str:
    """Ensure commercial review scripts include at least one objective boundary/reservation marker
    WITHOUT injecting banned filler phrases like '有一说一' or '说实话'."""
    check_words = [
        "及格线", "够用", "中规中矩", "不算", "还行",
        "差点意思", "短板", "吐槽", "遗憾", "不足", "不适合", "劝退", "前提是",
    ]
    if any(m in text for m in check_words):
        return text

    addition = "当然它也不算十全十美，入手前还是要看清自己的真实使用场景够不够用。"
    if "\n花字：" in text:
        head, tail = text.split("\n花字：", 1)
        return head.rstrip() + "\n" + addition + "\n花字：" + tail
    return text.rstrip() + "\n" + addition


def _enforce_opinion(text: str) -> str:
    """Ensure first-hand judgment phrasing exists WITHOUT re-introducing banned filler words."""
    check_words = [
        "我觉得", "我实测", "亲测", "上手", "用下来", "一上手", "对比下来", "拆开看", "算笔账",
    ]
    if any(m in text for m in check_words):
        return text

    insertion = "实际对比下来，有几个关键细节直接决定了它的真实体验。"
    lines = text.splitlines()
    insert_idx = min(3, len(lines))
    for idx, line in enumerate(lines):
        s = line.strip()
        if s and not s.startswith(("封面：", "封面:", "简介：", "简介:", "#")):
            insert_idx = min(idx + 1, len(lines))
            break
    lines.insert(insert_idx, insertion)
    return "\n".join(lines)
