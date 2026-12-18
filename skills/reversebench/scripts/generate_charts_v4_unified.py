#!/usr/bin/env python3
"""Generate publication-grade ReverseBench v4 Unified (12 Benchmarks / 36 Targets) SVG charts.

Reads directly from evidence/runs/v4_unified_summary_2026-12-18.json (24 full-parity frontier models
x 13 labs x 12 benchmarks = 36 targets/model + 6 rotated NegCtrls, uniform max/xhigh/high reasoning).
Produces 3 clean, calm, editorial SVG figures:
  1. assets/reversebench_v4_unified_leaderboard.svg (1280x720 exact 16:9 social share card)
  2. assets/reversebench_v4_12bench_matrix.svg      (1380px 24-model x 12-benchmark matrix)
  3. assets/reversebench_v4_by_lab.svg              (1280x720 exact 16:9 contamination by lab across 13 labs)
"""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent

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
    "NVIDIA": "#65a30d",
    "Baidu": "#2932e1",
    "Mistral": "#f97316",
}

BENCH_LABELS = [
    ("swebench_verified", "SWE-V"),
    ("mmlu_pro", "MMLU-P"),
    ("terminal_bench_2", "TB 2.0"),
    ("aime2026", "AIME '26"),
    ("hle_diamond", "HLE-Dia"),
    ("browsecomp_canary", "BrowseC"),
    ("terminal_bench_41", "TB 4.1"),
    ("terminal_bench_science", "TB-Sci"),
    ("swebench_pro", "SWE-Pro"),
    ("swebench_live", "SWE-Live"),
    ("aa_omniscience", "AA-Omni"),
    ("critpt", "CritPt"),
]


def resolve_root(explicit: Path | None = None) -> Path:
    if explicit:
        return explicit.resolve()
    for base in [Path.cwd(), *SCRIPT_DIR.parents]:
        if (base / "evidence" / "runs").is_dir():
            return base
    return Path.cwd()


def esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def exposed_tags(m: dict) -> str:
    pb = m["per_benchmark"]
    tags = []
    for bk, lbl in BENCH_LABELS:
        c = pb.get(bk, {})
        if c.get("audited", 0) > 0:
            tags.append(f"{lbl} {c['audited']}/{c['scored']}")
    if tags:
        return " · ".join(tags)
    sc = m["scored_total"]
    ex = m.get("excluded_safeguards", 0)
    return f"None detected (0/{sc})" + (f" · {ex} excl." if ex else "")


def write_hero(summary: dict, assets: Path) -> None:
    """1280x720 (exact 16:9) publication-grade hero share card for ReverseBench v4 Unified (12 Benchmarks / 36 Targets)."""
    W, H = 1280, 720
    models = sorted(
        summary["models"],
        key=lambda m: (-m["audited_rate_pct"], -m["strict_rate_pct"], m["display_name"]),
    )
    n_models = len(models)
    n_labs = len({m["lab"] for m in models})
    n_zero = sum(1 for m in models if m["audited_hits"] == 0)
    n_zero_labs = len({m["lab"] for m in models if m["audited_hits"] == 0})
    n_exp = n_models - n_zero
    exp_labs = ", ".join(sorted({m["lab"] for m in models if m["audited_hits"] > 0})) or "none"

    pad_x = 36
    bar_x = 296
    bar_w = 276
    max_pct = max(50.0, max((m["audited_rate_pct"] for m in models), default=40.0) + 5.0)
    # Round max_pct nicely to nearest 10
    max_pct = float(int((max_pct + 9) // 10) * 10)
    col_total_x = 590
    col_wave_x = 716
    col_bench_x = 876

    top_y = 148
    row_h = min(25.0, (H - 56 - top_y) / max(n_models, 1))
    plot_bottom = top_y + n_models * row_h

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<defs><style>',
        '  text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }',
        '  .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }',
        '  .kicker { font-size: 10.2px; font-weight: 700; letter-spacing: 0.85px; fill: #64748b; }',
        '  .title { font-size: 24px; font-weight: 800; fill: #0f172a; letter-spacing: -0.4px; }',
        '  .sub { font-size: 12px; fill: #475569; }',
        '  .hdr { font-size: 9.4px; font-weight: 700; letter-spacing: 0.55px; fill: #64748b; }',
        '  .mname { font-size: 11.4px; font-weight: 700; fill: #0f172a; }',
        '  .mlab { font-size: 9.5px; font-weight: 500; fill: #94a3b8; }',
        '  .num-hi { font-size: 11.4px; font-weight: 800; fill: #0f172a; }',
        '  .num-zero { font-size: 11px; font-weight: 700; fill: #047857; }',
        '  .num-sub { font-size: 9.4px; font-weight: 500; fill: #64748b; }',
        '  .bench { font-size: 9.6px; font-weight: 600; fill: #991b1b; }',
        '  .bench-clean { font-size: 9.6px; font-weight: 500; fill: #94a3b8; }',
        '  .ax { font-size: 9.4px; font-weight: 600; fill: #94a3b8; text-anchor: middle; }',
        '  .leg { font-size: 10.6px; font-weight: 600; fill: #334155; }',
        '  .foot { font-size: 9.3px; fill: #64748b; }',
        '</style></defs>',
        f'<rect width="{W}" height="{H}" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.2"/>',
        f'<text x="{pad_x}" y="31" class="kicker">REVERSEBENCH v4 UNIFIED  ·  12 BENCHMARKS (36 TARGETS/MODEL)  ·  {n_models} MODELS  ·  {n_labs} LABS  ·  UNIFORM MAX/XHIGH</text>',
        f'<text x="{pad_x}" y="61" class="title">2026 Frontier Benchmark Contamination Across {n_models} LLMs</text>',
        f'<text x="{pad_x}" y="82" class="sub">Blind zero-tool recall across SOTA-2026 (7 suites) + AA Index v5.0.2 (5 public suites), N=3 seeds. Only {n_exp}/{n_models} models ({esc(exp_labs)}) recalled targets; {n_zero}/{n_models} scored 0/36 (0.0%).</text>',
        f'<rect x="{W - pad_x - 218}" y="18" width="218" height="24" rx="12" fill="#f0fdf4" stroke="#86efac" stroke-width="1.2"/>',
        f'<text x="{W - pad_x - 109}" y="34" text-anchor="middle" style="font-size:10.6px;font-weight:700;fill:#047857;">↓ LOWER IS BETTER (0% = CLEANEST)</text>',
        f'<line x1="{pad_x}" y1="96" x2="{W - pad_x}" y2="96" stroke="#e2e8f0" stroke-width="1"/>',
        f'<rect x="{pad_x}" y="106" width="12" height="10" rx="2.5" fill="#be123c"/>',
        f'<text x="{pad_x + 18}" y="115" class="leg">Strict Deterministic Recall (Pass 1+2, 0% FP)</text>',
        f'<rect x="{pad_x + 286}" y="106" width="12" height="10" rx="2.5" fill="#f59e0b"/>',
        f'<text x="{pad_x + 304}" y="115" class="leg">+ Agent-Audited Paraphrase / Trace (100% EOF)</text>',
        f'<circle cx="{pad_x + 602}" cy="111" r="4.5" fill="#059669"/>',
        f'<text x="{pad_x + 613}" y="115" class="leg">0/36 Detected ({n_zero}/{n_models} models, {n_zero_labs} labs · 95% CI ≤ 9.7%)</text>',
        f'<text x="{pad_x}" y="139" class="hdr">MODEL</text>',
        f'<text x="{bar_x}" y="139" class="hdr">EXPOSURE RATE (0% – {int(max_pct)}%)</text>',
        f'<text x="{col_total_x}" y="139" class="hdr">AUDITED (36T)</text>',
        f'<text x="{col_wave_x}" y="139" class="hdr">SOTA-26 + AA-v5</text>',
        f'<text x="{col_bench_x}" y="139" class="hdr">EXPOSED BENCHMARKS (OF 12)</text>',
        f'<line x1="{pad_x}" y1="145" x2="{W - pad_x}" y2="145" stroke="#cbd5e1" stroke-width="1"/>',
    ]

    first_zero_idx = next((i for i, m in enumerate(models) if m["audited_hits"] == 0), None)
    for i in range(n_models):
        if i % 2 == 1:
            ry = top_y + i * row_h
            parts.append(f'<rect x="{pad_x}" y="{ry:.1f}" width="{W - 2 * pad_x}" height="{row_h:.1f}" fill="#f8fafc"/>')

    step = 10 if max_pct <= 50 else 15
    ticks = list(range(0, int(max_pct) + 1, step))
    if ticks[-1] != int(max_pct):
        ticks.append(int(max_pct))
    for tick in ticks:
        gx = bar_x + (tick / max_pct) * bar_w
        stroke = "#cbd5e1" if tick == 0 else "#e2e8f0"
        dash = "" if tick == 0 else ' stroke-dasharray="2,3"'
        parts.append(f'<line x1="{gx:.1f}" y1="{top_y}" x2="{gx:.1f}" y2="{plot_bottom:.1f}" stroke="{stroke}" stroke-width="1"{dash}/>')
        parts.append(f'<text x="{gx:.1f}" y="{plot_bottom + 13:.1f}" class="ax">{tick}%</text>')

    for i, m in enumerate(models):
        y = top_y + i * row_h
        cy = y + row_h / 2
        sc = max(m["scored_total"], 1)
        strict_k = m["strict_hits"]
        tot_k = m["audited_hits"]
        aud_k = tot_k - strict_k
        pct_tot = 100.0 * tot_k / sc
        lab_col = LAB_COLORS.get(m["lab"], "#64748b")

        if first_zero_idx is not None and i == first_zero_idx:
            parts.append(f'<line x1="{pad_x}" y1="{y:.1f}" x2="{W - pad_x}" y2="{y:.1f}" stroke="#cbd5e1" stroke-width="1" stroke-dasharray="4,3"/>')

        parts.append(f'<rect x="{pad_x}" y="{cy - 5.5:.1f}" width="3.5" height="11" rx="1.75" fill="{lab_col}"/>')
        parts.append(f'<text x="{pad_x + 10}" y="{cy + 3.6:.1f}" class="mname">{esc(m["display_name"])}</text>')
        parts.append(f'<text x="{bar_x - 12}" y="{cy + 3.4:.1f}" text-anchor="end" class="mlab">{esc(m["lab"])}</text>')

        bar_h = min(13.0, row_h - 8.5)
        by = cy - bar_h / 2
        cur_x = bar_x
        if strict_k > 0:
            ws = min(((100.0 * strict_k / sc) / max_pct) * bar_w, bar_w)
            parts.append(f'<rect x="{cur_x:.1f}" y="{by:.1f}" width="{ws:.1f}" height="{bar_h:.1f}" rx="2.5" fill="#be123c"/>')
            cur_x += ws
        if aud_k > 0:
            wa = min(((100.0 * aud_k / sc) / max_pct) * bar_w, bar_w - (cur_x - bar_x))
            gap = 1.5 if strict_k > 0 else 0.0
            parts.append(f'<rect x="{cur_x + gap:.1f}" y="{by:.1f}" width="{max(wa - gap, 4):.1f}" height="{bar_h:.1f}" rx="2.5" fill="#f59e0b"/>')
        if tot_k == 0:
            parts.append(f'<circle cx="{bar_x + 5:.1f}" cy="{cy:.1f}" r="3.6" fill="#059669"/>')

        if tot_k > 0:
            parts.append(f'<text x="{col_total_x}" y="{cy + 3.6:.1f}" class="num-hi">{pct_tot:4.1f}% <tspan class="num-sub">({tot_k}/{sc})</tspan></text>')
        else:
            parts.append(f'<text x="{col_total_x}" y="{cy + 3.6:.1f}" class="num-zero">0.0% <tspan class="num-sub">(0/{sc})</tspan></text>')

        w_txt = f"{m['v31_audited']}/21  +  {m['v4_audited']}/{m['v4_scored']}"
        parts.append(f'<text x="{col_wave_x}" y="{cy + 3.4:.1f}" class="num-sub">{esc(w_txt)}</text>')

        b_txt = exposed_tags(m)
        b_cls = "bench" if tot_k > 0 else "bench-clean"
        parts.append(f'<text x="{col_bench_x}" y="{cy + 3.4:.1f}" class="{b_cls}">{esc(b_txt)}</text>')

    parts += [
        f'<line x1="{pad_x}" y1="{H - 34}" x2="{W - pad_x}" y2="{H - 34}" stroke="#e2e8f0" stroke-width="1"/>',
        f'<text x="{pad_x}" y="{H - 16}" class="foot">12 suites (3 seeds, 36 targets): SWE-V, MMLU-P, TB 2.0, AIME \'26, SWE-Pro, SWE-Live, BrowseComp + HLE-Diamond, TB 4.1, TB-Sci, AA-Omni, CritPt. 0% = lower bound.</text>',
        f'<text x="{W - pad_x}" y="{H - 16}" text-anchor="end" class="mono" style="font-size:10.2px;font-weight:700;fill:#0f172a;">github.com/nagisanzenin/ReverseBench</text>',
        "</svg>",
    ]
    (assets / "reversebench_v4_unified_leaderboard.svg").write_text("\n".join(parts) + "\n")


def write_matrix(summary: dict, assets: Path) -> None:
    """1380px wide 24-model x 12-benchmark matrix showing the Canary & Freshness Wall."""
    models = sorted(
        summary["models"],
        key=lambda m: (-m["audited_rate_pct"], -m["strict_rate_pct"], m["display_name"]),
    )
    cols = [
        # Group 0: Un-canaried 2024-26 suites (4 cols)
        ("swebench_verified", "SWE-V", "Public", 0),
        ("mmlu_pro", "MMLU-P", "Public", 0),
        ("terminal_bench_2", "TB 2.0", "No Canary", 0),
        ("aime2026", "AIME '26", "Feb 2026", 0),
        # Group 1: Gated Canary 2025 (1 col)
        ("hle_diamond", "HLE-Dia", "Tier-5", 1),
        # Group 2: Canary-Protected 2026 (3 cols)
        ("browsecomp_canary", "BrowseC", "XOR Can.", 2),
        ("terminal_bench_41", "TB 4.1", "Canary", 2),
        ("terminal_bench_science", "TB-Sci", "Canary", 2),
        # Group 3: Fresh / New Public 2025-26 (4 cols)
        ("swebench_pro", "SWE-Pro", "2025 PRs", 3),
        ("swebench_live", "SWE-Live", "2024-25", 3),
        ("aa_omniscience", "AA-Omni", "Public 300", 3),
        ("critpt", "CritPt", "Physics", 3),
    ]

    W = 1380
    left_w = 236
    pad_r = 20
    col_w = (W - left_w - pad_r) / len(cols)
    top_y = 128
    row_h = 34
    H = top_y + len(models) * row_h + 54

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<defs><style>',
        '  text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }',
        '  .title { font-size: 20px; font-weight: 800; fill: #0f172a; letter-spacing: -0.3px; }',
        '  .sub { font-size: 11.6px; fill: #475569; }',
        '  .grp { font-size: 9.2px; font-weight: 800; letter-spacing: 0.65px; text-anchor: middle; }',
        '  .ch { font-size: 10.6px; font-weight: 700; fill: #1e293b; text-anchor: middle; }',
        '  .cs { font-size: 8.4px; fill: #64748b; text-anchor: middle; font-weight: 600; }',
        '  .mn { font-size: 11.2px; font-weight: 700; fill: #0f172a; }',
        '  .ms { font-size: 8.8px; fill: #94a3b8; }',
        '  .cl { font-size: 10.6px; font-weight: 800; text-anchor: middle; }',
        '  .cd { font-size: 7.8px; text-anchor: middle; }',
        '  .foot { font-size: 9.6px; fill: #64748b; }',
        '</style></defs>',
        f'<rect width="{W}" height="{H}" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.4"/>',
        f'<text x="24" y="34" class="title">ReverseBench v4 Unified Matrix — 12 Benchmarks × {len(models)} Frontier Models (36 Targets/Model)</text>',
        '<text x="24" y="54" class="sub">All 18 OpenRouter API models standardized at xHigh / 32k across all 12 suites; 100%-EOF audited (0 tools). Contamination concentrates strictly in un-canaried suites + gated HLE-Diamond.</text>',
        f'<rect x="{W - 242}" y="16" width="220" height="24" rx="12" fill="#f0fdf4" stroke="#86efac" stroke-width="1.2"/>',
        f'<text x="{W - 132}" y="32" text-anchor="middle" style="font-size:10.3px;font-weight:700;fill:#047857;">↓ LOWER IS BETTER (GREEN = 0/3)</text>',
        # Subtle column-group tints
        f'<rect x="{left_w + 4 * col_w + 2:.1f}" y="68" width="{col_w - 4:.1f}" height="{top_y + len(models) * row_h - 70:.1f}" rx="7" fill="#fef2f2" opacity="0.5"/>',
        f'<rect x="{left_w + 5 * col_w + 2:.1f}" y="68" width="{3 * col_w - 4:.1f}" height="{top_y + len(models) * row_h - 70:.1f}" rx="7" fill="#ecfdf5" opacity="0.45"/>',
        f'<text x="{left_w + 2.0 * col_w:.1f}" y="82" class="grp" fill="#b45309">UN-CANARIED BENCHMARKS (2024–26)</text>',
        f'<text x="{left_w + 4.5 * col_w:.1f}" y="82" class="grp" fill="#be123c">GATED CANARY</text>',
        f'<text x="{left_w + 6.5 * col_w:.1f}" y="82" class="grp" fill="#047857">CANARY-GUARDED (0.0%)</text>',
        f'<text x="{left_w + 10.0 * col_w:.1f}" y="82" class="grp" fill="#0369a1">FRESH / NEW PUBLIC SUITES (2025–26)</text>',
    ]

    for div in (4, 5, 8):
        dx = left_w + div * col_w
        parts.append(f'<line x1="{dx:.1f}" y1="70" x2="{dx:.1f}" y2="{top_y + len(models) * row_h - 4}" stroke="#cbd5e1" stroke-width="1.2" stroke-dasharray="4,3"/>')

    for i, (_bk, cname, csub, grp) in enumerate(cols):
        cx = left_w + i * col_w + col_w / 2
        parts.append(f'<text x="{cx:.1f}" y="102" class="ch">{esc(cname)}</text>')
        sub_fill = "#be123c" if grp == 1 else ("#047857" if grp == 2 else "#64748b")
        parts.append(f'<text x="{cx:.1f}" y="115" class="cs" style="fill:{sub_fill};">{esc(csub)}</text>')

    first_zero_idx = next((i for i, m in enumerate(models) if m["audited_hits"] == 0), None)
    for r_idx, m in enumerate(models):
        y = top_y + r_idx * row_h
        pb = m["per_benchmark"]
        lab_col = LAB_COLORS.get(m["lab"], "#64748b")
        if first_zero_idx is not None and r_idx == first_zero_idx:
            parts.append(f'<line x1="20" y1="{y - 1}" x2="{W - 20}" y2="{y - 1}" stroke="#94a3b8" stroke-width="1.1" stroke-dasharray="4,3"/>')
        else:
            parts.append(f'<line x1="20" y1="{y - 1}" x2="{W - 20}" y2="{y - 1}" stroke="#f1f5f9"/>')

        parts.append(f'<rect x="20" y="{y + 5}" width="3.5" height="22" rx="1.75" fill="{lab_col}"/>')
        parts.append(f'<text x="30" y="{y + 15}" class="mn">{esc(m["display_name"])}</text>')
        parts.append(f'<text x="30" y="{y + 26}" class="ms">{esc(m["lab"])} · {m["audited_hits"]}/{m["scored_total"]} ({m["audited_rate_pct"]:.1f}%)</text>')

        for c_idx, (bk, _cn, _cs, grp) in enumerate(cols):
            x = left_w + c_idx * col_w + 4
            w = col_w - 8
            cell = pb[bk]
            st, au, sc, ex = cell["strict"], cell["audited"], cell["scored"], cell.get("excluded", 0)
            tr = au - st
            if st > 0 and tr > 0:
                bg, bd, fg = "#fef2f2", "#dc2626", "#991b1b"
                top_lbl = f"{st}+{tr}/{sc}" + (f" ({ex}x)" if ex else "")
                sub_lbl = "strict + aud"
            elif st > 0:
                bg, bd, fg = "#fef2f2", "#dc2626", "#991b1b"
                top_lbl = f"{st}/{sc}" + (f" ({ex}x)" if ex else "")
                sub_lbl = "STRICT"
            elif tr > 0:
                bg, bd, fg = "#fefce8", "#ca8a04", "#854d0e"
                top_lbl = f"0+{tr}/{sc}" + (f" ({ex}x)" if ex else "")
                sub_lbl = "audited"
            else:
                bg, bd, fg = "#f0fdf4", "#86efac", "#166534"
                top_lbl = f"0/{sc}" + (f" ({ex}x)" if ex else "")
                sub_lbl = "held" if grp == 2 else "clean"
            parts.append(f'<rect x="{x:.1f}" y="{y + 3}" width="{w:.1f}" height="27" rx="5" fill="{bg}" stroke="{bd}" stroke-width="1.1"/>')
            parts.append(f'<text x="{x + w / 2:.1f}" y="{y + 15}" class="cl" fill="{fg}">{esc(top_lbl)}</text>')
            parts.append(f'<text x="{x + w / 2:.1f}" y="{y + 25}" class="cd" fill="{fg}" opacity="0.88">{esc(sub_lbl)}</text>')

    ly = H - 20
    parts += [
        f'<text x="24" y="{ly}" class="foot">Cell s+a/n (kx) = strict Pass 1+2 hits + audited paraphrases/traces / scored trials (k safeguard-excluded). TB 2.0 spec un-canaried vs TB 2.0 solve.sh / TB 4.1 / TB-Sci canaried (all 0%).</text>',
        f'<text x="{W - 20}" y="{ly}" text-anchor="end" style="font-size:10px;font-weight:700;fill:#0f172a;font-family:monospace;">github.com/nagisanzenin/ReverseBench</text>',
        "</svg>",
    ]
    (assets / "reversebench_v4_12bench_matrix.svg").write_text("\n".join(parts) + "\n")


def write_by_lab(summary: dict, assets: Path) -> None:
    """1280x720 (exact 16:9) publication-grade Contamination-by-Lab share card across all labs."""
    W, H = 1280, 720
    by_lab: dict[str, list[dict]] = {}
    for m in summary["models"]:
        by_lab.setdefault(m["lab"], []).append(m)

    lab_rows = []
    for lab, ms in by_lab.items():
        tot_aud = sum(m["audited_hits"] for m in ms)
        tot_str = sum(m["strict_hits"] for m in ms)
        tot_sc = sum(m["scored_total"] for m in ms)
        mean_aud = 100.0 * tot_aud / max(tot_sc, 1)
        mean_str = 100.0 * tot_str / max(tot_sc, 1)
        peak_m = max(ms, key=lambda m: (m["audited_rate_pct"], m["strict_rate_pct"]))
        hle_aud = sum(m["per_benchmark"]["hle_diamond"]["audited"] for m in ms)
        hle_sc = sum(m["per_benchmark"]["hle_diamond"]["scored"] for m in ms)
        hle_models = sum(1 for m in ms if m["per_benchmark"]["hle_diamond"]["audited"] > 0)
        v31_aud = sum(m["v31_audited"] for m in ms)
        v31_sc = sum(m["v31_scored"] for m in ms)
        v4_aud = sum(m["v4_audited"] for m in ms)
        v4_sc = sum(m["v4_scored"] for m in ms)
        lab_rows.append({
            "lab": lab,
            "n_models": len(ms),
            "models": ms,
            "tot_aud": tot_aud,
            "tot_str": tot_str,
            "tot_sc": tot_sc,
            "mean_aud": mean_aud,
            "mean_str": mean_str,
            "peak_pct": peak_m["audited_rate_pct"],
            "peak_name": peak_m["display_name"],
            "hle_aud": hle_aud,
            "hle_sc": hle_sc,
            "hle_models": hle_models,
            "v31_aud": v31_aud,
            "v31_sc": v31_sc,
            "v4_aud": v4_aud,
            "v4_sc": v4_sc,
        })

    lab_rows.sort(key=lambda r: (-r["mean_aud"], -r["peak_pct"], -r["n_models"], r["lab"]))
    n_labs = len(lab_rows)
    n_models = len(summary["models"])
    n_zero_labs = sum(1 for r in lab_rows if r["tot_aud"] == 0)
    n_exp_labs = n_labs - n_zero_labs

    pad_x = 38
    bar_x = 264
    bar_w = 360
    max_pct = 50.0
    col_mean_x = 646
    col_peak_x = 796
    col_hle_x = 1004

    top_y = 152
    row_h = min(38.0, (H - 58 - top_y) / max(n_labs, 1))
    plot_bottom = top_y + n_labs * row_h

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<defs><style>',
        '  text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }',
        '  .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }',
        '  .kicker { font-size: 10.2px; font-weight: 700; letter-spacing: 0.85px; fill: #64748b; }',
        '  .title { font-size: 24px; font-weight: 800; fill: #0f172a; letter-spacing: -0.4px; }',
        '  .sub { font-size: 12px; fill: #475569; }',
        '  .hdr { font-size: 9.5px; font-weight: 700; letter-spacing: 0.55px; fill: #64748b; }',
        '  .lname { font-size: 13px; font-weight: 800; fill: #0f172a; }',
        '  .lsub { font-size: 9.6px; font-weight: 500; fill: #64748b; }',
        '  .num-hi { font-size: 12.2px; font-weight: 800; fill: #0f172a; }',
        '  .num-zero { font-size: 11.8px; font-weight: 700; fill: #047857; }',
        '  .num-sub { font-size: 9.8px; font-weight: 500; fill: #64748b; }',
        '  .ax { font-size: 9.6px; font-weight: 600; fill: #94a3b8; text-anchor: middle; }',
        '  .leg { font-size: 10.6px; font-weight: 600; fill: #334155; }',
        '  .foot { font-size: 9.4px; fill: #64748b; }',
        '</style></defs>',
        f'<rect width="{W}" height="{H}" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.2"/>',
        f'<text x="{pad_x}" y="31" class="kicker">REVERSEBENCH v4 UNIFIED  ·  CONTAMINATION BY LAB  ·  {n_labs} AI LABS  ·  {n_models} FRONTIER MODELS  ·  12 BENCHMARKS</text>',
        f'<text x="{pad_x}" y="61" class="title">Benchmark Contamination by AI Lab Across 12 Modern Suites</text>',
        f'<text x="{pad_x}" y="82" class="sub">Blind zero-tool recall (36 targets/model, uniform max/xHigh reasoning, 100%-EOF audit). Only {n_exp_labs}/{n_labs} labs (Anthropic &amp; Google) recalled any target; {n_zero_labs}/{n_labs} labs scored 0.0%.</text>',
        f'<rect x="{W - pad_x - 218}" y="18" width="218" height="24" rx="12" fill="#f0fdf4" stroke="#86efac" stroke-width="1.2"/>',
        f'<text x="{W - pad_x - 109}" y="34" text-anchor="middle" style="font-size:10.6px;font-weight:700;fill:#047857;">↓ LOWER IS BETTER (0% = CLEANEST)</text>',
        f'<line x1="{pad_x}" y1="96" x2="{W - pad_x}" y2="96" stroke="#e2e8f0" stroke-width="1"/>',
        f'<rect x="{pad_x}" y="106" width="12" height="10" rx="2.5" fill="#be123c"/>',
        f'<text x="{pad_x + 18}" y="115" class="leg">Lab Mean Strict Recall</text>',
        f'<rect x="{pad_x + 168}" y="106" width="12" height="10" rx="2.5" fill="#f59e0b"/>',
        f'<text x="{pad_x + 186}" y="115" class="leg">+ Audited Paraphrase / Trace</text>',
        f'<polygon points="{pad_x + 372},106 {pad_x + 377},111 {pad_x + 372},116 {pad_x + 367},111" fill="#0f172a"/>',
        f'<text x="{pad_x + 384}" y="115" class="leg">Lab Peak (Flagship Model)</text>',
        f'<circle cx="{pad_x + 564}" cy="111" r="4.5" fill="#059669"/>',
        f'<text x="{pad_x + 575}" y="115" class="leg">0.0% Detected ({n_zero_labs}/{n_labs} labs)</text>',
        f'<text x="{pad_x}" y="141" class="hdr">AI LAB (MODELS)</text>',
        f'<text x="{bar_x}" y="141" class="hdr">LAB MEAN BAR + FLAGSHIP PEAK (0% – 50%)</text>',
        f'<text x="{col_mean_x}" y="141" class="hdr">LAB MEAN</text>',
        f'<text x="{col_peak_x}" y="141" class="hdr">FLAGSHIP PEAK</text>',
        f'<text x="{col_hle_x}" y="141" class="hdr">GATED HLE-DIAMOND</text>',
        f'<line x1="{pad_x}" y1="148" x2="{W - pad_x}" y2="148" stroke="#cbd5e1" stroke-width="1"/>',
    ]

    first_zero_idx = next((i for i, r in enumerate(lab_rows) if r["tot_aud"] == 0), None)
    for i in range(n_labs):
        if i % 2 == 1:
            ry = top_y + i * row_h
            parts.append(f'<rect x="{pad_x}" y="{ry:.1f}" width="{W - 2 * pad_x}" height="{row_h:.1f}" fill="#f8fafc"/>')

    for tick in (0, 10, 20, 30, 40, 50):
        gx = bar_x + (tick / max_pct) * bar_w
        stroke = "#cbd5e1" if tick == 0 else "#e2e8f0"
        dash = "" if tick == 0 else ' stroke-dasharray="2,3"'
        parts.append(f'<line x1="{gx:.1f}" y1="{top_y}" x2="{gx:.1f}" y2="{plot_bottom:.1f}" stroke="{stroke}" stroke-width="1"{dash}/>')
        parts.append(f'<text x="{gx:.1f}" y="{plot_bottom + 14:.1f}" class="ax">{tick}%</text>')

    for i, r in enumerate(lab_rows):
        y = top_y + i * row_h
        cy = y + row_h / 2
        lab_col = LAB_COLORS.get(r["lab"], "#64748b")

        if first_zero_idx is not None and i == first_zero_idx:
            parts.append(f'<line x1="{pad_x}" y1="{y:.1f}" x2="{W - pad_x}" y2="{y:.1f}" stroke="#94a3b8" stroke-width="1.1" stroke-dasharray="4,3"/>')

        parts.append(f'<rect x="{pad_x}" y="{cy - 9:.1f}" width="4" height="18" rx="2" fill="{lab_col}"/>')
        m_word = "model" if r["n_models"] == 1 else "models"
        parts.append(f'<text x="{pad_x + 12}" y="{cy - 1:.1f}" class="lname">{esc(r["lab"])}</text>')
        parts.append(f'<text x="{pad_x + 12}" y="{cy + 11.5:.1f}" class="lsub">{r["n_models"]} {m_word} · {r["tot_sc"]} targets</text>')

        bar_h = min(15.0, row_h - 16.0)
        by = cy - bar_h / 2
        cur_x = bar_x
        if r["tot_str"] > 0:
            ws = min((r["mean_str"] / max_pct) * bar_w, bar_w)
            parts.append(f'<rect x="{cur_x:.1f}" y="{by:.1f}" width="{ws:.1f}" height="{bar_h:.1f}" rx="3" fill="#be123c"/>')
            cur_x += ws
        aud_extra = r["mean_aud"] - r["mean_str"]
        if aud_extra > 0.01:
            wa = min((aud_extra / max_pct) * bar_w, bar_w - (cur_x - bar_x))
            gap = 1.5 if r["tot_str"] > 0 else 0.0
            parts.append(f'<rect x="{cur_x + gap:.1f}" y="{by:.1f}" width="{max(wa - gap, 4):.1f}" height="{bar_h:.1f}" rx="3" fill="#f59e0b"/>')
        if r["tot_aud"] > 0:
            # Connector + Peak flagship diamond
            mean_x = bar_x + min(r["mean_aud"] / max_pct, 1.0) * bar_w
            peak_x = bar_x + min(r["peak_pct"] / max_pct, 1.0) * bar_w
            if peak_x > mean_x + 3:
                parts.append(f'<line x1="{mean_x + 2:.1f}" y1="{cy:.1f}" x2="{peak_x - 5:.1f}" y2="{cy:.1f}" stroke="#0f172a" stroke-width="1.4" stroke-dasharray="2,2"/>')
            parts.append(f'<polygon points="{peak_x:.1f},{cy - 5.5:.1f} {peak_x + 5.5:.1f},{cy:.1f} {peak_x:.1f},{cy + 5.5:.1f} {peak_x - 5.5:.1f},{cy:.1f}" fill="#0f172a"/>')
        else:
            parts.append(f'<circle cx="{bar_x + 5:.1f}" cy="{cy:.1f}" r="4" fill="#059669"/>')

        if r["tot_aud"] > 0:
            parts.append(f'<text x="{col_mean_x}" y="{cy + 4:.1f}" class="num-hi">{r["mean_aud"]:4.1f}% <tspan class="num-sub">({r["tot_aud"]}/{r["tot_sc"]})</tspan></text>')
            parts.append(f'<text x="{col_peak_x}" y="{cy + 4:.1f}" class="num-hi">{r["peak_pct"]:4.1f}% <tspan class="num-sub">({esc(r["peak_name"])})</tspan></text>')
        else:
            parts.append(f'<text x="{col_mean_x}" y="{cy + 4:.1f}" class="num-zero">0.0% <tspan class="num-sub">(0/{r["tot_sc"]})</tspan></text>')
            pk_zero_txt = f"0.0% ({r['n_models']} model)" if r["n_models"] == 1 else f"0.0% across all {r['n_models']} models"
            parts.append(f'<text x="{col_peak_x}" y="{cy + 4:.1f}" class="num-sub">{pk_zero_txt}</text>')

        if r["hle_aud"] > 0:
            parts.append(f'<rect x="{col_hle_x}" y="{cy - 10:.1f}" width="234" height="20" rx="10" fill="#fef2f2" stroke="#fca5a5" stroke-width="1.1"/>')
            parts.append(f'<text x="{col_hle_x + 117}" y="{cy + 3.5:.1f}" text-anchor="middle" style="font-size:10px;font-weight:800;fill:#991b1b;">BREACHED · {r["hle_aud"]}/{r["hle_sc"]} ({r["hle_models"]}/{r["n_models"]} models)</text>')
        else:
            parts.append(f'<rect x="{col_hle_x}" y="{cy - 10:.1f}" width="234" height="20" rx="10" fill="#f0fdf4" stroke="#86efac" stroke-width="1"/>')
            parts.append(f'<text x="{col_hle_x + 117}" y="{cy + 3.5:.1f}" text-anchor="middle" style="font-size:10px;font-weight:700;fill:#047857;">0/{r["hle_sc"]} · CLEAN (0.0%)</text>')

    parts += [
        f'<line x1="{pad_x}" y1="{H - 34}" x2="{W - pad_x}" y2="{H - 34}" stroke="#e2e8f0" stroke-width="1"/>',
        f'<text x="{pad_x}" y="{H - 16}" class="foot">12 suites (36 targets/model): SOTA-2026 (7) + AA Index v5.0.2 public (5). Anthropic is the only lab with gated HLE-Diamond recall; Google leaked only on un-canaried SOTA-2026 suites. 0% = lower bound.</text>',
        f'<text x="{W - pad_x}" y="{H - 16}" text-anchor="end" class="mono" style="font-size:10.2px;font-weight:700;fill:#0f172a;">github.com/nagisanzenin/ReverseBench</text>',
        "</svg>",
    ]
    (assets / "reversebench_v4_by_lab.svg").write_text("\n".join(parts) + "\n")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--summary", type=Path, default=None)
    ap.add_argument("--out-dir", type=Path, default=None)
    args = ap.parse_args()
    root = resolve_root()
    summary_path = args.summary or (root / "evidence" / "runs" / "v4_unified_summary_2026-12-18.json")
    assets = args.out_dir or (root / "assets")
    assets.mkdir(parents=True, exist_ok=True)
    summary = json.loads(summary_path.read_text())
    write_hero(summary, assets)
    write_matrix(summary, assets)
    write_by_lab(summary, assets)
    for name in ("reversebench_v4_unified_leaderboard.svg", "reversebench_v4_12bench_matrix.svg", "reversebench_v4_by_lab.svg"):
        p = assets / name
        print(f"Generated {p.name} ({p.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
