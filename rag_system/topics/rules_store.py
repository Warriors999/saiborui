"""Persistent topic selection rules store with self-improvement capability."""

import json
import os
from datetime import datetime
from pathlib import Path
from tempfile import NamedTemporaryFile
from threading import RLock

from rag_system.utils import logger

_WRITE_LOCK = RLock()

STORE_PATH = Path("output/topics/topic_selection_rules.json")
FEEDBACK_PATH = Path("output/topics/topic_feedback_log.json")


class TopicRulesStore:
    """Persistent, self-improving store of topic selection rules.

    Rules are extracted from user's topic notes (.docx), competitive analysis
    deep dives, and explicit feedback. They persist across sessions and grow
    over time.
    """

    def __init__(self, path: Path | None = None):
        self.path = path or STORE_PATH
        self.data = self._load()

    def _load(self) -> dict:
        if self.path.exists():
            try:
                data = json.loads(self.path.read_text(encoding="utf-8"))
                if not isinstance(data, dict):
                    raise ValueError("Expected an object")
                # Migrate legacy keys
                if "topic_anti_patterns" in data and "anti_patterns" not in data:
                    data["anti_patterns"] = data.pop("topic_anti_patterns")
                # Ensure all required keys exist
                for key, default in self._default_store().items():
                    if key not in data:
                        data[key] = default
                    elif isinstance(default, (list, dict)) and not isinstance(data[key], type(default)):
                        raise ValueError(f"Invalid field {key}")
                for row in data["extracted_rules"] + data["anti_patterns"]:
                    if not isinstance(row, dict):
                        raise ValueError("Invalid rule")
                    groups = row.get("applicable_categories") or []
                    if not isinstance(groups, (str, list)) or not all(isinstance(g, str) for g in groups):
                        raise ValueError("Invalid categories")
                    if not isinstance(row.get("fingerprint", ""), str):
                        raise ValueError("Invalid fingerprint")
                return data
            except ValueError as exc:
                raise ValueError("规则库格式错误，已停止写入") from exc
        return self._default_store()

    def _default_store(self) -> dict:
        return {
            "version": 1,
            "updated_at": datetime.now().isoformat(),
            "extracted_rules": [],
            "anti_patterns": [],
            "quality_checklist": [],
            "category_specific_rules": {},
            "feedback_log": [],
            "cross_category_mappings": {},
        }

    def _write(self, data):
        data["updated_at"] = datetime.now().isoformat()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = NamedTemporaryFile("w", dir=self.path.parent, encoding="utf-8", delete=False)
        path = Path(tmp.name)
        try:
            with tmp:
                json.dump(data, tmp, ensure_ascii=False, indent=2, allow_nan=False)
                tmp.flush()
                os.fsync(tmp.fileno())
            os.replace(path, self.path)
        finally:
            path.unlink(missing_ok=True)

    def save(self):
        with _WRITE_LOCK:
            self._load()  # Refuse to overwrite a store damaged since construction.
            self._write(self.data)

    def apply_candidates(self, candidates: list[dict]) -> dict:
        with _WRITE_LOCK:
            data = self._load()
            seen = {r.get("fingerprint") for r in data["extracted_rules"] + data["anti_patterns"]}
            committed, skipped, rejected = [], [], []
            tables = {"anti_pattern": "anti_patterns", "extracted_rule": "extracted_rules"}
            for candidate in candidates:
                if not isinstance(candidate, dict):
                    rejected.append("候选规则格式错误")
                    continue
                groups = candidate.get("applicable_categories")
                kind = candidate.get("kind")
                required = ("candidate_id", "fingerprint", "rule_name", "description", "evidence")
                if (not isinstance(kind, str) or kind not in tables or candidate.get("is_demo")
                        or candidate.get("persistable", True) is not True
                        or not isinstance(groups, list) or not groups
                        or any(not isinstance(g, str) or g.strip().upper() in ("", "ALL") for g in groups)
                        or any(not isinstance(candidate.get(k), str) or not candidate[k].strip() for k in required)):
                    rejected.append("候选规则缺少有效品类、证据或采纳权限")
                    continue
                key = candidate["candidate_id"]
                fp = candidate["fingerprint"]
                if fp in seen:
                    skipped.append(key)
                    continue
                seen.add(fp)
                table = data[tables[kind]]
                entry = {k: candidate[k] for k in required}
                entry.update(source="publish_telemetry", created_at=datetime.now().isoformat(),
                             applicable_categories=[g.strip() for g in groups],
                             formula=candidate.get("formula", ""), approved=True)
                if kind == "anti_pattern":
                    entry["pattern"] = entry["description"]
                else:
                    entry.update(id=f"rule_{len(table)+1:03d}", usage_count=0, success_rate=None)
                table.append(entry)
                committed.append(key)
            if committed:
                self._write(data)
            self.data = data
            return dict(committed_count=len(committed), skipped_duplicate_count=len(skipped),
                        rejected_count=len(rejected), committed_ids=committed, skipped_ids=skipped,
                        rejected_reasons=rejected, total_rules=len(data["extracted_rules"]) + len(data["anti_patterns"]))

    @staticmethod
    def _matches(row, category):
        groups = row.get("applicable_categories") or []
        if isinstance(groups, str):
            groups = [groups]
        return row.get("approved", True) and ("ALL" in groups or bool(category and category in groups))

    def get_production_guidance(self, category: str = "", limit: int = 6) -> list[dict]:
        rows = []
        for table, kind in (("extracted_rules", "extracted_rule"), ("anti_patterns", "anti_pattern")):
            for row in self.data[table]:
                if self._matches(row, category.strip()):
                    rows.append({**row, "kind": kind, "rule_name": row.get("rule_name") or "避坑提示",
                                 "description": row.get("description") or row.get("pattern") or row.get("formula", "")})
        rows.sort(key=lambda r: r.get("created_at") or r.get("added_at") or "", reverse=True)
        return rows[:max(0, limit)]

    # ---- Rule CRUD ----

    def add_rule(self, rule: dict, source: str = "manual"):
        """Add a new topic selection rule."""
        rule["id"] = f"rule_{len(self.data['extracted_rules'])+1:03d}"
        rule["source"] = source
        rule["created_at"] = datetime.now().isoformat()
        rule["usage_count"] = 0
        rule["success_rate"] = None
        self.data["extracted_rules"].append(rule)
        self.save()
        logger.info(f"Rule added: {rule['rule_name']} (source: {source})")
        return rule["id"]

    def update_rule(self, rule_id: str, updates: dict):
        """Update an existing rule."""
        for rule in self.data["extracted_rules"]:
            if rule.get("id") == rule_id:
                rule.update(updates)
                self.save()
                return True
        return False

    def get_rules_for_category(self, category: str) -> list[dict]:
        """Get all rules applicable to a category, including universal rules."""
        specific = [r for r in self.data["extracted_rules"] if self._matches(r, category)]
        # Also check category_specific_rules
        cat_rules = self.data.get("category_specific_rules", {}).get(category, [])
        return specific + cat_rules

    def get_all_rules(self) -> list[dict]:
        return self.data["extracted_rules"]

    # ---- Anti-patterns ----

    def add_anti_pattern(self, pattern: str, source: str = "feedback"):
        self.data["anti_patterns"].append({
            "pattern": pattern,
            "source": source,
            "added_at": datetime.now().isoformat()
        })
        self.save()

    def get_anti_patterns(self, category: str = "") -> list[str]:
        return [p["pattern"] for p in self.data["anti_patterns"]
                if not p.get("applicable_categories") or self._matches(p, category)]

    # ---- Quality Checklist ----

    def add_checklist_item(self, item: str):
        self.data["quality_checklist"].append(item)
        self.save()

    def get_checklist(self) -> list[str]:
        return self.data["quality_checklist"]

    # ---- Feedback Loop ----

    def log_feedback(self, topic_title: str, category: str, feedback: str,
                     rating: int = 0, extracted_insight: str | None = None):
        """Log user feedback on a generated topic."""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "topic_title": topic_title,
            "category": category,
            "feedback": feedback,
            "rating": rating,  # -1=bad, 0=neutral, 1=good
            "extracted_insight": extracted_insight,
        }
        self.data["feedback_log"].append(entry)
        self.save()

    def get_recent_feedback(self, n: int = 20) -> list[dict]:
        return self.data["feedback_log"][-n:]

    # ---- Cross-category Mappings ----

    def add_cross_category_mapping(self, source_category: str,
                                   target_category: str,
                                   adaptation_note: str):
        """Record how a rule from one category applies to another."""
        key = f"{source_category}→{target_category}"
        if key not in self.data["cross_category_mappings"]:
            self.data["cross_category_mappings"][key] = []
        self.data["cross_category_mappings"][key].append({
            "adaptation_note": adaptation_note,
            "added_at": datetime.now().isoformat(),
        })
        self.save()

    # ---- Stats ----

    def record_rule_usage(self, rule_id: str, approved: bool):
        """Record when a rule was used in topic generation."""
        for rule in self.data["extracted_rules"]:
            if rule.get("id") == rule_id:
                rule["usage_count"] = rule.get("usage_count", 0) + 1
                if approved:
                    old = rule.get("success_rate") or 0
                    count = rule["usage_count"]
                    rule["success_rate"] = (old * (count - 1) + 1) / count
                self.save()
                break

    def get_stats(self) -> dict:
        rules = self.data["extracted_rules"]
        return {
            "total_rules": len(rules),
            "total_anti_patterns": len(self.data["anti_patterns"]),
            "total_feedback_entries": len(self.data["feedback_log"]),
            "most_used_rules": sorted(rules, key=lambda r: r.get("usage_count", 0), reverse=True)[:5],
            "category_mappings": len(self.data["cross_category_mappings"]),
        }
