#!/usr/bin/env python3
"""
query.py

Exposes ask(question: str, documents: Optional[List[Dict]] = None) -> dict

This module calls the Groq LLM with a strict system message requiring
grounded JSON output, then programmatically validates that the returned
JSON is correctly formed and that every evidence span appears verbatim
in the provided documents. On any validation failure it returns the exact
failure JSON required by the spec.
"""

from __future__ import annotations

import os
import json
from typing import Optional, List, Dict, Any
from dotenv import load_dotenv

# Groq SDK
from groq import Groq

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Exact failure response mandated by the spec
_FAILURE_RESPONSE: Dict[str, Any] = {"answer": "I don't have enough information on that.", "sources": [], "evidence": []}

SYSTEM_MESSAGE = """You are a grounded assistant. You MUST follow these rules exactly:

1) Output format: produce exactly one JSON object and nothing else (no preamble, no trailing text).
2) The JSON object MUST have exactly three keys: "answer", "sources", and "evidence".
   - "answer": a string with the assistant's concise answer.
   - "sources": a list of source names (strings). This list must equal the unique set of sources referenced in "evidence".
   - "evidence": a list of objects, each with exactly two keys:
       - "source": string (must match a Source in the DOCUMENTS block exactly)
       - "span": string (a verbatim excerpt that appears in the matching DOCUMENTS content)
3) For any question you cannot fully ground using the provided DOCUMENTS, output the exact JSON:
   {"answer":"I don't have enough information on that.","sources":[],"evidence":[]}
4) Do NOT output anything other than the single JSON object above.
5) When providing spans in "evidence", ensure they appear verbatim in the corresponding document content.
"""


def _build_documents_block(documents: List[Dict[str, str]]) -> str:
    parts = ["DOCUMENTS:"]
    for doc in documents:
        source = doc.get("source", "")
        content = doc.get("content", "")
        parts.append("---")
        parts.append(f"Source: {source}")
        parts.append("Content:")
        parts.append(f"{content}")
    parts.append("---")
    return "\n".join(parts) + "\n"


def _extract_text_from_response(resp: Any) -> Optional[str]:
    # Best-effort extraction from various SDK response shapes
    try:
        if isinstance(resp, dict):
            if "choices" in resp and isinstance(resp["choices"], list) and resp["choices"]:
                first = resp["choices"][0]
                if isinstance(first, dict):
                    msg = first.get("message")
                    if isinstance(msg, dict):
                        content = msg.get("content")
                        if isinstance(content, str):
                            return content
                    txt = first.get("text")
                    if isinstance(txt, str):
                        return txt
            if "output_text" in resp and isinstance(resp["output_text"], str):
                return resp["output_text"]
            if "output" in resp and isinstance(resp["output"], list) and resp["output"]:
                # join text pieces
                texts = []
                for item in resp["output"]:
                    if isinstance(item, dict):
                        if "content" in item and isinstance(item["content"], list):
                            for c in item["content"]:
                                if isinstance(c, dict) and "text" in c:
                                    texts.append(c["text"])
                        elif "text" in item and isinstance(item["text"], str):
                            texts.append(item["text"])
                if texts:
                    return "\n".join(texts)
    except Exception:
        pass

    # Try attribute access
    try:
        choices = getattr(resp, "choices", None)
        if choices:
            first = choices[0]
            message = getattr(first, "message", None)
            if message:
                content = getattr(message, "content", None)
                if isinstance(content, str):
                    return content
        output_text = getattr(resp, "output_text", None)
        if isinstance(output_text, str):
            return output_text
    except Exception:
        pass

    return None


def ask(question: str, documents: Optional[List[Dict[str, str]]] = None) -> dict:
    """Ask a question grounded in `documents` and return a validated JSON-like dict.

    documents: list of {'source': str, 'content': str}
    """
    if documents is None:
        return _FAILURE_RESPONSE

    if not isinstance(documents, list) or any("source" not in d or "content" not in d for d in documents):
        return _FAILURE_RESPONSE

    documents_block = _build_documents_block(documents)
    user_prompt = (
        f"{documents_block}\nTASK: Answer the single question below using ONLY the provided DOCUMENTS. Output exactly one JSON object and nothing else.\n\n"
        f"Question: {question}\n\nIf you cannot answer using only the provided DOCUMENTS, output exactly: {{\"answer\":\"I don't have enough information on that.\",\"sources\":[],\"evidence\":[]}}"
    )

    messages = [
        {"role": "system", "content": SYSTEM_MESSAGE},
        {"role": "user", "content": user_prompt},
    ]

    if not GROQ_API_KEY:
        return _FAILURE_RESPONSE

    client = Groq(api_key=GROQ_API_KEY)

    try:
        response = None
        try:
            response = client.chat.create(model="groq-1", messages=messages, max_tokens=1500)
        except Exception:
            try:
                response = client.responses.create(model="groq-1", input=messages)
            except Exception:
                response = client.create(messages=messages, model="groq-1")
    except Exception:
        return _FAILURE_RESPONSE

    text = _extract_text_from_response(response)
    if not text or not isinstance(text, str):
        return _FAILURE_RESPONSE

    text_stripped = text.strip()
    try:
        first_brace = text_stripped.find("{")
        last_brace = text_stripped.rfind("}")
        if first_brace == -1 or last_brace == -1 or last_brace < first_brace:
            return _FAILURE_RESPONSE
        json_text = text_stripped[first_brace : last_brace + 1]
        parsed = json.loads(json_text)
    except Exception:
        return _FAILURE_RESPONSE

    if not isinstance(parsed, dict):
        return _FAILURE_RESPONSE

    expected_keys = {"answer", "sources", "evidence"}
    if set(parsed.keys()) != expected_keys:
        return _FAILURE_RESPONSE

    if not isinstance(parsed["answer"], str):
        return _FAILURE_RESPONSE
    if not isinstance(parsed["sources"], list) or not all(isinstance(s, str) for s in parsed["sources"]):
        return _FAILURE_RESPONSE
    if not isinstance(parsed["evidence"], list):
        return _FAILURE_RESPONSE

    doc_map = {d["source"]: d["content"] for d in documents}

    evidence_items = parsed["evidence"]
    evidence_sources: List[str] = []
    for item in evidence_items:
        if not isinstance(item, dict):
            return _FAILURE_RESPONSE
        if set(item.keys()) != {"source", "span"}:
            return _FAILURE_RESPONSE
        src = item["source"]
        span = item["span"]
        if not isinstance(src, str) or not isinstance(span, str):
            return _FAILURE_RESPONSE
        if src not in doc_map:
            return _FAILURE_RESPONSE
        if span not in doc_map[src]:
            return _FAILURE_RESPONSE
        evidence_sources.append(src)

    sources_list = parsed["sources"]
    if len(sources_list) != len(set(sources_list)):
        return _FAILURE_RESPONSE
    if set(sources_list) != set(evidence_sources):
        return _FAILURE_RESPONSE

    return parsed
