"""Centralized configuration from environment variables with sensible defaults."""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# ---- Paths ----
PROJECT_ROOT = Path(__file__).parent.parent.resolve()
DOCS_DIR = Path(os.getenv("RAG_DOCS_DIR", PROJECT_ROOT / "2025text"))
DATA_DIR = Path(os.getenv("RAG_DATA_DIR", PROJECT_ROOT / "data"))
LANCEDB_DIR = Path(os.getenv("SAIBORUI_LANCEDB_DIR", DATA_DIR / "lancedb"))
# Legacy alias retained for backward compatibility with v1 scripts/tests
CHROMA_DIR = DATA_DIR / "chroma_db"
CACHE_DIR = DATA_DIR / "cache"
PACKS_CUSTOM_DIR = Path(os.getenv("SAIBORUI_PACKS_DIR", PROJECT_ROOT / "packs"))

# ---- LLM API (OpenAI-compatible: DeepSeek / OpenAI / Qwen / SiliconFlow) ----
DEEPSEEK_API_KEY = os.getenv("SAIBORUI_LLM_API_KEY", os.getenv("DEEPSEEK_API_KEY", ""))
DEEPSEEK_BASE_URL = os.getenv("SAIBORUI_LLM_BASE_URL", os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"))
DEEPSEEK_MODEL = os.getenv("SAIBORUI_LLM_MODEL", os.getenv("DEEPSEEK_MODEL", "deepseek-chat"))

LLM_API_KEY = DEEPSEEK_API_KEY
LLM_BASE_URL = DEEPSEEK_BASE_URL
LLM_MODEL = DEEPSEEK_MODEL

# ---- Bing Web Search (optional) ----
BING_SEARCH_API_KEY = os.getenv("BING_SEARCH_API_KEY", "")
BING_SEARCH_MKT = os.getenv("BING_SEARCH_MKT", "zh-CN")

# ---- Image Generation (optional) ----
IMAGE_GEN_API_KEY = os.getenv("IMAGE_GEN_API_KEY", "")
IMAGE_GEN_BASE_URL = os.getenv("IMAGE_GEN_BASE_URL", "https://api.openai.com/v1")
IMAGE_GEN_MODEL = os.getenv("IMAGE_GEN_MODEL", "gpt-image-1")

# ---- Dual-Provider Embedding (auto | api | fastembed | lexical) ----
EMBEDDING_PROVIDER = os.getenv("SAIBORUI_EMBEDDING_PROVIDER", "auto").strip().lower()
EMBEDDING_API_KEY = os.getenv("SAIBORUI_EMBEDDING_API_KEY", os.getenv("SILICONFLOW_API_KEY", ""))
EMBEDDING_BASE_URL = os.getenv("SAIBORUI_EMBEDDING_BASE_URL", "https://api.siliconflow.cn/v1")
EMBEDDING_API_MODEL = os.getenv("SAIBORUI_EMBEDDING_API_MODEL", "BAAI/bge-m3")
FASTEMBED_MODEL = os.getenv("SAIBORUI_FASTEMBED_MODEL", "BAAI/bge-small-zh-v1.5")

# Legacy config keys kept for backward compatibility
EMBEDDING_MODEL = os.getenv("RAG_EMBEDDING_MODEL", FASTEMBED_MODEL)
EMBEDDING_DEVICE = os.getenv("RAG_EMBEDDING_DEVICE", "cpu")

# ---- Content Pack Defaults ----
DEFAULT_ARCHETYPE = os.getenv("SAIBORUI_DEFAULT_ARCHETYPE", "review_commercial")
DEFAULT_DOMAIN = os.getenv("SAIBORUI_DEFAULT_DOMAIN", "tech_digital")

# ---- Chunking & Retrieval ----
CHUNK_SIZE = int(os.getenv("RAG_CHUNK_SIZE", "400"))
CHUNK_OVERLAP = int(os.getenv("RAG_CHUNK_OVERLAP", "60"))
DEFAULT_TOP_K = int(os.getenv("RAG_DEFAULT_TOP_K", "8"))

# ---- Supported extensions ----
SUPPORTED_EXTENSIONS = {".docx", ".doc", ".docm", ".xlsx", ".xls", ".pdf", ".md", ".txt"}

# ---- Default domain category keywords (extensible via Domain Overlays in packs/) ----
CATEGORY_KEYWORDS = {
    "keyboard": ["键盘", "磁轴", "轴体", "键帽", "机械键盘", "客制化", "热插拔"],
    "monitor": ["显示器", "电竞显示器", "IPS", "VA面板", "TN面板", "OLED", "Mini-LED", "HDR", "刷新率"],
    "mouse": ["鼠标", "轻量化", "传感器", "微动", "DPI", "回报率", "无线鼠标"],
    "gpu": ["显卡", "RTX", "GTX", "RX", "5060", "5070", "5080", "5090", "显存", "帧生成", "DLSS"],
    "laptop": ["笔记本", "游戏本", "轻薄本", "全能本", "处理器", "独显"],
    "headphone": ["耳机", "头戴式", "入耳式", "TWS", "降噪", "声场"],
    "phone": ["手机", "iPhone", "安卓", "旗舰", "影像", "续航"],
    "desk_chair": ["桌椅", "人体工学椅", "电竞椅", "升降桌", "腰托"],
    "speaker": ["音箱", "音响", "桌面音箱", "声学"],
    "ai_software": ["AI", "大模型", "Agent", "MCP", "工作流", "SaaS", "效率工具", "Prompt"],
    "business_finance": ["商业", "财经", "财报", "创业", "商业模式", "消费趋势", "行业分析"],
    "lifestyle_goods": ["家居", "家电", "护肤", "咖啡", "穿搭", "厨房好物", "日用测评"],
    "other": ["测评", "科普", "教程", "复盘", "避坑", "推荐", "性价比", "干货"],
}
