#!/usr/bin/env python3
"""
Minimal Gradio app demonstrating `ask` usage.

UI:
- Textbox for `question`
- TextArea for optional `documents` JSON (list of {"source":..., "content":...})
- Submit -> calls `ask(question, documents=parsed_documents)`

Note: For demo purposes, this app accepts a JSON list of documents in the UI.
In production, `documents` may be retrieved programmatically and passed directly to `ask`.
"""

from __future__ import annotations

import json
import gradio as gr
from typing import Optional, List, Dict, Any

from query import ask


def _safe_parse_documents(text: str) -> Optional[List[Dict[str, str]]]:
    if not text or not text.strip():
        return None
    try:
        parsed = json.loads(text)
        if not isinstance(parsed, list):
            return None
        for item in parsed:
            if not isinstance(item, dict) or "source" not in item or "content" not in item:
                return None
        return parsed
    except Exception:
        return None


def handle_query(question: str, documents_text: str) -> str:
    docs = _safe_parse_documents(documents_text)
    result = ask(question, documents=docs)
    return json.dumps(result, indent=2, ensure_ascii=False)


def main():
    with gr.Blocks() as demo:
        gr.Markdown("### Grounded QA demo — provide documents as JSON list and ask a question")
        question_in = gr.Textbox(label="Question", lines=2, placeholder="Enter a question...")
        docs_in = gr.TextArea(label="Documents (JSON list)", lines=8, placeholder='[{"source":"doc1.txt","content":"..."}]')
        submit = gr.Button("Ask")
        output = gr.Textbox(label="Result (JSON)", lines=10)

        submit.click(fn=handle_query, inputs=[question_in, docs_in], outputs=[output])

    demo.launch(server_name="0.0.0.0", server_port=7860)


if __name__ == "__main__":
    main()
