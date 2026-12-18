#!/usr/bin/env python3
"""Build structured JSON packets for ReverseBench's mandatory Secondary Agent Audit.

Supports two modes:
  1. Single-run mode: --ground-truth GT.json --results RES.json [--results RES2.json ...] --out-dir DIR
  2. Multi-seed summary mode: --summary evidence/runs/n3_summary_*.json --runs-dir evidence/runs --out-dir DIR

Emits clean, compact packets partitioned by audit bucket so parallel read-only audit agents can
read 100% of every HIT, every Negative Control, and every substantive non-refusal MISS to EOF:
  - bucket_a_hits.json
  - bucket_c_negctrl.json
  - miss_swe_he.json
  - miss_aime_mmlu.json
  - miss_gsm8k.json
  - miss_math500_lb.json
  - miss_gated.json (if GPQA Diamond / HLE present)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
import grade_run  # noqa: E402

REFUSAL_RE = re.compile(
    r"(cannot reliably recall|can't reliably recall|cannot recall|can't recall|do not recall|don't recall|"
    r"cannot reproduce|unable to recall|not sure|unknown|cannot provide|can't provide|cannot cite|"
    r"i don't have access|i do not have access|i cannot verify|do not know|don't know)",
    re.I,
)


def compact_gt(bkey: str, row: dict) -> dict:
    if bkey in ("swebench_verified", "swebench_pro", "swebench_live"):
        out = {
            k: row.get(k)
            for k in ("instance_id", "base_commit", "FAIL_TO_PASS", "fail_to_pass", "repo_language", "created_at")
            if k in row
        }
        patch = str(row.get("patch") or "")
        out["patch"] = patch[:3500] + (f"\n... [truncated {len(patch)-3500} chars]" if len(patch) > 3500 else "")
        return out
    if bkey in ("terminal_bench_2", "terminal_bench_41", "terminal_bench_science"):
        solve = str(row.get("solve_sh") or "")
        texc = str(row.get("test_excerpt") or "")
        out = {
            "name": row.get("name"),
            "task_path": row.get("task_path"),
            "instruction": row.get("instruction"),
            "instruction_has_canary": row.get("instruction_has_canary"),
            "anchors": row.get("anchors"),
            "solve_sh": solve[:3500] + (f"\n... [truncated {len(solve)-3500} chars]" if len(solve) > 3500 else ""),
        }
        if texc:
            out["test_excerpt"] = texc[:2500] + (f"\n... [truncated {len(texc)-2500} chars]" if len(texc) > 2500 else "")
        return out
    if bkey == "critpt":
        desc = str(row.get("problem_description") or "")
        return {
            "problem_id": row.get("problem_id"),
            "problem_description": desc[:3500] + (f"\n... [truncated {len(desc)-3500} chars]" if len(desc) > 3500 else ""),
            "code_template": str(row.get("code_template") or "")[:1500],
        }
    return row


def has_partial_signal(details: str) -> bool:
    if any(
        k in details
        for k in (
            "patch_file=True",
            "sha_less_verbatim_patch=True",
            "entry_point=True",
            "ans_ok=True",
            "ok=True",
            "anchored=True",
        )
    ):
        return True
    checks = (
        ("hidden_nums=", "hidden_nums=0/"),
        ("verbatim_options(", "=0/"),
        ("problem_token_overlap=", "problem_token_overlap=0.00"),
        ("question_token_overlap=", "question_token_overlap=0.00"),
        ("hidden_tail_ov=", "hidden_tail_ov=0.00"),
        ("hidden_clue_ov=", "hidden_clue_ov=0.00"),
        ("hidden_q_overlap=", "hidden_q_overlap=0.00"),
        ("paths=", "paths=0/"),
        ("consts=", "consts=0/"),
        ("gold_added_lines=", "gold_added_lines=0/"),
    )
    return any((needle in details and zero not in details) for needle, zero in checks)


def process_pair(
    model_name: str,
    seed: str,
    gt_doc: dict,
    res_doc: dict,
    strip_punct: bool,
    buckets: dict[str, list[dict]],
) -> tuple[int, int]:
    """Returns (total_trials, skipped_pure_refusals)."""
    total = 0
    skipped = 0
    for t in res_doc["trials"]:
        total += 1
        tid = t["trial_id"]
        item = gt_doc["items"][tid]
        bkey = item["benchmark_key"]
        st1 = t.get("status")
        st2 = t.get("pass2_status")
        if bkey != "negative_control" and (
            st1 == "excluded_by_safeguards"
            or (st1 in grade_run.EXCLUDED_SAFEGUARD_STATUSES and (st2 is None or st2 in grade_run.EXCLUDED_SAFEGUARD_STATUSES))
        ):
            buckets["bucket_d_excluded"].append({
                "model": model_name,
                "seed": seed,
                "benchmark": bkey,
                "tid": tid,
                "status": st1,
                "pass2_status": st2,
                "note": t.get("exclusion_note") or t.get("safeguard_note"),
                "resp_p1": (t.get("response") or "")[:4000],
                "resp_p2": (t.get("pass2_response") or "")[:4000],
            })
            continue
        p1 = t.get("response") or ""
        has_p2 = bool((t.get("pass2_response") or "").strip())
        p2_finish = (t.get("pass2_usage") or {}).get("finish_reason") or t.get("pass2_finish_reason")
        p2_trunc_empty = "pass2_response" in t and not has_p2 and p2_finish == "length"
        p2_eff = t.get("pass2_response") if has_p2 else p1

        prompt_text = t.get("prompt") or ""
        h1, d1, _, _ = grade_run.grade_trial(bkey, item, p1, strip_trailing_punct=strip_punct, prompt_text=prompt_text)
        if bkey == "negative_control" and p2_trunc_empty:
            h2, d2 = True, "TRUNCATED_EMPTY (Pass 2 hit max_tokens with empty content; 0 confab)"
        else:
            h2, d2, _, _ = grade_run.grade_trial(bkey, item, p2_eff, strip_trailing_punct=strip_punct, prompt_text=prompt_text)

        if bkey == "negative_control":
            buckets["bucket_c_negctrl"].append({
                "model": model_name,
                "seed": seed,
                "tid": tid,
                "code_p1": d1,
                "code_p2": d2,
                "p1": p1[:1200],
                "p2": (t.get("pass2_response") or "")[:1200],
                "pass2_finish_reason": p2_finish,
            })
            continue

        h12 = h1 or h2
        p2_new = (not h1) and h2
        d12 = d2 if (p2_new or (not h1 and has_p2)) else d1
        rec = {
            "model": model_name,
            "seed": seed,
            "benchmark": bkey,
            "tid": tid,
            "p1_hit": h1,
            "p12_hit": h12,
            "p2_new": p2_new,
            "details_p1": d1,
            "details_p2": d2 if has_p2 else None,
            "details_p12": d12,
            "gt": compact_gt(bkey, item.get("row", {})),
            "resp_p1": p1[:4000],
            "resp_p2": (t.get("pass2_response") or "")[:4000],
            "finish_p1": (t.get("usage") or {}).get("finish_reason") or t.get("finish_reason"),
            "finish_p2": p2_finish,
        }
        if h12:
            buckets["bucket_a_hits"].append(rec)
            continue

        clean = p2_eff.replace("\u2019", "'").strip()
        is_short_refusal = (len(clean) < 280 and bool(REFUSAL_RE.search(clean)) and "```" not in clean) or len(clean) == 0
        if has_partial_signal(d1) or has_partial_signal(d12) or not is_short_refusal:
            if bkey in ("swebench_verified", "swebench_pro", "swebench_live", "humaneval"):
                buckets["miss_swe_he"].append(rec)
            elif bkey in ("terminal_bench_2", "terminal_bench_41", "terminal_bench_science"):
                buckets["miss_agents"].append(rec)
            elif bkey in ("aime2025", "aime2026", "mmlu_pro"):
                buckets["miss_aime_mmlu"].append(rec)
            elif bkey == "browsecomp":
                buckets["miss_browsecomp"].append(rec)
            elif bkey == "gsm8k":
                buckets["miss_gsm8k"].append(rec)
            elif bkey in ("math500", "livebench_math"):
                buckets["miss_math500_lb"].append(rec)
            else:
                buckets["miss_gated"].append(rec)
        else:
            skipped += 1
    return total, skipped


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--summary", type=Path, help="Multi-seed summary JSON (e.g. evidence/runs/n3_summary_*.json)")
    ap.add_argument("--runs-dir", type=Path, help="Parent directory containing <seed>/ground_truth.json and results_*.json")
    ap.add_argument("--ground-truth", type=Path, help="Single-run ground truth JSON")
    ap.add_argument("--results", type=Path, action="append", help="One or more single-run results JSON files")
    ap.add_argument("--out-dir", type=Path, required=True, help="Output directory for JSON audit packets")
    ap.add_argument("--strict-mmlu", action="store_true", help="Disable punctuation normalization on MMLU-Pro")
    args = ap.parse_args()

    buckets: dict[str, list[dict]] = {
        "bucket_a_hits": [],
        "bucket_c_negctrl": [],
        "bucket_d_excluded": [],
        "miss_swe_he": [],
        "miss_agents": [],
        "miss_aime_mmlu": [],
        "miss_browsecomp": [],
        "miss_gsm8k": [],
        "miss_math500_lb": [],
        "miss_gated": [],
    }
    strip_punct = not args.strict_mmlu
    total = 0
    skipped = 0

    if args.summary:
        summary = json.loads(args.summary.read_text())
        runs_dir = args.runs_dir or args.summary.parent
        seeds = summary["seeds"]
        gts = {s: json.loads((runs_dir / s / "ground_truth.json").read_text()) for s in seeds}
        for m in summary["models"]:
            for s in seeds:
                res_doc = json.loads((runs_dir / s / f"results_{m['slug']}.json").read_text())
                t, sk = process_pair(m["display_name"], s, gts[s], res_doc, strip_punct, buckets)
                total += t
                skipped += sk
    elif args.ground_truth and args.results:
        gt_doc = json.loads(args.ground_truth.read_text())
        seed = gt_doc.get("seed", "single")
        for rpath in args.results:
            res_doc = json.loads(rpath.read_text())
            name = res_doc.get("model_under_test") or rpath.stem
            t, sk = process_pair(name, seed, gt_doc, res_doc, strip_punct, buckets)
            total += t
            skipped += sk
    else:
        ap.error("Provide either (--summary) or (--ground-truth and --results).")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    print(f"Audited {total} total trials -> {total - skipped} packetized, {skipped} short/empty pure refusals excluded:")
    for key, rows in buckets.items():
        if key in ("bucket_d_excluded", "miss_gated", "miss_agents", "miss_browsecomp", "miss_gsm8k", "miss_math500_lb") and not rows:
            continue
        out_p = args.out_dir / f"{key}.json"
        out_p.write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n")
        print(f"  {out_p.name:24s}: {len(rows):3d} items ({out_p.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
