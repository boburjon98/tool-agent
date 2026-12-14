"""Tiny tool-calling agent loop (offline heuristic + optional OpenAI)."""

from __future__ import annotations

import ast
import json
import operator
import os
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
}


def safe_calc(expr: str) -> str:
    node = ast.parse(expr, mode="eval")

    def _eval(n):
        if isinstance(n, ast.Expression):
            return _eval(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.UnaryOp) and type(n.op) in OPS:
            return OPS[type(n.op)](_eval(n.operand))
        if isinstance(n, ast.BinOp) and type(n.op) in OPS:
            return OPS[type(n.op)](_eval(n.left), _eval(n.right))
        raise ValueError("unsupported expression")

    return str(_eval(node))


def tool_now(_: str = "") -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def tool_wiki_snip(topic: str) -> str:
    path = Path(__file__).parent / "pages" / f"{topic.strip().lower()}.txt"
    if not path.exists():
        return f"no local page for '{topic}'"
    return path.read_text(encoding="utf-8").strip().split("\n\n")[0]


TOOLS = {
    "calc": safe_calc,
    "now": tool_now,
    "wiki_snip": tool_wiki_snip,
}


def heuristic_plan(question: str) -> tuple[str, str] | None:
    q = question.lower()
    if re.search(r"[\d\s\+\-\*/\^\(\)]+$", question.strip()) or "calc" in q or "*" in q or "+" in q:
        expr = re.findall(r"[\d\.\+\-\*/\^\(\) ]+", question)
        if expr:
            return "calc", expr[-1].strip()
    if "time" in q or "utc" in q:
        return "now", ""
    m = re.search(r"(?:about|who is|what is)\s+([a-z0-9_\- ]+)", q)
    if m:
        return "wiki_snip", m.group(1).strip()
    return None


def llm_plan(question: str) -> tuple[str, str] | None:
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        return None
    schema = (
        "Reply ONLY with JSON: {\"tool\": \"calc|now|wiki_snip|none\", \"arg\": \"...\"}."
    )
    body = json.dumps(
        {
            "model": "gpt-4o-mini",
            "messages": [
                {"role": "system", "content": schema},
                {"role": "user", "content": question},
            ],
        }
    ).encode()
    req = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=body,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        raw = resp.read().decode()
    m = re.search(r'"content"\s*:\s*"(.*?)"\s*(?:,|})', raw, re.S)
    if not m:
        return None
    content = bytes(m.group(1), "utf-8").decode("unicode_escape")
    data = json.loads(content)
    tool = data.get("tool", "none")
    if tool == "none" or tool not in TOOLS:
        return None
    return tool, str(data.get("arg", ""))


def run(question: str) -> None:
    print(f"Q: {question}")
    plan = llm_plan(question) or heuristic_plan(question)
    if not plan:
        print("A: (no tool picked) " + question)
        return
    tool, arg = plan
    print(f"→ tool={tool} arg={arg!r}")
    result = TOOLS[tool](arg)
    print(f"→ observe: {result}")
    print(f"A: {result}")


if __name__ == "__main__":
    run(" ".join(sys.argv[1:]) or "what is 17*19?")
