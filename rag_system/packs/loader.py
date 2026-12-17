"""Dual-layer Content Engineering Pack loader (L0 Universal Core + L1 Archetypes + L2 Domain Overlays).

Enables zero-code customization: drop any `.yaml` into `<project_root>/packs/archetypes/`
or `<project_root>/packs/domains/` to register new video formats or vertical industries.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from rag_system.config import DEFAULT_ARCHETYPE, DEFAULT_DOMAIN, PACKS_CUSTOM_DIR


@dataclass
class PersonaSpec:
    name: str
    description: str
    tone: str
    style_notes: str
    hook_preference: str = ""
    price_treatment: str = ""
    signature: str = ""


@dataclass
class ArchetypePack:
    id: str
    title: str
    subtitle: str
    speaking_rate_cpm: int
    default_persona: str
    archetype_laws: str
    storyboard_preset: dict[str, Any] = field(default_factory=dict)
    personas: dict[str, PersonaSpec] = field(default_factory=dict)
    legacy_persona_aliases: dict[str, str] = field(default_factory=dict)
    audit_weights: dict[str, Any] = field(default_factory=dict)

    def resolve_persona(self, persona_name: str = "") -> PersonaSpec:
        if not persona_name:
            target = self.default_persona
        elif persona_name in self.personas:
            target = persona_name
        elif persona_name in self.legacy_persona_aliases:
            target = self.legacy_persona_aliases[persona_name]
        else:
            target = self.default_persona
        return self.personas.get(target) or next(iter(self.personas.values()))


@dataclass
class DomainOverlay:
    id: str
    title: str
    description: str
    trend_keywords: list[str] = field(default_factory=list)
    domain_guidance: str = ""
    categories: dict[str, str] = field(default_factory=dict)


@dataclass
class UniversalCore:
    version: str
    name: str
    title: str
    speaking_rate_cpm: int
    iron_laws: str
    forbidden_ai_words: list[str] = field(default_factory=list)
    fake_casual_markers: list[str] = field(default_factory=list)


class PackRegistry:
    """Loads built-in YAML content packs and optional user-defined custom packs."""

    def __init__(self, custom_dir: Path | None = None):
        self.builtin_dir = Path(__file__).parent / "builtin"
        self.custom_dir = custom_dir if custom_dir is not None else PACKS_CUSTOM_DIR
        self.core: UniversalCore = self._load_core()
        self.archetypes: dict[str, ArchetypePack] = {}
        self.domains: dict[str, DomainOverlay] = {}
        self.reload()

    def _load_yaml(self, path: Path) -> dict[str, Any]:
        return yaml.safe_load(path.read_text(encoding="utf-8")) or {}

    def _load_core(self) -> UniversalCore:
        raw = self._load_yaml(self.builtin_dir / "core_universal.yaml")
        return UniversalCore(
            version=str(raw.get("version", "2.0")),
            name=str(raw.get("name", "universal_audiovisual_core")),
            title=str(raw.get("title", "视听口播通用底座")),
            speaking_rate_cpm=int(raw.get("speaking_rate_cpm", 285)),
            iron_laws=str(raw.get("iron_laws", "")).strip(),
            forbidden_ai_words=list(raw.get("forbidden_ai_words", [])),
            fake_casual_markers=list(raw.get("fake_casual_markers", [])),
        )

    def _parse_archetype(self, raw: dict[str, Any]) -> ArchetypePack:
        personas: dict[str, PersonaSpec] = {}
        for pname, pdata in (raw.get("personas") or {}).items():
            personas[str(pname)] = PersonaSpec(
                name=str(pname),
                description=str(pdata.get("description", "")),
                tone=str(pdata.get("tone", "")),
                style_notes=str(pdata.get("style_notes", "")),
                hook_preference=str(pdata.get("hook_preference", "")),
                price_treatment=str(pdata.get("price_treatment", "")),
                signature=str(pdata.get("signature", "")),
            )
        default_p = str(raw.get("default_persona") or (next(iter(personas)) if personas else "通用创作者"))
        return ArchetypePack(
            id=str(raw["id"]),
            title=str(raw.get("title", raw["id"])),
            subtitle=str(raw.get("subtitle", "")),
            speaking_rate_cpm=int(raw.get("speaking_rate_cpm", self.core.speaking_rate_cpm)),
            default_persona=default_p,
            archetype_laws=str(raw.get("archetype_laws", "")).strip(),
            storyboard_preset=dict(raw.get("storyboard_preset") or {}),
            personas=personas,
            legacy_persona_aliases={str(k): str(v) for k, v in (raw.get("legacy_persona_aliases") or {}).items()},
            audit_weights=dict(raw.get("audit_weights") or {}),
        )

    def _parse_domain(self, raw: dict[str, Any]) -> DomainOverlay:
        return DomainOverlay(
            id=str(raw["id"]),
            title=str(raw.get("title", raw["id"])),
            description=str(raw.get("description", "")),
            trend_keywords=[str(x) for x in (raw.get("trend_keywords") or [])],
            domain_guidance=str(raw.get("domain_guidance", "")).strip(),
            categories={str(k): str(v) for k, v in (raw.get("categories") or {}).items()},
        )

    def reload(self) -> None:
        self.core = self._load_core()
        self.archetypes.clear()
        self.domains.clear()

        for arch_dir in [self.builtin_dir / "archetypes", self.custom_dir / "archetypes"]:
            if arch_dir.exists():
                for yml in sorted(arch_dir.glob("*.y*ml")):
                    pack = self._parse_archetype(self._load_yaml(yml))
                    self.archetypes[pack.id] = pack

        for dom_dir in [self.builtin_dir / "domains", self.custom_dir / "domains"]:
            if dom_dir.exists():
                for yml in sorted(dom_dir.glob("*.y*ml")):
                    dom = self._parse_domain(self._load_yaml(yml))
                    self.domains[dom.id] = dom

    def get_archetype(self, archetype_id: str = "", persona_hint: str = "") -> ArchetypePack:
        if archetype_id and archetype_id in self.archetypes:
            return self.archetypes[archetype_id]
        if persona_hint:
            for pack in self.archetypes.values():
                if persona_hint in pack.personas or persona_hint in pack.legacy_persona_aliases:
                    return pack
        return self.archetypes.get(DEFAULT_ARCHETYPE) or next(iter(self.archetypes.values()))

    def get_domain(self, domain_id: str = "", category_hint: str = "") -> DomainOverlay:
        if domain_id and domain_id in self.domains:
            return self.domains[domain_id]
        if category_hint:
            for dom in self.domains.values():
                if category_hint in dom.categories:
                    return dom
        return self.domains.get(DEFAULT_DOMAIN) or self.domains.get("general_universal") or next(iter(self.domains.values()))

    def get_all_personas_dict(self) -> dict[str, dict[str, str]]:
        """Export flat persona dictionary across all archetypes (plus legacy aliases) for compatibility."""
        out: dict[str, dict[str, str]] = {}
        for pack in self.archetypes.values():
            for pname, pspec in pack.personas.items():
                out[pname] = {
                    "archetype": pack.id,
                    "description": pspec.description,
                    "tone": pspec.tone,
                    "style_notes": pspec.style_notes,
                    "hook_preference": pspec.hook_preference,
                    "price_treatment": pspec.price_treatment,
                    "signature": pspec.signature,
                }
            for alias, target in pack.legacy_persona_aliases.items():
                if target in pack.personas and alias not in out:
                    pspec = pack.personas[target]
                    out[alias] = {
                        "archetype": pack.id,
                        "description": pspec.description,
                        "tone": pspec.tone,
                        "style_notes": pspec.style_notes,
                        "hook_preference": pspec.hook_preference,
                        "price_treatment": pspec.price_treatment,
                        "signature": pspec.signature,
                    }
        return out

    def get_all_category_context(self) -> dict[str, str]:
        out: dict[str, str] = {}
        for dom in self.domains.values():
            out.update(dom.categories)
        return out

    def to_summary_dict(self) -> dict[str, Any]:
        return {
            "core_version": self.core.version,
            "archetypes": [
                {
                    "id": p.id,
                    "title": p.title,
                    "subtitle": p.subtitle,
                    "speaking_rate_cpm": p.speaking_rate_cpm,
                    "default_persona": p.default_persona,
                    "personas": [
                        {"name": s.name, "description": s.description, "tone": s.tone}
                        for s in p.personas.values()
                    ],
                    "storyboard_preset": p.storyboard_preset,
                }
                for p in self.archetypes.values()
            ],
            "domains": [
                {
                    "id": d.id,
                    "title": d.title,
                    "description": d.description,
                    "categories": list(d.categories.keys()),
                }
                for d in self.domains.values()
            ],
        }


_REGISTRY: PackRegistry | None = None


def get_pack_registry() -> PackRegistry:
    global _REGISTRY
    if _REGISTRY is None:
        _REGISTRY = PackRegistry()
    return _REGISTRY
