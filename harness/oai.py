"""One OpenAI API call with no tools: prompt on stdin, answer on stdout. Billed to OPENAI_API_KEY, never to a ChatGPT
plan (it does not use the codex CLI or its login). Each call's token usage is appended to runs/openai-usage.jsonl.

    echo "Say hi" | python3 harness/oai.py --model gpt-6.2-astra
"""

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

USAGE_LOG = Path(__file__).resolve().parents[1] / "runs" / "openai-usage.jsonl"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--effort", default="medium", help="reasoning effort")
    ap.add_argument("--tag", default="", help="written to the usage log")
    ap.add_argument("--json", action="store_true", help="print dsh-style events (final text, then usage) for evolve.py")
    args = ap.parse_args()
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        sys.exit("OPENAI_API_KEY is not set")
    body = {"model": args.model, "input": sys.stdin.read(), "reasoning": {"effort": args.effort}}
    req = urllib.request.Request("https://api.openai.com/v1/responses", data=json.dumps(body).encode(),
                                 headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=900) as resp:
                data = json.load(resp)
            break
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:400]
            if e.code in (429, 500, 502, 503) and attempt < 3:
                time.sleep(10 * (attempt + 1))
                continue
            sys.exit(f"OpenAI API {e.code}: {msg}")
    text = "".join(c.get("text", "") for item in data.get("output", []) if item.get("type") == "message"
                   for c in item.get("content", []))
    u = data.get("usage", {})
    row = {"t": int(time.time()), "model": args.model, "tag": args.tag, "input": u.get("input_tokens", 0),
           "cached": (u.get("input_tokens_details") or {}).get("cached_tokens", 0),
           "output": u.get("output_tokens", 0),
           "reasoning": (u.get("output_tokens_details") or {}).get("reasoning_tokens", 0)}
    USAGE_LOG.parent.mkdir(exist_ok=True)
    with USAGE_LOG.open("a") as f:
        f.write(json.dumps(row) + "\n")
    if args.json:
        print(json.dumps({"type": "final", "text": text}))
        print(json.dumps({"type": "status", "usage": {"inputTokens": row["input"], "outputTokens": row["output"]}}))
    else:
        print(text)


if __name__ == "__main__":
    main()
