from collections import OrderedDict
from threading import Lock
from time import monotonic

from rag_system.topics.rules_store import TopicRulesStore
from .attribution import diagnose, fingerprint
from .base import PlatformAdapter, validate_id
from .bilibili import BilibiliAdapter
from .douyin import DouyinAdapter
from .models import CommitResult, Diagnosis, PublishMetrics
from .youtube import YouTubeAdapter

ADAPTERS: dict[str, PlatformAdapter] = {
    "douyin": DouyinAdapter(), "youtube": YouTubeAdapter(), "bilibili": BilibiliAdapter(),
}
DEMO_SAMPLE = dict(platform="douyin", title="键盘延迟实测（演练）", category="keyboard",
                   views=3800, retention_3s=0.33, completion_rate=0.18, is_demo=True,
                   retention_curve=[{"sec": 1, "rate": .85}, {"sec": 3, "rate": .33}],
                   comments=["有实测数据吗？", "想看同价位对比"])
_MAX_SESSIONS = 128
_TTL = 1800
_sessions: OrderedDict[str, tuple[float, Diagnosis]] = OrderedDict()
_lock = Lock()


class AnalysisExpiredError(ValueError):
    pass


def get_connectors_status() -> list[dict]:
    return [adapter.capabilities() for adapter in ADAPTERS.values()]


def _adapter(platform):
    if not isinstance(platform, str) or platform not in ADAPTERS:
        raise ValueError("请选择支持的平台")
    return ADAPTERS[platform]


def sync_platform_metrics(platform: str, video_id: str) -> PublishMetrics:
    validate_id(video_id)
    return _adapter(platform).fetch(video_id)


def _enrich(result):
    from openai import OpenAI
    from rag_system.config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, DEEPSEEK_MODEL
    if not DEEPSEEK_API_KEY:
        raise ValueError("Missing key")
    with OpenAI(api_key=DEEPSEEK_API_KEY, base_url=DEEPSEEK_BASE_URL, timeout=15, max_retries=0) as client:
        response = client.chat.completions.create(
            model=DEEPSEEK_MODEL, max_tokens=400,
            messages=[{"role": "user", "content": "根据以下观察给出简短对照测试建议，避免推断因果。\n"
                       + "\n".join(f.detail for f in result.findings)}])
        return response.choices[0].message.content


def analyze_telemetry(metrics: PublishMetrics | dict, *, storyboard: dict | None = None,
                      use_llm: bool = False) -> Diagnosis:
    if isinstance(metrics, dict):
        metrics = _adapter(metrics.get("platform")).parse(metrics)
    if not isinstance(metrics, PublishMetrics):
        raise ValueError("需要发布数据对象")
    result = diagnose(metrics, storyboard)
    if use_llm:
        try:
            result.llm_notes = _enrich(result)
        except Exception:
            result.warnings.append("模型补充不可用，已保留确定性诊断。")
    with _lock:
        now = monotonic()
        while _sessions and next(iter(_sessions.values()))[0] <= now:
            _sessions.popitem(last=False)
        _sessions[result.analysis_id] = (now + _TTL, result.model_copy(deep=True))
        while len(_sessions) > _MAX_SESSIONS:
            _sessions.popitem(last=False)
    return result


def commit_candidates(analysis_id: str, candidate_ids: list[str], *,
                      store: TopicRulesStore | None = None, category_override: str = "") -> CommitResult:
    with _lock:
        session = _sessions.get(analysis_id)
        if not session or session[0] <= monotonic():
            _sessions.pop(analysis_id, None)
            raise AnalysisExpiredError("分析已过期或不存在，请重新分析")
        result = session[1]
    category = category_override.strip() or result.category
    if not category or category.upper() == "ALL":
        raise ValueError("请选择具体品类")
    known = {c.candidate_id: c for c in result.candidates}
    if result.is_demo or not candidate_ids or any(
            key not in known or not known[key].persistable for key in candidate_ids):
        raise ValueError("请选择本次真实分析中可采纳的候选规则")
    selected = []
    for key in dict.fromkeys(candidate_ids):
        candidate = known[key]
        selected.append({**candidate.model_dump(), "applicable_categories": [category],
                         "fingerprint": fingerprint(candidate.diagnostic_code, category, candidate.description)})
    return CommitResult(**(store or TopicRulesStore()).apply_candidates(selected))
