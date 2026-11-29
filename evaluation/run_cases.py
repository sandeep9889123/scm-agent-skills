#!/usr/bin/env python3
"""Export case prompts for manual runs, or run them against any OpenAI-compatible chat endpoint.

Free option: a local model through Ollama (https://ollama.com) exposes an OpenAI-compatible endpoint at
http://localhost:11434/v1, so the whole loop runs on your machine at no cost. Any other compatible endpoint
works too (set SCM_EVAL_API_KEY if it needs a key). Nothing is sent anywhere unless you pass --endpoint.

The skill's SKILL.md is sent as the system message, simulating an installed skill.

Usage:
  python evaluation/run_cases.py --export evaluation/prompts [--skill spend-analysis]
  python evaluation/run_cases.py --endpoint http://localhost:11434/v1 --model llama3.1 --out evaluation/answers
  python evaluation/grade.py --answers-dir evaluation/answers
"""
import argparse
import json
import os
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from grade import ROOT, grade, load_cases  # noqa: E402


def skill_md(case):
    return (ROOT / Path(case["file"]).parent.parent / "SKILL.md").read_text(encoding="utf-8")


def call(endpoint, model, system, user, timeout=300):
    body = json.dumps({"model": model, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
                       "temperature": 0}).encode()
    req = urllib.request.Request(endpoint.rstrip("/") + "/chat/completions", data=body, headers={"Content-Type": "application/json"})
    key = os.environ.get("SCM_EVAL_API_KEY")
    if key:
        req.add_header("Authorization", f"Bearer {key}")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())["choices"][0]["message"]["content"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--skill")
    ap.add_argument("--export")
    ap.add_argument("--endpoint")
    ap.add_argument("--model")
    ap.add_argument("--out", default="evaluation/answers")
    a = ap.parse_args()
    cases = {k: v for k, v in load_cases().items() if not a.skill or v["skill"] == a.skill}
    if a.export:
        d = Path(a.export)
        d.mkdir(parents=True, exist_ok=True)
        for cid, c in cases.items():
            (d / f"{cid}.md").write_text(c["prompt"] + "\n", encoding="utf-8")
        print(f"wrote {len(cases)} prompts to {d}. Save each answer as <case-id>.md, then run grade.py --answers-dir.")
        return
    if not (a.endpoint and a.model):
        ap.error("use --export DIR, or --endpoint URL --model NAME")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    passed = 0
    for cid, c in cases.items():
        answer = call(a.endpoint, a.model, skill_md(c), c["prompt"])
        (out / f"{cid}.md").write_text(answer, encoding="utf-8")
        r = grade(c, answer)
        passed += r["pass"]
        print(f"{'PASS' if r['pass'] else 'FAIL'} {cid} ({r['passed']}/{r['total']})")
    print(f"{passed} of {len(cases)} passed with {a.model}")


if __name__ == "__main__":
    main()
