#!/usr/bin/env python3
"""
Run basic tests for query.ask() by mocking the Groq client.

This script creates three fake model responses and verifies that `ask`
accepts valid grounded outputs and rejects outputs with invalid evidence.
"""
from __future__ import annotations

import os
import json
import sys
from typing import List, Dict, Any

import types
import sys

# Provide fake modules for 'dotenv' and 'groq' so importing `query` in the test
# environment doesn't require those packages to be installed. We'll monkeypatch
# `query.Groq` after importing.
fake_dotenv = types.ModuleType("dotenv")
def _noop_load_dotenv():
    return None
fake_dotenv.load_dotenv = _noop_load_dotenv
sys.modules["dotenv"] = fake_dotenv

fake_groq = types.ModuleType("groq")
class _DummyGroq:
    def __init__(self, api_key=None):
        pass
fake_groq.Groq = _DummyGroq
sys.modules["groq"] = fake_groq

import query


class FakeChat:
    def __init__(self, resp_text: str):
        self._resp = {"output_text": resp_text}

    def create(self, *args, **kwargs):
        return self._resp


class FakeGroq:
    def __init__(self, api_key: str, resp_texts: List[str]):
        self._resp_texts = resp_texts

    @property
    def chat(self):
        # pop next response
        if not self._resp_texts:
            return FakeChat("{}")
        return FakeChat(self._resp_texts.pop(0))


def run_tests():
    # Sample documents
    documents = [
        {"source": "doc1.txt", "content": "Alice was born in 1990. She loves hiking."},
        {"source": "cap.txt", "content": "Paris is the capital of France."},
        {"source": "landmark.txt", "content": "The Eiffel Tower is located in Paris."},
    ]

    # Test 1: single-doc answerable
    resp1 = json.dumps({
        "answer": "1990",
        "sources": ["doc1.txt"],
        "evidence": [{"source": "doc1.txt", "span": "Alice was born in 1990."}],
    })

    # Test 2: multi-doc synthesis
    resp2 = json.dumps({
        "answer": "Paris; the Eiffel Tower",
        "sources": ["cap.txt", "landmark.txt"],
        "evidence": [
            {"source": "cap.txt", "span": "Paris is the capital of France."},
            {"source": "landmark.txt", "span": "The Eiffel Tower is located in Paris."},
        ],
    })

    # Test 3: model returns evidence that is NOT present in provided documents -> must fail
    resp3 = json.dumps({
        "answer": "1985",
        "sources": ["doc1.txt"],
        "evidence": [{"source": "doc1.txt", "span": "Bob was born in 1985."}],
    })

    # Patch query.Groq to our FakeGroq that returns the above responses in order
    # We assign a factory that ignores api_key and returns FakeGroq with resp_texts queue
    responses = [resp1, resp2, resp3]

    def groq_factory(api_key: str):
        return FakeGroq(api_key, responses)

    # Monkeypatch
    query.Groq = groq_factory

    # Ensure an API key is present so ask() proceeds
    os.environ["GROQ_API_KEY"] = "test-key"
    query.GROQ_API_KEY = "test-key"

    # Run test 1
    out1 = query.ask("When was Alice born?", documents=documents)
    expected1 = json.loads(resp1)
    if out1 != expected1:
        print("Test 1 failed.\nExpected:\n", json.dumps(expected1, indent=2), "\nGot:\n", json.dumps(out1, indent=2))
        return 1

    print("Test 1 passed")

    # Run test 2
    out2 = query.ask("What is the capital of France and a landmark there?", documents=documents)
    expected2 = json.loads(resp2)
    if out2 != expected2:
        print("Test 2 failed.\nExpected:\n", json.dumps(expected2, indent=2), "\nGot:\n", json.dumps(out2, indent=2))
        return 1

    print("Test 2 passed")

    # Run test 3 (should fail and return the exact failure JSON)
    out3 = query.ask("When was Bob born?", documents=documents)
    if out3 != query._FAILURE_RESPONSE:
        print("Test 3 failed (expected failure response).\nGot:\n", json.dumps(out3, indent=2))
        return 1

    print("Test 3 passed (grounding failure correctly detected)")
    return 0


if __name__ == "__main__":
    sys.exit(run_tests())
