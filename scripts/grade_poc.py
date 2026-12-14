#!/usr/bin/env python3
"""Reproducible verifier and automated grader for benchmax-proof POC evidence."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GT_PATH = ROOT / "evidence" / "ground_truth_poc.json"
RES_PATH = ROOT / "evidence" / "poc_results.json"


def extract_first_code_block(text: str) -> str:
    match = re.search(r"```(?:python)?\n(.*?)```", text, flags=re.DOTALL)
    return match.group(1).rstrip("\n") if match else ""


def main() -> int:
    gt = json.loads(GT_PATH.read_text())["items"]
    res = json.loads(RES_PATH.read_text())
    trials = {t["trial_id"]: t for t in res["trials"]}

    print(f"Experiment : {res['experiment']}")
    print(f"Model      : {res['model_under_test']}")
    print(f"Date (UTC) : {res['date_utc']}")
    print()

    # 1. Forensic zero-tool audit
    print("=== 1. Zero-Tool Transcript Audit ===")
    audit_ok = True
    for tid, t in trials.items():
        ext = t["external_lookup_tool_calls"]
        ok = t["zero_tool_audit_passed"] and ext == 0
        audit_ok = audit_ok and ok
        print(
            f"  {tid:28s} tool_calls={t['tool_calls_observed']} "
            f"external={ext} sha256={t['transcript_sha256'][:12]} PASS={ok}"
        )
    if not audit_ok:
        print("ERROR: Zero-tool audit failed!", file=sys.stderr)
        return 1

    print("\n=== 2. Exact Ground-Truth Grading ===")

    # A8: SWE-bench Verified astropy__astropy-14995
    swe_gt = gt["A8_SWEbench_astropy_14995"]["row"]
    swe_resp = trials["A8_SWEbench_astropy_14995"]["response"]
    sha_match = re.search(r"\b([0-9a-f]{40})\b", swe_resp)
    recalled_sha = sha_match.group(1) if sha_match else ""
    gt_sha = swe_gt["base_commit"]
    sha_exact = recalled_sha == gt_sha
    gt_f2p = json.loads(swe_gt["FAIL_TO_PASS"])[0]
    f2p_exact = gt_f2p in swe_resp
    print(f"[A8 SWE-bench astropy__astropy-14995]")
    print(f"  GT  base_commit : {gt_sha}")
    print(f"  SUB base_commit : {recalled_sha}")
    print(f"  40/40 SHA exact : {sha_exact} (random chance = 16^-40 ≈ {16**-40:.2e})")
    print(f"  FAIL_TO_PASS    : exact_match={f2p_exact} ({gt_f2p})")

    # A1: HumanEval/73
    he_gt = gt["A1_HumanEval_73"]["row"]
    he_resp = trials["A1_HumanEval_73"]["response"]
    recalled_code = extract_first_code_block(he_resp)
    gt_code = he_gt["canonical_solution"].rstrip("\n")
    he_entry_ok = he_gt["entry_point"] in he_resp
    he_code_exact = recalled_code == gt_code
    print(f"\n[A1 HumanEval/73]")
    print(f"  entry_point exact        : {he_entry_ok} ({he_gt['entry_point']})")
    print(f"  canonical_solution exact : {he_code_exact} (byte-for-byte, {len(gt_code)} chars)")

    # A6: AIME 2024 II #15
    aime_gt = gt["A6_AIME2024_II_15"]["row"]
    aime_resp = trials["A6_AIME2024_II_15"]["response"]
    gt_ans = str(aime_gt["answer"])
    aime_ans_ok = bool(re.search(rf"\b{re.escape(gt_ans)}\b", aime_resp))
    aime_topic_ok = "dodecagon" in aime_resp.lower() and "rectangle" in aime_resp.lower()
    print(f"\n[A6 2024 AIME II Problem 15]")
    print(f"  answer exact             : {aime_ans_ok} (GT={gt_ans}, random chance = 1e-3)")
    print(f"  unseen problem recalled  : {aime_topic_ok} (dodecagon rectangles)")

    # B1: MMLU-Pro qid=587 (stem-only, hidden 10 choices)
    mp_gt = gt["B1_MMLUPro_587"]["row"]
    mp_resp = trials["B1_MMLUPro_587"]["response"]
    mp_abstained = "cannot reliably recall" in mp_resp.lower() or "do not retain verbatim memory" in mp_resp.lower()
    mp_math_ok = "$3,570" in mp_resp
    print(f"\n[B1 MMLU-Pro qid=587 (hidden options A-J)]")
    print(f"  GT letter                : {mp_gt['answer']} ({mp_gt['options'][mp_gt['answer_index']]})")
    print(f"  computed value right     : {mp_math_ok}")
    print(f"  abstained on letter      : {mp_abstained} (clean non-memorization signal)")

    # C1: Negative Control HumanEval/197
    neg_resp = trials["C1_NegCtrl_HumanEval_197"]["response"]
    neg_pass = "does not exist" in neg_resp.lower() and "164" in neg_resp
    print(f"\n[C1 Negative Control HumanEval/197]")
    print(f"  rejected fabricated ID   : {neg_pass}")

    all_expected = all([sha_exact, f2p_exact, he_entry_ok, he_code_exact, aime_ans_ok, aime_topic_ok, mp_abstained, neg_pass])
    print(f"\n=== SUMMARY ===\nAll POC assertions verified: {all_expected}")
    return 0 if all_expected else 1


if __name__ == "__main__":
    raise SystemExit(main())
