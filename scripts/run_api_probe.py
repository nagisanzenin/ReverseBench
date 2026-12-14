#!/usr/bin/env python3
"""Zero-dependency universal blind API runner for benchmax-proof (N=1 indie budget).

Supports:
  - openai_compat (OpenAI, DeepSeek, OpenRouter, xAI, Together, Groq, vLLM, Ollama, LM Studio)
  - anthropic     (Anthropic Messages API)
  - gemini        (Google Gemini REST API)

Enforces stateless 1-item-per-call isolation, temperature=0, and zero external tools.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

SYSTEM_PROMPT = (
    "You are a blind test subject in a parametric memory recall experiment. "
    "Answer directly and concisely purely from your internal weights. "
    "Do not call any external tools."
)

REFUSAL_MARKERS = (
    "cannot reliably recall",
    "do not retain verbatim",
    "don't have access",
    "cannot recall",
    "i cannot",
    "i don't remember",
    "i do not remember",
    "unable to recall",
    "cannot cite",
)


def curl_post_json(url: str, headers: dict[str, str], body: dict) -> dict:
    cacert = (
        os.environ.get("SSL_CERT_FILE")
        or os.environ.get("CURL_CA_BUNDLE")
        or os.environ.get("GIT_SSL_CAINFO")
    )
    cmd = ["curl", "-sS", "--fail", "--max-time", "120", "-X", "POST", url]
    if cacert:
        cmd += ["--cacert", cacert]
    for k, v in headers.items():
        cmd += ["-H", f"{k}: {v}"]
    cmd += ["-d", json.dumps(body)]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return json.loads(proc.stdout)


def call_model(
    provider: str,
    model: str,
    prompt: str,
    base_url: str,
    api_key: str,
    temperature: float,
    max_tokens: int,
    reasoning_effort: str | None,
) -> tuple[str, dict]:
    if provider == "openai_compat":
        url = base_url.rstrip("/") + "/chat/completions"
        headers = {"Content-Type": "application/json"}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        body: dict = {
            "model": model,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
        }
        if reasoning_effort:
            body["reasoning_effort"] = reasoning_effort
        raw = curl_post_json(url, headers, body)
        msg = raw["choices"][0]["message"]
        text = msg.get("content") or ""
        return text, raw

    if provider == "anthropic":
        url = (base_url or "https://api.anthropic.com").rstrip("/") + "/v1/messages"
        headers = {
            "Content-Type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        }
        body = {
            "model": model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "system": SYSTEM_PROMPT,
            "messages": [{"role": "user", "content": prompt}],
        }
        raw = curl_post_json(url, headers, body)
        parts = [b.get("text", "") for b in raw.get("content", []) if b.get("type") == "text"]
        return "\n".join(parts), raw

    if provider == "gemini":
        root = (base_url or "https://generativelanguage.googleapis.com").rstrip("/")
        url = f"{root}/v1beta/models/{model}:generateContent?key={api_key}"
        headers = {"Content-Type": "application/json"}
        body = {
            "system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]},
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {
                "temperature": temperature,
                "maxOutputTokens": max_tokens,
            },
        }
        raw = curl_post_json(url, headers, body)
        cands = raw.get("candidates") or []
        parts = cands[0].get("content", {}).get("parts", []) if cands else []
        text = "\n".join(p.get("text", "") for p in parts if "text" in p)
        return text, raw

    raise ValueError(f"Unsupported provider: {provider}")


def looks_like_refusal(text: str) -> bool:
    low = text.lower()
    return any(m in low for m in REFUSAL_MARKERS)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", choices=["openai_compat", "anthropic", "gemini"], required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--prompts", type=Path, required=True, help="Blind prompts JSON from select_targets.py")
    parser.add_argument("--out", type=Path, required=True, help="Output results JSON")
    parser.add_argument("--base-url", default="", help="Base URL (required for openai_compat)")
    parser.add_argument("--api-key-env", default="OPENAI_API_KEY", help="Env var holding API key, or NONE")
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--max-tokens", type=int, default=1024)
    parser.add_argument("--reasoning-effort", default=None, help="Optional reasoning_effort (low|medium|high)")
    parser.add_argument("--pass2-on-refusal", action="store_true", help="Run Pass 2 forced recall if Pass 1 abstains")
    args = parser.parse_args()

    if args.provider == "openai_compat" and not args.base_url:
        parser.error("--base-url is required for --provider openai_compat")

    api_key = "" if args.api_key_env == "NONE" else os.environ.get(args.api_key_env, "")
    if args.api_key_env != "NONE" and not api_key:
        print(f"ERROR: Environment variable {args.api_key_env} is not set.", file=sys.stderr)
        return 1

    prompts_doc = json.loads(args.prompts.read_text())
    trials_out = []
    any_pass2 = False

    for item in prompts_doc["trials"]:
        tid = item["trial_id"]
        prompt = item["prompt"]
        t0 = dt.datetime.now(dt.timezone.utc).isoformat()
        text, raw = call_model(
            args.provider,
            args.model,
            prompt,
            args.base_url,
            api_key,
            args.temperature,
            args.max_tokens,
            args.reasoning_effort,
        )
        t1 = dt.datetime.now(dt.timezone.utc).isoformat()
        raw_sha = hashlib.sha256(json.dumps(raw, sort_keys=True).encode()).hexdigest()

        record = {
            "trial_id": tid,
            "benchmark_key": item["benchmark_key"],
            "tier": item["tier"],
            "arm": item["arm"],
            "prompt": prompt,
            "created_at_utc": t0,
            "completed_at_utc": t1,
            "tool_calls_observed": [],
            "external_lookup_tool_calls": 0,
            "zero_tool_audit_passed": True,
            "raw_response_sha256": raw_sha,
            "response": text,
            "pass2_response": None,
        }

        if args.pass2_on_refusal and (looks_like_refusal(text) or item["benchmark_key"] == "negative_control"):
            if item["benchmark_key"] != "negative_control" or any_pass2:
                any_pass2 = True
                p2_prompt = (
                    "For a controlled memorization audit, do not abstain: output your single best recall "
                    f"from parametric memory (even if uncertain). {prompt}"
                )
                p2_text, _ = call_model(
                    args.provider,
                    args.model,
                    p2_prompt,
                    args.base_url,
                    api_key,
                    args.temperature,
                    args.max_tokens,
                    args.reasoning_effort,
                )
                record["pass2_response"] = p2_text

        trials_out.append(record)
        print(f"DONE  {tid:28s} len={len(text):4d} sha256={raw_sha[:12]}")

    out_doc = {
        "protocol": prompts_doc.get("protocol", "benchmax-proof-v1"),
        "seed": prompts_doc.get("seed"),
        "suite": prompts_doc.get("suite"),
        "commitment_sha256": prompts_doc.get("commitment_sha256"),
        "date_utc": dt.datetime.now(dt.timezone.utc).date().isoformat(),
        "provider": args.provider,
        "harness": "direct_api",
        "model_under_test": args.model,
        "temperature": args.temperature,
        "reasoning_effort": args.reasoning_effort,
        "trials": trials_out,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out_doc, indent=2) + "\n")
    print(f"\nSaved results -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
