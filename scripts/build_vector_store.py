#!/usr/bin/env python3
"""Build a ChromaDB vector store from data/chunks.jsonl.

This script:
- reads `data/chunks.jsonl`
- uses `sentence-transformers` model `all-MiniLM-L6-v2` to compute embeddings
- stores embeddings in ChromaDB persisted to `chroma_db`
- keeps `source` and `chunk_index` metadata
- prints how many chunks were added
"""
from __future__ import annotations

import json
import sys

from pathlib import Path
from typing import List, Dict, Any
import argparse

from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings


def load_chunks(path: Path) -> List[Dict[str, Any]]:
    chunks: List[Dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for lineno, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError as e:
                print(f"Skipping invalid JSON on line {lineno}: {e}", file=sys.stderr)
                continue

            # Best-effort extraction of fields
            text = obj.get("text") or obj.get("content") or obj.get("chunk") or ""
            source = obj.get("source") or obj.get("source_id") or obj.get("filename")
            chunk_index = obj.get("chunk_index") if "chunk_index" in obj else obj.get("index")

            chunks.append({
                "text": text,
                "source": source,
                "chunk_index": chunk_index,
            })

    return chunks


def build_and_persist(chunks: List[Dict[str, Any]], persist_dir: Path) -> int:
    texts = [c["text"] for c in chunks]
    if not texts:
        return 0

    # Create stable unique IDs for each chunk
    ids: List[str] = []
    for i, c in enumerate(chunks):
        src = c.get("source") or "unknown"
        idx = c.get("chunk_index")
        if idx is None:
            uid = f"{src}::{i}"
        else:
            uid = f"{src}::{idx}"
        # ensure string
        ids.append(str(uid))

    metadatas = [{"source": c.get("source"), "chunk_index": c.get("chunk_index")} for c in chunks]

    print("Loading embedding model 'all-MiniLM-L6-v2'...")
    model = SentenceTransformer("all-MiniLM-L6-v2")

    print(f"Embedding {len(texts)} texts...")
    embeddings = model.encode(texts, show_progress_bar=True, batch_size=64, convert_to_numpy=True)
    # Convert to plain python lists for ChromaDB
    embeddings = embeddings.tolist()

    persist_dir.mkdir(parents=True, exist_ok=True)

    client = chromadb.Client(Settings(chroma_db_impl="duckdb+parquet", persist_directory=str(persist_dir)))
    collection = client.get_or_create_collection(name="documents")

    collection.add(ids=ids, embeddings=embeddings, metadatas=metadatas, documents=texts)

    # Persist (safe to call; some client implementations no-op)
    try:
        client.persist()
    except Exception:
        pass

    return len(texts)


def retrieve_top_k(question: str, persist_dir: Path, top_k: int = 5) -> List[Dict[str, Any]]:
    """Return the top_k most relevant chunks for `question`.

    Each returned item is a dict with keys: `id`, `text`, `source`, `chunk_index`, `distance`.
    """
    # Load model
    model = SentenceTransformer("all-MiniLM-L6-v2")
    embedding = model.encode([question], convert_to_numpy=True)[0].tolist()

    client = chromadb.Client(Settings(chroma_db_impl="duckdb+parquet", persist_directory=str(persist_dir)))
    collection = client.get_or_create_collection(name="documents")

    # Query by embedding
    results = collection.query(
        query_embeddings=[embedding],
        n_results=top_k,
        include=["documents", "metadatas", "distances", "ids"],
    )

    answers: List[Dict[str, Any]] = []
    # Results are batched by query; we queried a single question so index 0
    docs = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]
    ids = results.get("ids", [[]])[0]

    for i in range(len(docs)):
        md = metadatas[i] if i < len(metadatas) else {}
        answers.append({
            "id": ids[i] if i < len(ids) else None,
            "text": docs[i],
            "source": md.get("source"),
            "chunk_index": md.get("chunk_index"),
            "distance": distances[i] if i < len(distances) else None,
        })

    return answers


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    chunks_path = root / "data" / "chunks.jsonl"

    if not chunks_path.exists():
        print(f"Chunks file not found: {chunks_path}", file=sys.stderr)
        sys.exit(1)

    chunks = load_chunks(chunks_path)
    if not chunks:
        print("No valid chunks found in file.", file=sys.stderr)
        sys.exit(1)

    parser = argparse.ArgumentParser(description="Build or query ChromaDB vector store")
    parser.add_argument("--query", "-q", help="If provided, run a retrieval for this question and print top results")
    parser.add_argument("--persist-dir", default=str(root / "chroma_db"), help="ChromaDB persist directory")
    parser.add_argument("--top-k", type=int, default=5, help="Number of results to return for queries")
    args = parser.parse_args()

    persist_dir = Path(args.persist_dir)

    # Build DB (safe to call even if it already exists)
    added = build_and_persist(chunks, persist_dir)
    print(f"Added {added} chunks to ChromaDB at {persist_dir}")

    if args.query:
        print(f"\nQuery: {args.query}\n--- retrieving top {args.top_k} ---\n")
        hits = retrieve_top_k(args.query, persist_dir, top_k=args.top_k)
        for i, h in enumerate(hits, start=1):
            print(f"Result {i}: (id={h.get('id')}) source={h.get('source')} chunk_index={h.get('chunk_index')} distance={h.get('distance')}")
            print(h.get("text")[:1000])
            print("---")


if __name__ == "__main__":
    main()
