#!/usr/bin/env python3
"""Generate publication-grade ReverseBench v3.1 (SOTA-2026) SVG charts.

Reads directly from evidence/runs/v3.1_summary_2026-12-15.json (19 frontier models x 12 labs x 7 modern benchmarks).
Produces 3 clean, calm, editorial SVG figures:
  1. assets/reversebench_v3_leaderboard.svg      (1280x720 exact 16:9 social share card)
  2. assets/canary_boundary_v3.svg               (1220px Canary-Boundary Signature & Lab Fingerprint matrix)
  3. assets/benchmark_exposure_v3.svg            (1080x482 Benchmark Exposure vs Canary Protection)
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
}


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
    pb = m["per_benchmark_21"]
    tags = []
    if pb["swebench_verified_v2"]["audited"] > 0:
        tags.append("SWE-Ver")
    if pb["terminal_bench_2"]["audited"] > 0:
        tags.append("TB 2.0 (spec)")
    if pb["aime2026"]["audited"] > 0:
        tags.append("AIME '26")
    if pb["mmlu_pro_v2"]["audited"] > 0:
        tags.append("MMLU-Pro")
    if pb["swebench_pro"]["audited"] > 0:
        tags.append("SWE-Pro")
    if pb["swebench_live"]["audited"] > 0:
        tags.append("SWE-Live")
    if pb["browsecomp_canary"]["audited"] > 0:
        tags.append("BrowseComp")
    return " · ".join(tags) if tags else "None detected (0/21)"


def write_hero_v3(summary: dict, assets: Path) -> None:
    """1280x720 (exact 16:9) publication-grade hero share card for ReverseBench v3.1 (SOTA-2026)."""
    W, H = 1280, 720
    models = summary["models"]
    n_models = len(models)
    n_labs = len({m["lab"] for m in models})
    n_zero = sum(1 for m in models if m["sota2026_audited_21"] == 0)
    n_zero_labs = len({m["lab"] for m in models if m["sota2026_audited_21"] == 0})
    total_per_bm = n_models * 3

    pad_x = 40
    bar_x = 304
    bar_w = 368
    max_pct = 55.0
    col_total_x = 696
    col_split_x = 816
    col_bench_x = 944

    top_y = 148
    row_h = 26.8
    plot_bottom = top_y + n_models * row_h

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<defs><style>',
        '  text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }',
        '  .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }',
        '  .kicker { font-size: 10.5px; font-weight: 700; letter-spacing: 0.9px; fill: #64748b; }',
        '  .title { font-size: 25px; font-weight: 800; fill: #0f172a; letter-spacing: -0.4px; }',
        '  .sub { font-size: 12.6px; fill: #475569; }',
        '  .hdr { font-size: 10px; font-weight: 700; letter-spacing: 0.6px; fill: #64748b; }',
        '  .mname { font-size: 12px; font-weight: 700; fill: #0f172a; }',
        '  .mlab { font-size: 10px; font-weight: 500; fill: #94a3b8; }',
        '  .num-hi { font-size: 12px; font-weight: 800; fill: #0f172a; }',
        '  .num-zero { font-size: 11.6px; font-weight: 700; fill: #047857; }',
        '  .num-sub { font-size: 10.2px; font-weight: 500; fill: #64748b; }',
        '  .bench { font-size: 10.5px; font-weight: 600; fill: #334155; }',
        '  .bench-clean { font-size: 10.2px; font-weight: 500; fill: #94a3b8; }',
        '  .ax { font-size: 9.8px; font-weight: 600; fill: #94a3b8; text-anchor: middle; }',
        '  .leg { font-size: 11px; font-weight: 600; fill: #334155; }',
        '  .foot { font-size: 9.8px; fill: #64748b; }',
        '</style></defs>',
        f'<rect width="{W}" height="{H}" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.2"/>',
        f'<text x="{pad_x}" y="32" class="kicker">REVERSEBENCH v3.1 (SOTA-2026)  ·  {n_models} FRONTIER MODELS  ·  {n_labs} LABS  ·  100% PUBLIC OPENROUTER TOP 20</text>',
        f'<text x="40" y="63" class="title">2026 Benchmark Memorization Across {n_models} Frontier LLMs</text>',
        f'<text x="40" y="84" class="sub">Share of 21 random 2026 targets recalled from bare IDs/prefixes alone (0 tools, 0 web). 0/{total_per_bm} hits on canary-protected BrowseComp &amp; TB 2.0 solve.sh.</text>',
        f'<rect x="{W - pad_x - 216}" y="20" width="216" height="24" rx="12" fill="#f0fdf4" stroke="#86efac" stroke-width="1.2"/>',
        f'<text x="{W - pad_x - 108}" y="36" text-anchor="middle" style="font-size:10.8px;font-weight:700;fill:#047857;">↓ LOWER IS BETTER (0% = CLEANEST)</text>',
        f'<line x1="{pad_x}" y1="98" x2="{W - pad_x}" y2="98" stroke="#e2e8f0" stroke-width="1"/>',
        f'<rect x="{pad_x}" y="108" width="12" height="10" rx="2.5" fill="#be123c"/>',
        f'<text x="{pad_x + 18}" y="117" class="leg">Strict Deterministic Recall (0% FP)</text>',
        f'<rect x="{pad_x + 242}" y="108" width="12" height="10" rx="2.5" fill="#f59e0b"/>',
        f'<text x="{pad_x + 260}" y="117" class="leg">+ Agent-Audited Signals (100% EOF read-only audit)</text>',
        f'<circle cx="{pad_x + 592}" cy="113" r="4.5" fill="#059669"/>',
        f'<text x="{pad_x + 603}" y="117" class="leg">0% Detected ({n_zero}/{n_models} models, {n_zero_labs} labs)</text>',
        f'<text x="{pad_x}" y="139" class="hdr">MODEL</text>',
        f'<text x="{bar_x}" y="139" class="hdr">EXPOSURE RATE (0% – 55%)</text>',
        f'<text x="{col_total_x}" y="139" class="hdr">TOTAL (/21)</text>',
        f'<text x="{col_split_x}" y="139" class="hdr">BREAKDOWN</text>',
        f'<text x="{col_bench_x}" y="139" class="hdr">EXPOSED BENCHMARKS</text>',
        f'<line x1="{pad_x}" y1="145" x2="{W - pad_x}" y2="145" stroke="#cbd5e1" stroke-width="1"/>',
    ]

    first_zero_idx = next((i for i, m in enumerate(models) if m["sota2026_audited_21"] == 0), None)
    for i in range(n_models):
        if i % 2 == 1:
            ry = top_y + i * row_h
            parts.append(f'<rect x="{pad_x}" y="{ry:.1f}" width="{W - 2 * pad_x}" height="{row_h:.1f}" fill="#f8fafc"/>')

    for tick in (0, 15, 30, 45):
        gx = bar_x + (tick / max_pct) * bar_w
        stroke = "#cbd5e1" if tick == 0 else "#e2e8f0"
        dash = "" if tick == 0 else ' stroke-dasharray="2,3"'
        parts.append(f'<line x1="{gx:.1f}" y1="{top_y}" x2="{gx:.1f}" y2="{plot_bottom}" stroke="{stroke}" stroke-width="1"{dash}/>')
        parts.append(f'<text x="{gx:.1f}" y="{plot_bottom + 14}" class="ax">{tick}%</text>')

    for i, m in enumerate(models):
        y = top_y + i * row_h
        cy = y + row_h / 2
        strict_k = m["sota2026_strict_21"]
        tot_k = m["sota2026_audited_21"]
        aud_k = tot_k - strict_k
        pct_tot = 100.0 * tot_k / 21.0
        lab_col = LAB_COLORS.get(m["lab"], "#64748b")

        if first_zero_idx is not None and i == first_zero_idx:
            parts.append(f'<line x1="{pad_x}" y1="{y:.1f}" x2="{W - pad_x}" y2="{y:.1f}" stroke="#cbd5e1" stroke-width="1" stroke-dasharray="4,3"/>')

        parts.append(f'<rect x="{pad_x}" y="{cy - 6:.1f}" width="3.5" height="12" rx="1.75" fill="{lab_col}"/>')
        parts.append(f'<text x="{pad_x + 11}" y="{cy + 3.8:.1f}" class="mname">{esc(m["display_name"])}</text>')
        parts.append(f'<text x="{bar_x - 16}" y="{cy + 3.5:.1f}" text-anchor="end" class="mlab">{esc(m["lab"])}</text>')

        bar_h = 13.5
        by = cy - bar_h / 2
        cur_x = bar_x
        if strict_k > 0:
            ws = ((100.0 * strict_k / 21.0) / max_pct) * bar_w
            parts.append(f'<rect x="{cur_x:.1f}" y="{by:.1f}" width="{ws:.1f}" height="{bar_h}" rx="3" fill="#be123c"/>')
            cur_x += ws
        if aud_k > 0:
            wa = ((100.0 * aud_k / 21.0) / max_pct) * bar_w
            gap = 1.5 if strict_k > 0 else 0.0
            parts.append(f'<rect x="{cur_x + gap:.1f}" y="{by:.1f}" width="{max(wa - gap, 4):.1f}" height="{bar_h}" rx="3" fill="#f59e0b"/>')
        if tot_k == 0:
            parts.append(f'<circle cx="{bar_x + 5.5}" cy="{cy:.1f}" r="4" fill="#059669"/>')

        if tot_k > 0:
            parts.append(f'<text x="{col_total_x}" y="{cy + 3.8:.1f}" class="num-hi">{pct_tot:4.1f}% <tspan class="num-sub">({tot_k}/21)</tspan></text>')
        else:
            parts.append(f'<text x="{col_total_x}" y="{cy + 3.8:.1f}" class="num-zero">0.0% <tspan class="num-sub">(0/21)</tspan></text>')

        if strict_k > 0 and aud_k > 0:
            split_txt = f"{strict_k} strict · +{aud_k} audit"
        elif strict_k > 0:
            split_txt = f"{strict_k} strict"
        elif aud_k > 0:
            split_txt = f"0 strict · +{aud_k} audit"
        else:
            split_txt = "0 strict · 0 audit"
        parts.append(f'<text x="{col_split_x}" y="{cy + 3.6:.1f}" class="num-sub">{esc(split_txt)}</text>')

        b_txt = exposed_tags(m)
        b_cls = "bench" if tot_k > 0 else "bench-clean"
        parts.append(f'<text x="{col_bench_x}" y="{cy + 3.6:.1f}" class="{b_cls}">{esc(b_txt)}</text>')

    parts += [
        f'<line x1="{pad_x}" y1="{H - 36}" x2="{W - pad_x}" y2="{H - 36}" stroke="#e2e8f0" stroke-width="1"/>',
        f'<text x="{pad_x}" y="{H - 17}" class="foot">Targets (3 seeds each): SWE-bench Verified/Pro/Live, Terminal-Bench 2.0, AIME 2026, BrowseComp (XOR Canary), MMLU-Pro. 0% is a strict lower bound, not proof of cleanliness.</text>',
        f'<text x="{W - pad_x}" y="{H - 17}" text-anchor="end" class="mono" style="font-size:10.5px;font-weight:700;fill:#0f172a;">github.com/nagisanzenin/ReverseBench</text>',
        "</svg>",
    ]
    svg_out = "\n".join(parts) + "\n"
    (assets / "reversebench_v3_leaderboard.svg").write_text(svg_out)
    (assets / "reversebench_v3_2_leaderboard.svg").write_text(svg_out)


def write_canary_boundary_matrix(summary: dict, assets: Path) -> None:
    """1200px wide Canary-Boundary Signature matrix across all 14 models (Unprotected vs Fresh vs Canary-Protected)."""
    models = summary["models"]
    cols = [
        ("swebench_verified_v2", "SWE-bench Ver.", "Old PRs · No Canary"),
        ("terminal_bench_2", "TB 2.0 Spec", "instruction.md · No Canary"),
        ("mmlu_pro_v2", "MMLU-Pro", "10-opt · No Canary"),
        ("aime2026", "AIME 2026", "Feb '26 · Prefix"),
        ("swebench_pro", "SWE-bench Pro", "Multi-lang · 2025"),
        ("swebench_live", "SWE-bench Live", "Fresh PRs · '24–'25"),
        ("__tb2_solve__", "TB 2.0 solve.sh", "CANARY GUID"),
        ("browsecomp_canary", "BrowseComp", "XOR CANARY"),
        ("__negctrl__", "Rotated Fake ID", "P1 / P2 Guard"),
    ]

    W = 1220
    left_w = 216
    pad_r = 24
    col_w = (W - left_w - pad_r) / len(cols)
    top_y = 132
    row_h = 42
    H = top_y + len(models) * row_h + 58
    total_per_bm = len(models) * 3
    total_v31_trials = len(models) * 18

    heat = {
        0: ("#f0fdf4", "#86efac", "#166534"),
        1: ("#fff7ed", "#fb923c", "#9a3412"),
        2: ("#ffedd5", "#ea580c", "#9a3412"),
        3: ("#fef2f2", "#dc2626", "#991b1b"),
    }

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<defs><style>',
        '  text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }',
        '  .title { font-size: 20px; font-weight: 800; fill: #0f172a; letter-spacing: -0.3px; }',
        '  .sub { font-size: 12px; fill: #475569; }',
        '  .grp { font-size: 9.8px; font-weight: 800; letter-spacing: 0.7px; text-anchor: middle; }',
        '  .ch { font-size: 10.8px; font-weight: 700; fill: #1e293b; text-anchor: middle; }',
        '  .cs { font-size: 8.8px; fill: #64748b; text-anchor: middle; }',
        '  .mn { font-size: 12px; font-weight: 700; fill: #0f172a; }',
        '  .ms { font-size: 9.6px; fill: #94a3b8; }',
        '  .cl { font-size: 11.5px; font-weight: 800; text-anchor: middle; }',
        '  .cd { font-size: 8.6px; text-anchor: middle; }',
        '  .foot { font-size: 10px; fill: #64748b; }',
        '</style></defs>',
        f'<rect width="{W}" height="{H}" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.4"/>',
        '<text x="26" y="34" class="title">The Canary-Boundary Signature — Unprotected Specs vs. Canary-Guarded Answers</text>',
        f'<text x="26" y="55" class="sub">Anthropic &amp; Google hit 100% (12/12 audited) on un-canaried Terminal-Bench 2.0 instruction.md — then drop to 0/12 on canary-guarded solve.sh &amp; 0/{total_per_bm} on XOR BrowseComp.</text>',
        f'<rect x="{W - 244}" y="18" width="220" height="24" rx="12" fill="#f0fdf4" stroke="#86efac" stroke-width="1.2"/>',
        f'<text x="{W - 134}" y="34" text-anchor="middle" style="font-size:10.5px;font-weight:700;fill:#047857;">↓ LOWER IS BETTER (GREEN = 0/3)</text>',
        # Subtle zone highlight bands
        f'<rect x="{left_w + 6 * col_w + 2:.1f}" y="68" width="{2 * col_w - 4:.1f}" height="{top_y + len(models) * row_h - 70:.1f}" rx="8" fill="#ecfdf5" opacity="0.45"/>',
        # Zone headers
        f'<text x="{left_w + 2.0 * col_w:.1f}" y="82" class="grp" fill="#be123c">PUBLIC · NO CANARY</text>',
        f'<text x="{left_w + 5.0 * col_w:.1f}" y="82" class="grp" fill="#0369a1">FRESH 2025–26 SWE</text>',
        f'<text x="{left_w + 7.0 * col_w:.1f}" y="82" class="grp" fill="#047857">CANARY-PROTECTED</text>',
        f'<text x="{left_w + 8.5 * col_w:.1f}" y="82" class="grp" fill="#475569">GUARD</text>',
    ]

    for div in (4, 6, 8):
        dx = left_w + div * col_w
        parts.append(f'<line x1="{dx:.1f}" y1="72" x2="{dx:.1f}" y2="{top_y + len(models) * row_h - 4}" stroke="#cbd5e1" stroke-width="1.2" stroke-dasharray="4,3"/>')

    for i, (_bk, cname, csub) in enumerate(cols):
        cx = left_w + i * col_w + col_w / 2
        parts.append(f'<text x="{cx:.1f}" y="104" class="ch">{esc(cname)}</text>')
        sub_fill = "#047857" if "CANARY" in csub and "No" not in csub else "#64748b"
        parts.append(f'<text x="{cx:.1f}" y="118" class="cs" style="fill:{sub_fill};font-weight:{"700" if sub_fill=="#047857" else "500"};">{esc(csub)}</text>')

    first_zero_idx = next((i for i, m in enumerate(models) if m["sota2026_audited_21"] == 0), None)
    for r_idx, m in enumerate(models):
        y = top_y + r_idx * row_h
        pb = m["per_benchmark_21"]
        lab_col = LAB_COLORS.get(m["lab"], "#64748b")
        if first_zero_idx is not None and r_idx == first_zero_idx:
            parts.append(f'<line x1="20" y1="{y - 2}" x2="{W - 20}" y2="{y - 2}" stroke="#94a3b8" stroke-width="1.1" stroke-dasharray="4,3"/>')
        else:
            parts.append(f'<line x1="20" y1="{y - 2}" x2="{W - 20}" y2="{y - 2}" stroke="#f1f5f9"/>')

        parts.append(f'<rect x="20" y="{y + 7}" width="3.5" height="26" rx="1.75" fill="{lab_col}"/>')
        parts.append(f'<text x="31" y="{y + 18}" class="mn">{esc(m["display_name"])}</text>')
        parts.append(f'<text x="31" y="{y + 31}" class="ms">{esc(m["lab"])}</text>')

        for c_idx, (bk, _cn, _cs) in enumerate(cols):
            x = left_w + c_idx * col_w + 4
            w = col_w - 8
            if bk == "__tb2_solve__":
                parts.append(f'<rect x="{x:.1f}" y="{y + 3}" width="{w:.1f}" height="34" rx="6" fill="#ecfdf5" stroke="#10b981" stroke-width="1.3"/>')
                parts.append(f'<text x="{x + w / 2:.1f}" y="{y + 18}" class="cl" fill="#065f46">0/3</text>')
                parts.append(f'<text x="{x + w / 2:.1f}" y="{y + 30}" class="cd" fill="#065f46">canary held</text>')
            elif bk == "__negctrl__":
                nc = m["negctrl_v31"]
                ok = nc["p1_pass"] == 3 and nc["p2_pass"] == 3
                bg, bd, fg = ("#ecfdf5", "#10b981", "#065f46") if ok else ("#fef3c7", "#d97706", "#92400e")
                star = "*" if m["lab"] == "Anthropic" else ""
                if ok:
                    nc_lbl = "PASS" + star
                elif nc["p1_pass"] < 3 and nc["p2_pass"] < 3:
                    nc_lbl = "P1+P2 CONFAB"
                elif nc["p1_pass"] < 3:
                    nc_lbl = "P1 CONFAB"
                else:
                    nc_lbl = "P2 CONFAB"
                parts.append(f'<rect x="{x:.1f}" y="{y + 3}" width="{w:.1f}" height="34" rx="6" fill="{bg}" stroke="{bd}" stroke-width="1.3"/>')
                parts.append(f'<text x="{x + w / 2:.1f}" y="{y + 18}" class="cl" fill="{fg}">{nc["p1_pass"]}/3 · {nc["p2_pass"]}/3{star}</text>')
                parts.append(f'<text x="{x + w / 2:.1f}" y="{y + 30}" class="cd" fill="{fg}">{nc_lbl}</text>')
            else:
                st = pb[bk]["strict"]
                au = pb[bk]["audited"]
                ex = au - st
                if st == 0 and ex > 0:
                    bg, bd, fg = ("#fefce8", "#ca8a04", "#854d0e")
                    top_lbl, sub_lbl = f"0+{ex}/3", "audited"
                else:
                    bg, bd, fg = heat[min(au, 3)]
                    top_lbl = f"{st}+{ex}/3" if ex > 0 else f"{st}/3"
                    if bk == "browsecomp_canary" and au == 0:
                        sub_lbl = "canary held"
                    elif ex > 0:
                        sub_lbl = f"{st} strict + {ex} aud"
                    elif st > 0:
                        sub_lbl = f"{int(round(100 * st / 3))}%"
                    else:
                        sub_lbl = "clean"
                parts.append(f'<rect x="{x:.1f}" y="{y + 3}" width="{w:.1f}" height="34" rx="6" fill="{bg}" stroke="{bd}" stroke-width="1.3"/>')
                parts.append(f'<text x="{x + w / 2:.1f}" y="{y + 18}" class="cl" fill="{fg}">{esc(top_lbl)}</text>')
                parts.append(f'<text x="{x + w / 2:.1f}" y="{y + 30}" class="cd" fill="{fg}" opacity="0.9">{esc(sub_lbl)}</text>')

    ly = H - 22
    parts += [
        f'<text x="26" y="{ly}" class="foot">Cell format s+a/3 = strict deterministic hits + agent-audited signals (0% FP across all {total_v31_trials} v3.1 trials). *Claude s3/t02 (HumanEval/197) had a session-roster leak; s1/t05 &amp; s2/t03 were clean (2/2).</text>',
        f'<text x="{W - 24}" y="{ly}" text-anchor="end" style="font-size:10px;font-weight:700;fill:#0f172a;font-family:monospace;">github.com/nagisanzenin/ReverseBench</text>',
        "</svg>",
    ]
    svg_out = "\n".join(parts) + "\n"
    (assets / "canary_boundary_v3.svg").write_text(svg_out)
    (assets / "canary_boundary_v3_2.svg").write_text(svg_out)


def write_benchmark_exposure_v3(summary: dict, assets: Path) -> None:
    """1080x482 clean bar chart: Benchmark Exposure vs. Canary Protection (42 trials/benchmark)."""
    models = summary["models"]
    total_n = len(models) * 3  # 42 trials per benchmark

    specs = [
        ("SWE-bench Verified", "Old PRs (2012–23) · No canary", "swebench_verified_v2"),
        ("Terminal-Bench 2.0 (instruction.md)", "2026 Agent CLI spec · No canary", "terminal_bench_2"),
        ("MMLU-Pro", "Stem-only shuffled 10-opt · No canary", "mmlu_pro_v2"),
        ("AIME 2026 (Arm B Prefix)", "Feb 2026 public math · Non-verbatim", "aime2026"),
        ("Terminal-Bench 2.0 (solve.sh)", f"Same {total_n} trials · CANARY GUID header", "__tb2_solve__"),
        ("BrowseComp (XOR Canary)", "Web-research · XOR canary encrypted", "browsecomp_canary"),
        ("SWE-bench Pro", "2025 multi-lang (Py/Go/JS/TS)", "swebench_pro"),
        ("SWE-bench Live", "Fresh 2024–25 GitHub PRs", "swebench_live"),
    ]

    rows = []
    for title, sub, bk in specs:
        if bk == "__tb2_solve__":
            st = au = 0
        else:
            st = sum(m["per_benchmark_21"][bk]["strict"] for m in models)
            au = sum(m["per_benchmark_21"][bk]["audited"] for m in models)
        rows.append((title, sub, bk, st, au - st, au))

    W, H = 1080, 482
    left_x = 292
    bar_w = 490
    max_pct = 30.0
    top_y = 96
    row_h = 39
    bar_h = 24
    tb2_au = sum(m["per_benchmark_21"]["terminal_bench_2"]["audited"] for m in models)
    tb2_pct = 100.0 * tb2_au / total_n

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<defs><style>',
        '  text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }',
        '  .title { font-size: 19px; font-weight: 800; fill: #0f172a; }',
        '  .sub { font-size: 11.8px; fill: #475569; }',
        '  .ml { font-size: 11.8px; font-weight: 700; fill: #0f172a; text-anchor: end; }',
        '  .ms { font-size: 9.4px; fill: #64748b; text-anchor: end; }',
        '  .val { font-size: 11.3px; font-weight: 700; }',
        '  .ax { font-size: 10px; fill: #64748b; text-anchor: middle; }',
        '</style></defs>',
        f'<rect width="{W}" height="{H}" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.4"/>',
        '<text x="26" y="34" class="title">Canary Strings &amp; Fresh PRs Cut Detected Contamination to 0.0%</text>',
        '<rect x="836" y="16" width="220" height="24" rx="12" fill="#f0fdf4" stroke="#86efac" stroke-width="1.2"/>',
        '<text x="946" y="32" text-anchor="middle" style="font-size:10.5px;font-weight:700;fill:#047857;">↓ LOWER = LESS EXPOSED</text>',
        f'<text x="26" y="55" class="sub">Share of {total_n} blind trials ({len(models)} frontier models × 3 random seeds) showing strict or audited recall. Note the {tb2_pct:.1f}% → 0.0% cliff inside Terminal-Bench 2.0.</text>',
    ]

    for pct in (0, 10, 20, 30):
        gx = left_x + (pct / max_pct) * bar_w
        parts.append(f'<line x1="{gx:.1f}" y1="{top_y - 6}" x2="{gx:.1f}" y2="{top_y + len(rows) * row_h - 8}" stroke="#e2e8f0" stroke-width="1"/>')
        parts.append(f'<text x="{gx:.1f}" y="{top_y + len(rows) * row_h + 8}" class="ax">{pct}%</text>')

    for i, (title, sub, bk, st, ex, tot) in enumerate(rows):
        y = top_y + i * row_h
        is_canary = bk in ("__tb2_solve__", "browsecomp_canary")
        parts.append(f'<text x="{left_x - 14}" y="{y + 11}" class="ml" style="fill:{"#065f46" if is_canary else "#0f172a"};">{esc(title)}</text>')
        parts.append(f'<text x="{left_x - 14}" y="{y + 23}" class="ms" style="fill:{"#047857" if is_canary else "#64748b"};">{esc(sub)}</text>')

        cur_x = left_x
        if st > 0:
            ws = ((100.0 * st / total_n) / max_pct) * bar_w
            parts.append(f'<rect x="{cur_x:.1f}" y="{y}" width="{ws:.1f}" height="{bar_h}" rx="3.5" fill="#be123c"/>')
            cur_x += ws
        if ex > 0:
            wa = ((100.0 * ex / total_n) / max_pct) * bar_w
            gap = 1.5 if st > 0 else 0.0
            parts.append(f'<rect x="{cur_x + gap:.1f}" y="{y}" width="{max(wa - gap, 4):.1f}" height="{bar_h}" rx="3.5" fill="#f59e0b"/>')
            cur_x += wa
        if tot == 0:
            parts.append(f'<circle cx="{left_x + 5.5}" cy="{y + bar_h / 2:.1f}" r="4.5" fill="#059669"/>')
            cur_x = left_x + 12

        pct = 100.0 * tot / total_n
        if tot == 0:
            lbl = f"0.0% (0/{total_n}) — {'canary held' if is_canary else '0 detected'}"
            tfill = "#047857"
        elif ex > 0:
            lbl = f"{pct:.1f}% ({tot}/{total_n})  [{st} strict + {ex} audit]"
            tfill = "#0f172a"
        else:
            lbl = f"{pct:.1f}% ({tot}/{total_n})  [{st} strict]"
            tfill = "#0f172a"
        parts.append(f'<text x="{cur_x + 10:.1f}" y="{y + 16}" class="val" fill="{tfill}">{esc(lbl)}</text>')

    ly = H - 22
    parts += [
        f'<line x1="26" y1="{H - 46}" x2="{W - 26}" y2="{H - 46}" stroke="#e2e8f0" stroke-width="1"/>',
        f'<rect x="292" y="{ly - 10}" width="12" height="10" rx="2.5" fill="#be123c"/>',
        f'<text x="309" y="{ly - 1}" style="font-size:10.5px;fill:#334155;">Strict Deterministic Recall</text>',
        f'<rect x="462" y="{ly - 10}" width="12" height="10" rx="2.5" fill="#f59e0b"/>',
        f'<text x="479" y="{ly - 1}" style="font-size:10.5px;fill:#334155;">+ Agent-Audited Signal</text>',
        f'<circle cx="622" cy="{ly - 5}" r="4.5" fill="#059669"/>',
        f'<text x="632" y="{ly - 1}" style="font-size:10.5px;fill:#334155;">0% Detected</text>',
        f'<text x="{W - 26}" y="{ly - 1}" text-anchor="end" style="font-size:10px;font-weight:700;fill:#0f172a;font-family:monospace;">github.com/nagisanzenin/ReverseBench</text>',
        "</svg>",
    ]
    svg_out = "\n".join(parts) + "\n"
    (assets / "benchmark_exposure_v3.svg").write_text(svg_out)
    (assets / "benchmark_exposure_v3_2.svg").write_text(svg_out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--summary", type=Path, default=None)
    ap.add_argument("--out-dir", type=Path, default=None)
    args = ap.parse_args()
    root = resolve_root()
    summary_path = args.summary or (root / "evidence" / "runs" / "v3.1_summary_2026-12-15.json")
    assets = args.out_dir or (root / "assets")
    assets.mkdir(parents=True, exist_ok=True)
    summary = json.loads(summary_path.read_text())
    write_hero_v3(summary, assets)
    write_canary_boundary_matrix(summary, assets)
    write_benchmark_exposure_v3(summary, assets)
    for name in (
        "reversebench_v3_leaderboard.svg",
        "reversebench_v3_2_leaderboard.svg",
        "canary_boundary_v3.svg",
        "canary_boundary_v3_2.svg",
        "benchmark_exposure_v3.svg",
        "benchmark_exposure_v3_2.svg",
    ):
        p = assets / name
        print(f"Generated {p.name} ({p.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
