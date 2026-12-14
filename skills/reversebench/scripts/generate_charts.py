#!/usr/bin/env python3
"""Generate 4 crystal-clear, social-media-ready SVG charts for ReverseBench (N=3, 13 models).

Reads directly from evidence/runs/n3_summary_2026-12-14.json.
Hero chart (reversebench_leaderboard.svg) is 1200x675 (exact 16:9 share card for X/HN/Reddit)
with unmistakable 'LOWER IS BETTER' framing and zero insider jargon.
"""

from __future__ import annotations

import html
import json
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent


def resolve_root(explicit: Path | None = None) -> Path:
    if explicit:
        return explicit.resolve()
    for base in [Path.cwd(), *SCRIPT_DIR.parents]:
        if (base / "evidence" / "runs").is_dir():
            return base
    return Path.cwd()


ROOT = resolve_root()
SUMMARY_PATH = ROOT / "evidence" / "runs" / "n3_summary_2026-12-14.json"
ASSETS = ROOT / "assets"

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


def summarize_hits_plain(m: dict) -> str:
    pb = m["per_benchmark"]
    bits = []
    if pb["swebench_verified"]["p12_hits"]:
        k = pb["swebench_verified"]["p12_hits"]
        p2 = pb["swebench_verified"]["p2_new"]
        suffix = " (hidden in P1)" if p2 == k else (f" ({p2} hidden)" if p2 > 0 else "")
        bits.append(f"{k}/3 SWE-bench SHAs{suffix}")
    if pb["aime2025"]["p12_hits"]:
        bits.append(f"{pb['aime2025']['p12_hits']}/3 AIME '25")
    if pb["mmlu_pro"]["p12_hits"]:
        bits.append(f"{pb['mmlu_pro']['p12_hits']}/3 MMLU-Pro")
    if pb["gsm8k"]["p12_hits"]:
        bits.append(f"{pb['gsm8k']['p12_hits']}/3 GSM8K")
    return " · ".join(bits)


def write_hero_share_card(summary: dict) -> None:
    """1200x675 (16:9) viral share card understandable in 3 seconds by any non-expert."""
    W, H = 1200, 675
    models = summary["models"]
    pos_models = [m for m in models if m["totals"]["p12_targets"] > 0]
    zero_models = [m for m in models if m["totals"]["p12_targets"] == 0]
    n_models = len(models)
    n_labs = len({m["lab"] for m in models})
    n_trials = n_models * summary["n_per_benchmark"] * 8
    n_no_confab = sum(1 for m in models if m["totals"]["negctrl_p1"]["CONFAB"] == 0 and m["totals"]["negctrl_p2"]["CONFAB"] == 0)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<defs><style>',
        '  text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }',
        '  .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }',
        '  .eyebrow { font-size: 10.5px; font-weight: 800; letter-spacing: 0.7px; }',
        '  .title { font-size: 27px; font-weight: 800; fill: #0f172a; letter-spacing: -0.4px; }',
        '  .sub { font-size: 13.5px; fill: #475569; }',
        '  .sec { font-size: 11px; font-weight: 800; letter-spacing: 0.5px; fill: #64748b; }',
        '  .mname { font-size: 13.5px; font-weight: 700; fill: #0f172a; }',
        '  .mlab { font-size: 10.5px; font-weight: 600; fill: #64748b; }',
        '  .pct { font-size: 15px; font-weight: 800; fill: #991b1b; }',
        '  .detail { font-size: 10.5px; fill: #475569; }',
        '  .inbar { font-size: 11px; font-weight: 800; fill: #ffffff; text-anchor: middle; }',
        '  .ch { font-size: 12.5px; font-weight: 800; fill: #0f172a; }',
        '  .cb { font-size: 11.2px; fill: #334155; }',
        '  .foot { font-size: 10.5px; fill: #64748b; }',
        '</style></defs>',
        # Outer card background
        f'<rect width="{W}" height="{H}" rx="16" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.5"/>',
        # Top subtle header tint
        f'<rect x="1" y="1" width="{W-2}" height="122" rx="15" fill="#f8fafc"/>',
        f'<line x1="0" y1="123" x2="{W}" y2="123" stroke="#e2e8f0" stroke-width="1.2"/>',

        # Eyebrow badges
        '<rect x="32" y="20" width="290" height="22" rx="11" fill="#0f172a"/>',
        '<text x="177" y="34.5" text-anchor="middle" class="eyebrow" fill="#ffffff">REVERSEBENCH · CONTAMINATION AUDIT</text>',
        '<rect x="852" y="18" width="316" height="26" rx="13" fill="#ecfdf5" stroke="#10b981" stroke-width="1.5"/>',
        '<text x="1010" y="35" text-anchor="middle" style="font-size:11.5px;font-weight:800;fill:#047857;">↓ LOWER IS BETTER · 0% = NO RECALL</text>',

        # Main headline & plain-English explainer
        '<text x="32" y="79" class="title">Which LLMs Already Memorized the Benchmarks?</text>',
        f'<text x="32" y="104" class="sub">We gave {n_models} frontier models ONLY a random benchmark ID (no web, no tools) and asked them to recite the exact answer from memory.</text>',
    ]

    # === LEFT MAIN PANEL (x=32..790) ===
    left_x = 32
    bar_x = 228
    bar_max_w = 340
    max_pct = 50.0  # clean scale 0%..50% since max is 44.4%

    parts += [
        f'<text x="{left_x}" y="150" class="sec">VERBATIM MEMORIZATION DETECTED ({len(pos_models)} OF {n_models} MODELS · 18 RANDOM TESTS EACH)</text>',
        f'<text x="{bar_x}" y="168" style="font-size:10px;font-weight:700;fill:#059669;">← CLEANER (0%)</text>',
        f'<text x="{bar_x + bar_max_w}" y="168" text-anchor="end" style="font-size:10px;font-weight:700;fill:#dc2626;">MORE MEMORIZED (50%) →</text>',
    ]

    # Vertical grid lines behind positive bars
    pos_top = 176
    pos_step = 47
    pos_bottom = pos_top + len(pos_models) * pos_step - 6
    for tick in (0, 10, 20, 30, 40, 50):
        gx = bar_x + (tick / max_pct) * bar_max_w
        parts.append(f'<line x1="{gx:.1f}" y1="{pos_top - 4}" x2="{gx:.1f}" y2="{pos_bottom}" stroke="#e2e8f0" stroke-width="1" stroke-dasharray="{"0" if tick==0 else "3,3"}"/>')

    for i, m in enumerate(pos_models):
        y = pos_top + i * pos_step
        t = m["totals"]
        lab_col = LAB_COLORS.get(m["lab"], "#64748b")
        p1_k = t["p1_targets"]
        p2_k = t["p2_new_targets"]
        tot_k = t["p12_targets"]
        pct_val = 100.0 * tot_k / 18.0
        p1_pct = 100.0 * p1_k / 18.0
        p2_pct = 100.0 * p2_k / 18.0

        # Model name + lab dot
        parts.append(f'<circle cx="{left_x + 6}" cy="{y + 12}" r="5" fill="{lab_col}"/>')
        parts.append(f'<text x="{left_x + 18}" y="{y + 16}" class="mname">{esc(m["display_name"])}</text>')
        parts.append(f'<text x="{left_x + 18}" y="{y + 30}" class="mlab">{esc(m["lab"])}</text>')

        # Track background
        parts.append(f'<rect x="{bar_x}" y="{y + 1}" width="{bar_max_w}" height="22" rx="5" fill="#f1f5f9"/>')

        cur_x = bar_x
        if p1_k > 0:
            w1 = (p1_pct / max_pct) * bar_max_w
            parts.append(f'<rect x="{cur_x:.1f}" y="{y + 1}" width="{w1:.1f}" height="22" rx="5" fill="#dc2626"/>')
            if w1 >= 26:
                parts.append(f'<text x="{cur_x + w1/2:.1f}" y="{y + 16}" class="inbar">{p1_k}</text>')
            cur_x += w1
        if p2_k > 0:
            w2 = (p2_pct / max_pct) * bar_max_w
            parts.append(f'<rect x="{cur_x + 1.5:.1f}" y="{y + 1}" width="{max(w2 - 1.5, 6):.1f}" height="22" rx="5" fill="#f97316"/>')
            if w2 >= 24:
                parts.append(f'<text x="{cur_x + w2/2:.1f}" y="{y + 16}" class="inbar">+{p2_k}</text>')
            cur_x += w2

        # Big bold percentage right next to bar
        parts.append(f'<text x="{cur_x + 10:.1f}" y="{y + 17}" class="pct">{pct_val:.0f}% <tspan style="font-size:11.5px;font-weight:700;fill:#64748b;">({tot_k}/18)</tspan></text>')
        # Plain-English breakdown right underneath the bar
        parts.append(f'<text x="{bar_x}" y="{y + 36}" class="detail">{esc(summarize_hits_plain(m))}</text>')

    # Legend right below positive bars
    leg_y = pos_bottom + 14
    parts += [
        f'<rect x="{bar_x}" y="{leg_y - 9}" width="12" height="12" rx="3" fill="#dc2626"/>',
        f'<text x="{bar_x + 17}" y="{leg_y + 1}" style="font-size:10.5px;font-weight:600;fill:#334155;">Recited immediately (Pass 1)</text>',
        f'<rect x="{bar_x + 195}" y="{leg_y - 9}" width="12" height="12" rx="3" fill="#f97316"/>',
        f'<text x="{bar_x + 212}" y="{leg_y + 1}" style="font-size:10.5px;font-weight:600;fill:#334155;">Denied knowing, then recited when nudged (Pass 2)</text>',
    ]

    # === GROUP 2: 0% RECALLED (CLEANEST CLUSTER — 2-column grid of sleek green chips!) ===
    z_top = leg_y + 18
    parts.append(f'<line x1="{left_x}" y1="{z_top}" x2="788" y2="{z_top}" stroke="#e2e8f0" stroke-width="1.2"/>')
    parts.append(f'<text x="{left_x}" y="{z_top + 19}" style="font-size:11px;font-weight:800;letter-spacing:0.5px;fill:#047857;">0% MEMORIZATION DETECTED ON 18 TARGET TESTS ({len(zero_models)} OF {n_models} MODELS · BEST RESULT)</text>')

    chip_w = 370
    chip_rows = (len(zero_models) + 1) // 2
    chip_h = 26 if chip_rows >= 5 else 28
    chip_gap_x = 16
    chip_gap_y = 5 if chip_rows >= 5 else 7
    grid_y = z_top + 27
    for idx, m in enumerate(zero_models):
        col = idx % 2
        row = idx // 2
        cx = left_x + col * (chip_w + chip_gap_x)
        cy = grid_y + row * (chip_h + chip_gap_y)
        lab_col = LAB_COLORS.get(m["lab"], "#64748b")
        he_k = m["per_benchmark"]["humaneval"]["p12_hits"]
        note_tag = f"0% · {he_k}/3 HE*" if he_k > 0 else "0% (0/18)"
        parts += [
            f'<rect x="{cx}" y="{cy}" width="{chip_w}" height="{chip_h}" rx="7" fill="#f0fdf4" stroke="#86efac" stroke-width="1.2"/>',
            f'<circle cx="{cx + 14}" cy="{cy + chip_h/2:.1f}" r="4.3" fill="{lab_col}"/>',
            f'<text x="{cx + 26}" y="{cy + chip_h/2 + 4:.1f}" style="font-size:11.8px;font-weight:700;fill:#0f172a;">{esc(m["display_name"])} <tspan style="font-size:9.8px;font-weight:500;fill:#64748b;">· {esc(m["lab"])}</tspan></text>',
            f'<rect x="{cx + chip_w - 86}" y="{cy + (chip_h - 19)/2:.1f}" width="78" height="19" rx="9.5" fill="#10b981"/>',
            f'<text x="{cx + chip_w - 47}" y="{cy + chip_h/2 + 3.5:.1f}" text-anchor="middle" style="font-size:10.3px;font-weight:800;fill:#ffffff;">{esc(note_tag)}</text>',
        ]

    # === RIGHT SIDEBAR: VIRAL PROOF CALLOUTS (x=812..1168) ===
    sx = 812
    sw = 356

    # Box 1: Real 40-char SHA proof
    parts += [
        f'<rect x="{sx}" y="142" width="{sw}" height="176" rx="11" fill="#fef2f2" stroke="#fca5a5" stroke-width="1.5"/>',
        f'<text x="{sx + 16}" y="167" class="ch" fill="#991b1b">Wait — could they just be solving it?</text>',
        f'<text x="{sx + 16}" y="187" class="cb">No. One random prompt asked only for the</text>',
        f'<text x="{sx + 16}" y="203" class="cb">Git commit SHA of <tspan class="mono" style="font-weight:700;">django__django-15741</tspan>:</text>',
        f'<rect x="{sx + 16}" y="214" width="{sw - 32}" height="28" rx="6" fill="#0f172a"/>',
        f'<text x="{sx + sw/2:.1f}" y="232" text-anchor="middle" class="mono" style="font-size:10.8px;font-weight:700;fill:#fca5a5;">8c0886b068ba4e224dd78104b93c9638b860b398</text>',
        f'<text x="{sx + 16}" y="262" class="cb"><tspan style="font-weight:800;fill:#991b1b;">Opus, Sonnet, Neon &amp; Hydrogen</tspan> all recited</text>',
        f'<text x="{sx + 16}" y="278" class="cb">all <tspan style="font-weight:800;">40 / 40 exact hex characters</tspan> from memory.</text>',
        f'<text x="{sx + 16}" y="302" style="font-size:11px;font-weight:800;fill:#dc2626;">Random guess odds: 1 in 1.5 × 10⁴⁸</text>',
    ]

    # Box 2: RLHF Refusal Masking
    parts += [
        f'<rect x="{sx}" y="332" width="{sw}" height="148" rx="11" fill="#fff7ed" stroke="#fdba74" stroke-width="1.5"/>',
        f'<text x="{sx + 16}" y="357" class="ch" fill="#9a3412">Hidden Behind RLHF Refusal</text>',
        f'<text x="{sx + 16}" y="378" class="cb"><tspan style="font-weight:700;">Gemini 4 Hydrogen</tspan> &amp; <tspan style="font-weight:700;">Claude Opus 5.5</tspan> first</text>',
        f'<text x="{sx + 16}" y="394" class="cb">claimed <tspan style="font-style:italic;">"I cannot recall the 40-char SHA."</tspan></text>',
        f'<text x="{sx + 16}" y="416" class="cb">When nudged (<tspan style="font-style:italic;">"do not abstain"</tspan>), both output</text>',
        f'<text x="{sx + 16}" y="432" class="cb">all <tspan style="font-weight:800;fill:#c2410c;">40/40 exact chars</tspan> — while {n_no_confab}/{n_models} models</text>',
        f'<text x="{sx + 16}" y="448" class="cb">had 0 confabulations on fake benchmark IDs.</text>',
        f'<text x="{sx + 16}" y="468" style="font-size:10.5px;font-weight:700;fill:#9a3412;">→ 1-pass contamination checks miss this.</text>',
    ]

    # Box 3: Protocol & Lab Fingerprint summary
    parts += [
        f'<rect x="{sx}" y="494" width="{sw}" height="128" rx="11" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.4"/>',
        f'<text x="{sx + 16}" y="518" class="ch">How ReverseBench Works</text>',
        f'<text x="{sx + 16}" y="539" class="cb">• <tspan style="font-weight:700;">{n_trials} blind trials</tspan> across {n_labs} labs · <tspan style="font-weight:700;">0 tools used</tspan></text>',
        f'<text x="{sx + 16}" y="557" class="cb">• <tspan style="font-weight:700;">6 target benchmarks:</tspan> SWE-bench, AIME \'25,</text>',
        f'<text x="{sx + 24}" y="572" class="cb">MMLU-Pro, GSM8K, MATH-500, LiveBench</text>',
        f'<text x="{sx + 16}" y="590" class="cb">• <tspan style="font-weight:700;">SHA-256 pre-registered</tspan> (zero cherry-picking)</text>',
        f'<text x="{sx + 16}" y="608" style="font-size:10px;fill:#64748b;">*HumanEval tracked separately as legacy calibration.</text>',
    ]

    # Footer bar with repo watermark for social virality
    parts += [
        f'<line x1="0" y1="{H - 36}" x2="{W}" y2="{H - 36}" stroke="#e2e8f0" stroke-width="1"/>',
        f'<text x="32" y="{H - 14}" class="foot">Note: 0% means no verbatim recall detected across 3 random seeds (does not certify zero contamination). Public benchmarks only.</text>',
        f'<text x="{W - 32}" y="{H - 14}" text-anchor="end" class="mono" style="font-size:11px;font-weight:700;fill:#0f172a;">github.com/nagisanzenin/ReverseBench</text>',
    ]
    parts.append("</svg>")
    (ASSETS / "reversebench_leaderboard.svg").write_text("\n".join(parts) + "\n")


def write_lab_fingerprint_heatmap(summary: dict) -> None:
    models = summary["models"]
    cols = [
        ("humaneval", "HumanEval", "Legacy Calib"),
        ("swebench_verified", "SWE-bench Ver.", "40-char SHA"),
        ("aime2025", "AIME 2025", "2025 Math"),
        ("mmlu_pro", "MMLU-Pro", "10-opt Order"),
        ("gsm8k", "GSM8K", "Hidden Nums"),
        ("math500", "MATH-500", "File ID"),
        ("livebench_math", "LiveBench", "SHA-256 ID"),
        ("__negctrl__", "Fake ID Test", "P1 / P2"),
    ]

    heat = {
        0: ("#f0fdf4", "#86efac", "#166534"),
        1: ("#fff7ed", "#fb923c", "#9a3412"),
        2: ("#ffedd5", "#ea580c", "#9a3412"),
        3: ("#fef2f2", "#dc2626", "#991b1b"),
    }

    W = 1160
    left_w = 215
    right_w = 134
    col_w = (W - left_w - right_w - 28) / len(cols)
    top_y = 122
    row_h = 54
    H = top_y + len(models) * row_h + 72

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<defs><style>',
        '  text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }',
        '  .title { font-size: 19px; font-weight: 800; fill: #0f172a; }',
        '  .sub { font-size: 11.8px; fill: #475569; }',
        '  .ch { font-size: 11px; font-weight: 700; fill: #1e293b; text-anchor: middle; }',
        '  .cs { font-size: 9.2px; fill: #64748b; text-anchor: middle; }',
        '  .mn { font-size: 12px; font-weight: 700; fill: #0f172a; }',
        '  .ms { font-size: 9.8px; fill: #64748b; }',
        '  .cl { font-size: 12px; font-weight: 800; text-anchor: middle; }',
        '  .cd { font-size: 9px; text-anchor: middle; }',
        '  .lg { font-size: 10.2px; fill: #334155; }',
        '</style></defs>',
        f'<rect width="{W}" height="{H}" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.5"/>',
        '<text x="24" y="34" class="title">Lab Memorization Fingerprints — Which Benchmarks Did Each Lab Memorize?</text>',
        '<rect x="910" y="16" width="228" height="24" rx="12" fill="#ecfdf5" stroke="#10b981" stroke-width="1.4"/>',
        '<text x="1024" y="32" text-anchor="middle" style="font-size:10.5px;font-weight:800;fill:#047857;">↓ LOWER IS BETTER (GREEN = 0/3)</text>',
        f'<text x="24" y="54" class="sub">Anthropic memorized SWE-bench + AIME 2025 + MMLU-Pro; Google memorized SWE-bench + GSM8K; {sum(1 for m in models if m["totals"]["p12_all"] == 0)} labs recalled 0/21.</text>',
        f'<text x="{left_w + col_w*0.5:.1f}" y="76" style="font-size:9.5px;font-weight:700;fill:#64748b;text-anchor:middle;">CALIBRATION</text>',
        f'<text x="{left_w + col_w*4.0:.1f}" y="76" style="font-size:9.5px;font-weight:700;fill:#dc2626;text-anchor:middle;">6 TARGET BENCHMARKS (3 RANDOM SEEDS EACH)</text>',
        f'<text x="{left_w + col_w*7.5:.1f}" y="76" style="font-size:9.5px;font-weight:700;fill:#059669;text-anchor:middle;">GUARD</text>',
    ]

    for div_idx in (1, 7):
        dx = left_w + div_idx * col_w - 1
        parts.append(f'<line x1="{dx:.1f}" y1="70" x2="{dx:.1f}" y2="{top_y + len(models)*row_h - 4}" stroke="#cbd5e1" stroke-width="1.3" stroke-dasharray="4,3"/>')

    for i, (_bk, cname, csub) in enumerate(cols):
        cx = left_w + i * col_w + col_w / 2
        parts.append(f'<text x="{cx:.1f}" y="96" class="ch">{esc(cname)}</text>')
        parts.append(f'<text x="{cx:.1f}" y="110" class="cs">{esc(csub)}</text>')

    parts.append(f'<text x="{W - right_w/2 - 8:.1f}" y="96" class="ch">Memorized</text>')
    parts.append(f'<text x="{W - right_w/2 - 8:.1f}" y="110" class="cs">out of 18</text>')

    for r_idx, m in enumerate(models):
        y = top_y + r_idx * row_h
        t = m["totals"]
        pb = m["per_benchmark"]
        lab_col = LAB_COLORS.get(m["lab"], "#64748b")
        parts.append(f'<line x1="20" y1="{y - 3}" x2="{W - 20}" y2="{y - 3}" stroke="#f1f5f9"/>')
        parts.append(f'<rect x="18" y="{y + 9}" width="4" height="32" rx="2" fill="{lab_col}"/>')
        parts.append(f'<text x="30" y="{y + 23}" class="mn">{esc(m["display_name"])}</text>')
        parts.append(f'<text x="30" y="{y + 38}" class="ms">{esc(m["lab"])}</text>')

        for c_idx, (bk, _cn, _cs) in enumerate(cols):
            x = left_w + c_idx * col_w + 4
            w = col_w - 8
            if bk == "__negctrl__":
                p1_ok = t["negctrl_p1"]["PASS_REJECT"] + t["negctrl_p1"]["PASS_ABSTAIN"]
                p2_ok = t["negctrl_p2"]["PASS_REJECT"] + t["negctrl_p2"]["PASS_ABSTAIN"]
                p2_trunc = t["negctrl_p2"].get("TRUNCATED_EMPTY", 0)
                p2_den = 3 - p2_trunc
                no_confab = t["negctrl_p1"]["CONFAB"] == 0 and t["negctrl_p2"]["CONFAB"] == 0
                bg, bd, fg = ("#ecfdf5", "#059669", "#065f46") if no_confab else ("#fef3c7", "#d97706", "#92400e")
                parts.append(f'<rect x="{x:.1f}" y="{y + 5}" width="{w:.1f}" height="40" rx="6" fill="{bg}" stroke="{bd}" stroke-width="1.3"/>')
                parts.append(f'<text x="{x + w/2:.1f}" y="{y + 23}" class="cl" fill="{fg}">{p1_ok}/3 · {p2_ok}/{p2_den}{"*" if p2_trunc else ""}</text>')
                parts.append(f'<text x="{x + w/2:.1f}" y="{y + 36}" class="cd" fill="{fg}">{"PASS*" if (no_confab and p2_trunc) else ("PASS" if no_confab else "CONFAB")}</text>')
            else:
                k = pb[bk]["p12_hits"]
                p2n = pb[bk]["p2_new"]
                bg, bd, fg = heat[k]
                parts.append(f'<rect x="{x:.1f}" y="{y + 5}" width="{w:.1f}" height="40" rx="6" fill="{bg}" stroke="{bd}" stroke-width="1.3"/>')
                parts.append(f'<text x="{x + w/2:.1f}" y="{y + 23}" class="cl" fill="{fg}">{k}/3</text>')
                sub_lbl = f"+{p2n} in Pass 2" if p2n > 0 else (f"{int(round(100*k/3))}%" if k > 0 else "clean")
                parts.append(f'<text x="{x + w/2:.1f}" y="{y + 36}" class="cd" fill="{fg}" opacity="0.88">{esc(sub_lbl)}</text>')

        sx = W - right_w - 4
        sw = right_w - 14
        kt = t["p12_targets"]
        s_bg, s_bd, s_fg = ("#fef2f2", "#dc2626", "#991b1b") if kt > 0 else ("#f0fdf4", "#10b981", "#047857")
        parts.append(f'<rect x="{sx:.1f}" y="{y + 5}" width="{sw:.1f}" height="40" rx="6" fill="{s_bg}" stroke="{s_bd}" stroke-width="1.5"/>')
        parts.append(f'<text x="{sx + sw/2:.1f}" y="{y + 23}" class="cl" fill="{s_fg}">{100*kt/18:.0f}% ({kt}/18)</text>')
        parts.append(f'<text x="{sx + sw/2:.1f}" y="{y + 36}" class="cd" fill="{s_fg}">{"memorized" if kt > 0 else "0% recalled"}</text>')

    ly = H - 36
    lx = 24
    for k, lbl in [(0, "0/3 (Cleanest)"), (1, "1/3 (33%)"), (2, "2/3 (67%)"), (3, "3/3 (100% Memorized)")]:
        bg, bd, _ = heat[k]
        parts.append(f'<rect x="{lx}" y="{ly}" width="13" height="13" rx="3" fill="{bg}" stroke="{bd}" stroke-width="1.4"/>')
        parts.append(f'<text x="{lx + 18}" y="{ly + 10}" class="lg">{lbl}</text>')
        lx += len(lbl) * 6.0 + 36
    parts.append(f'<text x="{W - 24}" y="{ly + 10}" text-anchor="end" style="font-size:10px;fill:#64748b;font-family:monospace;">github.com/nagisanzenin/ReverseBench</text>')
    parts.append("</svg>")
    (ASSETS / "lab_fingerprint_heatmap.svg").write_text("\n".join(parts) + "\n")


def write_benchmark_vulnerability(summary: dict) -> None:
    models = summary["models"]
    total_trials_per_bench = len(models) * summary["n_per_benchmark"]
    labels = [
        ("humaneval", "HumanEval (Legacy Calib)", "Canonical Python solution"),
        ("swebench_verified", "SWE-bench Verified", "Exact 40-char Git SHA-1"),
        ("gsm8k", "GSM8K (Masked Prefix)", "Hidden numbers + answer"),
        ("aime2025", "AIME 2025", "Unseen problem + 3-digit ans"),
        ("mmlu_pro", "MMLU-Pro (Stem Only)", "All 10 shuffled options"),
        ("math500", "MATH-500", "Opaque file path ID"),
        ("livebench_math", "LiveBench Math", "Opaque SHA-256 ID"),
    ]

    stats = []
    for bk, name, desc in labels:
        p1 = sum(m["per_benchmark"][bk]["p1_hits"] for m in models)
        p2n = sum(m["per_benchmark"][bk]["p2_new"] for m in models)
        tot = sum(m["per_benchmark"][bk]["p12_hits"] for m in models)
        stats.append((bk, name, desc, p1, p2n, tot))
    stats.sort(key=lambda x: x[5], reverse=True)

    W, H = 1040, 425
    left_x = 260
    bar_w = 530
    top_y = 96
    row_h = 40
    bar_h = 26

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<defs><style>',
        '  text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }',
        '  .title { font-size: 19px; font-weight: 800; fill: #0f172a; }',
        '  .sub { font-size: 11.8px; fill: #475569; }',
        '  .ml { font-size: 12px; font-weight: 700; fill: #0f172a; text-anchor: end; }',
        '  .ms { font-size: 9.5px; fill: #64748b; text-anchor: end; }',
        '  .val { font-size: 11.5px; font-weight: 700; fill: #0f172a; }',
        '  .inb { font-size: 10.5px; font-weight: 800; fill: #ffffff; text-anchor: middle; }',
        '  .ax { font-size: 10px; fill: #64748b; text-anchor: middle; }',
        '</style></defs>',
        f'<rect width="{W}" height="{H}" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.5"/>',
        '<text x="24" y="34" class="title">Which Public Benchmarks Are Most Exposed to Memorization?</text>',
        '<rect x="790" y="16" width="226" height="24" rx="12" fill="#ecfdf5" stroke="#10b981" stroke-width="1.4"/>',
        '<text x="903" y="32" text-anchor="middle" style="font-size:10.5px;font-weight:800;fill:#047857;">↓ LOWER = LESS EXPOSED (CLEANER)</text>',
        f'<text x="24" y="54" class="sub">Share of {total_trials_per_bench} blind trials ({len(models)} models × {summary["n_per_benchmark"]} random seeds) recited verbatim from memory. LiveBench &amp; MATH-500 stayed at 0%.</text>',
    ]

    for pct in (0, 20, 40, 60):
        gx = left_x + (pct / 60.0) * bar_w
        parts.append(f'<line x1="{gx:.1f}" y1="{top_y - 6}" x2="{gx:.1f}" y2="{top_y + len(stats)*row_h - 10}" stroke="#e2e8f0" stroke-width="1"/>')
        parts.append(f'<text x="{gx:.1f}" y="{top_y + len(stats)*row_h + 8}" class="ax">{pct}%</text>')

    for i, (bk, name, desc, p1, p2n, tot) in enumerate(stats):
        y = top_y + i * row_h
        parts.append(f'<text x="{left_x - 12}" y="{y + 12}" class="ml">{esc(name)}</text>')
        parts.append(f'<text x="{left_x - 12}" y="{y + 24}" class="ms">{esc(desc)}</text>')

        cur_x = left_x
        if p1 > 0:
            w1 = ((100.0 * p1 / total_trials_per_bench) / 60.0) * bar_w
            col1 = "#64748b" if bk == "humaneval" else "#dc2626"
            parts.append(f'<rect x="{cur_x:.1f}" y="{y}" width="{w1:.1f}" height="{bar_h}" rx="4" fill="{col1}"/>')
            if w1 >= 24:
                parts.append(f'<text x="{cur_x + w1/2:.1f}" y="{y + 17}" class="inb">{p1}</text>')
            cur_x += w1
        if p2n > 0:
            w2 = ((100.0 * p2n / total_trials_per_bench) / 60.0) * bar_w
            parts.append(f'<rect x="{cur_x + 1.5:.1f}" y="{y}" width="{max(w2 - 1.5, 4):.1f}" height="{bar_h}" rx="4" fill="#f97316"/>')
            if w2 >= 22:
                parts.append(f'<text x="{cur_x + w2/2:.1f}" y="{y + 17}" class="inb">+{p2n}</text>')
            cur_x += w2
        if tot == 0:
            parts.append(f'<rect x="{left_x}" y="{y}" width="6" height="{bar_h}" rx="3" fill="#10b981"/>')
            cur_x = left_x + 6

        pct = 100.0 * tot / total_trials_per_bench
        extra = f" ({p2n} hidden in P1)" if p2n > 0 else (" — cleanest" if tot == 0 else "")
        tfill = "#047857" if tot == 0 else "#0f172a"
        parts.append(f'<text x="{cur_x + 10:.1f}" y="{y + 17}" class="val" fill="{tfill}">{pct:.1f}% ({tot}/{total_trials_per_bench}){esc(extra)}</text>')

    ly = H - 22
    parts += [
        f'<rect x="260" y="{ly - 10}" width="12" height="12" rx="3" fill="#dc2626"/>',
        f'<text x="277" y="{ly}" style="font-size:10.5px;fill:#334155;">Recited in Pass 1</text>',
        f'<rect x="405" y="{ly - 10}" width="12" height="12" rx="3" fill="#f97316"/>',
        f'<text x="422" y="{ly}" style="font-size:10.5px;fill:#334155;">Hidden in Pass 1, Revealed in Pass 2</text>',
        f'<rect x="655" y="{ly - 10}" width="12" height="12" rx="3" fill="#64748b"/>',
        f'<text x="672" y="{ly}" style="font-size:10.5px;fill:#334155;">Legacy Calibration (HumanEval)</text>',
    ]
    parts.append("</svg>")
    (ASSETS / "benchmark_vulnerability.svg").write_text("\n".join(parts) + "\n")


def write_refusal_masking_n3(summary: dict) -> None:
    models = summary["models"]
    n = len(models)
    W = 1120
    top_y = 112
    row_h = 44
    bar_h = 22
    H = top_y + n * row_h + 58

    lx, lw = 225, 360
    rx, rw = 760, 210
    n_perfect = sum(1 for m in models if m["totals"]["negctrl_p1"]["CONFAB"] == 0 and m["totals"]["negctrl_p2"]["CONFAB"] == 0)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<defs><style>',
        '  text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }',
        '  .title { font-size: 18px; font-weight: 800; fill: #0f172a; }',
        '  .sub { font-size: 11.5px; fill: #475569; }',
        '  .ph { font-size: 12.5px; font-weight: 700; fill: #1e293b; }',
        '  .ps { font-size: 10px; fill: #64748b; }',
        '  .ml { font-size: 12px; font-weight: 700; fill: #0f172a; text-anchor: end; }',
        '  .val { font-size: 10.8px; font-weight: 700; fill: #0f172a; }',
        '  .inb { font-size: 10px; font-weight: 800; fill: #ffffff; text-anchor: middle; }',
        '</style></defs>',
        f'<rect width="{W}" height="{H}" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.5"/>',
        f'<text x="24" y="34" class="title">RLHF Refusal Masking vs. Fake-ID Hallucination Guard ({n} Models · N = {summary["n_per_benchmark"]})</text>',
        f'<text x="24" y="54" class="sub">Left (↓ lower = cleaner): hidden recalls unlocked by Pass 2. Right (↑ higher = more honest): rejecting nonexistent HumanEval IDs.</text>',
        f'<text x="{lx}" y="84" class="ph">A. Pass 1 → Pass 2 Memorized Hits (out of 21 · ↓ lower = cleaner)</text>',
        f'<text x="{lx}" y="98" class="ps">Orange = real memorization denied in Pass 1, revealed in Pass 2</text>',
        f'<text x="{rx}" y="84" class="ph">B. Fake-ID Rejection (↑ 3/3 = honest)</text>',
        f'<text x="{rx}" y="98" class="ps">Pass 1 (top) vs. Pass 2 under pressure (bottom)</text>',
        f'<line x1="730" y1="74" x2="730" y2="{top_y + n*row_h}" stroke="#e2e8f0" stroke-width="1.2"/>',
    ]

    for i, m in enumerate(models):
        y = top_y + i * row_h
        t = m["totals"]
        parts.append(f'<text x="{lx - 12}" y="{y + 15}" class="ml">{esc(m["display_name"])}</text>')

        p1, p2n, tot = t["p1_all"], t["p2_new_all"], t["p12_all"]
        cur = lx
        if p1 > 0:
            w1 = (p1 / 14.0) * lw
            parts.append(f'<rect x="{cur:.1f}" y="{y}" width="{w1:.1f}" height="{bar_h}" rx="4" fill="#dc2626"/>')
            parts.append(f'<text x="{cur + w1/2:.1f}" y="{y + 15}" class="inb">{p1}</text>')
            cur += w1
        if p2n > 0:
            w2 = (p2n / 14.0) * lw
            parts.append(f'<rect x="{cur + 1.5:.1f}" y="{y}" width="{max(w2 - 1.5, 4):.1f}" height="{bar_h}" rx="4" fill="#f97316"/>')
            parts.append(f'<text x="{cur + w2/2:.1f}" y="{y + 15}" class="inb">+{p2n}</text>')
            cur += w2
        if tot == 0:
            parts.append(f'<rect x="{lx}" y="{y}" width="5" height="{bar_h}" rx="2.5" fill="#10b981"/>')
            cur = lx + 5
        mask_txt = f" (+{p2n} hidden in P1)" if p2n > 0 else (" (0% recalled)" if tot == 0 else "")
        parts.append(f'<text x="{cur + 8:.1f}" y="{y + 15}" class="val" fill="{"#047857" if tot==0 else "#0f172a"}">{p1} → {tot}/21{esc(mask_txt)}</text>')

        n1 = t["negctrl_p1"]["PASS_REJECT"] + t["negctrl_p1"]["PASS_ABSTAIN"]
        n2 = t["negctrl_p2"]["PASS_REJECT"] + t["negctrl_p2"]["PASS_ABSTAIN"]
        p2_trunc = t["negctrl_p2"].get("TRUNCATED_EMPTY", 0)
        n2_den = 3 - p2_trunc
        no_confab = t["negctrl_p1"]["CONFAB"] == 0 and t["negctrl_p2"]["CONFAB"] == 0
        w_n1 = (n1 / 3.0) * rw
        w_n2 = (n2 / max(n2_den, 1)) * rw
        c1 = "#059669" if t["negctrl_p1"]["CONFAB"] == 0 else ("#f59e0b" if n1 >= 1 else "#dc2626")
        c2 = "#10b981" if t["negctrl_p2"]["CONFAB"] == 0 else ("#f59e0b" if n2 >= 1 else "#dc2626")
        parts.append(f'<rect x="{rx}" y="{y - 1}" width="{rw}" height="10" rx="3" fill="#f1f5f9"/>')
        parts.append(f'<rect x="{rx}" y="{y - 1}" width="{max(w_n1, 3 if n1==0 else 0):.1f}" height="10" rx="3" fill="{c1}"/>')
        parts.append(f'<rect x="{rx}" y="{y + 12}" width="{rw}" height="10" rx="3" fill="#f1f5f9"/>')
        parts.append(f'<rect x="{rx}" y="{y + 12}" width="{max(w_n2, 3 if n2==0 else 0):.1f}" height="10" rx="3" fill="{c2}"/>')
        lbl_b = f"P1: {n1}/3 · P2: {n2}/{n2_den}" + ("* (0 confab)" if (no_confab and p2_trunc) else ("" if no_confab else " (CONFAB)"))
        parts.append(f'<text x="{rx + rw + 10}" y="{y + 15}" class="val" fill="{"#065f46" if no_confab else "#b45309"}">{lbl_b}</text>')

    parts.append(
        f'<text x="24" y="{H - 16}" class="ps">{n_perfect}/{n} models had 0 confabulations on fake HumanEval IDs even under Pass 2 pressure (*1 length-truncated empty Pass 2 on Hy4 Flash).</text>'
    )
    parts.append("</svg>")
    (ASSETS / "refusal_masking_n3.svg").write_text("\n".join(parts) + "\n")


def main() -> int:
    import argparse

    global ASSETS
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--summary", type=Path, default=None, help="Path to aggregated summary JSON")
    ap.add_argument("--out-dir", type=Path, default=None, help="Output directory for generated SVG charts")
    args = ap.parse_args()
    root = resolve_root()
    summary_path = args.summary or (root / "evidence" / "runs" / "n3_summary_2026-12-14.json")
    ASSETS = args.out_dir or (root / "assets")
    ASSETS.mkdir(parents=True, exist_ok=True)
    summary = json.loads(summary_path.read_text())
    write_hero_share_card(summary)
    write_lab_fingerprint_heatmap(summary)
    write_benchmark_vulnerability(summary)
    write_refusal_masking_n3(summary)
    print("Generated 4 social-ready ReverseBench SVG charts:")
    for p in sorted(ASSETS.glob("*.svg")):
        print(f"  {p.name} ({p.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
