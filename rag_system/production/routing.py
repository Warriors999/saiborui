"""Ordered engine preferences. Explicit compatible overrides always win."""
import re

from .models import AssetType, TargetEngine

ROUTES: dict[AssetType, tuple[TargetEngine, ...]] = {
    "talking_head": ("studio_live",),
    "b_roll_video": ("seedance", "kling"),
    "product_closeup": ("kling", "seedance"),
    "motion_graphic": ("vibe_motion",),
}
PRICE = re.compile(r"价格卡|价签|报价卡|价格牌|price[_ -]?card", re.I)
COMPARE = re.compile(r"对比|比较图|对照表|comparison|\bvs\.?\b", re.I)
DATA = re.compile(r"数据(?:图|卡|展示|可视化|面板|动画)|信息图|统计图|图表|柱状图|折线图|饼图|示意图|流程图|关系图|chart|diagram|infographic", re.I)


def _first_nonempty(row, name, alias):
    value = row.get(name)
    return value if str(value or "").strip() else row.get(alias) or ""


def infer_route(shot: dict) -> tuple[AssetType, TargetEngine]:
    asset, engine = shot.get("asset_type"), shot.get("target_engine")
    if asset is None:
        visual = str(_first_nonempty(shot, "visual", "visual_description") or "")
        cue = " ".join([visual, str(_first_nonempty(shot, "huazi", "on_screen_text") or ""),
                        str(_first_nonempty(shot, "ai_hook_prompt", "visual_hook") or "")])
        if engine == "vibe_motion" or (engine is None and any(p.search(cue) for p in (PRICE, COMPARE, DATA))):
            asset = "motion_graphic"
        elif engine == "studio_live":
            asset = "talking_head"
        elif re.search(r"产品.{0,5}特写|产品细节|微距|特写.{0,5}产品|product close.?up", cue, re.I) or (
            "特写" in str(shot.get("jingbie", "")) and "产品" in visual
        ):
            asset = "product_closeup"
        elif engine or re.search(r"空镜|素材|补景|街景|航拍|B[- ]?roll", visual, re.I):
            asset = "b_roll_video"
        elif str(shot.get("voiceover") or "").strip() or re.search(r"口播|出镜|对镜|主讲|主持人", visual):
            asset = "talking_head"
        else:
            asset = "b_roll_video"
    if not isinstance(asset, str) or asset not in ROUTES:
        raise ValueError(f"Invalid asset_type: {asset}")
    if engine is None:
        engine = ROUTES[asset][0]
    if engine not in ROUTES[asset]:
        raise ValueError(f"Incompatible asset_type and target_engine: {asset}, {engine}")
    return asset, engine
