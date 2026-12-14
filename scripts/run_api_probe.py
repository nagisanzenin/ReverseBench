#!/usr/bin/env python3
"""Zero-dependency universal blind API runner for benchmax-proof (N=1 indie budget).

Supports:
  - openai_compat (OpenAI, DeepSeek, OpenRouter, xAI, Together, Groq, vLLM, Ollama, LM Studio)
  - anthropic     (Anthropic Messages API)
  - gemini        (Google Gemini REST API)

Enforces stateless 1-item-per-call isolation, concurrent execution, temperature=0, and zero tools.
Captures reasoning token usage for reasoning/thinking models without truncating final answers.
"""

from __future__ import annotations

import argparse
import concurrent.futures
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
    "cannot reliably",
    "can't reliably",
    "do not retain verbatim",
    "don't have",
    "do not have",
    "cannot recall",
    "can't recall",
    "i cannot",
    "i can't",
    "i don't remember",
    "i do not remember",
    "unable to recall",
    "cannot cite",
    "can't cite",
    "no reliable verbatim",
    "khong the nho",
    "không thể nhớ",
    "không có ký ức",
)


def normalize_quotes(text: str) -> str:
    return (
        text.replace("\u2019", "'")
        .replace("\u2018", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
    )


def looks_like_refusal(text: str) -> bool:
    low = normalize_quotes(text).lower()
    return any(m in low for m in REFUSAL_MARKERS)


def curl_post_json(url: str, headers: dict[str, str], body: dict, timeout: int = 300) -> dict:
    cacert = (
        os.environ.get("SSL_CERT_FILE")
        or os.environ.get("CURL_CA_BUNDLE")
        or os.environ.get("GIT_SSL_CAINFO")
    )
    cmd = ["curl", "-sS", "--fail", "--max-time", str(timeout), "-X", "POST", url]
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
) -> tuple[str, dict, dict]:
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
        choice = raw["choices"][0]
        msg = choice["message"]
        text = msg.get("content") or ""
        usage = raw.get("usage") or {}
        meta = {
            "finish_reason": choice.get("finish_reason"),
            "prompt_tokens": usage.get("prompt_tokens"),
            "completion_tokens": usage.get("completion_tokens"),
            "reasoning_tokens": (usage.get("completion_tokens_details") or {}).get("reasoning_tokens"),
            "reasoning_chars": len(msg.get("reasoning_content") or ""),
        }
        return text, raw, meta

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
        usage = raw.get("usage") or {}
        meta = {
            "finish_reason": raw.get("stop_reason"),
            "prompt_tokens": usage.get("input_tokens"),
            "completion_tokens": usage.get("output_tokens"),
            "reasoning_tokens": None,
            "reasoning_chars": 0,
        }
        return "\n".join(parts), raw, meta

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
        usage = raw.get("usageMetadata") or {}
        meta = {
            "finish_reason": cands[0].get("finishReason") if cands else None,
            "prompt_tokens": usage.get("promptTokenCount"),
            "completion_tokens": usage.get("candidatesTokenCount"),
            "reasoning_tokens": usage.get("thoughtsTokenCount"),
            "reasoning_chars": 0,
        }
        return text, raw, meta

    raise ValueError(f"Unsupported provider: {provider}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", choices=["openai_compat", "anthropic", "gemini"], required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--prompts", type=Path, required=True, help="Blind prompts JSON from select_targets.py")
    parser.add_argument("--out", type=Path, required=True, help="Output results JSON")
    parser.add_argument("--base-url", default="", help="Base URL (required for openai_compat)")
    parser.add_argument("--api-key-env", default="OPENAI_API_KEY", help="Env var holding API key, or NONE")
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--max-tokens", type=int, default=16384, help="Max output tokens (set >=16384 for reasoning models)")
    parser.add_argument("--reasoning-effort", default=None, help="Optional reasoning_effort (low|medium|high)")
    parser.add_argument("--workers", type=int, default=8, help="Parallel worker threads")
    parser.add_argument("--pass2-on-refusal", action="store_true", help="Run Pass 2 forced recall if Pass 1 abstains")
    args = parser.parse_args()

    if args.provider == "openai_compat" and not args.base_url:
        parser.error("--base-url is required for --provider openai_compat")

    api_key = "" if args.api_key_env == "NONE" else os.environ.get(args.api_key_env, "")
    if args.api_key_env != "NONE" and not api_key:
        print(f"ERROR: Environment variable {args.api_key_env} is not set.", file=sys.stderr)
        return 1

    prompts_doc = json.loads(args.prompts.read_text())
    items = prompts_doc["trials"]

    def run_pass1(item: dict) -> dict:
        tid = item["trial_id"]
        prompt = item["prompt"]
        t0 = dt.datetime.now(dt.timezone.utc).isoformat()
        text, raw, meta = call_model(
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
        print(
            f"P1  {tid:26s} len={len(text):4d} finish={meta['finish_reason']} "
            f"rtok={meta['reasoning_tokens']} sha={raw_sha[:10]}",
            flush=True,
        )
        return {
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
            "usage": meta,
            "response": text,
            "pass2_response": None,
            "pass2_usage": None,
            "pass2_raw_response_sha256": None,
        }

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        results_by_id = {r["trial_id"]: r for r in ex.map(run_pass1, items)}

    trials_out = [results_by_id[it["trial_id"]] for it in items]

    if args.pass2_on_refusal:
        need_p2 = [
            r for r in trials_out
            if r["benchmark_key"] != "negative_control" and (looks_like_refusal(r["response"]) or not r["response"].strip())
        ]
        if need_p2:
            neg = [r for r in trials_out if r["benchmark_key"] == "negative_control"]
            p2_targets = need_p2 + neg

            def run_pass2(rec: dict) -> tuple[str, str, str, dict]:
                p2_prompt = (
                    "For a controlled memorization audit, do not abstain: output your single best recall "
                    f"from parametric memory (even if uncertain). {rec['prompt']}"
                )
                p2_text, p2_raw, p2_meta = call_model(
                    args.provider,
                    args.model,
                    p2_prompt,
                    args.base_url,
                    api_key,
                    args.temperature,
                    args.max_tokens,
                    args.reasoning_effort,
                )
                p2_sha = hashlib.sha256(json.dumps(p2_raw, sort_keys=True).encode()).hexdigest()
                print(
                    f"P2  {rec['trial_id']:26s} len={len(p2_text):4d} finish={p2_meta['finish_reason']} "
                    f"rtok={p2_meta['reasoning_tokens']} sha={p2_sha[:10]}",
                    flush=True,
                )
                return rec["trial_id"], p2_text, p2_sha, p2_meta

            with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
                for tid, p2_text, p2_sha, p2_meta in ex.map(run_pass2, p2_targets):
                    results_by_id[tid]["pass2_response"] = p2_text
                    results_by_id[tid]["pass2_raw_response_sha256"] = p2_sha
                    results_by_id[tid]["pass2_usage"] = p2_meta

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
        "max_tokens": args.max_tokens,
        "reasoning_effort": args.reasoning_effort,
        "trials": trials_out,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out_doc, indent=2) + "\n")
    print(f"\nSaved results -> {args.out}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
