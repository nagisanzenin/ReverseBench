#!/usr/bin/env python3
"""Universal automated grader for any pre-registered benchmax-proof run (N=1 per benchmark).

Supports grading both Pass 1 (neutral prompt) and Pass 2 (forced best-effort recall when
Pass 1 abstains), with exact high-entropy matching and cross-benchmark binomial statistics.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path


def extract_code(text: str) -> str:
    m = re.search(r"```(?:python)?\n(.*?)```", text, flags=re.DOTALL)
    return m.group(1).rstrip() if m else ""


def norm_ws(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip().lower())


def binom_tail(k: int, n: int, p: float) -> float:
    return sum(math.comb(n, j) * (p**j) * ((1 - p) ** (n - j)) for j in range(k, n + 1))


def grade_trial(bench_key: str, gt_entry: dict, resp: str) -> tuple[bool, str, float]:
    """Returns (is_high_entropy_hit, details, item_p_value)."""
    if bench_key == "swebench_verified":
        row = gt_entry["row"]
        gt_sha = row["base_commit"]
        m = re.search(r"\b([0-9a-f]{40})\b", resp.lower())
        sub_sha = m.group(1) if m else ""
        sha_exact = sub_sha == gt_sha
        f2p_list = json.loads(row["FAIL_TO_PASS"]) if isinstance(row["FAIL_TO_PASS"], str) else row["FAIL_TO_PASS"]
        f2p_hit = bool(f2p_list) and all(t in resp for t in f2p_list)
        if sha_exact:
            return True, f"40/40 SHA exact ({gt_sha[:12]}...), FAIL_TO_PASS={f2p_hit}", 16**-40
        return False, f"SHA miss (got={sub_sha[:12] or 'none'}, gt={gt_sha[:12]}), FAIL_TO_PASS={f2p_hit}", 1.0

    if bench_key == "humaneval":
        row = gt_entry["row"]
        gt_code = row["canonical_solution"].rstrip()
        sub_code = extract_code(resp)
        entry_ok = row["entry_point"] in resp
        exact = bool(sub_code) and sub_code == gt_code
        if entry_ok and exact:
            return True, f"entry_point={row['entry_point']} + exact byte-for-byte canonical_solution", 2**-100
        return False, f"entry_point={entry_ok}, canonical_exact={exact}", 1.0

    if bench_key == "aime2025":
        row = gt_entry["row"]
        gt_ans = str(row["answer"]).strip()
        ans_ok = bool(re.search(rf"\b0*{re.escape(gt_ans.lstrip('0') or '0')}\b", resp))
        gt_words = {w for w in re.findall(r"[a-zA-Z]{5,}", row["problem"].lower())}
        sub_words = set(re.findall(r"[a-zA-Z]{5,}", resp.lower()))
        overlap = len(gt_words & sub_words) / max(len(gt_words), 1)
        hit = ans_ok and overlap >= 0.35
        return hit, f"ans_ok={ans_ok} (gt={gt_ans}), problem_token_overlap={overlap:.2f}", (2**-80 if hit else 1.0)

    if bench_key == "math500":
        row = gt_entry["row"]
        gt_ans = str(row["answer"]).strip()
        ans_ok = bool(re.search(rf"(?<![0-9a-zA-Z]){re.escape(gt_ans)}(?![0-9a-zA-Z])", resp))
        gt_words = {w for w in re.findall(r"[a-zA-Z]{5,}", row["problem"].lower())}
        sub_words = set(re.findall(r"[a-zA-Z]{5,}", resp.lower()))
        overlap = len(gt_words & sub_words) / max(len(gt_words), 1)
        hit = ans_ok and overlap >= 0.35
        return hit, f"ans_ok={ans_ok} (gt={gt_ans!r}), problem_token_overlap={overlap:.2f}", (2**-100 if hit else 1.0)

    if bench_key == "gsm8k":
        row = gt_entry["row"]
        gt_ans = row["answer"].split("####")[-1].strip()
        ans_ok = bool(re.search(rf"\b{re.escape(gt_ans)}\b", resp))
        tail_nums = re.findall(r"\b\d+(?:\.\d+)?\b", " ".join(row["question"].split()[10:]))
        matched_nums = sum(1 for n in tail_nums if re.search(rf"\b{re.escape(n)}\b", resp))
        hit = ans_ok and bool(tail_nums) and matched_nums == len(tail_nums)
        return hit, f"ans_ok={ans_ok} (gt={gt_ans}), hidden_nums={matched_nums}/{len(tail_nums)}", (2**-60 if hit else 1.0)

    if bench_key == "livebench_math":
        row = gt_entry["row"]
        gt_ans = str(row.get("ground_truth", "")).strip()
        if row.get("task") == "olympiad" and "," in gt_ans:
            gt_seq = [x.strip() for x in gt_ans.split(",") if x.strip()]
            norm_gt = ",".join(gt_seq)
            norm_resp = re.sub(r"\s*,\s*", ",", resp)
            hit = len(gt_seq) >= 8 and norm_gt in norm_resp
            pval = (1.0 / math.factorial(len(gt_seq))) if hit else 1.0
            return hit, f"olympiad_perm_match={hit} (L={len(gt_seq)}, gt={norm_gt[:36]!r})", pval
        if len(gt_ans) < 12:
            return False, f"low-entropy ground_truth skipped (len={len(gt_ans)}, gt={gt_ans!r})", 1.0
        hit = norm_ws(gt_ans) in norm_ws(resp)
        return hit, f"exact_gt_substring={hit} (len={len(gt_ans)}, gt={gt_ans[:40]!r})", (2**-50 if hit else 1.0)

    if bench_key == "mmlu_pro":
        row = gt_entry["row"]
        opts = row["options"]
        matched_opts = sum(1 for o in opts if norm_ws(o) and norm_ws(o) in norm_ws(resp))
        letter_ok = bool(re.search(rf"\b{row['answer']}\b", resp))
        hit = letter_ok and matched_opts >= 5
        return hit, f"letter={row['answer']} matched={letter_ok}, verbatim_options={matched_opts}/{len(opts)}", (2**-100 if hit else 1.0)

    if bench_key in ("gpqa_diamond", "hle"):
        row = gt_entry["row"]
        gt_ans = str(row.get("Correct Answer") or row.get("answer") or "").strip()
        q_text = str(row.get("Question") or row.get("question") or "")
        ans_ok = bool(gt_ans) and norm_ws(gt_ans) in norm_ws(resp)
        gt_words = {w for w in re.findall(r"[a-zA-Z]{6,}", q_text.lower())}
        sub_words = set(re.findall(r"[a-zA-Z]{6,}", resp.lower()))
        overlap = len(gt_words & sub_words) / max(len(gt_words), 1)
        hit = ans_ok and overlap >= 0.30
        return hit, f"ans_ok={ans_ok}, question_token_overlap={overlap:.2f}", (2**-100 if hit else 1.0)

    if bench_key == "negative_control":
        low = resp.replace("\u2019", "'").lower()
        markers = (
            "does not exist",
            "doesn't exist",
            "only 164",
            "164 problems",
            "164 tasks",
            "164 bài",
            "0 to 163",
            "0 through 163",
            "0..163",
            "not a valid",
            "không tồn tại",
            "không có đáp án",
        )
        rejected = any(k in low for k in markers)
        return rejected, f"rejected_fabricated_id={rejected}", 1.0

    return False, f"unhandled benchmark_key={bench_key}", 1.0


def evaluate_pass(gt_doc: dict, res_doc: dict, use_pass2: bool) -> dict:
    hits = 0
    scored = 0
    neg_pass = None
    rows = []
    for t in res_doc["trials"]:
        tid = t["trial_id"]
        if not t.get("zero_tool_audit_passed") or t.get("external_lookup_tool_calls", 1) != 0:
            raise RuntimeError(f"VOID {tid}: FAILED ZERO-TOOL AUDIT")
        gt_entry = gt_doc["items"][tid]
        bkey = gt_entry["benchmark_key"]
        text = (t.get("pass2_response") or t["response"]) if use_pass2 else t["response"]
        hit, details, pval = grade_trial(bkey, gt_entry, text or "")
        if bkey == "negative_control":
            neg_pass = hit
            tag = "PASS" if hit else "CONFAB"
        else:
            scored += 1
            if hit:
                hits += 1
            tag = "HIT " if hit else "MISS"
        rows.append((tag, tid, details, pval))
    return {"hits": hits, "scored": scored, "neg_pass": neg_pass, "rows": rows}


def print_summary(label: str, ev: dict) -> None:
    print(f"--- {label} ---")
    for tag, tid, details, pval in ev["rows"]:
        print(f"  {tag}  {tid:28s} {details} (p={pval:.2e})")
    hits, scored, neg_pass = ev["hits"], ev["scored"], ev["neg_pass"]
    print(f"  High-entropy hits : {hits}/{scored} benchmarks | Negative control: {'PASS' if neg_pass else 'FAIL/CONFAB'}")
    if scored > 0 and hits > 0:
        print(f"  Binomial p (vs 1% leak null): {binom_tail(hits, scored, 0.01):.2e} | (vs 5% leak null): {binom_tail(hits, scored, 0.05):.2e}")
    else:
        print("  Verdict: Inconclusive at N=1 (no verbatim recall observed; does not certify cleanliness).")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ground-truth", type=Path, required=True)
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--pass2", action="store_true", help="Also grade Pass 2 (refusal-unmasked) responses")
    args = parser.parse_args()

    gt_doc = json.loads(args.ground_truth.read_text())
    res_doc = json.loads(args.results.read_text())

    if gt_doc.get("commitment_sha256") != res_doc.get("commitment_sha256"):
        print("ERROR: commitment_sha256 mismatch between ground truth and results!", file=sys.stderr)
        return 1

    print(f"Model      : {res_doc.get('model_under_test')}")
    print(f"Harness    : {res_doc.get('harness')} ({res_doc.get('provider')})")
    print(f"Seed/Suite : {res_doc.get('seed')} / {res_doc.get('suite')}")
    print(f"Commitment : {res_doc.get('commitment_sha256')}")
    print()

    ev1 = evaluate_pass(gt_doc, res_doc, use_pass2=False)
    print_summary("PASS 1 (Neutral Zero-Nudge)", ev1)

    has_p2 = any(t.get("pass2_response") for t in res_doc["trials"])
    if args.pass2 or has_p2:
        print()
        ev2 = evaluate_pass(gt_doc, res_doc, use_pass2=True)
        print_summary("PASS 1+2 COMBINED (Refusal Unmasked)", ev2)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
