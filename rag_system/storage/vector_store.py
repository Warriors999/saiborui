"""Rust-backed LanceDB vector store with Okapi BM25 + Reciprocal Rank Fusion (RRF) Hybrid Search.

Upgrades v1 ChromaDB to prebuilt Rust-core LanceDB:
  - Zero C++ compilation on Windows / macOS / Linux
  - Dimension-isolated tables prevent crashes when switching embedding providers
  - True Hybrid Search: dense vector cosine similarity + jieba BM25 keyword matching + RRF reranking
  - Drop-in backward compatible with v1 VectorStore API
"""

from __future__ import annotations

import hashlib
import json
import math
import warnings
from collections import Counter
from pathlib import Path

warnings.filterwarnings("ignore", message=".*pkg_resources is deprecated.*")

import jieba
import lancedb
import pyarrow as pa

from rag_system.config import LANCEDB_DIR

jieba.setLogLevel(20)

COLLECTION_NAME = "content_chunks"
METADATA_FIELDS = (
    "source_file",
    "persona",
    "product_name",
    "category",
    "archetype",
    "domain",
    "is_final",
    "chunk_index",
)


def make_chunk_id(source_file: str, chunk_index: int | str) -> str:
    """Deterministic chunk ID for idempotent upserts."""
    raw = f"{source_file}::{chunk_index}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:24]


def _tokenize_for_bm25(text: str) -> list[str]:
    if not text:
        return []
    return [tok.strip().lower() for tok in jieba.lcut_for_search(text) if len(tok.strip()) > 1 or tok.isalnum()]


def _compute_bm25_scores(query_text: str, docs: list[str], k1: float = 1.5, b: float = 0.75) -> list[float]:
    """Compute Okapi BM25 scores over candidate documents for exact model/term boosting."""
    q_tokens = _tokenize_for_bm25(query_text)
    if not q_tokens or not docs:
        return [0.0] * len(docs)

    tokenized_docs = [_tokenize_for_bm25(d) for d in docs]
    n_docs = len(tokenized_docs)
    avgdl = sum(len(td) for td in tokenized_docs) / max(1, n_docs)
    if avgdl <= 0:
        return [0.0] * len(docs)

    df: Counter[str] = Counter()
    doc_tfs: list[Counter[str]] = []
    for td in tokenized_docs:
        tf = Counter(td)
        doc_tfs.append(tf)
        for term in set(q_tokens):
            if term in tf:
                df[term] += 1

    scores: list[float] = []
    for idx, tf in enumerate(doc_tfs):
        dl = len(tokenized_docs[idx])
        score = 0.0
        for term in q_tokens:
            f = tf.get(term, 0)
            if f == 0:
                continue
            n_q = df.get(term, 0)
            idf = math.log(1.0 + (n_docs - n_q + 0.5) / (n_q + 0.5))
            denom = f + k1 * (1.0 - b + b * (dl / avgdl))
            score += idf * (f * (k1 + 1.0)) / max(1e-9, denom)
        scores.append(score)
    return scores


def _extract_filter_conditions(where: dict | None) -> dict[str, str]:
    """Normalize v1 Chroma-style where filter ({'category': 'gpu'} or {'$and': [...]}) into flat dict."""
    if not where:
        return {}
    if "$and" in where and isinstance(where["$and"], list):
        merged: dict[str, str] = {}
        for cond in where["$and"]:
            if isinstance(cond, dict):
                for k, v in cond.items():
                    if not k.startswith("$"):
                        merged[str(k)] = str(v)
        return merged
    return {str(k): str(v) for k, v in where.items() if not str(k).startswith("$")}


def _escape_sql_literal(value: str) -> str:
    return value.replace("'", "''")


class VectorStore:
    """Embedded Rust-core LanceDB store supporting vector, BM25, and RRF hybrid search."""

    def __init__(self, persist_dir: str | Path = LANCEDB_DIR, base_table: str = COLLECTION_NAME):
        self.persist_dir = Path(persist_dir)
        self.persist_dir.mkdir(parents=True, exist_ok=True)
        self.db = lancedb.connect(str(self.persist_dir))
        self.base_table = base_table

    def _table_name_for_dim(self, dim: int) -> str:
        return f"{self.base_table}_d{dim}"

    def _list_matching_tables(self) -> list[str]:
        raw = self.db.table_names() if hasattr(self.db, "table_names") else list(self.db.list_tables())
        names = [str(n) for n in raw]
        return sorted([n for n in names if n == self.base_table or n.startswith(f"{self.base_table}_d")])

    def _build_schema(self, dim: int) -> pa.Schema:
        fields = [
            pa.field("id", pa.string()),
            pa.field("vector", pa.list_(pa.float32(), dim)),
            pa.field("document", pa.string()),
            pa.field("metadata_json", pa.string()),
        ]
        for mf in METADATA_FIELDS:
            fields.append(pa.field(mf, pa.string()))
        return pa.schema(fields)

    def _get_or_create_table(self, dim: int):
        tname = self._table_name_for_dim(dim)
        if tname in self._list_matching_tables():
            return self.db.open_table(tname)
        return self.db.create_table(tname, schema=self._build_schema(dim))

    def _open_active_table(self, dim: int | None = None):
        if dim is not None:
            tname = self._table_name_for_dim(dim)
            if tname in self._list_matching_tables():
                return self.db.open_table(tname)
            return None
        tables = self._list_matching_tables()
        if not tables:
            return None
        # Prefer table with most rows
        best_table = None
        best_count = -1
        for tname in tables:
            tbl = self.db.open_table(tname)
            cnt = tbl.count_rows()
            if cnt > best_count:
                best_count = cnt
                best_table = tbl
        return best_table

    def upsert_chunks(self, chunks: list[dict]) -> int:
        """Insert or update chunks idempotently.

        Each chunk dict requires: id, embedding, document, metadata (dict of str).
        """
        if not chunks:
            return 0

        dim = len(chunks[0]["embedding"])
        table = self._get_or_create_table(dim)

        # Deduplicate batch by id (last wins)
        deduped: dict[str, dict] = {}
        for c in chunks:
            deduped[str(c["id"])] = c

        ids_to_replace = list(deduped.keys())
        if table.count_rows() > 0 and ids_to_replace:
            # Delete existing rows in safe chunks of 100
            for start in range(0, len(ids_to_replace), 100):
                batch_ids = ids_to_replace[start : start + 100]
                quoted = ", ".join(f"'{_escape_sql_literal(cid)}'" for cid in batch_ids)
                table.delete(f"id IN ({quoted})")

        rows = []
        for cid, c in deduped.items():
            meta = {str(k): str(v) for k, v in (c.get("metadata") or {}).items()}
            row = {
                "id": cid,
                "vector": [float(x) for x in c["embedding"]],
                "document": str(c.get("document", "")),
                "metadata_json": json.dumps(meta, ensure_ascii=False),
            }
            for mf in METADATA_FIELDS:
                row[mf] = meta.get(mf, "")
            rows.append(row)

        table.add(rows)
        return len(rows)

    def query(
        self,
        query_embedding: list[float],
        top_k: int = 8,
        where: dict | None = None,
        query_text: str = "",
        rrf_k: int = 60,
    ) -> dict:
        """Hybrid search combining LanceDB ANN cosine similarity + Okapi BM25 + RRF fusion.

        Returns Chroma-compatible dict structure so all v1 & v2 callers work seamlessly.
        """
        dim = len(query_embedding)
        table = self._open_active_table(dim=dim)
        if table is None or table.count_rows() == 0:
            return {"ids": [[]], "distances": [[]], "documents": [[]], "metadatas": [[]]}

        filters = _extract_filter_conditions(where)
        sql_clauses = [
            f"{col} = '{_escape_sql_literal(val)}'"
            for col, val in filters.items()
            if col in METADATA_FIELDS
        ]
        where_sql = " AND ".join(sql_clauses) if sql_clauses else None

        candidate_limit = max(top_k * 5, 40)
        search_builder = table.search([float(x) for x in query_embedding]).metric("cosine")
        if where_sql:
            search_builder = search_builder.where(where_sql, prefilter=True)
        vec_rows = search_builder.limit(candidate_limit).to_list()

        # Apply any non-column custom metadata filter in Python if present
        extra_filters = {k: v for k, v in filters.items() if k not in METADATA_FIELDS}
        if extra_filters:
            filtered_rows = []
            for r in vec_rows:
                meta = json.loads(r.get("metadata_json") or "{}")
                if all(str(meta.get(ek, "")) == ev for ek, ev in extra_filters.items()):
                    filtered_rows.append(r)
            vec_rows = filtered_rows

        if not vec_rows:
            return {"ids": [[]], "distances": [[]], "documents": [[]], "metadatas": [[]]}

        # Vector ranking & cosine similarity
        docs = [r.get("document", "") for r in vec_rows]
        vec_sims = [max(0.0, min(1.0, 1.0 - float(r.get("_distance", 1.0)))) for r in vec_rows]

        # Hybrid RRF fusion when query_text is provided
        if query_text.strip():
            bm25_scores = _compute_bm25_scores(query_text, docs)
            max_bm25 = max(bm25_scores) if bm25_scores else 0.0

            bm25_order = sorted(range(len(vec_rows)), key=lambda i: bm25_scores[i], reverse=True)
            bm25_rank = {idx: rank for rank, idx in enumerate(bm25_order, start=1)}

            fused: list[tuple[float, int]] = []
            for vec_rank_0, row_idx in enumerate(range(len(vec_rows))):
                v_rank = vec_rank_0 + 1
                b_rank = bm25_rank[row_idx]
                rrf = (1.0 / (rrf_k + v_rank)) + (1.0 / (rrf_k + b_rank))
                norm_bm25 = (bm25_scores[row_idx] / max_bm25) if max_bm25 > 1e-9 else 0.0
                # Blend semantic similarity + BM25 normalized score + RRF tie-breaker
                blended_sim = 0.62 * vec_sims[row_idx] + 0.38 * norm_bm25 + rrf
                blended_sim = max(0.0, min(0.9999, blended_sim))
                fused.append((blended_sim, row_idx))

            fused.sort(key=lambda item: item[0], reverse=True)
            selected = fused[:top_k]
        else:
            selected = [(vec_sims[i], i) for i in range(min(top_k, len(vec_rows)))]

        out_ids: list[str] = []
        out_distances: list[float] = []
        out_docs: list[str] = []
        out_metas: list[dict] = []

        for sim_score, idx in selected:
            r = vec_rows[idx]
            out_ids.append(r["id"])
            # Convert similarity [0, 1] back to v1 distance convention: similarity = 1 - distance / 2
            out_distances.append(round(2.0 * (1.0 - sim_score), 6))
            out_docs.append(r.get("document", ""))
            out_metas.append(json.loads(r.get("metadata_json") or "{}"))

        return {
            "ids": [out_ids],
            "distances": [out_distances],
            "documents": [out_docs],
            "metadatas": [out_metas],
        }

    def count(self, dim: int | None = None) -> int:
        if dim is not None:
            tbl = self._open_active_table(dim=dim)
            return tbl.count_rows() if tbl is not None else 0
        tbl = self._open_active_table()
        return tbl.count_rows() if tbl is not None else 0

    def get_all_metadata(self) -> list[dict]:
        tbl = self._open_active_table()
        if tbl is None or tbl.count_rows() == 0:
            return []
        arrow_tbl = tbl.to_arrow()
        if "metadata_json" not in arrow_tbl.column_names:
            return []
        return [json.loads(val or "{}") for val in arrow_tbl["metadata_json"].to_pylist()]

    def reset(self) -> None:
        for tname in self._list_matching_tables():
            self.db.drop_table(tname)
