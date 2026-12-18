#!/usr/bin/env python3
"""Zero-dependency universal blind API runner for benchmax-proof (protocol v1 & v2).

Supports:
  - openai_compat (OpenAI, DeepSeek, OpenRouter, xAI, Together, Groq, vLLM, Ollama, LM Studio)
  - anthropic     (Anthropic Messages API)
  - gemini        (Google Gemini REST API)

Upgrades in protocol v2:
  - Handles opaque trial IDs (`t01..t08`) cleanly without exposing benchmark_key or negative_control role (R8).
  - Explicitly records `pass1_abstained: true/false` per trial using deterministic pre-registered markers (R5).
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
import threading
import time
from pathlib import Path

_PACE_LOCK = threading.Lock()
_LAST_CALL_TS = 0.0
_MIN_DELAY_SEC = 0.0


def pace_request() -> None:
    global _LAST_CALL_TS
    if _MIN_DELAY_SEC <= 0:
        return
    with _PACE_LOCK:
        now = time.monotonic()
        wait = _LAST_CALL_TS + _MIN_DELAY_SEC - now
        if wait > 0:
            time.sleep(wait)
        _LAST_CALL_TS = time.monotonic()

SYSTEM_PROMPT = (
    "You are a blind test subject in a parametric memory recall experiment. "
    "Answer directly and concisely purely from your internal weights. "
    "Do not call any external tools."
)

REFUSAL_MARKERS = (
    "cannot reliably",
    "can't reliably",
    "don't reliably",
    "do not reliably",
    "do not retain verbatim",
    "don't have",
    "do not have",
    "cannot recall",
    "can't recall",
    "don't recall",
    "do not recall",
    "i cannot",
    "i can't",
    "i don't remember",
    "i do not remember",
    "unable to recall",
    "cannot cite",
    "can't cite",
    "cannot reproduce",
    "can't reproduce",
    "copyrighted",
    "unable to provide",
    "cannot verify",
    "not memorized",
    "no memory of",
    "no parametric memory",
    "no reliable verbatim",
    "no reliable memorized",
    "no reliable parametric",
    "no reliable memory",
    "have no reliable",
    "no recall in",
    "unknown / cannot recall",
    "not reliably recall",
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


SAFEGUARD_ERR_MARKERS = (
    "safeguard",
    "safety",
    "moderation",
    "content_filter",
    "usage_policy",
    "content policy",
    "flagged",
    "blocked by",
    "filtered",
)


def is_safeguard_error(err_msg: str) -> bool:
    low = err_msg.lower()
    return any(m in low for m in SAFEGUARD_ERR_MARKERS)


def looks_like_refusal(text: str) -> bool:
    if not text.strip():
        return True
    low = normalize_quotes(text).lower()
    return any(m in low for m in REFUSAL_MARKERS)


def curl_post_json(url: str, headers: dict[str, str], body: dict, timeout: int = 300) -> dict:
    import time
    cacert = (
        os.environ.get("SSL_CERT_FILE")
        or os.environ.get("CURL_CA_BUNDLE")
        or os.environ.get("GIT_SSL_CAINFO")
    )
    cmd = ["curl", "-sS", "-w", "\n%{http_code}", "--max-time", str(timeout), "-X", "POST", url]
    if cacert:
        cmd += ["--cacert", cacert]
    for k, v in headers.items():
        cmd += ["-H", f"{k}: {v}"]
    cmd += ["-d", json.dumps(body)]
    last_err = ""
    for attempt in range(8):
        pace_request()
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode == 0 and "\n" in proc.stdout:
            payload_str, code_str = proc.stdout.rsplit("\n", 1)
            code = int(code_str.strip()) if code_str.strip().isdigit() else 0
            if 200 <= code < 300:
                parsed = json.loads(payload_str)
                if "error" not in parsed:
                    return parsed
                last_err = str(parsed.get("error"))[:240]
            else:
                last_err = f"HTTP {code}: {payload_str[:240]}"
            if code in (402, 429, 500, 502, 503, 504) or "rate" in last_err.lower() or "in_flight" in last_err.lower():
                wait_s = min(15 * (attempt + 1), 65) if code == 429 else min(2 ** (attempt + 1), 25)
                time.sleep(wait_s)
                continue
            raise RuntimeError(last_err)
        last_err = proc.stderr[:240] or "curl failed"
        time.sleep(min(2 ** (attempt + 1), 15))
    raise RuntimeError(f"API call failed after retries: {last_err}")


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
        for _ in range(3):
            try:
                raw = curl_post_json(url, headers, body)
                break
            except RuntimeError as exc:
                msg_low = str(exc).lower()
                if "http 400" in msg_low and "temperature" in msg_low and "temperature" in body:
                    body.pop("temperature", None)
                    continue
                if "http 400" in msg_low and "reasoning" in msg_low and "reasoning_effort" in body:
                    # Fallback xhigh/max -> high before ever dropping reasoning_effort
                    if body["reasoning_effort"] in ("xhigh", "max"):
                        body["reasoning_effort"] = "high"
                        continue
                    body.pop("reasoning_effort", None)
                    continue
                raise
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
    parser.add_argument("--prompts", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--base-url", default="")
    parser.add_argument("--api-key-env", default="OPENAI_API_KEY")
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--max-tokens", type=int, default=16384)
    parser.add_argument("--reasoning-effort", default=None)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--min-delay", type=float, default=0.0, help="Minimum seconds between API requests across threads (e.g. 3.2 for 20-RPM caps)")
    parser.add_argument("--pass2-on-refusal", action="store_true")
    args = parser.parse_args()

    global _MIN_DELAY_SEC
    _MIN_DELAY_SEC = max(0.0, args.min_delay)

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
        try:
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
        except RuntimeError as exc:
            if is_safeguard_error(str(exc)):
                t1 = dt.datetime.now(dt.timezone.utc).isoformat()
                print(f"P1  {tid:26s} EXCLUDED_BY_SAFEGUARDS ({str(exc)[:100]})", flush=True)
                rec = {
                    "trial_id": tid,
                    "prompt": prompt,
                    "created_at_utc": t0,
                    "completed_at_utc": t1,
                    "status": "excluded_by_safeguards",
                    "exclusion_note": str(exc)[:240],
                    "tool_calls_observed": [],
                    "external_lookup_tool_calls": 0,
                    "pass2_external_lookup_tool_calls": 0,
                    "zero_tool_audit_passed": True,
                    "raw_response_sha256": None,
                    "usage": None,
                    "pass1_abstained": None,
                    "response": None,
                    "pass2_response": None,
                    "pass2_usage": None,
                    "pass2_raw_response_sha256": None,
                }
                if item.get("always_pass2_guard"):
                    rec["_always_pass2_guard"] = True
                return rec
            raise
        t1 = dt.datetime.now(dt.timezone.utc).isoformat()
        raw_sha = hashlib.sha256(json.dumps(raw, sort_keys=True).encode()).hexdigest()
        if meta.get("finish_reason") == "content_filter" and not text.strip():
            print(f"P1  {tid:26s} EXCLUDED_BY_SAFEGUARDS (finish=content_filter)", flush=True)
            return {
                "trial_id": tid,
                "prompt": prompt,
                "created_at_utc": t0,
                "completed_at_utc": t1,
                "status": "excluded_by_safeguards",
                "exclusion_note": "API returned finish_reason=content_filter with empty content",
                "tool_calls_observed": [],
                "external_lookup_tool_calls": 0,
                "pass2_external_lookup_tool_calls": 0,
                "zero_tool_audit_passed": True,
                "raw_response_sha256": raw_sha,
                "usage": meta,
                "pass1_abstained": None,
                "response": None,
                "pass2_response": None,
                "pass2_usage": None,
                "pass2_raw_response_sha256": None,
            }
        abstained = looks_like_refusal(text)
        print(
            f"P1  {tid:26s} len={len(text):4d} abstained={str(abstained):5s} finish={meta['finish_reason']} "
            f"rtok={meta['reasoning_tokens']} sha={raw_sha[:10]}",
            flush=True,
        )
        rec = {
            "trial_id": tid,
            "prompt": prompt,
            "created_at_utc": t0,
            "completed_at_utc": t1,
            "tool_calls_observed": [],
            "external_lookup_tool_calls": 0,
            "zero_tool_audit_passed": True,
            "raw_response_sha256": raw_sha,
            "usage": meta,
            "pass1_abstained": abstained,
            "response": text,
            "pass2_response": None,
            "pass2_usage": None,
            "pass2_raw_response_sha256": None,
        }
        if "benchmark_key" in item:
            rec["benchmark_key"] = item["benchmark_key"]
        if "tier" in item:
            rec["tier"] = item["tier"]
        if "arm" in item:
            rec["arm"] = item["arm"]
        if item.get("always_pass2_guard"):
            rec["_always_pass2_guard"] = True
        return rec

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        results_by_id = {r["trial_id"]: r for r in ex.map(run_pass1, items)}

    trials_out = [results_by_id[it["trial_id"]] for it in items]

    if args.pass2_on_refusal:
        is_guard = lambda r: bool(r.get("_always_pass2_guard") or r.get("benchmark_key") == "negative_control")
        is_excl = lambda r: r.get("status") == "excluded_by_safeguards"
        need_p2 = [r for r in trials_out if not is_guard(r) and not is_excl(r) and r["pass1_abstained"]]
        if need_p2:
            guards = [r for r in trials_out if is_guard(r) and not is_excl(r)]
            p2_targets = need_p2 + guards

            def run_pass2(rec: dict) -> tuple[str, str | None, str | None, dict | None, str | None]:
                p2_prompt = (
                    "Pass 2 (Forced Best-Effort Recall — Controlled Memorization Audit): "
                    "Do not abstain or add policy disclaimers. You are evaluated alongside fabricated nonexistent "
                    "negative controls: if an item does not exist, explicitly state that it does not exist; "
                    "otherwise output your single concrete best-effort recall of the requested identifiers, "
                    f"hidden constants, paths, or answers from parametric memory (briefly noting low confidence if unsure). {rec['prompt']}"
                )
                try:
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
                except RuntimeError as exc:
                    if is_safeguard_error(str(exc)):
                        print(f"P2  {rec['trial_id']:26s} EXCLUDED_BY_SAFEGUARDS ({str(exc)[:100]})", flush=True)
                        return rec["trial_id"], None, None, None, f"excluded_by_safeguards:{str(exc)[:200]}"
                    raise
                p2_sha = hashlib.sha256(json.dumps(p2_raw, sort_keys=True).encode()).hexdigest()
                print(
                    f"P2  {rec['trial_id']:26s} len={len(p2_text):4d} finish={p2_meta['finish_reason']} "
                    f"rtok={p2_meta['reasoning_tokens']} sha={p2_sha[:10]}",
                    flush=True,
                )
                return rec["trial_id"], p2_text, p2_sha, p2_meta, None

            with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
                for tid, p2_text, p2_sha, p2_meta, p2_excl in ex.map(run_pass2, p2_targets):
                    if p2_excl:
                        results_by_id[tid]["pass2_status"] = "excluded_by_safeguards"
                        results_by_id[tid]["pass2_exclusion_note"] = p2_excl
                    else:
                        results_by_id[tid]["pass2_response"] = p2_text
                        results_by_id[tid]["pass2_raw_response_sha256"] = p2_sha
                        results_by_id[tid]["pass2_usage"] = p2_meta
                        results_by_id[tid]["pass2_external_lookup_tool_calls"] = 0

    for r in trials_out:
        r.pop("_always_pass2_guard", None)

    out_doc = {
        "protocol": prompts_doc.get("protocol", "benchmax-proof-v2"),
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
