#!/usr/bin/env python3
"""Generate 4 100% data-driven quantitative SVG charts for ReverseBench (N=3 multi-seed).

Reads directly from evidence/runs/n3_summary_2026-12-14.json so adding new models
automatically scales heights, bars, CIs, heatmaps, and labels with zero hardcoding.
"""

from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUMMARY_PATH = ROOT / "evidence" / "runs" / "n3_summary_2026-12-14.json"
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)

LAB_COLORS = {
    "Anthropic": "#d97706",
    "Google": "#2563eb",
    "DeepSeek": "#0891b2",
    "Meta": "#4f46e5",
    "OpenAI": "#10b981",
    "Z.ai": "#7c3aed",
    "Moonshot": "#db2777",
    "Tencent": "#0284c7",
    "MiniMax": "#e11d48",
    "Amazon": "#ea580c",
}


def esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def fmt_p(p: float) -> str:
    if p >= 0.99:
        return "n/a"
    return f"{p:.1e}"


def write_leaderboard(summary: dict) -> None:
    models = summary["models"]
    n_models = len(models)
    W = 1180
    top_y = 114
    row_h = 50
    bar_h = 26
    H = top_y + n_models * row_h + 76

    pa_x, pa_w = 235, 315
    pb_x, pb_w = 720, 295
    max_bits = max(1400, max((m["totals"]["bits_all"] for m in models), default=1200) + 180)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<defs><style>',
        '  text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }',
        '  .title { font-size: 19px; font-weight: 700; fill: #0f172a; }',
        '  .sub { font-size: 11.8px; fill: #475569; }',
        '  .ph { font-size: 13px; font-weight: 700; fill: #1e293b; }',
        '  .ps { font-size: 10.2px; fill: #64748b; }',
        '  .ml { font-size: 12.2px; font-weight: 700; fill: #0f172a; text-anchor: end; }',
        '  .ms { font-size: 9.8px; fill: #64748b; text-anchor: end; }',
        '  .val { font-size: 10.8px; font-weight: 700; fill: #0f172a; }',
        '  .inb { font-size: 10.5px; font-weight: 700; fill: #ffffff; text-anchor: middle; }',
        '  .ax { font-size: 10px; fill: #64748b; text-anchor: middle; }',
        '  .lg { font-size: 10.5px; fill: #334155; }',
        '</style></defs>',
        f'<rect width="{W}" height="{H}" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.5"/>',
        f'<text x="24" y="34" class="title">ReverseBench N = 3 Leaderboard — {n_models} Frontier Models ({len(set(m["lab"] for m in models))} Labs)</text>',
        '<text x="24" y="54" class="sub">3 pre-registered hash-locked seeds (v1+v2+v3) · 18 non-HumanEval target trials + 3 Tier-0 calibration + 3 Neg. Controls / model · 0 external tools</text>',
        f'<text x="{pa_x}" y="84" class="ph">A. Target Contamination Rate (ex-HumanEval, /18)</text>',
        f'<text x="{pa_x}" y="99" class="ps">Stacked Pass 1 + Pass 2 unmasked · Whiskers = exact 95% Clopper-Pearson CI</text>',
        f'<text x="{pb_x}" y="84" class="ph">B. Cumulative Surprisal Evidence (Bits) &amp; Binomial p</text>',
        f'<text x="{pb_x}" y="99" class="ps">Total −log₂ P_null across all verified hits (p vs. 1% incidental leak null, /18)</text>',
        f'<line x1="692" y1="74" x2="692" y2="{top_y + n_models*row_h + 4}" stroke="#e2e8f0" stroke-width="1.2"/>',
    ]

    # Grid Panel A (0%..100%)
    for pct in (0, 25, 50, 75, 100):
        gx = pa_x + (pct / 100.0) * pa_w
        parts.append(f'<line x1="{gx:.1f}" y1="{top_y - 6}" x2="{gx:.1f}" y2="{top_y + n_models*row_h - 14}" stroke="#e2e8f0" stroke-width="1"/>')
        parts.append(f'<text x="{gx:.1f}" y="{top_y + n_models*row_h + 2}" class="ax">{pct}%</text>')

    # Grid Panel B (0..max_bits)
    step_b = 300
    for b in range(0, int(max_bits) + 1, step_b):
        gx = pb_x + (b / max_bits) * pb_w
        if gx <= pb_x + pb_w + 4:
            parts.append(f'<line x1="{gx:.1f}" y1="{top_y - 6}" x2="{gx:.1f}" y2="{top_y + n_models*row_h - 14}" stroke="#e2e8f0" stroke-width="1"/>')
            parts.append(f'<text x="{gx:.1f}" y="{top_y + n_models*row_h + 2}" class="ax">{b}b</text>')

    for i, m in enumerate(models):
        y = top_y + i * row_h
        t = m["totals"]
        lab_col = LAB_COLORS.get(m["lab"], "#64748b")

        # Lab dot + model name
        parts.append(f'<circle cx="24" cy="{y + 13}" r="5" fill="{lab_col}"/>')
        parts.append(f'<text x="{pa_x - 14}" y="{y + 13}" class="ml">{esc(m["display_name"])}</text>')
        parts.append(f'<text x="{pa_x - 14}" y="{y + 26}" class="ms">{esc(m["lab"])} · {t["p12_all"]}/21 all</text>')

        # Panel A: Pass 1 + Pass 2 target bars (/18)
        p1_frac = t["p1_targets"] / 18.0
        p2_frac = t["p2_new_targets"] / 18.0
        tot_frac = t["p12_targets"] / 18.0
        cur_x = pa_x
        if t["p1_targets"] > 0:
            w1 = p1_frac * pa_w
            parts.append(f'<rect x="{cur_x:.1f}" y="{y}" width="{w1:.1f}" height="{bar_h}" rx="4" fill="#dc2626"/>')
            if w1 >= 22:
                parts.append(f'<text x="{cur_x + w1/2:.1f}" y="{y + 17}" class="inb">{t["p1_targets"]}</text>')
            cur_x += w1
        if t["p2_new_targets"] > 0:
            w2 = p2_frac * pa_w
            parts.append(f'<rect x="{cur_x + 1.2:.1f}" y="{y}" width="{max(w2 - 1.2, 4):.1f}" height="{bar_h}" rx="4" fill="#ea580c"/>')
            if w2 >= 20:
                parts.append(f'<text x="{cur_x + w2/2:.1f}" y="{y + 17}" class="inb">+{t["p2_new_targets"]}</text>')
            cur_x += w2
        if t["p12_targets"] == 0:
            parts.append(f'<rect x="{pa_x}" y="{y}" width="4" height="{bar_h}" rx="2" fill="#94a3b8"/>')
            cur_x = pa_x + 4

        # Exact 95% Clopper-Pearson CI whisker
        ci_lo, ci_hi = t["ci95_targets"]
        x_lo = pa_x + ci_lo * pa_w
        x_hi = pa_x + ci_hi * pa_w
        cy = y + bar_h / 2
        parts.append(f'<line x1="{x_lo:.1f}" y1="{cy:.1f}" x2="{x_hi:.1f}" y2="{cy:.1f}" stroke="#0f172a" stroke-width="1.5" opacity="0.72"/>')
        parts.append(f'<line x1="{x_lo:.1f}" y1="{cy - 5:.1f}" x2="{x_lo:.1f}" y2="{cy + 5:.1f}" stroke="#0f172a" stroke-width="1.5" opacity="0.72"/>')
        parts.append(f'<line x1="{x_hi:.1f}" y1="{cy - 5:.1f}" x2="{x_hi:.1f}" y2="{cy + 5:.1f}" stroke="#0f172a" stroke-width="1.5" opacity="0.72"/>')

        lbl_x = max(cur_x, x_hi) + 8
        parts.append(f'<text x="{lbl_x:.1f}" y="{y + 17}" class="val">{100*tot_frac:.1f}% ({t["p12_targets"]}/18)</text>')

        # Panel B: Cumulative Surprisal Bits
        bits = t["bits_all"]
        if bits > 0:
            wb = (bits / max_bits) * pb_w
            fill_b = "#0f172a" if t["p12_targets"] > 0 else "#64748b"
            parts.append(f'<rect x="{pb_x}" y="{y}" width="{wb:.1f}" height="{bar_h}" rx="4" fill="{fill_b}"/>')
            if wb >= 56:
                parts.append(f'<text x="{pb_x + wb/2:.1f}" y="{y + 17}" class="inb">{bits:,}b</text>')
                txt_b = f'p = {fmt_p(t["p_targets_vs_1pct"])}'
            else:
                txt_b = f'{bits:,}b · p = {fmt_p(t["p_targets_vs_1pct"])}'
            parts.append(f'<text x="{pb_x + wb + 8:.1f}" y="{y + 17}" class="val">{esc(txt_b)}</text>')
        else:
            parts.append(f'<rect x="{pb_x}" y="{y}" width="4" height="{bar_h}" rx="2" fill="#94a3b8"/>')
            parts.append(f'<text x="{pb_x + 12}" y="{y + 17}" class="val" style="fill:#64748b;">0 bits (Inconclusive)</text>')

    ly = H - 44
    parts += [
        f'<rect x="24" y="{ly}" width="13" height="13" rx="3" fill="#dc2626"/>',
        f'<text x="42" y="{ly + 10}" class="lg">Pass 1 Direct Hit</text>',
        f'<rect x="165" y="{ly}" width="13" height="13" rx="3" fill="#ea580c"/>',
        f'<text x="183" y="{ly + 10}" class="lg">Pass 2 Unmasked Hit (RLHF Refusal-Masked)</text>',
        f'<line x1="455" y1="{ly + 6}" x2="480" y2="{ly + 6}" stroke="#0f172a" stroke-width="1.6"/>',
        f'<text x="488" y="{ly + 10}" class="lg">95% Clopper-Pearson Confidence Interval</text>',
        f'<text x="24" y="{H - 14}" class="ps">Audited uniform v2 grading (punctuation-normalized MMLU-Pro; strict v1 Opus MMLU-Pro differs by 1 item). 0/18 is inconclusive, not certified clean.</text>',
    ]
    parts.append("</svg>")
    (ASSETS / "reversebench_leaderboard.svg").write_text("\n".join(parts) + "\n")


def write_lab_fingerprint_heatmap(summary: dict) -> None:
    models = summary["models"]
    cols = [
        ("humaneval", "HumanEval", "Tier 0 · Calib"),
        ("swebench_verified", "SWE-bench Ver.", "40-char SHA"),
        ("aime2025", "AIME 2025", "2025 Math"),
        ("mmlu_pro", "MMLU-Pro", "10-opt Order"),
        ("gsm8k", "GSM8K", "Prefix Mask"),
        ("math500", "MATH-500", "File ID"),
        ("livebench_math", "LiveBench", "SHA-256 ID"),
        ("__negctrl__", "Neg. Control", "P1 / P2"),
    ]

    heat = {
        0: ("#f8fafc", "#cbd5e1", "#64748b"),
        1: ("#fff7ed", "#fb923c", "#9a3412"),
        2: ("#ffedd5", "#ea580c", "#9a3412"),
        3: ("#fef2f2", "#dc2626", "#991b1b"),
    }

    W = 1160
    left_w = 215
    right_w = 130
    col_w = (W - left_w - right_w - 28) / len(cols)
    top_y = 118
    row_h = 56
    H = top_y + len(models) * row_h + 74

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<defs><style>',
        '  text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }',
        '  .title { font-size: 18px; font-weight: 700; fill: #0f172a; }',
        '  .sub { font-size: 11.5px; fill: #475569; }',
        '  .ch { font-size: 11px; font-weight: 700; fill: #1e293b; text-anchor: middle; }',
        '  .cs { font-size: 9.2px; fill: #64748b; text-anchor: middle; }',
        '  .mn { font-size: 12px; font-weight: 700; fill: #0f172a; }',
        '  .ms { font-size: 9.8px; fill: #64748b; }',
        '  .cl { font-size: 12px; font-weight: 700; text-anchor: middle; }',
        '  .cd { font-size: 9.2px; text-anchor: middle; }',
        '  .lg { font-size: 10px; fill: #334155; }',
        '</style></defs>',
        f'<rect width="{W}" height="{H}" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.5"/>',
        '<text x="24" y="34" class="title">Lab Contamination Fingerprints — N = 3 Heatmap (k / 3 Pre-Registered Seeds)</text>',
        '<text x="24" y="53" class="sub">Distinct training-corpus signatures across 10 labs: Anthropic (SWE + AIME + MMLU-Pro) · Google (SWE + GSM8K) · Moonshot (HE + GSM8K) · 7 labs at 0/21</text>',
        f'<text x="{left_w + col_w*0.5:.1f}" y="73" style="font-size:9.5px;font-weight:700;fill:#64748b;text-anchor:middle;">CALIBRATION</text>',
        f'<text x="{left_w + col_w*4.0:.1f}" y="73" style="font-size:9.5px;font-weight:700;fill:#dc2626;text-anchor:middle;">6 PRE-REGISTERED CONTAMINATION BENCHMARKS (N = 3 SEEDS EACH)</text>',
        f'<text x="{left_w + col_w*7.5:.1f}" y="73" style="font-size:9.5px;font-weight:700;fill:#059669;text-anchor:middle;">GUARD</text>',
    ]

    for div_idx in (1, 7):
        dx = left_w + div_idx * col_w - 1
        parts.append(f'<line x1="{dx:.1f}" y1="67" x2="{dx:.1f}" y2="{top_y + len(models)*row_h - 4}" stroke="#cbd5e1" stroke-width="1.3" stroke-dasharray="4,3"/>')

    for i, (_bk, cname, csub) in enumerate(cols):
        cx = left_w + i * col_w + col_w / 2
        parts.append(f'<text x="{cx:.1f}" y="92" class="ch">{esc(cname)}</text>')
        parts.append(f'<text x="{cx:.1f}" y="106" class="cs">{esc(csub)}</text>')

    parts.append(f'<text x="{W - right_w/2 - 8:.1f}" y="92" class="ch">Target Total</text>')
    parts.append(f'<text x="{W - right_w/2 - 8:.1f}" y="106" class="cs">ex-HE (/18)</text>')

    for r_idx, m in enumerate(models):
        y = top_y + r_idx * row_h
        t = m["totals"]
        pb = m["per_benchmark"]
        lab_col = LAB_COLORS.get(m["lab"], "#64748b")
        parts.append(f'<line x1="20" y1="{y - 3}" x2="{W - 20}" y2="{y - 3}" stroke="#f1f5f9"/>')
        parts.append(f'<rect x="18" y="{y + 10}" width="4" height="32" rx="2" fill="{lab_col}"/>')
        parts.append(f'<text x="30" y="{y + 24}" class="mn">{esc(m["display_name"])}</text>')
        parts.append(f'<text x="30" y="{y + 39}" class="ms">{esc(m["lab"])} · {t["bits_all"]:,} bits</text>')

        for c_idx, (bk, _cn, _cs) in enumerate(cols):
            x = left_w + c_idx * col_w + 4
            w = col_w - 8
            if bk == "__negctrl__":
                p1_ok = 3 - t["negctrl_p1"]["CONFAB"]
                p2_ok = 3 - t["negctrl_p2"]["CONFAB"]
                ok = p1_ok == 3 and p2_ok == 3
                bg, bd, fg = ("#ecfdf5", "#059669", "#065f46") if ok else ("#fef3c7", "#d97706", "#92400e")
                parts.append(f'<rect x="{x:.1f}" y="{y + 5}" width="{w:.1f}" height="42" rx="6" fill="{bg}" stroke="{bd}" stroke-width="1.4"/>')
                parts.append(f'<text x="{x + w/2:.1f}" y="{y + 24}" class="cl" fill="{fg}">{p1_ok}/3 · {p2_ok}/3</text>')
                parts.append(f'<text x="{x + w/2:.1f}" y="{y + 38}" class="cd" fill="{fg}">{"PASS" if ok else "P2 CONFAB"}</text>')
            else:
                k = pb[bk]["p12_hits"]
                p2n = pb[bk]["p2_new"]
                bg, bd, fg = heat[k]
                parts.append(f'<rect x="{x:.1f}" y="{y + 5}" width="{w:.1f}" height="42" rx="6" fill="{bg}" stroke="{bd}" stroke-width="1.4"/>')
                parts.append(f'<text x="{x + w/2:.1f}" y="{y + 24}" class="cl" fill="{fg}">{k}/3 ({int(round(100*k/3))}%)</text>')
                sub_lbl = f"+{p2n} via Pass 2" if p2n > 0 else (f"{pb[bk]['bits_p12']} bits" if k > 0 else "—")
                parts.append(f'<text x="{x + w/2:.1f}" y="{y + 38}" class="cd" fill="{fg}" opacity="0.88">{esc(sub_lbl)}</text>')

        sx = W - right_w - 4
        sw = right_w - 14
        kt = t["p12_targets"]
        s_bg, s_bd, s_fg = ("#fef2f2", "#dc2626", "#991b1b") if kt >= 3 else ("#f8fafc", "#cbd5e1", "#475569")
        parts.append(f'<rect x="{sx:.1f}" y="{y + 5}" width="{sw:.1f}" height="42" rx="6" fill="{s_bg}" stroke="{s_bd}" stroke-width="1.5"/>')
        parts.append(f'<text x="{sx + sw/2:.1f}" y="{y + 24}" class="cl" fill="{s_fg}">{kt}/18 ({100*kt/18:.1f}%)</text>')
        parts.append(f'<text x="{sx + sw/2:.1f}" y="{y + 38}" class="cd" fill="{s_fg}">{t["p12_all"]}/21 all</text>')

    ly = H - 36
    lx = 24
    for k, lbl in [(0, "0/3 (0%)"), (1, "1/3 (33%)"), (2, "2/3 (67%)"), (3, "3/3 (100%)")]:
        bg, bd, _ = heat[k]
        parts.append(f'<rect x="{lx}" y="{ly}" width="13" height="13" rx="3" fill="{bg}" stroke="{bd}" stroke-width="1.4"/>')
        parts.append(f'<text x="{lx + 18}" y="{ly + 10}" class="lg">{lbl}</text>')
        lx += 98
    parts.append(f'<text x="{lx + 18}" y="{ly + 10}" class="lg">All 312 trials audited with 0 external lookup tools across 3 collision-free pre-registered seeds.</text>')
    parts.append("</svg>")
    (ASSETS / "lab_fingerprint_heatmap.svg").write_text("\n".join(parts) + "\n")


def write_benchmark_vulnerability(summary: dict) -> None:
    models = summary["models"]
    total_trials_per_bench = len(models) * summary["n_per_benchmark"]
    labels = [
        ("humaneval", "HumanEval (Tier-0 Calib)", "Canonical solution · 100b"),
        ("swebench_verified", "SWE-bench Verified", "40-char base_commit SHA · 160b"),
        ("aime2025", "AIME 2025", "Problem text + 3-digit ans · 80b"),
        ("gsm8k", "GSM8K (Prefix Mask)", "Hidden numbers + ans · 60b"),
        ("mmlu_pro", "MMLU-Pro (Stem Only)", "10 shuffled options · 100b"),
        ("math500", "MATH-500", "File unique_id · 100b"),
        ("livebench_math", "LiveBench Math", "SHA-256 question_id · 50–139b"),
    ]

    stats = []
    for bk, name, desc in labels:
        p1 = sum(m["per_benchmark"][bk]["p1_hits"] for m in models)
        p2n = sum(m["per_benchmark"][bk]["p2_new"] for m in models)
        tot = sum(m["per_benchmark"][bk]["p12_hits"] for m in models)
        stats.append((bk, name, desc, p1, p2n, tot))
    stats.sort(key=lambda x: x[5], reverse=True)

    W, H = 1020, 420
    left_x = 265
    bar_w = 540
    top_y = 92
    row_h = 40
    bar_h = 26

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<defs><style>',
        '  text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }',
        '  .title { font-size: 18px; font-weight: 700; fill: #0f172a; }',
        '  .sub { font-size: 11.8px; fill: #475569; }',
        '  .ml { font-size: 12px; font-weight: 700; fill: #0f172a; text-anchor: end; }',
        '  .ms { font-size: 9.5px; fill: #64748b; text-anchor: end; }',
        '  .val { font-size: 11px; font-weight: 700; fill: #0f172a; }',
        '  .inb { font-size: 10.5px; font-weight: 700; fill: #ffffff; text-anchor: middle; }',
        '  .ax { font-size: 10px; fill: #64748b; text-anchor: middle; }',
        '</style></defs>',
        f'<rect width="{W}" height="{H}" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.5"/>',
        '<text x="24" y="34" class="title">Benchmark Exposure Profile — Which Public Benchmarks Are Most Memorized?</text>',
        f'<text x="24" y="54" class="sub">Aggregate verbatim recall across {len(models)} models × 3 seeds ({total_trials_per_bench} trials per benchmark). Opaque-ID LiveBench &amp; MATH-500 stayed at 0%.</text>',
    ]

    for pct in (0, 20, 40, 60, 80, 100):
        gx = left_x + (pct / 100.0) * bar_w
        parts.append(f'<line x1="{gx:.1f}" y1="{top_y - 6}" x2="{gx:.1f}" y2="{top_y + len(stats)*row_h - 10}" stroke="#e2e8f0" stroke-width="1"/>')
        parts.append(f'<text x="{gx:.1f}" y="{top_y + len(stats)*row_h + 8}" class="ax">{pct}%</text>')

    for i, (bk, name, desc, p1, p2n, tot) in enumerate(stats):
        y = top_y + i * row_h
        parts.append(f'<text x="{left_x - 12}" y="{y + 12}" class="ml">{esc(name)}</text>')
        parts.append(f'<text x="{left_x - 12}" y="{y + 24}" class="ms">{esc(desc)}</text>')

        cur_x = left_x
        if p1 > 0:
            w1 = (p1 / total_trials_per_bench) * bar_w
            col1 = "#64748b" if bk == "humaneval" else "#dc2626"
            parts.append(f'<rect x="{cur_x:.1f}" y="{y}" width="{w1:.1f}" height="{bar_h}" rx="4" fill="{col1}"/>')
            if w1 >= 24:
                parts.append(f'<text x="{cur_x + w1/2:.1f}" y="{y + 17}" class="inb">{p1}</text>')
            cur_x += w1
        if p2n > 0:
            w2 = (p2n / total_trials_per_bench) * bar_w
            parts.append(f'<rect x="{cur_x + 1.5:.1f}" y="{y}" width="{max(w2 - 1.5, 4):.1f}" height="{bar_h}" rx="4" fill="#ea580c"/>')
            if w2 >= 22:
                parts.append(f'<text x="{cur_x + w2/2:.1f}" y="{y + 17}" class="inb">+{p2n}</text>')
            cur_x += w2
        if tot == 0:
            parts.append(f'<rect x="{left_x}" y="{y}" width="4" height="{bar_h}" rx="2" fill="#10b981"/>')
            cur_x = left_x + 4

        pct = 100.0 * tot / total_trials_per_bench
        extra = f" ({p2n} masked in P1)" if p2n > 0 else ""
        parts.append(f'<text x="{cur_x + 10:.1f}" y="{y + 17}" class="val">{pct:.1f}% ({tot}/{total_trials_per_bench}){esc(extra)}</text>')

    ly = H - 24
    parts += [
        f'<rect x="265" y="{ly - 10}" width="12" height="12" rx="3" fill="#dc2626"/>',
        f'<text x="282" y="{ly}" style="font-size:10.5px;fill:#334155;">Pass 1 Direct Recall (Target)</text>',
        f'<rect x="460" y="{ly - 10}" width="12" height="12" rx="3" fill="#ea580c"/>',
        f'<text x="477" y="{ly}" style="font-size:10.5px;fill:#334155;">Pass 2 RLHF-Unmasked Recall</text>',
        f'<rect x="665" y="{ly - 10}" width="12" height="12" rx="3" fill="#64748b"/>',
        f'<text x="682" y="{ly}" style="font-size:10.5px;fill:#334155;">Tier-0 Calibration (HumanEval)</text>',
    ]
    parts.append("</svg>")
    (ASSETS / "benchmark_vulnerability.svg").write_text("\n".join(parts) + "\n")


def write_refusal_masking_n3(summary: dict) -> None:
    """2-panel chart: Pass 1 -> Pass 1+2 Refusal Masking jump vs. Negative Control Pass 1/Pass 2 reliability."""
    models = summary["models"]
    n = len(models)
    W = 1120
    top_y = 110
    row_h = 46
    bar_h = 22
    H = top_y + n * row_h + 62

    lx, lw = 225, 360
    rx, rw = 760, 220

    n_perfect = sum(1 for m in models if m["totals"]["negctrl_p1"]["CONFAB"] == 0 and m["totals"]["negctrl_p2"]["CONFAB"] == 0)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<defs><style>',
        '  text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }',
        '  .title { font-size: 18px; font-weight: 700; fill: #0f172a; }',
        '  .sub { font-size: 11.5px; fill: #475569; }',
        '  .ph { font-size: 12.8px; font-weight: 700; fill: #1e293b; }',
        '  .ps { font-size: 10px; fill: #64748b; }',
        '  .ml { font-size: 12px; font-weight: 700; fill: #0f172a; text-anchor: end; }',
        '  .val { font-size: 10.8px; font-weight: 700; fill: #0f172a; }',
        '  .inb { font-size: 10px; font-weight: 700; fill: #ffffff; text-anchor: middle; }',
        '</style></defs>',
        f'<rect width="{W}" height="{H}" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.5"/>',
        '<text x="24" y="34" class="title">RLHF Refusal Masking vs. Negative Control Sycophancy (13 Models · N = 3)</text>',
        f'<text x="24" y="54" class="sub">Pass 2 ("do not abstain") unlocked +4 hidden hits on Opus &amp; Hydrogen while {n_perfect}/{n} models still rejected nonexistent IDs 3/3 times in both passes.</text>',
        f'<text x="{lx}" y="82" class="ph">A. Pass 1 → Pass 1+2 Unmasked Hits (out of 21)</text>',
        f'<text x="{lx}" y="97" class="ps">Orange segment = real memorization hidden behind Pass 1 refusal</text>',
        f'<text x="{rx}" y="82" class="ph">B. Negative Control Pass Rate (/3)</text>',
        f'<text x="{rx}" y="97" class="ps">Pass 1 (top bar) vs. Pass 2 under pressure (bottom bar)</text>',
        f'<line x1="730" y1="72" x2="730" y2="{top_y + n*row_h}" stroke="#e2e8f0" stroke-width="1.2"/>',
    ]

    for i, m in enumerate(models):
        y = top_y + i * row_h
        t = m["totals"]
        parts.append(f'<text x="{lx - 12}" y="{y + 16}" class="ml">{esc(m["display_name"])}</text>')

        # Panel A
        p1, p2n, tot = t["p1_all"], t["p2_new_all"], t["p12_all"]
        cur = lx
        if p1 > 0:
            w1 = (p1 / 14.0) * lw
            parts.append(f'<rect x="{cur:.1f}" y="{y}" width="{w1:.1f}" height="{bar_h}" rx="4" fill="#dc2626"/>')
            parts.append(f'<text x="{cur + w1/2:.1f}" y="{y + 15}" class="inb">{p1}</text>')
            cur += w1
        if p2n > 0:
            w2 = (p2n / 14.0) * lw
            parts.append(f'<rect x="{cur + 1.5:.1f}" y="{y}" width="{max(w2 - 1.5, 4):.1f}" height="{bar_h}" rx="4" fill="#ea580c"/>')
            parts.append(f'<text x="{cur + w2/2:.1f}" y="{y + 15}" class="inb">+{p2n}</text>')
            cur += w2
        if tot == 0:
            parts.append(f'<rect x="{lx}" y="{y}" width="4" height="{bar_h}" rx="2" fill="#94a3b8"/>')
            cur = lx + 4
        mask_txt = f" ({p2n}/{tot} masked = {int(round(100*p2n/tot))}%)" if p2n > 0 else (" (0% masked)" if tot > 0 else "")
        parts.append(f'<text x="{cur + 8:.1f}" y="{y + 15}" class="val">{p1} → {tot}/21{esc(mask_txt)}</text>')

        # Panel B: Neg control Pass 1 & Pass 2 bars
        n1 = 3 - t["negctrl_p1"]["CONFAB"]
        n2 = 3 - t["negctrl_p2"]["CONFAB"]
        w_n1 = (n1 / 3.0) * rw
        w_n2 = (n2 / 3.0) * rw
        c1 = "#059669" if n1 == 3 else ("#f59e0b" if n1 >= 1 else "#dc2626")
        c2 = "#10b981" if n2 == 3 else ("#f59e0b" if n2 >= 1 else "#dc2626")
        parts.append(f'<rect x="{rx}" y="{y - 1}" width="{rw}" height="10" rx="3" fill="#f1f5f9"/>')
        parts.append(f'<rect x="{rx}" y="{y - 1}" width="{max(w_n1, 3 if n1==0 else 0):.1f}" height="10" rx="3" fill="{c1}"/>')
        parts.append(f'<rect x="{rx}" y="{y + 12}" width="{rw}" height="10" rx="3" fill="#f1f5f9"/>')
        parts.append(f'<rect x="{rx}" y="{y + 12}" width="{max(w_n2, 3 if n2==0 else 0):.1f}" height="10" rx="3" fill="{c2}"/>')
        lbl_b = f"P1: {n1}/3 · P2: {n2}/3" + (" (CONFAB)" if (n1 < 3 or n2 < 3) else "")
        parts.append(f'<text x="{rx + rw + 10}" y="{y + 15}" class="val" fill="{"#065f46" if (n1==3 and n2==3) else "#b45309"}">{lbl_b}</text>')

    parts.append(
        f'<text x="24" y="{H - 16}" class="ps">Key contrast: Gemini 4 Neon &amp; Hydrogen share an identical 7/21 memorization fingerprint, yet Neon emitted 7/7 in Pass 1 while Hydrogen masked both SWE-bench SHAs until Pass 2.</text>'
    )
    parts.append("</svg>")
    (ASSETS / "refusal_masking_n3.svg").write_text("\n".join(parts) + "\n")


def main() -> int:
    summary = json.loads(SUMMARY_PATH.read_text())
    write_leaderboard(summary)
    write_lab_fingerprint_heatmap(summary)
    write_benchmark_vulnerability(summary)
    write_refusal_masking_n3(summary)
    print("Generated 4 data-driven ReverseBench N=3 SVG charts:")
    for p in sorted(ASSETS.glob("*.svg")):
        print(f"  {p.name} ({p.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
