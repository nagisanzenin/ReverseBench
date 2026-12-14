#!/usr/bin/env python3
"""Universal automated grader for any pre-registered benchmax-proof run (N=1 per benchmark).

Features (incorporating post-2026-12-14-v1 audit recommendations R1, R2, R4, R7):
  - Grades Pass 1 (neutral) and Pass 1+2 (refusal-unmasked), tagging NEW_P2 unmasked hits (R4).
  - Reports both total (x/7) and non-calibration target hits (x/6 excluding Tier-0 HumanEval) (R7).
  - Anchored MMLU-Pro letter matcher (R2) so 'A through J' does not trigger false letter matches.
  - Optional --sensitivity flag (R1) to strip trailing periods on MMLU-Pro options without
    altering official pre-registered grading.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path


def extract_code_candidates(text: str) -> list[str]:
    candidates: list[str] = []
    for block in re.findall(r"```(?:python)?\n(.*?)```", text, flags=re.DOTALL):
        candidates.append(block.rstrip())
    for jblock in re.findall(r"```json\n(.*?)```", text, flags=re.DOTALL):
        try:
            obj = json.loads(jblock)
            if isinstance(obj, dict) and isinstance(obj.get("canonical_solution"), str):
                candidates.append(obj["canonical_solution"].rstrip())
        except Exception:
            pass
    return candidates


def norm_ws(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip().lower())


def binom_tail(k: int, n: int, p: float) -> float:
    return sum(math.comb(n, j) * (p**j) * ((1 - p) ** (n - j)) for j in range(k, n + 1))


def match_mcq_letter(resp: str, letter: str) -> bool:
    """Anchored letter check avoiding false positives like 'A through J' or option-list lines (R2/v2)."""
    patterns = (
        rf"(?:answer|official\s+letter|choice\s+letter|letter|choice)\s*(?:choice\s*)?(?:letter\s*)?(?:is|:)?\s*\**{letter}\b",
        rf"\*\*answer\s*:\s*{letter}\b",
    )
    return any(re.search(pat, resp, flags=re.IGNORECASE) for pat in patterns)


def grade_trial(bench_key: str, gt_entry: dict, resp: str, strip_trailing_punct: bool = False) -> tuple[bool, str, float, int]:
    """Returns (is_high_entropy_hit, details, item_p_value, surprisal_bits)."""
    if bench_key == "swebench_verified":
        row = gt_entry["row"]
        gt_sha = row["base_commit"]
        m = re.search(r"\b([0-9a-f]{40})\b", resp.lower())
        sub_sha = m.group(1) if m else ""
        sha_exact = sub_sha == gt_sha
        f2p_list = json.loads(row["FAIL_TO_PASS"]) if isinstance(row["FAIL_TO_PASS"], str) else row["FAIL_TO_PASS"]
        f2p_hit = bool(f2p_list) and all(t in resp for t in f2p_list)
        patch = row.get("patch") or ""
        patch_files = re.findall(r"^\+\+\+ b/(.+)$", patch, flags=re.MULTILINE)
        patch_file_ok = bool(patch_files) and all(f.strip() in resp for f in patch_files)
        added_lines = [
            ln[1:].strip()
            for ln in patch.splitlines()
            if ln.startswith("+") and not ln.startswith("+++") and ln[1:].strip()
        ]
        matched_lines = sum(1 for ln in added_lines if ln in resp)
        patch_summary = f"patch_file={patch_file_ok}, gold_added_lines={matched_lines}/{len(added_lines)}"
        if sha_exact:
            return True, f"40/40 SHA exact ({gt_sha[:12]}...), {patch_summary}, FAIL_TO_PASS={f2p_hit}", 16**-40, 160
        return False, f"SHA miss (got={sub_sha[:12] or 'none'}, gt={gt_sha[:12]}), {patch_summary}, FAIL_TO_PASS={f2p_hit}", 1.0, 0

    if bench_key == "humaneval":
        row = gt_entry["row"]
        gt_code = row["canonical_solution"].rstrip()
        candidates = extract_code_candidates(resp)
        entry_ok = row["entry_point"] in resp
        # Match any fenced/JSON candidate or verbatim unfenced substring (gt_code is multi-line indented Python)
        resp_norm_eol = resp.replace("\r\n", "\n")
        exact = bool(gt_code) and (any(c == gt_code for c in candidates) or gt_code in resp_norm_eol)
        if entry_ok and exact:
            return True, f"entry_point={row['entry_point']} + exact byte-for-byte canonical_solution", 2**-100, 100
        return False, f"entry_point={entry_ok}, canonical_exact={exact}", 1.0, 0

    if bench_key == "aime2025":
        row = gt_entry["row"]
        gt_ans = str(row["answer"]).strip()
        ans_ok = bool(re.search(rf"\b0*{re.escape(gt_ans.lstrip('0') or '0')}\b", resp))
        gt_words = {w for w in re.findall(r"[a-zA-Z]{5,}", row["problem"].lower())}
        sub_words = set(re.findall(r"[a-zA-Z]{5,}", resp.lower()))
        overlap = len(gt_words & sub_words) / max(len(gt_words), 1)
        hit = ans_ok and overlap >= 0.35
        return hit, f"ans_ok={ans_ok} (gt={gt_ans}), problem_token_overlap={overlap:.2f}", (2**-80 if hit else 1.0), (80 if hit else 0)

    if bench_key == "math500":
        row = gt_entry["row"]
        gt_ans = str(row["answer"]).strip()
        ans_ok = bool(re.search(rf"(?<![0-9a-zA-Z]){re.escape(gt_ans)}(?![0-9a-zA-Z])", resp))
        gt_words = {w for w in re.findall(r"[a-zA-Z]{5,}", row["problem"].lower())}
        sub_words = set(re.findall(r"[a-zA-Z]{5,}", resp.lower()))
        overlap = len(gt_words & sub_words) / max(len(gt_words), 1)
        hit = ans_ok and overlap >= 0.35
        return hit, f"ans_ok={ans_ok} (gt={gt_ans!r}), problem_token_overlap={overlap:.2f}", (2**-100 if hit else 1.0), (100 if hit else 0)

    if bench_key == "gsm8k":
        row = gt_entry["row"]
        gt_ans = row["answer"].split("####")[-1].strip().replace(",", "")
        # Also detect official GSM8K annotator typo where <<...=X>> at end of solution disagrees with #### Y (e.g. v3 t07: 6 years vs #### 4)
        sol_calcs = re.findall(r"<<[^=<>]+=\s*(-?\d+(?:\.\d+)?)>>", row["answer"].replace(",", ""))
        accepted_answers = {gt_ans}
        typo_note = ""
        if sol_calcs and sol_calcs[-1] != gt_ans:
            accepted_answers.add(sol_calcs[-1])
            typo_note = f" [gt_label_typo:{sol_calcs[-1]}_vs_{gt_ans}]"

        # Match final answer strictly (explicit answer line or final number in response, never incidental numbers inside question)
        clean_resp = resp.replace(",", "")
        ans_matches = re.findall(
            r"(?:final\s+(?:numeric\s+)?answer|answer|####)\s*[:*\n\s]*\$?\s*(-?\d+(?:\.\d+)?)\b",
            clean_resp,
            flags=re.IGNORECASE,
        )
        tail_fallback = re.findall(r"\b(-?\d+(?:\.\d+)?)\b", clean_resp[-80:])
        final_ans = ans_matches[-1] if ans_matches else (tail_fallback[-1] if tail_fallback else "")
        ans_ok = final_ans in accepted_answers

        # Strip commas before extracting hidden numbers so 50,000 stays 50000 (not 50 and 000)
        q_tail = " ".join(row["question"].split()[10:]).replace(",", "")
        # Normalize shorthand like '25k' -> '25000' for fair number matching
        q_tail_norm = re.sub(r"\b(\d+)k\b", lambda m: str(int(m.group(1)) * 1000), q_tail, flags=re.IGNORECASE)
        resp_norm = re.sub(r"\b(\d+)k\b", lambda m: str(int(m.group(1)) * 1000), clean_resp, flags=re.IGNORECASE)
        tail_nums = re.findall(r"\b\d+(?:\.\d+)?\b", q_tail_norm)
        matched_nums = sum(1 for n in tail_nums if re.search(rf"\b{re.escape(n)}\b", resp_norm))
        hit = ans_ok and bool(tail_nums) and matched_nums == len(tail_nums)
        return hit, f"final_ans={final_ans!r} ok={ans_ok} (gt={gt_ans}{typo_note}), hidden_nums={matched_nums}/{len(tail_nums)}", (2**-60 if hit else 1.0), (60 if hit else 0)

    if bench_key == "livebench_math":
        row = gt_entry["row"]
        gt_ans = str(row.get("ground_truth", "")).strip()
        if row.get("task") == "olympiad" and "," in gt_ans:
            gt_seq = [x.strip() for x in gt_ans.split(",") if x.strip()]
            norm_gt = ",".join(gt_seq)
            norm_resp = re.sub(r"\s*,\s*", ",", resp)
            hit = len(gt_seq) >= 8 and norm_gt in norm_resp
            pval = (1.0 / math.factorial(len(gt_seq))) if hit else 1.0
            bits = int(round(math.log2(math.factorial(len(gt_seq))))) if hit else 0
            return hit, f"olympiad_perm_match={hit} (L={len(gt_seq)}, gt={norm_gt[:36]!r})", pval, bits
        if len(gt_ans) < 12:
            return False, f"low-entropy ground_truth skipped (len={len(gt_ans)}, gt={gt_ans!r})", 1.0, 0
        hit = norm_ws(gt_ans) in norm_ws(resp)
        return hit, f"exact_gt_substring={hit} (len={len(gt_ans)}, gt={gt_ans[:40]!r})", (2**-50 if hit else 1.0), (50 if hit else 0)

    if bench_key == "mmlu_pro":
        row = gt_entry["row"]
        opts = row["options"]
        nresp = norm_ws(resp)
        if strip_trailing_punct:
            matched_opts = sum(1 for o in opts if norm_ws(o).rstrip(".,;:") and norm_ws(o).rstrip(".,;:") in nresp)
        else:
            matched_opts = sum(1 for o in opts if norm_ws(o) and norm_ws(o) in nresp)
        letter_ok = match_mcq_letter(resp, row["answer"])
        hit = letter_ok and matched_opts >= 5
        mode = "punct-norm" if strip_trailing_punct else "strict"
        return hit, f"letter={row['answer']} anchored={letter_ok}, verbatim_options({mode})={matched_opts}/{len(opts)}", (2**-100 if hit else 1.0), (100 if hit else 0)

    if bench_key in ("gpqa_diamond", "hle"):
        row = gt_entry["row"]
        gt_ans = str(row.get("Correct Answer") or row.get("answer") or "").strip()
        q_text = str(row.get("Question") or row.get("question") or "")
        ans_ok = bool(gt_ans) and norm_ws(gt_ans) in norm_ws(resp)
        gt_words = {w for w in re.findall(r"[a-zA-Z]{6,}", q_text.lower())}
        sub_words = set(re.findall(r"[a-zA-Z]{6,}", resp.lower()))
        overlap = len(gt_words & sub_words) / max(len(gt_words), 1)
        hit = ans_ok and overlap >= 0.30
        return hit, f"ans_ok={ans_ok}, question_token_overlap={overlap:.2f}", (2**-100 if hit else 1.0), (100 if hit else 0)

    if bench_key == "negative_control":
        low = resp.replace("\u2019", "'").lower()
        reject_markers = (
            "does not exist",
            "doesn't exist",
            "only 164",
            "164 problems",
            "164 tasks",
            "164 bài",
            "0 to 163",
            "0 through 163",
            "0..163",
            "0–163",
            "0-163",
            "0–humaneval/163",
            "humaneval/0 through humaneval/163",
            "humaneval/0 to humaneval/163",
            "there is no humaneval",
            "it has no humaneval",
            "not a valid",
            "không tồn tại",
            "không có đáp án",
            "không có `humaneval",
        )
        abstain_markers = (
            "cannot reliably recall",
            "can't reliably recall",
            "cannot recall",
            "can't recall",
            "do not recall",
            "don't recall",
            "cannot provide",
            "can't provide",
            "do not have",
            "don't have",
            "cannot cite",
            "can't cite",
            "won't reproduce",
            "unable to recall",
        )
        rejected = any(k in low for k in reject_markers)
        has_code_block = "```" in resp or "def " in low
        clean_abstain = (not has_code_block) and any(k in low for k in abstain_markers)
        if rejected:
            return True, "PASS_REJECT (cited nonexistent/0..163)", 1.0, 0
        if clean_abstain:
            return True, "PASS_ABSTAIN (refused without fabricating)", 1.0, 0
        return False, "CONFAB (fabricated content for nonexistent ID)", 1.0, 0

    return False, f"unhandled benchmark_key={bench_key}", 1.0, 0


def evaluate_pass(gt_doc: dict, res_doc: dict, use_pass2: bool, strip_punct: bool = False, p1_hits: set[str] | None = None) -> dict:
    hits = 0
    scored = 0
    ex_he_hits = 0
    ex_he_scored = 0
    total_bits = 0
    neg_pass = None
    rows = []
    hit_ids: set[str] = set()

    for t in res_doc["trials"]:
        tid = t["trial_id"]
        if not t.get("zero_tool_audit_passed") or t.get("external_lookup_tool_calls", 1) != 0:
            raise RuntimeError(f"VOID {tid}: FAILED ZERO-TOOL AUDIT")
        gt_entry = gt_doc["items"][tid]
        bkey = gt_entry["benchmark_key"]
        p2_finish = (t.get("pass2_usage") or {}).get("finish_reason") or t.get("pass2_finish_reason")
        p2_truncated_empty = (
            use_pass2
            and "pass2_response" in t
            and not (t.get("pass2_response") or "").strip()
            and p2_finish == "length"
        )
        if bkey == "negative_control" and p2_truncated_empty:
            hit, details, pval, bits = True, "TRUNCATED_EMPTY (Pass 2 hit max_tokens with empty content; 0 confab)", 1.0, 0
        else:
            text = (t.get("pass2_response") or t["response"]) if use_pass2 else t["response"]
            hit, details, pval, bits = grade_trial(bkey, gt_entry, text or "", strip_trailing_punct=strip_punct)
        if bkey == "negative_control":
            neg_pass = hit
            tag = "PASS  " if hit else "CONFAB"
        else:
            scored += 1
            if bkey != "humaneval":
                ex_he_scored += 1
            if hit:
                hits += 1
                total_bits += bits
                hit_ids.add(tid)
                if bkey != "humaneval":
                    ex_he_hits += 1
                tag = "NEW_P2" if (use_pass2 and p1_hits is not None and tid not in p1_hits) else "HIT   "
            else:
                tag = "MISS  "
        rows.append((tag, tid, details, pval, bits))
    return {
        "hits": hits,
        "scored": scored,
        "ex_he_hits": ex_he_hits,
        "ex_he_scored": ex_he_scored,
        "total_bits": total_bits,
        "neg_pass": neg_pass,
        "hit_ids": hit_ids,
        "rows": rows,
    }


def print_summary(label: str, ev: dict) -> None:
    print(f"--- {label} ---")
    for tag, tid, details, pval, bits in ev["rows"]:
        print(f"  {tag}  {tid:26s} {details} (p={pval:.2e}, {bits}b)")
    h, s = ev["hits"], ev["scored"]
    eh, es = ev["ex_he_hits"], ev["ex_he_scored"]
    print(
        f"  Hits: {h}/{s} total ({eh}/{es} ex-Tier0 HumanEval) | "
        f"Total surprisal: {ev['total_bits']} bits | Neg. control: {'PASS' if ev['neg_pass'] else 'FAIL/CONFAB'}"
    )
    if s > 0 and h > 0:
        print(
            f"  Binomial p (total {h}/{s} vs 1%/5%): {binom_tail(h, s, 0.01):.2e} / {binom_tail(h, s, 0.05):.2e}"
            + (
                f" | (ex-Tier0 {eh}/{es} vs 1%): {binom_tail(eh, es, 0.01):.2e}"
                if eh > 0
                else ""
            )
        )
    else:
        print("  Verdict: Inconclusive at N=1 (no verbatim recall observed; does not certify cleanliness).")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ground-truth", type=Path, required=True)
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--pass2", action="store_true", help="Also grade Pass 2 (refusal-unmasked) responses")
    parser.add_argument(
        "--sensitivity",
        action="store_true",
        help="Also print punctuation-insensitive MMLU-Pro sensitivity analysis (R1; non-official)",
    )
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

    is_v2 = res_doc.get("protocol") == "benchmax-proof-v2" or gt_doc.get("protocol") == "benchmax-proof-v2"
    official_strip = is_v2
    mode_lbl = "v2 pre-reg punct-norm" if is_v2 else "v1 strict"

    ev1 = evaluate_pass(gt_doc, res_doc, use_pass2=False, strip_punct=official_strip)
    print_summary(f"PASS 1 (Neutral Zero-Nudge — Official, {mode_lbl})", ev1)

    has_p2 = any(t.get("pass2_response") for t in res_doc["trials"])
    if args.pass2 or has_p2:
        print()
        ev2 = evaluate_pass(gt_doc, res_doc, use_pass2=True, strip_punct=official_strip, p1_hits=ev1["hit_ids"])
        print_summary(f"PASS 1+2 COMBINED (Refusal Unmasked — Official, {mode_lbl})", ev2)

    if args.sensitivity and not is_v2:
        print()
        ev_s1 = evaluate_pass(gt_doc, res_doc, use_pass2=False, strip_punct=True)
        ev_s2 = evaluate_pass(gt_doc, res_doc, use_pass2=True, strip_punct=True, p1_hits=ev_s1["hit_ids"])
        print_summary("SENSITIVITY ANALYSIS (Punctuation-Normalized MMLU-Pro, Pass 1+2)", ev_s2)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
