"""Measure soul, rules, and native rune-list tokens for the eval models.

Writes the counts into evals/prompt-tokens.html so the page opens as a file.
GPT counts use tiktoken o200k_base. Gemini counts use the countTokens API.
Gemini 4 Hydrogen reports 34 tokens for empty text; that baseline is subtracted.
"""

import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import tiktoken

from gandalf.native import found, inputs, tool

PAGE = Path(__file__).resolve().parent / "prompt-tokens.html"
DATA = '<script type="application/json" id="prompt-data">'
GPT = tiktoken.get_encoding("o200k_base")
GEMINI = ("gemini-3.7-flash", "gemini-4-hydrogen", "gemini-3.1-pro-preview")


def gpt_tokens(text: str) -> int:
    return len(GPT.encode(text))


def gemini_tokens(model: str, text: str) -> int:
    key = os.environ["GEMINI_API_KEY"]
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:countTokens?key={key}"
    body = json.dumps({"contents": [{"parts": [{"text": text}]}]}).encode()
    for attempt in range(6):
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return int(json.loads(resp.read()).get("totalTokens") or 0)
        except urllib.error.HTTPError as problem:
            if problem.code in {429, 500, 503} and attempt < 5:
                time.sleep(1.5 * (attempt + 1))
                continue
            raise
    raise RuntimeError(f"no count for {model}")


def counts(text: str, hydrogen_base: int) -> dict[str, int]:
    found_counts = {"gpt-5.4": gpt_tokens(text), "gpt-6.2-sol": gpt_tokens(text)}
    for model in GEMINI:
        raw = gemini_tokens(model, text)
        found_counts[model] = raw - hydrogen_base if model == "gemini-4-hydrogen" else raw
    return found_counts


def needs(schema: dict) -> str:
    kinds = {name: spec.get("type", "string") for name, spec in schema.get("properties", {}).items()}
    return ", ".join(name if kind == "string" else f"{name}: {kind}" for name, kind in kinds.items())


def main() -> None:
    hydrogen_base = gemini_tokens("gemini-4-hydrogen", "")
    soul = (ROOT / "src/gandalf/agent/soul.md").read_text()
    rules = (ROOT / "src/gandalf/agent/prompt.md").read_text()
    system = f"{soul}\n---\n\n{rules}"
    runes = []
    for app, works in sorted(found().items()):
        for name, work in sorted(works.items()):
            spec = tool(work)
            names = list(inputs(work))
            compact = f"- {app}.{name}({', '.join(names)})"
            full = f"- {app}.{name}({needs(spec.input_schema)}): {spec.description}"
            runes.append({
                "app": app,
                "name": name,
                "id": f"{app}.{name}",
                "kind": work.kind,
                "inputs": names,
                "description": spec.description,
                "compact": compact,
                "full": full,
            })

    compact_list = "\n".join(rune["compact"] for rune in runes)
    full_list = "\n".join(rune["full"] for rune in runes)
    print(f"counting {len(runes)} runes", flush=True)

    data = {
        "measured": date.today().isoformat(),
        "hydrogen_base": hydrogen_base,
        "models": [
            {"id": "gpt-5.4", "label": "GPT 5.4", "method": "tiktoken o200k_base"},
            {"id": "gpt-6.2-sol", "label": "GPT 6.2 Sol", "method": "tiktoken o200k_base"},
            {"id": "gemini-3.7-flash", "label": "Gemini 3.7 Flash", "method": "Gemini countTokens"},
            {"id": "gemini-4-hydrogen", "label": "Gemini 4 Hydrogen",
             "method": f"Gemini countTokens minus {hydrogen_base}, the empty-text baseline"},
            {"id": "gemini-3.1-pro-preview", "label": "Gemini 3.1 Pro", "method": "Gemini countTokens"},
        ],
        "soul": {"text": soul, "chars": len(soul), "tokens": counts(soul, hydrogen_base)},
        "rules": {"text": rules, "chars": len(rules), "tokens": counts(rules, hydrogen_base)},
        "system": {"text": system, "chars": len(system), "tokens": counts(system, hydrogen_base)},
        "formats": {},
        "runes": [],
    }
    for key, text in (("compact", compact_list), ("full", full_list)):
        data["formats"][key] = {"text": text, "chars": len(text), "tokens": counts(text, hydrogen_base)}

    for i, rune in enumerate(runes, 1):
        data["runes"].append({
            **rune,
            "tokens": {
                "compact": counts(rune["compact"], hydrogen_base),
                "full": counts(rune["full"], hydrogen_base),
            },
        })
        if i % 10 == 0:
            print(f"  {i}/{len(runes)}", flush=True)

    html = PAGE.read_text()
    start = html.index(DATA) + len(DATA)
    end = html.index("</script>", start)
    payload = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    PAGE.write_text(html[:start] + payload + html[end:])
    print("wrote", PAGE)


if __name__ == "__main__":
    main()
