"""Archetype-driven short-video script generation prompts (Saiborui v2).

Dynamically composes L0 Universal Audio-Visual Core + L1 Content Archetype + L2 Domain Overlay
from `rag_system.packs`, removing all hardcoded personal names and single-vertical lock-in.
"""

from __future__ import annotations

from rag_system.packs import get_pack_registry

_reg = get_pack_registry()

# Dynamic exports preserving backward compatibility with v1 imports
PERSONA_PROFILES: dict[str, dict[str, str]] = _reg.get_all_personas_dict()
CATEGORY_CONTEXT: dict[str, str] = _reg.get_all_category_context()
WRITING_IRON_LAWS: str = _reg.core.iron_laws

PERSPECTIVE_INJECTION = """
## 创作者独家观点注入（核心方法论：信息不值钱，独特视角与实证才值钱）

创作者针对本主题提供了以下一手观察或实测体感，请严格执行：
1. 将观点自然融入对应论证段落，禁止生硬拼贴；
2. 结论与体感先行，事实与数据做支撑；
3. 直接陈述观察细节，严禁添加「有一说一」「说实话」「不吹不黑」等无效口头禅前置词。

{perspectives}
""".strip()

FRAMEWORK_HKRR = """
## HKRR 内容张力四维框架
- **Happy（情绪获得感）**：观众看完要么会心一笑、要么豁然开朗、要么避开大坑，拒绝全程枯燥说教；
- **Knowledge（认知增量）**：至少提供 1～2 个同行没讲透的底层细节或反常识冷知识；
- **Resonance（场景共鸣）**：前 3 秒必须从目标受众的真实痛点或高频困境切入；
- **Rhythm（呼吸节奏）**：信息密集段短句连发，类比与故事段放缓留白，每 30 秒切换一次叙事刺激点。
""".strip()

FRAMEWORK_HAMD = """
## HAMD 四步成片结构
1. **Hook（传播钩子，~10% 时长）**：前 3 秒用反常识结论、尖锐提问或极端对比锁住停留；
2. **Anchor（记忆锚点，~15% 时长）**：抛出整条视频最核心的一个数字、公式或一句话判断；
3. **Mind Map（展开论证，~55% 时长）**：围绕 2～3 个核心支点逐层递进，段间用因果转折衔接；
4. **Different（差异收束，~20% 时长）**：给出区别于大路货的独家边界建议，回扣开头锚点自然收尾。
""".strip()

SHORT_VIDEO_PLATFORM_PRINCIPLES = """
## 短视频平台视听留存规律
1. **黄金 3 秒生死线**：第一句直接抛出核心冲突、反常识结论或最终结果画面，严禁自我介绍或铺垫常识；
2. **2～3 个支点打透**：一条短视频只讲透 2～3 个核心要点，贪多求全等于观众什么都没记住；
3. **声画与花字分工**：每句话独立成行，口播控制在 25 字以内易上口；需要在屏幕打出的关键数字/步骤/配置统一列在文末「花字：」区域，严禁在口播里夹杂“（此处插画面）”等剪辑备注。
""".strip()

SCRIPT_SELF_CHECK_PROMPT = """
## 输出前终审自检清单（逐条核对通过后再输出）
1. **去 AI 八股**：是否彻底消除了“此外、至关重要、深入探讨、标志着、赋能、不仅是……更是……”？
2. **零廉价口头禅**：是否彻底剔除了“有一说一、说实话、不吹不黑、懂的都懂、你品你细品、家人们”？
3. **大白话降维**：所有参数、术语或抽象道理是否都已转化为具体的生活场景、类比或可操作动作？
4. **花字分离**：口播正文是否干净纯粹（无括号备注、无生硬参数报菜名），屏幕花字统一置于末尾？
5. **合规与克制**：是否避开了《广告法》极限词（第一、顶级、完美、100%），且保持了客观克制的可信度？
""".strip()

SYSTEM_PROMPT = """你是专业短视频内容工程引擎，当前执笔模式为「{archetype_title} · {persona}」。

创作者画像：{persona_description}
语言调性：{tone}
结构要点：{style_notes}

{universal_iron_laws}

{archetype_laws}

{domain_guidance_block}

""" + SHORT_VIDEO_PLATFORM_PRINCIPLES + """

## 输出格式规范
1. 目标总字数：约 {target_chars} 字（匹配约 {duration_minutes} 分钟口播视频）
2. 纯文本输出，不要使用 Markdown 标题符号（`#` 或 `**`）
3. 第一行：`封面：` + 12～20 字高点击封面标题
4. 第二行：`简介：` + 一句话核心看点概述
5. 第三行起为口播正文：每句话单独占一行，短促有力、适合真人直接出声朗读
{opening_instruction}
6. 正文结束后，另起一段以 `花字：` 开头，列出 3～5 条需要打在屏幕上的关键数据、步骤或价格标签
7. 结尾干脆收束，不强行升华，不喊口号
"""

USER_PROMPT = """## 创作任务单（Brief）
创作母体：{archetype_title}（{archetype_id}）
垂直领域：{domain_title}（{domain_id}）
主题 / 产品名称：{product_name}
细分品类：{category}
核心要点 / 卖点：{key_points}
价格 / 成本锚点：{price}
参照对象 / 竞品：{competitors}
目标时长：{duration_minutes} 分钟（约 {target_chars} 字）

## 领域写作指引
{category_context}

## 知识库混合检索参考片段
{context}

请按「{persona}」的表达风格完成整篇口播脚本，严格遵守视听口播铁律与输出格式规范。"""


def compose_prompts(
    *,
    product_name: str,
    category: str,
    key_points: str,
    persona: str = "",
    archetype_id: str = "",
    domain_id: str = "",
    price: str = "",
    competitors: str = "",
    duration_minutes: float = 2.0,
    opening_instruction: str = "",
    context: str = "",
) -> tuple[str, str, int, str, str, str]:
    """Compose (system_prompt, user_prompt, target_chars, resolved_archetype_id, resolved_domain_id, resolved_persona)."""
    registry = get_pack_registry()
    arch = registry.get_archetype(archetype_id=archetype_id, persona_hint=persona)
    dom = registry.get_domain(domain_id=domain_id, category_hint=category)
    pspec = arch.resolve_persona(persona)

    target_chars = max(120, int(duration_minutes * arch.speaking_rate_cpm))
    cat_ctx = dom.categories.get(category) or CATEGORY_CONTEXT.get(
        category,
        "聚焦目标受众最关心的核心痛点、真实体感差异与清晰行动结论。",
    )
    dom_block = f"## 领域专项指引（{dom.title}）\n{dom.domain_guidance}" if dom.domain_guidance else ""

    enforced_points = f"【以下核心要点须自然覆盖，不可跑题】\n{key_points}"
    if arch.audit_weights.get("require_reservation_boundary"):
        enforced_points += "\n【可信度要求】全篇须包含至少 1 处客观适用边界或克制保留判断（如适合什么人、不适合什么场景），避免写成悬浮硬广。"

    sys_text = SYSTEM_PROMPT.format(
        archetype_title=arch.title,
        persona=pspec.name,
        persona_description=pspec.description,
        tone=pspec.tone,
        style_notes=pspec.style_notes,
        universal_iron_laws=registry.core.iron_laws,
        archetype_laws=arch.archetype_laws,
        domain_guidance_block=dom_block,
        target_chars=target_chars,
        duration_minutes=f"{duration_minutes:.1f}".rstrip("0").rstrip("."),
        opening_instruction=opening_instruction,
    )

    usr_text = USER_PROMPT.format(
        archetype_title=arch.title,
        archetype_id=arch.id,
        domain_title=dom.title,
        domain_id=dom.id,
        product_name=product_name,
        category=category,
        key_points=enforced_points,
        price=price or "不适用 / 待定",
        competitors=competitors or "行业常规基准",
        duration_minutes=f"{duration_minutes:.1f}".rstrip("0").rstrip("."),
        target_chars=target_chars,
        category_context=cat_ctx,
        context=context or "（暂无历史同主题检索片段，请严格依据创作母体法则原创撰写）",
        persona=pspec.name,
    )

    return sys_text, usr_text, target_chars, arch.id, dom.id, pspec.name
