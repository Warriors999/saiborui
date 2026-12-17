"""Hybrid semantic + BM25 retrieval with metadata filtering, wiki seeding, and post-processing.

Post-processing steps:
  1. Hybrid LanceDB ANN + Okapi BM25 + RRF fusion
  2. Same-source dedup: max 2 chunks per source file
  3. Final-version boost: 定稿 / wiki chunks get slight score boost
  4. Revision exclusion: optionally remove non-final revisions
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from rag_system.chunking.splitter import split_text
from rag_system.config import DEFAULT_TOP_K, PROJECT_ROOT
from rag_system.embedding.embedder import Embedder
from rag_system.storage.vector_store import VectorStore, make_chunk_id


@dataclass
class RetrievedChunk:
    score: float
    document: str
    source_file: str
    persona: str
    product_name: str
    category: str
    is_final: bool
    chunk_index: str
    archetype: str = ""
    domain: str = ""
    _revision_patterns: list = field(
        default_factory=lambda: ["修改", "v2", "v3", "v4", "(1)"],
        repr=False,
    )

    def is_revision(self) -> bool:
        return any(p in self.source_file for p in self._revision_patterns)


class Retriever:
    """Hybrid retriever combining dense embeddings, BM25 keyword match, and RRF fusion."""

    def __init__(self, embedder: Embedder | None = None, store: VectorStore | None = None):
        self.embedder = embedder or Embedder()
        self.store = store or VectorStore()

    def ensure_wiki_indexed(self, wiki_dir: Path | None = None) -> int:
        """Auto-index Karpathy Wiki markdown pages if the active LanceDB table is empty."""
        if self.store.count(dim=self.embedder.dimension) > 0:
            return 0
        return self.index_wiki_directory(wiki_dir or (PROJECT_ROOT / "wiki"))

    def index_wiki_directory(self, wiki_dir: Path) -> int:
        """Ingest Markdown knowledge pages from wiki/ into LanceDB for instant retrieval."""
        if not wiki_dir.exists():
            return 0

        pending_texts: list[str] = []
        pending_metas: list[dict] = []
        pending_ids: list[str] = []

        for md_file in sorted(wiki_dir.rglob("*.md")):
            if md_file.name in {"log.md", "index.md", "output-index.md", "kanban-board.md", "dashboard.md"}:
                continue
            try:
                content = md_file.read_text(encoding="utf-8", errors="ignore").strip()
            except OSError:
                continue
            if len(content) < 40:
                continue

            rel_path = md_file.relative_to(wiki_dir).as_posix()
            category = md_file.parent.name if md_file.parent != wiki_dir else "general"
            text_chunks = split_text(content)
            for idx, chunk_str in enumerate(text_chunks):
                cid = make_chunk_id(f"wiki/{rel_path}", idx)
                pending_ids.append(cid)
                pending_texts.append(chunk_str)
                pending_metas.append(
                    {
                        "source_file": f"wiki/{rel_path}",
                        "persona": "universal",
                        "product_name": md_file.stem,
                        "category": category,
                        "archetype": "universal",
                        "domain": "general",
                        "is_final": "true",
                        "chunk_index": str(idx),
                    }
                )

        if not pending_texts:
            return 0

        embeddings = self.embedder.embed_documents(pending_texts)
        records = [
            {
                "id": pending_ids[i],
                "embedding": embeddings[i],
                "document": pending_texts[i],
                "metadata": pending_metas[i],
            }
            for i in range(len(pending_texts))
        ]
        return self.store.upsert_chunks(records)

    def retrieve(
        self,
        query: str,
        top_k: int = DEFAULT_TOP_K,
        persona: str | None = None,
        category: str | None = None,
        is_final_only: bool = False,
        exclude_revisions: bool = False,
        auto_seed_wiki: bool = True,
    ) -> list[RetrievedChunk]:
        if auto_seed_wiki:
            self.ensure_wiki_indexed()

        query_embedding = self.embedder.embed_query(query)

        conditions = []
        if persona:
            conditions.append({"persona": persona})
        if category:
            conditions.append({"category": category})
        if is_final_only:
            conditions.append({"is_final": "true"})
        where = (
            {"$and": conditions}
            if len(conditions) > 1
            else (conditions[0] if len(conditions) == 1 else None)
        )

        fetch_k = top_k * 3 if (persona or category) else top_k * 2
        results = self.store.query(
            query_embedding,
            top_k=fetch_k,
            where=where,
            query_text=query,
        )

        # Fallback without strict category filter if filtered query returned 0 chunks
        ids = results.get("ids", [[]])[0]
        if not ids and where is not None:
            results = self.store.query(
                query_embedding,
                top_k=fetch_k,
                where=None,
                query_text=query,
            )
            ids = results.get("ids", [[]])[0]

        distances = results.get("distances", [[]])[0]
        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]

        chunks: list[RetrievedChunk] = []
        for i, _chunk_id in enumerate(ids):
            meta = metadatas[i]
            distance = distances[i]
            similarity = 1.0 - (distance / 2.0)

            chunks.append(
                RetrievedChunk(
                    score=round(similarity, 4),
                    document=documents[i],
                    source_file=meta.get("source_file", ""),
                    persona=meta.get("persona", ""),
                    product_name=meta.get("product_name", ""),
                    category=meta.get("category", ""),
                    is_final=meta.get("is_final", "false") == "true",
                    chunk_index=meta.get("chunk_index", "0"),
                    archetype=meta.get("archetype", ""),
                    domain=meta.get("domain", ""),
                )
            )

        chunks = _deduplicate_by_source(chunks)
        chunks = _boost_finals(chunks)
        if exclude_revisions:
            chunks = _exclude_revisions(chunks)

        return chunks[:top_k]


def _deduplicate_by_source(chunks: list[RetrievedChunk], max_per_source: int = 2) -> list[RetrievedChunk]:
    seen: dict[str, int] = {}
    result = []
    for c in chunks:
        count = seen.get(c.source_file, 0)
        if count < max_per_source:
            result.append(c)
            seen[c.source_file] = count + 1
    return result


def _boost_finals(chunks: list[RetrievedChunk], boost: float = 0.02) -> list[RetrievedChunk]:
    for c in chunks:
        if c.is_final:
            c.score = round(min(c.score + boost, 1.0), 4)
    chunks.sort(key=lambda c: c.score, reverse=True)
    return chunks


def _exclude_revisions(chunks: list[RetrievedChunk]) -> list[RetrievedChunk]:
    non_revision_products = {c.product_name for c in chunks if not c.is_revision()}
    if not non_revision_products:
        return chunks
    return [c for c in chunks if c.product_name not in non_revision_products or not c.is_revision()]
