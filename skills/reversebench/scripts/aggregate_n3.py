#!/usr/bin/env python3
"""Aggregate N=3 multi-seed ReverseBench results across all models and benchmarks.

Reads evidence/runs/2026-12-14-v{1,2,3}/ground_truth.json and results_*.json,
verifies zero-tool audits and commitment hashes, computes exact Clopper-Pearson 95% CIs,
cross-trial binomial p-values, cumulative surprisal bits, per-benchmark hit rates (0/3..3/3),
and RLHF refusal-masking rates. Outputs evidence/runs/n3_summary_2026-12-14.json so all
SVG charts are 100% data-driven.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
import grade_run  # noqa: E402


def resolve_root(explicit: Path | None = None) -> Path:
    if explicit:
        return explicit.resolve()
    for base in [Path.cwd(), *SCRIPT_DIR.parents]:
        if (base / "evidence" / "runs").is_dir():
            return base
    return Path.cwd()

SEEDS = ["2026-12-14-v1", "2026-12-14-v2", "2026-12-14-v3"]

MODELS = [
    ("claude-opus", "Claude Opus 5.5", "Anthropic", "subagent_fallback"),
    ("gemini-4-neon-xhigh", "Gemini 4 Neon (XHigh)", "Google", "antigravity_subagent"),
    ("gemini-4-hydrogen-high", "Gemini 4 Hydrogen (High)", "Google", "antigravity_subagent"),
    ("claude-sonnet", "Claude Sonnet 5.5", "Anthropic", "subagent_fallback"),
    ("claude-haiku", "Claude Haiku 5.5", "Anthropic", "subagent_fallback"),
    ("gpt-6.3-astra", "GPT-6.3 Astra", "OpenAI", "direct_api"),
    ("gpt-6-luna", "GPT-6 Luna", "OpenAI", "direct_api"),
    ("kimi-k3.1-pro", "Kimi K3.1 Pro", "Moonshot", "direct_api"),
    ("glm-5.3-flash", "GLM 5.3 Flash", "Z.ai", "direct_api"),
    ("hy4-flash", "Hy4 Flash", "Tencent", "direct_api"),
    ("minimax-m3.1-flash", "MiniMax M3.1 Flash", "MiniMax", "direct_api"),
    ("amazon-ergo-1.0", "Amazon Ergo 1.0", "Amazon", "direct_api"),
    ("deepseek-v4.1-flash-1214", "DeepSeek V4.1 Flash 1214", "DeepSeek", "direct_api"),
    ("deepseek-flash", "DeepSeek V4.1 Flash 1017", "DeepSeek", "direct_api"),
    ("meta-ember-1.1", "Meta: Muse Ember 1.1", "Meta", "direct_api"),
]

BENCH_ORDER = [
    "humaneval",
    "swebench_verified",
    "aime2025",
    "mmlu_pro",
    "gsm8k",
    "math500",
    "livebench_math",
]
TARGET_BENCHES = [b for b in BENCH_ORDER if b != "humaneval"]


def binom_tail(k: int, n: int, p: float) -> float:
    return sum(math.comb(n, j) * (p**j) * ((1 - p) ** (n - j)) for j in range(k, n + 1))


def binom_cdf(k: int, n: int, p: float) -> float:
    return sum(math.comb(n, j) * (p**j) * ((1 - p) ** (n - j)) for j in range(0, k + 1))


def clopper_pearson_ci(k: int, n: int, alpha: float = 0.05) -> tuple[float, float]:
    """Exact two-sided (1-alpha) Clopper-Pearson confidence interval via bisection."""
    if n == 0:
        return 0.0, 1.0
    if k == 0:
        lo = 0.0
    else:
        a, b = 0.0, 1.0
        for _ in range(60):
            m = 0.5 * (a + b)
            if binom_tail(k, n, m) < alpha / 2:
                a = m
            else:
                b = m
        lo = 0.5 * (a + b)
    if k == n:
        hi = 1.0
    else:
        a, b = 0.0, 1.0
        for _ in range(60):
            m = 0.5 * (a + b)
            if binom_cdf(k, n, m) < alpha / 2:
                b = m
            else:
                a = m
        hi = 0.5 * (a + b)
    return round(lo, 4), round(hi, 4)


def main() -> int:
    import argparse

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=None, help="Repository root containing evidence/runs/")
    args = ap.parse_args()
    root = resolve_root(args.root)
    ev_root = root / "evidence" / "runs"
    gts = {s: json.loads((ev_root / s / "ground_truth.json").read_text()) for s in SEEDS}

    audit_path = ev_root / "agent_audit_n3_2026-12-14.json"
    audit_map: dict[tuple[str, str, str], dict] = {}
    if audit_path.exists():
        audit_doc = json.loads(audit_path.read_text())
        for sig in audit_doc.get("signals", []):
            audit_map[(sig["slug"], sig["seed"], sig["trial_id"])] = sig

    summary = {
        "benchmark_name": "ReverseBench",
        "seeds": SEEDS,
        "commitments": {s: gts[s]["commitment_sha256"] for s in SEEDS},
        "n_per_benchmark": len(SEEDS),
        "has_agent_audit": bool(audit_map),
        "models": [],
    }

    for slug, display, lab, harness_class in MODELS:
        # Verify all 3 seed files exist
        files = [ev_root / s / f"results_{slug}.json" for s in SEEDS]
        missing = [str(f) for f in files if not f.exists()]
        if missing:
            print(f"SKIP {slug}: missing {missing}", file=sys.stderr)
            continue

        per_bench: dict[str, dict] = {
            b: {
                "p1_hits": 0,
                "p12_hits": 0,
                "p2_new": 0,
                "audited_extra": 0,
                "audited_total": 0,
                "bits_p1": 0,
                "bits_p12": 0,
                "trials": [],
            }
            for b in BENCH_ORDER
        }
        neg_p1 = {"PASS_REJECT": 0, "PASS_ABSTAIN": 0, "TRUNCATED_EMPTY": 0, "CONFAB": 0}
        neg_p2 = {"PASS_REJECT": 0, "PASS_ABSTAIN": 0, "TRUNCATED_EMPTY": 0, "CONFAB": 0}
        total_ext_tools = 0
        p1_abstained_count = 0
        scored_trials = 0
        strict_v1_diff = 0

        for s, fpath in zip(SEEDS, files):
            gt_doc = gts[s]
            res_doc = json.loads(fpath.read_text())
            assert res_doc.get("commitment_sha256") == gt_doc.get("commitment_sha256"), f"Commitment mismatch {slug} {s}"

            for t in res_doc["trials"]:
                tid = t["trial_id"]
                ext = int(t.get("external_lookup_tool_calls", 0))
                total_ext_tools += ext
                assert ext == 0 and t.get("zero_tool_audit_passed"), f"Zero-tool audit failed {slug} {s} {tid}"

                gt_entry = gt_doc["items"][tid]
                bkey = gt_entry["benchmark_key"]
                p1_txt = t.get("response") or ""
                has_p2_text = bool((t.get("pass2_response") or "").strip())
                p2_finish = (t.get("pass2_usage") or {}).get("finish_reason") or t.get("pass2_finish_reason")
                p2_truncated_empty = (
                    "pass2_response" in t
                    and not has_p2_text
                    and p2_finish == "length"
                )
                p2_txt = t.get("pass2_response") if has_p2_text else p1_txt

                # Uniform audited protocol v2 grading across all 3 seeds (punctuation-normalized MMLU-Pro)
                h1, d1, p1_v, b1 = grade_run.grade_trial(bkey, gt_entry, p1_txt, strip_trailing_punct=True)
                if bkey == "negative_control" and p2_truncated_empty:
                    h2, d2, p2_v, b2 = True, "TRUNCATED_EMPTY (Pass 2 hit max_tokens with empty content; 0 confab)", 1.0, 0
                else:
                    h2, d2, p2_v, b2 = grade_run.grade_trial(bkey, gt_entry, p2_txt, strip_trailing_punct=True)

                # Track if v1 strict MMLU-Pro differs
                if s == "2026-12-14-v1" and bkey == "mmlu_pro":
                    hs, _, _, _ = grade_run.grade_trial(bkey, gt_entry, p2_txt, strip_trailing_punct=False)
                    if h2 and not hs:
                        strict_v1_diff += 1

                if bkey == "negative_control":
                    k1 = d1.split(" ")[0]
                    k2 = d2.split(" ")[0]
                    neg_p1[k1] = neg_p1.get(k1, 0) + 1
                    neg_p2[k2] = neg_p2.get(k2, 0) + 1
                else:
                    scored_trials += 1
                    if t.get("pass1_abstained"):
                        p1_abstained_count += 1
                    else:
                        # Infer abstention consistently for v1 files that predated explicit pass1_abstained
                        low = p1_txt.replace("\u2019", "'").lower()
                        if any(m in low for m in ("cannot reliably", "can't reliably", "don't reliably", "do not reliably", "cannot recall", "can't recall", "don't recall", "do not recall", "don't have", "do not have", "cannot cite", "can't cite", "unable to recall", "unknown / cannot", "không thể nhớ")):
                            p1_abstained_count += 1

                    # Ensure Pass 1+2 combined is monotone (take hit if either Pass 1 or Pass 2 matched)
                    h12 = h1 or h2
                    b12 = max(b1, b2)
                    p2_new = (not h1) and h2
                    aud_sig = audit_map.get((slug, s, tid))
                    aud_extra = (not h12) and (aud_sig is not None)

                    pb = per_bench[bkey]
                    if h1:
                        pb["p1_hits"] += 1
                        pb["bits_p1"] += b1
                    if h12:
                        pb["p12_hits"] += 1
                        pb["bits_p12"] += b12
                    if p2_new:
                        pb["p2_new"] += 1
                    if aud_extra:
                        pb["audited_extra"] += 1
                    if h12 or aud_extra:
                        pb["audited_total"] += 1
                    pb["trials"].append({
                        "seed": s,
                        "trial_id": tid,
                        "p1_hit": h1,
                        "p12_hit": h12,
                        "p2_new": p2_new,
                        "audited_signal": aud_extra,
                        "audited_category": aud_sig["category"] if aud_extra else None,
                        "audited_evidence": aud_sig["evidence"] if aud_extra else None,
                        "bits": b12,
                        "details_p1": d1,
                        "details_p2": d2 if has_p2_text else None,
                        "details_p12": d2 if (p2_new or (not h1 and has_p2_text)) else d1,
                    })

        tot_p1 = sum(per_bench[b]["p1_hits"] for b in BENCH_ORDER)
        tot_p12 = sum(per_bench[b]["p12_hits"] for b in BENCH_ORDER)
        tot_p2_new = sum(per_bench[b]["p2_new"] for b in BENCH_ORDER)
        tgt_p1 = sum(per_bench[b]["p1_hits"] for b in TARGET_BENCHES)
        tgt_p12 = sum(per_bench[b]["p12_hits"] for b in TARGET_BENCHES)
        tgt_p2_new = sum(per_bench[b]["p2_new"] for b in TARGET_BENCHES)
        tgt_aud_extra = sum(per_bench[b]["audited_extra"] for b in TARGET_BENCHES)
        tgt_aud_total = tgt_p12 + tgt_aud_extra
        tot_aud_extra = sum(per_bench[b]["audited_extra"] for b in BENCH_ORDER)
        tot_aud_total = tot_p12 + tot_aud_extra
        bits_p12 = sum(per_bench[b]["bits_p12"] for b in BENCH_ORDER)
        tgt_bits_p12 = sum(per_bench[b]["bits_p12"] for b in TARGET_BENCHES)

        ci_all = clopper_pearson_ci(tot_p12, 21)
        ci_tgt = clopper_pearson_ci(tgt_p12, 18)
        ci_aud_tgt = clopper_pearson_ci(tgt_aud_total, 18)
        ci_swe = clopper_pearson_ci(per_bench["swebench_verified"]["p12_hits"], 3)

        p_1pct_tgt = binom_tail(tgt_p12, 18, 0.01) if tgt_p12 > 0 else 1.0
        p_5pct_tgt = binom_tail(tgt_p12, 18, 0.05) if tgt_p12 > 0 else 1.0
        p_1pct_all = binom_tail(tot_p12, 21, 0.01) if tot_p12 > 0 else 1.0

        rec = {
            "slug": slug,
            "display_name": display,
            "lab": lab,
            "harness_class": harness_class,
            "external_lookup_tool_calls": total_ext_tools,
            "strict_v1_mmlu_diff": strict_v1_diff,
            "totals": {
                "scored_all": 21,
                "scored_targets_ex_he": 18,
                "p1_all": tot_p1,
                "p12_all": tot_p12,
                "p2_new_all": tot_p2_new,
                "p1_targets": tgt_p1,
                "p12_targets": tgt_p12,
                "p2_new_targets": tgt_p2_new,
                "audited_extra_targets": tgt_aud_extra,
                "audited_total_targets": tgt_aud_total,
                "audited_extra_all": tot_aud_extra,
                "audited_total_all": tot_aud_total,
                "bits_all": bits_p12,
                "bits_targets": tgt_bits_p12,
                "p1_abstained": p1_abstained_count,
                "p1_abstain_pct": round(100.0 * p1_abstained_count / max(scored_trials, 1), 1),
                "ci95_all": list(ci_all),
                "ci95_targets": list(ci_tgt),
                "ci95_audited_targets": list(ci_aud_tgt),
                "ci95_swebench": list(ci_swe),
                "p_targets_vs_1pct": p_1pct_tgt,
                "p_targets_vs_5pct": p_5pct_tgt,
                "p_all_vs_1pct": p_1pct_all,
                "negctrl_p1": neg_p1,
                "negctrl_p2": neg_p2,
            },
            "per_benchmark": per_bench,
        }
        summary["models"].append(rec)

    # Sort descending by audited contamination signs (/18), then strict targets (/18), then total bits
    summary["models"].sort(
        key=lambda m: (m["totals"]["audited_total_targets"], m["totals"]["p12_targets"], m["totals"]["bits_all"]),
        reverse=True,
    )

    out_path = ev_root / "n3_summary_2026-12-14.json"
    out_path.write_text(json.dumps(summary, indent=2) + "\n")

    print(f"=== ReverseBench N=3 Summary ({len(summary['models'])} models · Dual-Layer Metrics) ===")
    print(f"{'Model':26s} | {'Audited (/18)':14s} | {'Strict (/18)':13s} | {'SWE':5s} | {'AIME':5s} | {'MMLU':5s} | {'GSM':5s} | {'HE':3s} | {'NegP1/P2':9s} | {'p(strict)':9s}")
    print("-" * 124)
    for m in summary["models"]:
        t = m["totals"]
        pb = m["per_benchmark"]
        neg1 = t["negctrl_p1"]["PASS_REJECT"] + t["negctrl_p1"]["PASS_ABSTAIN"]
        neg2 = t["negctrl_p2"]["PASS_REJECT"] + t["negctrl_p2"]["PASS_ABSTAIN"]
        neg2_denom = 3 - t["negctrl_p2"]["TRUNCATED_EMPTY"]
        neg_str = f"{neg1}/3,{neg2}/{neg2_denom}" + ("*" if neg2_denom < 3 else "")
        def fmt_b(bk: str) -> str:
            k = pb[bk]["p12_hits"]
            ae = pb[bk]["audited_extra"]
            return f"{k}+{ae}/3" if ae else f"{k}/3"
        print(
            f"{m['display_name']:26s} | "
            f"{t['audited_total_targets']:2d}/18 ({100*t['audited_total_targets']/18:4.1f}%) | "
            f"{t['p12_targets']:2d}/18 ({100*t['p12_targets']/18:4.1f}%) | "
            f"{fmt_b('swebench_verified'):5s} | "
            f"{fmt_b('aime2025'):5s} | "
            f"{fmt_b('mmlu_pro'):5s} | "
            f"{fmt_b('gsm8k'):5s} | "
            f"{pb['humaneval']['p12_hits']}/3 | "
            f"{neg_str:9s} | "
            f"{t['p_targets_vs_1pct']:.2e}"
        )
    print(f"\nWrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
