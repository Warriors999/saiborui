"""Import editable fields only. Round once per shot before accumulating time."""
import re
from decimal import Decimal, ROUND_HALF_UP

from .models import ProductionIR, ProductionShot
from .routing import _first_nonempty, infer_route


def _milliseconds(value: object) -> int:
    match = re.fullmatch(r"(\d+(?:\.\d+)?|\.\d+)\s*(?:s|秒)?", str(value).strip(), re.I)
    if not match:
        raise ValueError(f"Invalid duration: {value}")
    ms = int((Decimal(match[1]) * 1000).to_integral_value(rounding=ROUND_HALF_UP))
    if not 0 < ms < 10**18:
        raise ValueError(f"Duration outside supported millisecond range: {value}")
    return ms


def normalize_production_ir(storyboard: dict, *, aspect_ratio: str = "9:16") -> ProductionIR:
    rows = storyboard.get("shots") if isinstance(storyboard, dict) else None
    if not isinstance(rows, list) or not rows or not all(isinstance(s, dict) for s in rows):
        raise ValueError("Expected a non-empty shots array of objects")
    reserved = set()
    for row in rows:
        key = row.get("shot_id")
        if key is not None:
            if not isinstance(key, str) or not key.strip() or key in reserved:
                raise ValueError(f"Invalid or duplicate shot_id: {key}")
            reserved.add(key)

    cursor = 0
    shots = []
    aliases = {"visual": "visual_description", "ai_hook_prompt": "visual_hook",
               "huazi": "on_screen_text", "audio": "sound_effects"}
    for number, row in enumerate(rows, 1):
        key = row.get("shot_id")
        if key is None:
            candidate = number
            while f"sh_{candidate:04d}" in reserved:
                candidate += 1
            key = f"sh_{candidate:04d}"
            reserved.add(key)
        ms = _milliseconds(row.get("duration", 3))
        fields = {name: _first_nonempty(row, name, alias) for name, alias in aliases.items()}
        for name in ("voiceover", "lighting", "notes", "camera_setup", "transition"):
            fields[name] = row.get(name) or ""
        framing, _, camera = str(row.get("shot_type") or "").partition("·")
        asset, engine = infer_route({**row, **fields, "jingbie": row.get("jingbie") or framing})
        shots.append(ProductionShot(
            shot_id=key, shot_number=number, asset_type=asset, target_engine=engine,
            continuity_tags=row.get("continuity_tags", []), duration=ms / 1000,
            jingbie=row.get("jingbie") or framing, yunjing=row.get("yunjing") or camera,
            start_ms=cursor, end_ms=cursor + ms, **fields,
        ))
        cursor += ms
    return ProductionIR(aspect_ratio=aspect_ratio, metadata=storyboard.get("metadata") or {},
                        shots=shots, total_duration_ms=cursor)
