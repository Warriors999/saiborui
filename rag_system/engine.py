"""Unified Content Engineering Core Service shared across Web Studio, MCP Server, CLI, and Benchmarks.

Provides deterministic auditing, programmatic auto-refinement, hybrid LanceDB RAG search,
archetype-aware storyboard synthesis, and .docx / 10-column .xlsx deliverable rendering.
"""

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path
from typing import Any

from rag_system.cli.core_cmds import _apply_structural_fixes
from rag_system.config import DEEPSEEK_API_KEY, PROJECT_ROOT
from rag_system.embedding.embedder import Embedder
from rag_system.generation.auditor import AuditResult, _extract_script_body, audit_script
from rag_system.generation.docx_formatter import format_script_to_docx
from rag_system.generation.douyin_filter import filter_prohibited, reduce_filler_phrases, strip_huazi
from rag_system.generation.generator import Generator
from rag_system.generation.glossary import ECOMMERCE_SMELL, FAKE_CASUAL_MARKERS, FORBIDDEN_WORDS
from rag_system.generation.xlsx_formatter import format_storyboard_to_xlsx
from rag_system.packs import get_pack_registry
from rag_system.retrieval.retriever import Retriever
from rag_system.storage.vector_store import VectorStore

# Pre-curated cross-industry showcase presets for zero-key Demo Mode & instant Studio walkthroughs
DEMO_PRESETS: dict[str, dict[str, Any]] = {
    "review_commercial": {
        "title": "桌面磁轴键盘深度实测（科技硬件测评）",
        "archetype": "review_commercial",
        "domain": "tech_digital",
        "category": "keyboard",
        "persona": "硬核实测派",
        "product_name": "极光 K75 Pro 磁轴键盘",
        "key_points": "0.02mm RT急停触发, 全铝CNC机身1.8kg, 网页驱动免安装",
        "price": "399元",
        "duration_minutes": 1.0,
        "demo_script": (
            "封面：三百档给全铝磁轴？实测三天看清真相\n"
            "简介：急停响应、铝坨坨手感与真实短板一次测透\n"
            "三百多块钱的磁轴键盘居然直接上了全铝机身？\n"
            "先给实测结论吧。\n"
            "我亲测打了三天无畏契约，对比下来它的急停确实到位，但有一个短板入手前必须知道。\n"
            "以前高价旗舰才舍得给高精霍尔传感器，这次它把触发压到了手指刚抬起就能断触，比普通红轴快太多。\n"
            "直接进靶场看实测！\n"
            "连打十组左右横移，准星回正干脆利落，整块全铝机身放桌上猛按纹丝不动，这价位性价比确实划算。\n"
            "说白了，直接打开网页驱动就能免安装调键程，彻底省掉装流氓后台的麻烦。\n"
            "当然它也不算完美，机身偏重根本不适合带出门办公，建议固定桌面玩家再考虑入手。\n\n"
            "花字：RT 0.02mm 急停精度 | 1.8kg 全铝 CNC 机身 | 网页驱动免安装 | 桌面 FPS 定位"
        ),
    },
    "deep_explainer": {
        "title": "瑞幸与平价咖啡供应链拆解（商业财经科普）",
        "archetype": "deep_explainer",
        "domain": "business_finance",
        "category": "business_finance",
        "persona": "犀利商业拆解",
        "product_name": "9块9咖啡价格战底层账本",
        "key_points": "门店租金与人效摊薄, 烘焙工厂自建供应链, 高频饮品交叉复购率",
        "price": "9.9元价格带",
        "duration_minutes": 1.0,
        "demo_script": (
            "封面：9块9卖咖啡到底亏不亏？拆开单店账本看真相\n"
            "简介：一杯平价美式背后的供应链成本与流量算盘\n"
            "九块九一杯现磨咖啡连卖两年，为什么头部连锁财报利润反而回正了呢？\n"
            "真相其实很反常识。\n"
            "算笔账你就发现，人家赚的压根不是豆子差价，本质上是门店租金与人效摊薄之后的效率红利。\n"
            "把两百平的传统大店砍成二十平快取档口，相当于单杯分摊成本直接比传统咖啡馆便宜一半以上。\n"
            "核心壁垒还在后端供应链！\n"
            "拆开看它的烘焙工厂自建供应链就会明白，万吨级生豆直采把单杯原料成本死死压在了安全线内。\n"
            "说白了，低价美式好比超市入口的引流特价蛋，真正赚利润的是靠高频饮品交叉复购率带动的果咖新品。\n"
            "对比下来，没有自建供应链的小店千万别盲目跟风降价，算清投入产出比才是活下去的关键。\n\n"
            "花字：20㎡ 快取店租金与人效摊薄 | 烘焙工厂自建供应链降本 | 高频饮品交叉复购率模型"
        ),
    },
    "tutorial_guide": {
        "title": "3步搭建本地 AI 知识库工作流（实操效率教程）",
        "archetype": "tutorial_guide",
        "domain": "tech_digital",
        "category": "ai_software",
        "persona": "极简效率派",
        "product_name": "本地AI混合检索知识库搭建",
        "key_points": "文档按语义切块, 开启向量加关键词混合检索, 挂载MCP让AI直接调用",
        "price": "开源免费",
        "duration_minutes": 1.0,
        "demo_script": (
            "封面：别再把百页文档硬塞给AI了！3步搭好高准度知识库\n"
            "简介：混合检索加MCP挂载，十分钟彻底解决AI胡编乱造\n"
            "把几十份文档直接拖进聊天框，为什么AI还是经常漏数据甚至胡编乱造呢？\n"
            "记住下面这三步就够了。\n"
            "第一步，先把历史文档按语义切块并留出重叠窗口，这样上下文才不会在关键结论处被硬生生切断。\n"
            "第二步最容易踩坑，千万别漏！\n"
            "实测遇到具体型号时纯向量很容易漂移，推荐开启向量加关键词混合检索，召回准度比单路检索稳得多。\n"
            "第三步，直接挂载MCP让AI直接调用本地检索引擎，说白了相当于给智能体装上了随查随用的外挂大脑。\n"
            "我亲测对比下来，这套方案成本几乎为零而且响应到位，不用每次重复上传几十兆文件了。\n"
            "关键配置命令都在屏幕花字里，建议先收藏起来照着配一遍吧。\n\n"
            "花字：第一步：文档按语义切块 | 第二步：开启向量加关键词混合检索 | 第三步：挂载MCP让AI直接调用"
        ),
    },
    "story_opinion": {
        "title": "做了70版AI工具迭代后的清醒复盘（个人IP观点）",
        "archetype": "story_opinion",
        "domain": "business_finance",
        "category": "startup_review",
        "persona": "真诚复盘叙事",
        "product_name": "AI时代独立开发的真正护城河",
        "key_points": "提示词套壳毫无壁垒, 行业脏活与确定性规则才是护城河, 把模糊经验变成可复利系统",
        "price": "实战复盘",
        "duration_minutes": 1.0,
        "demo_script": (
            "封面：写了上万行AI代码我才想通：提示词根本不是护城河\n"
            "简介：连续三个月打磨内容工作流踩出来的三条真话\n"
            "花三个月写了上万行代码之后，为什么我亲手删掉了一半花里胡哨的提示词呢？\n"
            "真相其实很扎心。\n"
            "复盘下来我才看透，单纯靠提示词套壳毫无壁垒，模型一升级你的包装三天就会被同行抄光。\n"
            "真正的分水岭在哪儿？\n"
            "实测连改八版商单分镜后我发现，大模型算不准两分钟口播的呼吸停顿，更画不出摄影师能直接看懂的布光图。\n"
            "说白了，替用户兜底行业脏活与确定性规则才是护城河，这比调一百遍温度参数靠谱得多。\n"
            "算笔长期投入产出账，只有把模糊经验变成可复利系统，每一次人工批注才不会白费。\n"
            "建议正在做AI应用的朋友别再迷信神级指令了，先沉下心死磕一个真实业务闭环吧。\n\n"
            "花字：痛点：提示词套壳毫无壁垒 | 核心：行业脏活与确定性规则才是护城河 | 终局：把模糊经验变成可复利系统"
        ),
    },
}


def compute_composite_quality_score(audit_res: AuditResult) -> dict[str, Any]:
    """Compute a 0-100 deterministic quality score and 5-dimension radar metrics from AuditResult."""
    checks_map = {c["name"]: c for c in audit_res.checks}
    total_checks = max(1, len(audit_res.checks))
    passed_checks = sum(1 for c in audit_res.checks if c.get("passed"))

    def _dim_score(names: list[str], fallback: int = 85) -> int:
        matched = [checks_map[n] for n in names if n in checks_map]
        if not matched:
            return fallback
        ratio = sum(1.0 if m.get("passed") else 0.35 for m in matched) / len(matched)
        return int(round(ratio * 100))

    radar = {
        "合规与去AI味": _dim_score(["禁用词", "电商味", "虚假口语检测", "拉踩检测", "价格检测"]),
        "口语呼吸节奏": _dim_score(["口语化程度", "长短句节奏"]),
        "核心要点覆盖": _dim_score(["卖点覆盖", "流水账检测"]),
        "观点与可信度": _dim_score(["态度密度", "信息搬运检测"]),
        "时长语速匹配": _dim_score(["口播时长"]),
    }

    overall = int(round((passed_checks / total_checks) * 70 + (sum(radar.values()) / (5 * 100)) * 30))
    return {
        "overall_score": max(0, min(100, overall)),
        "passed": audit_res.passed,
        "passed_checks": passed_checks,
        "total_checks": total_checks,
        "radar": radar,
        "checks": audit_res.checks,
        "warnings": audit_res.warnings,
        "suggestions": audit_res.suggestions,
    }


def extract_flagged_phrases(script_text: str) -> list[dict[str, str]]:
    """Pinpoint exact offending words in voiceover body for inline UI highlighting."""
    body = _extract_script_body(script_text)
    flagged: list[dict[str, str]] = []
    seen: set[str] = set()

    for w in FORBIDDEN_WORDS:
        if w in body and w not in seen:
            flagged.append({"phrase": w, "kind": "AI八股 / 禁用词", "level": "error"})
            seen.add(w)
    for w in FAKE_CASUAL_MARKERS:
        if w in body and w not in seen:
            flagged.append({"phrase": w, "kind": "廉价口头禅", "level": "warn"})
            seen.add(w)
    for w in ECOMMERCE_SMELL:
        if w in body and w not in seen:
            flagged.append({"phrase": w, "kind": "电商软广腔", "level": "warn"})
            seen.add(w)
    for m in re.findall(r"\d{2,5}\s*元", body):
        if m not in seen:
            flagged.append({"phrase": m, "kind": "价格应移入花字", "level": "error"})
            seen.add(m)
    return flagged


def audit_and_refine_script(
    script_text: str,
    key_points: str = "",
    duration_minutes: float = 1.5,
    auto_fix: bool = False,
) -> dict[str, Any]:
    """Run deterministic 12+ check audit and optional programmatic refinement."""
    working = script_text.strip()
    before_audit = audit_script(working, key_points=key_points, duration_minutes=duration_minutes)
    before_metrics = compute_composite_quality_score(before_audit)

    applied_fixes: list[str] = []
    if auto_fix:
        filtered, changes = filter_prohibited(working)
        if changes:
            applied_fixes.append(f"合规与极限词替换 {len(changes)} 处")
        filtered2, removals = reduce_filler_phrases(filtered)
        if removals:
            applied_fixes.append(f"剔除口头禅与AI连接词 {removals} 处")
        cleaned = re.sub(r"[（(]花字[：:][^）)]*[）)]", "", filtered2)
        if cleaned != filtered2:
            applied_fixes.append("剥离行内冗余花字括号")

        # Always scrub remaining e-commerce smell & forbidden AI adjectives
        direct_swaps = {
            "全新升级": "这一代改进", "震撼上市": "刚发布", "重磅来袭": "刚推出",
            "匠心打造": "打磨得", "精心设计": "专门设计", "颠覆想象": "超出预期",
            "超越期待": "表现扎实", "前所未有的体验": "很顺手的体验", "为用户带来": "实际用起来有",
            "值得拥有": "值得放进备选", "不容错过": "可以重点关注", "无与伦比": "同档少见",
            "颠覆性": "实质性", "改变生活": "省心不少", "非常出色": "表现扎实",
            "出色": "扎实", "非常": "确实", "非凡": "亮眼", "赋能": "助力",
            "全方位": "多维度", "一站式": "一套配齐", "沉浸式": "专注",
        }
        swap_hits = 0
        for bad_w, good_w in direct_swaps.items():
            if bad_w in cleaned:
                cleaned = cleaned.replace(bad_w, good_w)
                swap_hits += 1
        if swap_hits:
            applied_fixes.append(f"清理电商软广与AI形容词 {swap_hits} 处")

        # Relocate inline voiceover prices ("售价只要399元" / "399元") into 花字 callout section
        extracted_prices: list[str] = []
        out_lines: list[str] = []
        in_hz = False
        for ln in cleaned.splitlines():
            s = ln.strip()
            if s.startswith(("花字：", "花字:")):
                in_hz = True
            if not in_hz and not s.startswith(("封面", "简介")):
                found_p = re.findall(r"\d{2,5}\s*元", ln)
                if found_p:
                    extracted_prices.extend(found_p)
                    ln = re.sub(r"(?:售价|价格)?(?:只要|仅需|才)?\s*\d{2,5}\s*元", "这个价位档", ln)
            out_lines.append(ln)
        if extracted_prices:
            uniq_p = " / ".join(dict.fromkeys(p.replace(" ", "") for p in extracted_prices))
            joined_out = "\n".join(out_lines)
            if "花字：" in joined_out or "花字:" in joined_out:
                joined_out = joined_out.rstrip() + f" | 参考价 {uniq_p}"
            else:
                joined_out = joined_out.rstrip() + f"\n\n花字：参考价 {uniq_p}"
            cleaned = joined_out
            applied_fixes.append(f"将口播具体价格 ({uniq_p}) 自动剥离至屏幕花字区")

        failed_names = [c["name"] for c in before_audit.checks if not c.get("passed")]
        if failed_names:
            cleaned = _apply_structural_fixes(cleaned, failed_names)
            applied_fixes.append("优化口播句长呼吸节奏")

        working = cleaned
        after_audit = audit_script(working, key_points=key_points, duration_minutes=duration_minutes)
        after_metrics = compute_composite_quality_score(after_audit)
    else:
        after_metrics = before_metrics

    return {
        "script": working,
        "auto_fix_applied": auto_fix,
        "applied_fixes": applied_fixes,
        "before_score": before_metrics["overall_score"],
        "quality": after_metrics,
        "flagged_phrases": extract_flagged_phrases(working),
    }


def _split_shot_type(shot_type: str) -> tuple[str, str]:
    """Split a combined framing/movement string like '特写·推' or '中近景 | 定' into (jingbie, yunjing)."""
    raw = str(shot_type or "").strip()
    if not raw:
        return ("中近景", "定")
    parts = [p.strip() for p in re.split(r"[·•|｜/]+", raw) if p.strip()]
    if len(parts) >= 2:
        return (parts[0], parts[1])
    ws_parts = [p.strip() for p in raw.split() if p.strip()]
    if len(ws_parts) >= 2:
        return (ws_parts[0], ws_parts[1])
    return (parts[0], "")


def normalize_storyboard_for_export(storyboard: dict[str, Any]) -> dict[str, Any]:
    """Normalize a storyboard dict so both Studio UI keys and 10-column xlsx_formatter keys stay in sync."""
    meta = dict((storyboard or {}).get("metadata") or {})
    raw_shots = list((storyboard or {}).get("shots") or [])

    normalized_shots: list[dict[str, Any]] = []
    total_sec = 0.0

    for idx, raw in enumerate(raw_shots, start=1):
        shot = dict(raw or {})
        raw_jb = str(shot.get("jingbie") or "").strip()
        raw_yj = str(shot.get("yunjing") or "").strip()
        raw_st = str(shot.get("shot_type") or "").strip()

        if raw_jb or raw_yj:
            jingbie = raw_jb
            yunjing = raw_yj
            shot_type = f"{jingbie}·{yunjing}" if (jingbie and yunjing) else (jingbie or yunjing)
        elif raw_st:
            jingbie, yunjing = _split_shot_type(raw_st)
            shot_type = f"{jingbie}·{yunjing}" if (jingbie and yunjing) else (jingbie or raw_st)
        else:
            jingbie, yunjing = "中近景", "定"
            shot_type = "中近景·定"

        visual = str(
            shot.get("visual")
            if shot.get("visual") not in (None, "")
            else (shot.get("visual_description") or "")
        ).strip()
        ai_hook = str(
            shot.get("ai_hook_prompt")
            if shot.get("ai_hook_prompt") not in (None, "")
            else (shot.get("visual_hook") or "")
        ).strip()
        huazi = str(
            shot.get("huazi")
            if shot.get("huazi") not in (None, "")
            else (shot.get("on_screen_text") or "")
        ).strip()
        audio = str(
            shot.get("audio")
            if shot.get("audio") not in (None, "")
            else (shot.get("sound_effects") or "")
        ).strip()
        voiceover = str(shot.get("voiceover") or "").strip()
        lighting = str(shot.get("lighting") or "").strip()
        camera_setup = str(shot.get("camera_setup") or "").strip()
        transition = str(shot.get("transition") or "").strip()
        notes = str(shot.get("notes") or "").strip()

        raw_dur = shot.get("duration", 3.0)
        if isinstance(raw_dur, (int, float)):
            dur_val = round(max(0.5, float(raw_dur)), 1)
        else:
            m = re.search(r"\d+(?:\.\d+)?", str(raw_dur))
            dur_val = round(max(0.5, float(m.group(0))), 1) if m else 3.0
        total_sec += dur_val

        normalized_shots.append(
            {
                **{key: shot[key] for key in ("shot_id", "asset_type", "target_engine", "continuity_tags")
                   if key in shot},
                "shot_number": idx,
                "jingbie": jingbie,
                "yunjing": yunjing,
                "shot_type": shot_type,
                "transition": transition,
                "visual": visual,
                "visual_description": visual,
                "ai_hook_prompt": ai_hook,
                "visual_hook": ai_hook,
                "voiceover": voiceover,
                "duration": dur_val,
                "huazi": huazi,
                "on_screen_text": huazi,
                "audio": audio,
                "sound_effects": audio,
                "lighting": lighting,
                "camera_setup": camera_setup,
                "notes": notes,
            }
        )

    total_sec_rounded = round(total_sec, 1)
    meta["shot_count"] = len(normalized_shots)
    meta["total_duration_sec"] = total_sec_rounded
    meta["total_duration"] = f"{int(round(total_sec_rounded))}s"
    if not meta.get("title"):
        meta["title"] = meta.get("cover_title") or meta.get("product_name") or "短视频分镜脚本"

    return {
        "metadata": meta,
        "shots": normalized_shots,
    }


def synthesize_storyboard_from_script(
    script_text: str,
    product_name: str,
    archetype_id: str = "review_commercial",
    persona: str = "",
) -> dict[str, Any]:
    """Deterministically convert a structured script into a 10-column production storyboard + lighting setup.

    Works instantly offline (0 API tokens) while honoring the selected Content Archetype's
    cinematography, pacing, Foley restraint (~20% shots), and 3-point lighting specification.
    """
    reg = get_pack_registry()
    arch = reg.get_archetype(archetype_id=archetype_id, persona_hint=persona)
    pspec = arch.resolve_persona(persona)
    preset = arch.storyboard_preset

    dominant_shots: list[str] = preset.get("dominant_shots") or ["中近景", "特写", "全景", "图文形式动画"]
    lighting_default: str = preset.get(
        "lighting_default",
        "主灯:右前45°柔光箱 | 辅灯:左侧补光(主辅比3:1) | 色温:5600K",
    )
    cps = max(3.8, arch.speaking_rate_cpm / 60.0)

    lines = [ln.strip() for ln in script_text.splitlines() if ln.strip()]
    cover_title = product_name
    callouts: list[str] = []
    vo_lines: list[str] = []

    in_huazi = False
    for ln in lines:
        if ln.startswith(("封面：", "封面:")):
            cover_title = ln.split("：", 1)[-1].split(":", 1)[-1].strip()
            continue
        if ln.startswith(("简介：", "简介:")):
            continue
        if ln.startswith(("花字：", "花字:")):
            in_huazi = True
            raw_hz = ln.split("：", 1)[-1].split(":", 1)[-1].strip()
            callouts.extend([x.strip() for x in re.split(r"[|｜;；]", raw_hz) if x.strip()])
            continue
        if in_huazi:
            callouts.extend([x.strip() for x in re.split(r"[|｜;；]", ln) if x.strip()])
            continue
        if not ln.startswith("#"):
            vo_lines.append(ln)

    movements = ["推", "定", "摇", "移", "拉"]
    shots: list[dict[str, Any]] = []
    total_sec = 0.0

    for idx, vo in enumerate(vo_lines, start=1):
        dur = round(max(2.0, min(7.5, len(vo) / cps)), 1)
        total_sec += dur
        scale = dominant_shots[(idx - 1) % len(dominant_shots)]
        move = movements[(idx - 1) % len(movements)]

        if idx == 1:
            visual_desc = f"【黄金3秒钩子】{product_name}核心冲突/成品画面直出，配合快速{move}镜锁住视线"
            hook = "前3秒高反差视觉锚点"
            sfx = "短促升势重音"
            light = lighting_default
        elif idx == len(vo_lines):
            visual_desc = f"【收束定帧】主讲人/核心主体稳健定格，留出评论互动与收藏引导视觉空间"
            hook = "结尾记忆锚点定格"
            sfx = "克制落势收束音"
            light = ""
        else:
            visual_desc = f"围绕「{vo[:18]}…」展示实拍细节或动态图解对照，景别由{scale}衔接平滑切镜"
            hook = "关键细节局部高亮" if idx % 2 == 0 else "动作匹配顺滑切镜"
            # Enforce ~20% audio restraint rule
            sfx = "短促数据确认音 '叮'" if idx % 4 == 0 else ""
            light = lighting_default if idx in (1, 3, 6) else ""

        hz = callouts[idx - 1] if (idx - 1) < len(callouts) else (callouts[-1] if (idx == 2 and callouts) else "")

        shots.append(
            {
                "shot_number": idx,
                "shot_type": f"{scale}·{move}",
                "visual_description": visual_desc,
                "visual_hook": hook,
                "voiceover": vo,
                "duration": dur,
                "on_screen_text": hz,
                "sound_effects": sfx,
                "lighting": light,
                "notes": f"{arch.title}标准节奏" if idx == 1 else "",
            }
        )

    return normalize_storyboard_for_export(
        {
            "metadata": {
                "product_name": product_name,
                "cover_title": cover_title,
                "title": cover_title or product_name,
                "archetype": arch.id,
                "archetype_title": arch.title,
                "persona": pspec.name,
                "total_duration_sec": round(total_sec, 1),
                "shot_count": len(shots),
                "lighting_setup": lighting_default,
                "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
            },
            "shots": shots,
        }
    )


def export_deliverable_files(
    script_text: str,
    product_name: str,
    archetype_id: str = "review_commercial",
    persona: str = "",
    key_points: str = "",
    output_dir: Path | None = None,
    storyboard_override: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Render both formatted Word (.docx) script and 10-column Excel (.xlsx) storyboard."""
    reg = get_pack_registry()
    arch = reg.get_archetype(archetype_id=archetype_id, persona_hint=persona)
    pspec = arch.resolve_persona(persona)

    safe_name = re.sub(r'[\\/:*?"<>|\s]+', "_", product_name.strip())[:40] or "saiborui_project"
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")

    base_out = output_dir or (PROJECT_ROOT / "output" / "studio_exports")
    base_out.mkdir(parents=True, exist_ok=True)

    docx_path = base_out / f"{ts}_{safe_name}_{pspec.name}_脚本.docx"
    xlsx_path = base_out / f"{ts}_{safe_name}_{pspec.name}_分镜表.xlsx"

    format_script_to_docx(
        text=script_text,
        product_name=product_name,
        persona=pspec.name,
        key_points=key_points,
        output_path=docx_path,
    )

    if storyboard_override and storyboard_override.get("shots"):
        override_meta = dict(storyboard_override.get("metadata") or {})
        override_meta.setdefault("product_name", product_name)
        override_meta.setdefault("archetype", arch.id)
        override_meta.setdefault("archetype_title", arch.title)
        override_meta.setdefault("persona", pspec.name)
        override_meta.setdefault(
            "lighting_setup",
            arch.storyboard_preset.get(
                "lighting_default",
                "主灯:右前45°柔光箱 | 辅灯:左侧补光(主辅比3:1) | 色温:5600K",
            ),
        )
        storyboard = normalize_storyboard_for_export(
            {
                "metadata": override_meta,
                "shots": list(storyboard_override.get("shots") or []),
            }
        )
    else:
        storyboard = synthesize_storyboard_from_script(
            script_text=script_text,
            product_name=product_name,
            archetype_id=arch.id,
            persona=pspec.name,
        )
    format_storyboard_to_xlsx(
        storyboard=storyboard,
        product_name=product_name,
        persona=pspec.name,
        output_path=xlsx_path,
    )

    return {
        "docx_path": str(docx_path),
        "docx_filename": docx_path.name,
        "xlsx_path": str(xlsx_path),
        "xlsx_filename": xlsx_path.name,
        "storyboard": storyboard,
    }


def run_content_pipeline(
    *,
    product_name: str,
    key_points: str,
    archetype_id: str = "review_commercial",
    domain_id: str = "tech_digital",
    category: str = "other",
    persona: str = "",
    price: str = "",
    competitors: str = "",
    duration_minutes: float = 1.5,
    demo_mode: bool = False,
    auto_fix: bool = True,
) -> dict[str, Any]:
    """End-to-end execution: Hybrid RAG retrieval -> Script Generation (or Demo Preset) -> 5-Layer Audit -> Storyboard."""
    reg = get_pack_registry()
    arch = reg.get_archetype(archetype_id=archetype_id, persona_hint=persona)
    dom = reg.get_domain(domain_id=domain_id, category_hint=category)
    pspec = arch.resolve_persona(persona)

    embedder = Embedder()
    store = VectorStore()
    retriever = Retriever(embedder, store)
    chunks = retriever.retrieve(
        f"{product_name} {category} {key_points}",
        top_k=5,
        category=category if category != "other" else None,
    )

    used_demo = demo_mode or not bool(DEEPSEEK_API_KEY)
    if used_demo:
        preset = DEMO_PRESETS.get(arch.id) or next(iter(DEMO_PRESETS.values()))
        if product_name and product_name != preset["product_name"]:
            # Synthesize tailored offline draft using the user's custom product & key points
            pts = [p.strip() for p in re.split(r"[,，;；\n]", key_points) if p.strip()] or ["核心亮点实测", "真实场景对比"]
            lines = [
                f"封面：{product_name}深度拆解：看清这三个关键细节",
                f"简介：用{arch.title}框架讲透{product_name}的真实价值与边界",
                f"都在聊{product_name}，但九成人第一眼关注错了重点。",
                f"实际对比下来，真正决定体验分水岭的其实是以下这几个核心细节。",
            ]
            for i, pt in enumerate(pts[:4], start=1):
                lines.append(f"先看第{i}个关键支点：{pt}——落到日常高频场景里，它省掉的是最磨人的重复试错成本。")
            if arch.audit_weights.get("require_reservation_boundary"):
                lines.append(f"当然{product_name}也不算十全十美，入手前一定先核对自己的核心场景够不够用，不盲目跟风。")
            else:
                lines.append(f"把这套底层逻辑跑通一次，你会发现{product_name}真正解决的是长期确定性问题。")
            lines.append("核心指标与步骤要点已经整理在屏幕花字里，建议先收藏再按需对照。")
            lines.append("")
            lines.append("花字：" + " | ".join(pts[:4] + ([price] if price else [])))
            raw_script = "\n".join(lines)
        else:
            raw_script = preset["demo_script"]
    else:
        gen = Generator()
        raw_script = gen.generate(
            product_name=product_name,
            category=category,
            key_points=key_points,
            persona=pspec.name,
            archetype=arch.id,
            domain=dom.id,
            price=price,
            competitors=competitors,
            duration_minutes=duration_minutes,
            retrieved_chunks=chunks,
        )

    audit_bundle = audit_and_refine_script(
        raw_script,
        key_points=key_points,
        duration_minutes=duration_minutes,
        auto_fix=auto_fix,
    )
    storyboard = synthesize_storyboard_from_script(
        audit_bundle["script"],
        product_name=product_name,
        archetype_id=arch.id,
        persona=pspec.name,
    )

    return {
        "mode": "demo_offline" if used_demo else "live_llm",
        "archetype": {"id": arch.id, "title": arch.title},
        "domain": {"id": dom.id, "title": dom.title},
        "persona": pspec.name,
        "embedding_provider": embedder.provider_name,
        "retrieved_chunks": [
            {
                "score": c.score,
                "source_file": c.source_file,
                "category": c.category,
                "snippet": c.document[:180],
            }
            for c in chunks
        ],
        "script": audit_bundle["script"],
        "applied_fixes": audit_bundle["applied_fixes"],
        "before_score": audit_bundle["before_score"],
        "quality": audit_bundle["quality"],
        "flagged_phrases": audit_bundle["flagged_phrases"],
        "storyboard": storyboard,
    }
