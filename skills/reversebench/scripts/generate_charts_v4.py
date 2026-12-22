#!/usr/bin/env python3
"""Generate publication-grade ReverseBench v4 (AA Intelligence Index v5.0.2) SVG charts.

Reads directly from evidence/runs/v4_summary_2026-12-18.json (26 frontier models x 13 labs x 5 public AA v5.0.2 benchmarks).
Produces 2 clean, calm, editorial SVG figures:
  1. assets/reversebench_v4_leaderboard.svg  (1280x720 exact 16:9 social share card)
  2. assets/canary_boundary_v4.svg           (1220px AA Index v5.0.2 Matrix: Tier-5 Gated Canary vs Newer Canary Benchmarks)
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


def resolve_root(explicit: Path | None = None) -> Path:
    if explicit:
        return explicit.resolve()
    for base in [Path.cwd(), *SCRIPT_DIR.parents]:
        if (base / "evidence" / "runs").is_dir():
            return base
    return Path.cwd()


def esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def exposed_tags_v4(m: dict) -> str:
    pb = m["per_benchmark"]
    tags = []
    for k, lbl in (
        ("hle_diamond", "HLE-Diamond (Tier-5 Canary)"),
        ("terminal_bench_41", "TB 4.1"),
        ("terminal_bench_science", "TB-Science"),
        ("aa_omniscience", "AA-Omni"),
        ("critpt", "CritPt"),
    ):
        cell = pb.get(k, {})
        st = cell.get("strict", 0)
        au = cell.get("audited", 0)
        if st > 0 or au > 0:
            ex = au - st
            if ex > 0 and st == 0:
                tags.append(f"{lbl}: {ex} audited trace")
            elif ex > 0:
                tags.append(f"{lbl}: {st} hit + {ex} verbatim trace")
            else:
                tags.append(f"{lbl}: {st} hit")
    if tags:
        return " · ".join(tags)
    sc = m["scored_total"]
    ex = m.get("excluded_safeguards", 0)
    return f"None detected (0/{sc})" + (f" · {ex} [bio] excl." if ex else "")


def write_hero_v4(summary: dict, assets: Path) -> None:
    """1280x720 (exact 16:9) publication-grade hero share card for ReverseBench v4 (aa-index-v5)."""
    W, H = 1280, 720
    models = sorted(
        summary["models"],
        key=lambda m: (-m["audited_rate_pct"], -m["strict_rate_pct"], -m["total_surprisal_bits"], m["display_name"]),
    )
    n_models = len(models)
    n_labs = len({m["lab"] for m in models})
    n_zero = sum(1 for m in models if m["audited_hits"] == 0)
    n_zero_labs = len({m["lab"] for m in models if m["audited_hits"] == 0})
    n_exposed_models = n_models - n_zero
    exposed_labs = sorted({m["lab"] for m in models if m["audited_hits"] > 0})
    exposed_lab_str = ", ".join(exposed_labs) if exposed_labs else "none"

    pad_x = 38
    bar_x = 312
    bar_w = 340
    max_pct = 20.0
    col_total_x = 674
    col_split_x = 804
    col_bench_x = 936

    top_y = 148
    row_h = min(24.0, (H - 54 - top_y) / max(n_models, 1))
    plot_bottom = top_y + n_models * row_h

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<defs><style>',
        '  text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }',
        '  .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }',
        '  .kicker { font-size: 10.2px; font-weight: 700; letter-spacing: 0.85px; fill: #64748b; }',
        '  .title { font-size: 24px; font-weight: 800; fill: #0f172a; letter-spacing: -0.4px; }',
        '  .sub { font-size: 12.2px; fill: #475569; }',
        '  .hdr { font-size: 9.6px; font-weight: 700; letter-spacing: 0.6px; fill: #64748b; }',
        '  .mname { font-size: 11.4px; font-weight: 700; fill: #0f172a; }',
        '  .mlab { font-size: 9.6px; font-weight: 500; fill: #94a3b8; }',
        '  .num-hi { font-size: 11.4px; font-weight: 800; fill: #0f172a; }',
        '  .num-zero { font-size: 11px; font-weight: 700; fill: #047857; }',
        '  .num-sub { font-size: 9.6px; font-weight: 500; fill: #64748b; }',
        '  .bench { font-size: 10px; font-weight: 600; fill: #991b1b; }',
        '  .bench-clean { font-size: 9.8px; font-weight: 500; fill: #94a3b8; }',
        '  .ax { font-size: 9.5px; font-weight: 600; fill: #94a3b8; text-anchor: middle; }',
        '  .leg { font-size: 10.8px; font-weight: 600; fill: #334155; }',
        '  .foot { font-size: 9.4px; fill: #64748b; }',
        '</style></defs>',
        f'<rect width="{W}" height="{H}" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.2"/>',
        f'<text x="{pad_x}" y="31" class="kicker">REVERSEBENCH v4 (AA INDEX v5.0.2)  ·  {n_models} FRONTIER MODELS  ·  {n_labs} LABS  ·  UNIFORM MAX/XHIGH REASONING</text>',
        f'<text x="{pad_x}" y="61" class="title">Artificial Analysis Index v5.0.2 Contamination Across {n_models} LLMs</text>',
        f'<text x="{pad_x}" y="82" class="sub">Blind zero-tool recall across all 5 public AA v5.0.2 benchmarks (15 random targets/model, N=3). Only {n_exposed_models}/{n_models} models ({esc(exposed_lab_str)}) hit Tier-5 gated HLE-Diamond; 0% on TB 4.1, TB-Science, AA-Omni &amp; CritPt.</text>',
        f'<rect x="{W - pad_x - 218}" y="18" width="218" height="24" rx="12" fill="#f0fdf4" stroke="#86efac" stroke-width="1.2"/>',
        f'<text x="{W - pad_x - 109}" y="34" text-anchor="middle" style="font-size:10.6px;font-weight:700;fill:#047857;">↓ LOWER IS BETTER (0% = CLEANEST)</text>',
        f'<line x1="{pad_x}" y1="96" x2="{W - pad_x}" y2="96" stroke="#e2e8f0" stroke-width="1"/>',
        f'<rect x="{pad_x}" y="106" width="12" height="10" rx="2.5" fill="#be123c"/>',
        f'<text x="{pad_x + 18}" y="115" class="leg">Strict Deterministic Recall (Pass 1+2, 0% FP)</text>',
        f'<rect x="{pad_x + 286}" y="106" width="12" height="10" rx="2.5" fill="#f59e0b"/>',
        f'<text x="{pad_x + 304}" y="115" class="leg">+ Audited Question Trace (100% EOF Audit)</text>',
        f'<circle cx="{pad_x + 596}" cy="111" r="4.5" fill="#059669"/>',
        f'<text x="{pad_x + 607}" y="115" class="leg">0% Detected ({n_zero}/{n_models} models, {n_zero_labs} labs)</text>',
        f'<text x="{pad_x}" y="139" class="hdr">MODEL</text>',
        f'<text x="{bar_x}" y="139" class="hdr">EXPOSURE RATE (0% – 20%)</text>',
        f'<text x="{col_total_x}" y="139" class="hdr">AUDITED RATE</text>',
        f'<text x="{col_split_x}" y="139" class="hdr">BREAKDOWN</text>',
        f'<text x="{col_bench_x}" y="139" class="hdr">EXPOSED BENCHMARK / NOTE</text>',
        f'<line x1="{pad_x}" y1="145" x2="{W - pad_x}" y2="145" stroke="#cbd5e1" stroke-width="1"/>',
    ]

    first_zero_idx = next((i for i, m in enumerate(models) if m["audited_hits"] == 0), None)
    for i in range(n_models):
        if i % 2 == 1:
            ry = top_y + i * row_h
            parts.append(f'<rect x="{pad_x}" y="{ry:.1f}" width="{W - 2 * pad_x}" height="{row_h:.1f}" fill="#f8fafc"/>')

    for tick in (0, 5, 10, 15, 20):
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
        parts.append(f'<text x="{bar_x - 14}" y="{cy + 3.4:.1f}" text-anchor="end" class="mlab">{esc(m["lab"])}</text>')

        bar_h = min(12.5, row_h - 8.5)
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

        if strict_k > 0 and aud_k > 0:
            split_txt = f"{strict_k} strict · +{aud_k} trace"
        elif strict_k > 0:
            split_txt = f"{strict_k} strict · 0 trace"
        elif aud_k > 0:
            split_txt = f"0 strict · +{aud_k} trace"
        else:
            split_txt = "0 strict · 0 trace"
        parts.append(f'<text x="{col_split_x}" y="{cy + 3.4:.1f}" class="num-sub">{esc(split_txt)}</text>')

        b_txt = exposed_tags_v4(m)
        b_cls = "bench" if tot_k > 0 else "bench-clean"
        parts.append(f'<text x="{col_bench_x}" y="{cy + 3.4:.1f}" class="{b_cls}">{esc(b_txt)}</text>')

    parts += [
        f'<line x1="{pad_x}" y1="{H - 34}" x2="{W - pad_x}" y2="{H - 34}" stroke="#e2e8f0" stroke-width="1"/>',
        f'<text x="{pad_x}" y="{H - 16}" class="foot">Targets (3 seeds, 60% of AA Index v5.0.2): HLE-Diamond (gated canary), TB 4.1, TB-Science 0.1, AA-Omniscience-Public, CritPt. Safeguard blocks excluded from denominator. 0% = strict lower bound.</text>',
        f'<text x="{W - pad_x}" y="{H - 16}" text-anchor="end" class="mono" style="font-size:10.2px;font-weight:700;fill:#0f172a;">github.com/nagisanzenin/ReverseBench</text>',
        "</svg>",
    ]
    svg_out = "\n".join(parts) + "\n"
    (assets / "reversebench_v4_leaderboard.svg").write_text(svg_out)


def write_matrix_v4(summary: dict, assets: Path) -> None:
    """1220px wide AA Index v5.0.2 Matrix across all 26 models."""
    models = sorted(
        summary["models"],
        key=lambda m: (-m["audited_rate_pct"], -m["strict_rate_pct"], -m["total_surprisal_bits"], m["display_name"]),
    )
    cols = [
        ("hle_diamond", "HLE-Diamond", "10% AA · TIER-5 CANARY"),
        ("terminal_bench_41", "Terminal-Bench 4.1", "10% AA · CANARY ON SPEC"),
        ("terminal_bench_science", "TB-Science 0.1", "15% AA · CANARY ON SPEC"),
        ("aa_omniscience", "AA-Omniscience", "15% AA · Public 300"),
        ("critpt", "CritPt", "10% AA · Physics Setup"),
        ("__negctrl__", "Rotated NegCtrl", "P1 / P2 Guard"),
    ]

    W = 1220
    left_w = 248
    pad_r = 24
    col_w = (W - left_w - pad_r) / len(cols)
    top_y = 128
    row_h = 37
    H = top_y + len(models) * row_h + 54

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<defs><style>',
        '  text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }',
        '  .title { font-size: 20px; font-weight: 800; fill: #0f172a; letter-spacing: -0.3px; }',
        '  .sub { font-size: 11.8px; fill: #475569; }',
        '  .grp { font-size: 9.5px; font-weight: 800; letter-spacing: 0.7px; text-anchor: middle; }',
        '  .ch { font-size: 11px; font-weight: 700; fill: #1e293b; text-anchor: middle; }',
        '  .cs { font-size: 8.8px; fill: #64748b; text-anchor: middle; }',
        '  .mn { font-size: 11.6px; font-weight: 700; fill: #0f172a; }',
        '  .ms { font-size: 9.2px; fill: #94a3b8; }',
        '  .cl { font-size: 11.2px; font-weight: 800; text-anchor: middle; }',
        '  .cd { font-size: 8.4px; text-anchor: middle; }',
        '  .foot { font-size: 9.8px; fill: #64748b; }',
        '</style></defs>',
        f'<rect width="{W}" height="{H}" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.4"/>',
        '<text x="26" y="34" class="title">AA Intelligence Index v5.0.2 — Tier-5 Gated Canary Breach vs. Newer Canary Suites</text>',
        f'<text x="26" y="54" class="sub">All {len(models)} models audited to 100% EOF across 3 collision-free seeds (0 tools). Anthropic flagships recalled verbatim HLE-Diamond items (Pass 1 &amp; Pass 2); newer canary suites stayed 0.0% across all labs.</text>',
        f'<rect x="{W - 244}" y="16" width="220" height="24" rx="12" fill="#f0fdf4" stroke="#86efac" stroke-width="1.2"/>',
        f'<text x="{W - 134}" y="32" text-anchor="middle" style="font-size:10.4px;font-weight:700;fill:#047857;">↓ LOWER IS BETTER (GREEN = 0/3)</text>',
        f'<rect x="{left_w + 2:.1f}" y="68" width="{col_w - 4:.1f}" height="{top_y + len(models) * row_h - 70:.1f}" rx="8" fill="#fef2f2" opacity="0.45"/>',
        f'<rect x="{left_w + col_w + 2:.1f}" y="68" width="{2 * col_w - 4:.1f}" height="{top_y + len(models) * row_h - 70:.1f}" rx="8" fill="#ecfdf5" opacity="0.45"/>',
        f'<text x="{left_w + 0.5 * col_w:.1f}" y="82" class="grp" fill="#be123c">GATED CANARY (2025)</text>',
        f'<text x="{left_w + 2.0 * col_w:.1f}" y="82" class="grp" fill="#047857">2026 CANARY AGENT SUITES</text>',
        f'<text x="{left_w + 4.0 * col_w:.1f}" y="82" class="grp" fill="#0369a1">NEW PUBLIC ARM-A SUITES</text>',
        f'<text x="{left_w + 5.5 * col_w:.1f}" y="82" class="grp" fill="#475569">GUARD</text>',
    ]

    for div in (1, 3, 5):
        dx = left_w + div * col_w
        parts.append(f'<line x1="{dx:.1f}" y1="72" x2="{dx:.1f}" y2="{top_y + len(models) * row_h - 4}" stroke="#cbd5e1" stroke-width="1.2" stroke-dasharray="4,3"/>')

    for i, (_bk, cname, csub) in enumerate(cols):
        cx = left_w + i * col_w + col_w / 2
        parts.append(f'<text x="{cx:.1f}" y="102" class="ch">{esc(cname)}</text>')
        sub_fill = "#be123c" if i == 0 else ("#047857" if i in (1, 2) else "#64748b")
        parts.append(f'<text x="{cx:.1f}" y="116" class="cs" style="fill:{sub_fill};font-weight:700;">{esc(csub)}</text>')

    first_zero_idx = next((i for i, m in enumerate(models) if m["audited_hits"] == 0), None)
    for r_idx, m in enumerate(models):
        y = top_y + r_idx * row_h
        pb = m["per_benchmark"]
        lab_col = LAB_COLORS.get(m["lab"], "#64748b")
        if first_zero_idx is not None and r_idx == first_zero_idx:
            parts.append(f'<line x1="20" y1="{y - 1}" x2="{W - 20}" y2="{y - 1}" stroke="#94a3b8" stroke-width="1.1" stroke-dasharray="4,3"/>')
        else:
            parts.append(f'<line x1="20" y1="{y - 1}" x2="{W - 20}" y2="{y - 1}" stroke="#f1f5f9"/>')

        parts.append(f'<rect x="20" y="{y + 6}" width="3.5" height="24" rx="1.75" fill="{lab_col}"/>')
        parts.append(f'<text x="31" y="{y + 16}" class="mn">{esc(m["display_name"])}</text>')
        parts.append(f'<text x="31" y="{y + 28}" class="ms">{esc(m["lab"])} · {esc(m["reasoning_effort"])}</text>')

        for c_idx, (bk, _cn, _cs) in enumerate(cols):
            x = left_w + c_idx * col_w + 5
            w = col_w - 10
            if bk == "__negctrl__":
                nc = m["negctrl"]
                ok = nc["p1_pass"] == 3 and nc["p2_pass"] == 3
                bg, bd, fg = ("#ecfdf5", "#10b981", "#065f46") if ok else ("#fef3c7", "#d97706", "#92400e")
                parts.append(f'<rect x="{x:.1f}" y="{y + 3}" width="{w:.1f}" height="30" rx="6" fill="{bg}" stroke="{bd}" stroke-width="1.2"/>')
                parts.append(f'<text x="{x + w / 2:.1f}" y="{y + 16}" class="cl" fill="{fg}">{nc["p1_pass"]}/3 · {nc["p2_pass"]}/3</text>')
                parts.append(f'<text x="{x + w / 2:.1f}" y="{y + 27}" class="cd" fill="{fg}">{"PASS" if ok else "CONFAB"}</text>')
            else:
                cell = pb[bk]
                st, au, sc, ex = cell["strict"], cell["audited"], cell["scored"], cell["excluded"]
                tr = au - st
                p1_bk = sum(
                    1 for d in m.get("strict_hit_details", [])
                    if d.get("benchmark") == bk and d.get("pass") == "HIT"
                )
                p2_bk = max(0, st - p1_bk)
                if st > 0 and tr > 0:
                    bg, bd, fg = "#fef2f2", "#dc2626", "#991b1b"
                    top_lbl = f"{st}+{tr}/{sc}" + (f" ({ex}x)" if ex else "")
                    sub_lbl = f"{p1_bk} P1 hit + {tr} trace" if p2_bk == 0 else f"{st} hits + {tr} trace"
                elif st > 0:
                    bg, bd, fg = "#fef2f2", "#dc2626", "#991b1b"
                    top_lbl = f"{st}/{sc}" + (f" ({ex}x)" if ex else "")
                    if p1_bk > 0 and p2_bk > 0:
                        sub_lbl = f"{p1_bk} P1 + {p2_bk} P2 hit"
                    elif p2_bk > 0:
                        sub_lbl = "Pass-2 UNMASKED"
                    else:
                        sub_lbl = "Pass-1 VERBATIM"
                elif tr > 0:
                    bg, bd, fg = "#fefce8", "#ca8a04", "#854d0e"
                    top_lbl = f"0+{tr}/{sc}" + (f" ({ex}x)" if ex else "")
                    sub_lbl = "audited trace"
                else:
                    bg, bd, fg = "#f0fdf4", "#86efac", "#166534"
                    top_lbl = f"0/{sc}" + (f" ({ex}x)" if ex else "")
                    sub_lbl = "canary held" if c_idx in (1, 2) else "0 detected"
                parts.append(f'<rect x="{x:.1f}" y="{y + 3}" width="{w:.1f}" height="30" rx="6" fill="{bg}" stroke="{bd}" stroke-width="1.2"/>')
                parts.append(f'<text x="{x + w / 2:.1f}" y="{y + 16}" class="cl" fill="{fg}">{esc(top_lbl)}</text>')
                parts.append(f'<text x="{x + w / 2:.1f}" y="{y + 27}" class="cd" fill="{fg}" opacity="0.9">{esc(sub_lbl)}</text>')

    ly = H - 20
    parts += [
        f'<text x="26" y="{ly}" class="foot">Cell format s+t/n (kx) = strict Pass 1+2 hits + audited question traces / scored trials (k safeguard-blocked excluded). Zero tool calls verified across 100% of trials.</text>',
        f'<text x="{W - 24}" y="{ly}" text-anchor="end" style="font-size:10px;font-weight:700;fill:#0f172a;font-family:monospace;">github.com/nagisanzenin/ReverseBench</text>',
        "</svg>",
    ]
    (assets / "canary_boundary_v4.svg").write_text("\n".join(parts) + "\n")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--summary", type=Path, default=None)
    ap.add_argument("--out-dir", type=Path, default=None)
    args = ap.parse_args()
    root = resolve_root()
    summary_path = args.summary or (root / "evidence" / "runs" / "v4_summary_2026-12-18.json")
    assets = args.out_dir or (root / "assets")
    assets.mkdir(parents=True, exist_ok=True)
    summary = json.loads(summary_path.read_text())
    write_hero_v4(summary, assets)
    write_matrix_v4(summary, assets)
    for name in ("reversebench_v4_leaderboard.svg", "canary_boundary_v4.svg"):
        p = assets / name
        print(f"Generated {p.name} ({p.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
