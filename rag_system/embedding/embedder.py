"""Dual-provider embedding engine (Cloud API + Local ONNX/Rust FastEmbed + Zero-Download Lexical Fallback).

Replaces the heavyweight v1 PyTorch + sentence-transformers dependency while preserving
full semantic retrieval accuracy and adding 0-download instant startup capability.
"""

from __future__ import annotations

import hashlib
import os
import warnings
from pathlib import Path
from typing import Protocol

warnings.filterwarnings("ignore", message=".*pkg_resources is deprecated.*")

import jieba
import numpy as np

from rag_system.config import (
    EMBEDDING_API_KEY,
    EMBEDDING_API_MODEL,
    EMBEDDING_BASE_URL,
    EMBEDDING_PROVIDER,
    FASTEMBED_MODEL,
)
from rag_system.utils import logger

# Suppress noisy jieba startup banner
jieba.setLogLevel(20)

QUERY_INSTRUCTION = "为这个句子生成表示以用于检索相关文章："


class EmbeddingBackend(Protocol):
    provider_name: str
    dimension: int

    def embed_documents(self, texts: list[str]) -> list[list[float]]: ...
    def embed_query(self, query: str) -> list[float]: ...


class OpenAICompatibleEmbedder:
    """Cloud API embedder (SiliconFlow BAAI/bge-m3, OpenAI, Qwen, etc.) — zero model download."""

    provider_name = "api"

    def __init__(
        self,
        api_key: str = EMBEDDING_API_KEY,
        base_url: str = EMBEDDING_BASE_URL,
        model: str = EMBEDDING_API_MODEL,
    ):
        from openai import OpenAI

        if not api_key:
            raise ValueError("EMBEDDING_API_KEY is required for 'api' embedding provider.")
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model = model
        self._dim: int | None = None

    @property
    def dimension(self) -> int:
        if self._dim is None:
            sample = self.embed_documents(["维度探测"])[0]
            self._dim = len(sample)
        return self._dim

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        cleaned = [t.strip() or " " for t in texts]
        resp = self.client.embeddings.create(model=self.model, input=cleaned)
        vectors = [item.embedding for item in resp.data]
        if vectors and self._dim is None:
            self._dim = len(vectors[0])
        return vectors

    def embed_query(self, query: str) -> list[float]:
        q = (QUERY_INSTRUCTION + query) if "bge" in self.model.lower() else query
        return self.embed_documents([q])[0]


class FastEmbedder:
    """Offline ONNX Runtime + Rust tokenizers embedder (replaces 2.5GB PyTorch)."""

    provider_name = "fastembed"

    def __init__(self, model_name: str = FASTEMBED_MODEL):
        from fastembed import TextEmbedding

        self.model_name = model_name
        self.model = TextEmbedding(model_name=model_name)
        self._dim: int | None = None

    @property
    def dimension(self) -> int:
        if self._dim is None:
            sample = self.embed_documents(["维度探测"])[0]
            self._dim = len(sample)
        return self._dim

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        vecs = [v.tolist() for v in self.model.embed(texts)]
        if vecs and self._dim is None:
            self._dim = len(vecs[0])
        return vecs

    def embed_query(self, query: str) -> list[float]:
        q = (QUERY_INSTRUCTION + query) if "bge" in self.model_name.lower() else query
        return self.embed_documents([q])[0]


class LexicalFeatureEmbedder:
    """Zero-download, zero-network signed feature-hashing embedder (jieba + char n-grams).

    Produces L2-normalized 512-d vectors in <1ms so LanceDB vector + BM25 hybrid retrieval
    works immediately out of the box even in air-gapped / CI / no-key environments.
    """

    provider_name = "lexical"
    dimension = 512

    def __init__(self, dim: int = 512):
        self.dimension = dim

    def _encode_one(self, text: str) -> list[float]:
        vec = np.zeros(self.dimension, dtype=np.float32)
        if not text or not text.strip():
            vec[0] = 1.0
            return vec.tolist()

        norm_text = text.lower().strip()
        tokens = [t.strip() for t in jieba.lcut_for_search(norm_text) if len(t.strip()) > 0]
        # Add character bigrams for resilient CJK fuzzy matching
        compact = "".join(norm_text.split())
        bigrams = [compact[i : i + 2] for i in range(max(0, len(compact) - 1))]

        for feat, weight in [(t, 1.5) for t in tokens] + [(bg, 0.7) for bg in bigrams]:
            digest = hashlib.blake2b(feat.encode("utf-8", errors="ignore"), digest_size=8).digest()
            h = int.from_bytes(digest, "little")
            idx = h % self.dimension
            sign = 1.0 if ((h >> 32) & 1) == 0 else -1.0
            vec[idx] += sign * weight

        norm = float(np.linalg.norm(vec))
        if norm > 1e-8:
            vec /= norm
        else:
            vec[0] = 1.0
        return vec.tolist()

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._encode_one(t) for t in texts]

    def embed_query(self, query: str) -> list[float]:
        return self._encode_one(query)


def _has_cached_fastembed_model(model_name: str) -> bool:
    """Check if FastEmbed ONNX model is already cached locally so 'auto' never blocks on downloads."""
    slug = model_name.replace("/", "--")
    candidates = [
        Path(os.getenv("FASTEMBED_CACHE_PATH", "")),
        Path.home() / ".cache" / "fastembed",
        Path(os.getenv("LOCALAPPDATA", "")) / "Temp" / "fastembed_cache",
        Path(os.getenv("TEMP", "")) / "fastembed_cache",
    ]
    for base in candidates:
        if base and str(base) != "." and base.exists():
            for child in base.iterdir():
                if slug.lower() in child.name.lower() or "bge-small-zh" in child.name.lower():
                    return True
    return False


class Embedder:
    """Unified embedder facade with auto-negotiation across API, FastEmbed (ONNX/Rust), and Lexical."""

    def __init__(
        self,
        provider: str = "",
        model_name: str = "",
        device: str = "cpu",
    ):
        chosen = (provider or EMBEDDING_PROVIDER or "auto").strip().lower()
        self.backend: EmbeddingBackend = self._resolve_backend(chosen, model_name)
        self.provider_name = self.backend.provider_name

    def _resolve_backend(self, chosen: str, model_name: str) -> EmbeddingBackend:
        if chosen == "api":
            return OpenAICompatibleEmbedder(model=model_name or EMBEDDING_API_MODEL)

        if chosen == "fastembed":
            return FastEmbedder(model_name=model_name or FASTEMBED_MODEL)

        if chosen == "lexical":
            return LexicalFeatureEmbedder()

        # 'auto' mode: API Key -> Cached FastEmbed ONNX -> Instant Lexical Hybrid
        if EMBEDDING_API_KEY:
            try:
                backend = OpenAICompatibleEmbedder(model=model_name or EMBEDDING_API_MODEL)
                logger.info("Embedder auto-selected cloud API (%s)", EMBEDDING_API_MODEL)
                return backend
            except Exception as exc:
                logger.warning("Cloud Embedding API init failed, falling back: %s", exc)

        target_fast_model = model_name or FASTEMBED_MODEL
        if _has_cached_fastembed_model(target_fast_model):
            try:
                backend = FastEmbedder(model_name=target_fast_model)
                logger.info("Embedder auto-selected cached FastEmbed ONNX (%s)", target_fast_model)
                return backend
            except Exception as exc:
                logger.warning("FastEmbed ONNX init failed, falling back to lexical: %s", exc)

        logger.info("Embedder using instant zero-download Lexical+BM25 hybrid backend")
        return LexicalFeatureEmbedder()

    @property
    def dimension(self) -> int:
        return self.backend.dimension

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return self.backend.embed_documents(texts)

    def embed_query(self, query: str) -> list[float]:
        return self.backend.embed_query(query)
