"""Ingest documents (local files or URLs), clean text, and chunk into character-sized
chunks with overlap. Saves chunks as JSONL with source metadata.

Usage examples:
  python scripts/ingest_and_chunk.py https://example.com page.txt --output data/chunks.jsonl
  python scripts/ingest_and_chunk.py --manifest inputs.txt --output data/chunks.jsonl

The script supports reading from URLs (http/https) and local text/markdown/html files.
For PDF support, extend the loader with a pdf library (not included by default).
"""
"""Ingest documents, clean text, and chunk into character-sized chunks with overlap."""


import argparse
import json
import re
from pathlib import Path
from typing import Iterable, List, Dict

import requests
from bs4 import BeautifulSoup
from tqdm import tqdm


def is_url(s: str) -> bool:
    return s.startswith("http://") or s.startswith("https://")


def load_text_from_url(url: str) -> str:
    headers = {"User-Agent": "Mozilla/5.0"}
    resp = requests.get(url, timeout=20, headers=headers)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")

    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()

    return soup.get_text("\n")


def load_text_from_file(path: Path) -> str:
    if not path.exists():
        raise FileNotFoundError(path)

    text = path.read_text(encoding="utf-8", errors="ignore")

    if path.suffix.lower() in (".html", ".htm"):
        soup = BeautifulSoup(text, "html.parser")
        return soup.get_text("\n")

    return text


def clean_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"<[^>]+>", "", text)

    lines = [line.strip() for line in text.splitlines()]
    lines = [line for line in lines if line]

    text = "\n".join(lines)
    text = re.sub(r"[ \t]{2,}", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def chunk_text(text: str, chunk_size: int = 800, overlap: int = 150) -> List[Dict]:
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0")

    if overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")

    chunks: List[Dict] = []
    start = 0
    chunk_index = 0
    text_length = len(text)

    while start < text_length:
        end = min(start + chunk_size, text_length)
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(
                {
                    "chunk_index": chunk_index,
                    "char_start": start,
                    "char_end": end,
                    "text": chunk,
                }
            )
            chunk_index += 1

        if end == text_length:
            break

        start += chunk_size - overlap

    return chunks


def ingest_sources(
    sources: Iterable[str], chunk_size: int = 800, overlap: int = 150
) -> List[Dict]:
    all_chunks: List[Dict] = []

    for source in tqdm(list(sources), desc="Ingesting sources"):
        try:
            if is_url(source):
                raw_text = load_text_from_url(source)
            else:
                raw_text = load_text_from_file(Path(source))

            cleaned_text = clean_text(raw_text)

            if not cleaned_text:
                print(f"Warning: no text extracted from {source}")
                continue

            chunks = chunk_text(cleaned_text, chunk_size=chunk_size, overlap=overlap)

            for chunk in chunks:
                chunk["source"] = source

            all_chunks.extend(chunks)

        except Exception as error:
            print(f"Warning: failed to load {source}: {error}")

    return all_chunks


def save_chunks_jsonl(chunks: Iterable[Dict], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        for chunk in chunks:
            file.write(json.dumps(chunk, ensure_ascii=False) + "\n")


def parse_manifest(path: Path) -> List[str]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    lines = [line.strip() for line in text.splitlines()]
    return [line for line in lines if line and not line.startswith("#")]


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest and chunk documents.")
    parser.add_argument("inputs", nargs="*", help="URLs or local file paths")
    parser.add_argument("--manifest", type=str, help="File containing source list")
    parser.add_argument("--output", type=str, default="data/chunks.jsonl")
    parser.add_argument("--chunk-size", type=int, default=800)
    parser.add_argument("--overlap", type=int, default=150)

    args = parser.parse_args()

    sources: List[str] = []

    if args.manifest:
        sources.extend(parse_manifest(Path(args.manifest)))

    sources.extend(args.inputs)

    if not sources:
        parser.error("No input sources provided.")

    chunks = ingest_sources(
        sources=sources,
        chunk_size=args.chunk_size,
        overlap=args.overlap,
    )

    save_chunks_jsonl(chunks, Path(args.output))
    print(f"Saved {len(chunks)} chunks to {args.output}")


if __name__ == "__main__":
    main()