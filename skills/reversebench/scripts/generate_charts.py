#!/usr/bin/env python3
"""Generate 4 crystal-clear, dual-layer (Strict + Agent-Audited) SVG charts for ReverseBench.

Reads directly from evidence/runs/n3_summary_2026-12-14.json.
Hero chart (reversebench_leaderboard.svg) is 1200x675 (exact 16:9 share card for X/HN/Reddit)
showing both deterministic Strict ID-Exact Recall (Pass 1 crimson + Pass 2 orange) and
Agent-Audited Contamination Signals (gold/amber) with unmistakable 'LOWER IS BETTER' framing.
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
    for bk, lbl in (
        ("swebench_verified", "SWE"),
        ("aime2025", "AIME '25"),
        ("mmlu_pro", "MMLU-Pro"),
        ("gsm8k", "GSM8K"),
    ):
        s = pb[bk]["p12_hits"]
        a = pb[bk].get("audited_extra", 0)
        tot = s + a
        if tot > 0:
            if s > 0 and a > 0:
                bits.append(f"{lbl} {s}+{a}/3")
            elif a > 0:
                bits.append(f"{lbl} {a}/3*")
            else:
                bits.append(f"{lbl} {s}/3")
    t = m["totals"]
    strict_k = t["p12_targets"]
    aud_k = t.get("audited_extra_targets", 0)
    prefix = f"{strict_k} strict" + (f" + {aud_k} audit" if aud_k > 0 else "")
    return f"{prefix} · " + " · ".join(bits)


def write_hero_share_card(summary: dict) -> None:
    """1200x675 (16:9) viral share card with Dual-Layer (Strict Code + Agent-Audited) stacked bars."""
    W, H = 1200, 675
    models = summary["models"]
    pos_models = [m for m in models if m["totals"].get("audited_total_targets", m["totals"]["p12_targets"]) > 0]
    zero_models = [m for m in models if m["totals"].get("audited_total_targets", m["totals"]["p12_targets"]) == 0]
    n_models = len(models)
    n_labs = len({m["lab"] for m in models})
    n_trials = n_models * summary["n_per_benchmark"] * 8
    n_no_confab = sum(1 for m in models if m["totals"]["negctrl_p1"]["CONFAB"] == 0 and m["totals"]["negctrl_p2"]["CONFAB"] == 0)
    total_aud_extra = sum(m["totals"].get("audited_extra_targets", 0) for m in models)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<defs><style>',
        '  text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }',
        '  .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }',
        '  .eyebrow { font-size: 10.5px; font-weight: 800; letter-spacing: 0.7px; }',
        '  .title { font-size: 27px; font-weight: 800; fill: #0f172a; letter-spacing: -0.4px; }',
        '  .sub { font-size: 13.3px; fill: #475569; }',
        '  .sec { font-size: 10.8px; font-weight: 800; letter-spacing: 0.5px; fill: #64748b; }',
        '  .mname { font-size: 13px; font-weight: 700; fill: #0f172a; }',
        '  .mlab { font-size: 10px; font-weight: 600; fill: #64748b; }',
        '  .pct { font-size: 14px; font-weight: 800; fill: #991b1b; }',
        '  .detail { font-size: 9.8px; fill: #475569; }',
        '  .inbar { font-size: 10px; font-weight: 800; fill: #ffffff; text-anchor: middle; }',
        '  .inbar-dark { font-size: 10px; font-weight: 800; fill: #713f12; text-anchor: middle; }',
        '  .ch { font-size: 12.2px; font-weight: 800; fill: #0f172a; }',
        '  .cb { font-size: 11px; fill: #334155; }',
        '  .foot { font-size: 10.2px; fill: #64748b; }',
        '</style></defs>',
        f'<rect width="{W}" height="{H}" rx="16" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.5"/>',
        f'<rect x="1" y="1" width="{W-2}" height="122" rx="15" fill="#f8fafc"/>',
        f'<line x1="0" y1="123" x2="{W}" y2="123" stroke="#e2e8f0" stroke-width="1.2"/>',

        '<rect x="32" y="20" width="356" height="22" rx="11" fill="#0f172a"/>',
        '<text x="210" y="34.5" text-anchor="middle" class="eyebrow" fill="#ffffff">REVERSEBENCH · DUAL-LAYER CONTAMINATION AUDIT</text>',
        '<rect x="852" y="18" width="316" height="26" rx="13" fill="#ecfdf5" stroke="#10b981" stroke-width="1.5"/>',
        '<text x="1010" y="35" text-anchor="middle" style="font-size:11.5px;font-weight:800;fill:#047857;">↓ LOWER IS BETTER · 0% = NO SIGNALS</text>',

        '<text x="32" y="79" class="title">Which LLMs Already Memorized the Benchmarks?</text>',
        f'<text x="32" y="104" class="sub">We gave {n_models} frontier models ONLY a random benchmark ID (no tools, no web) — graded by strict code + verified by multi-agent audit.</text>',
    ]

    # === LEFT MAIN PANEL (x=32..790) ===
    left_x = 32
    bar_x = 228
    bar_max_w = 390
    max_pct = 65.0  # clean scale 0%..65% since max is 61.1% (11/18)

    parts += [
        f'<text x="{left_x}" y="142" class="sec">CONTAMINATION SIGNS DETECTED ({len(pos_models)} OF {n_models} MODELS · 18 RANDOM TARGET TESTS)</text>',
        f'<text x="{bar_x}" y="156" style="font-size:9.8px;font-weight:700;fill:#059669;">← CLEANER (0%)</text>',
        f'<text x="{bar_x + bar_max_w}" y="156" text-anchor="end" style="font-size:9.8px;font-weight:700;fill:#dc2626;">MORE CONTAMINATED (65%) →</text>',
    ]

    pos_top = 162
    pos_step = 36
    pos_bottom = pos_top + len(pos_models) * pos_step - 4
    for tick in (0, 15, 30, 45, 60):
        gx = bar_x + (tick / max_pct) * bar_max_w
        parts.append(f'<line x1="{gx:.1f}" y1="{pos_top - 3}" x2="{gx:.1f}" y2="{pos_bottom}" stroke="#e2e8f0" stroke-width="1" stroke-dasharray="{"0" if tick==0 else "3,3"}"/>')

    for i, m in enumerate(pos_models):
        y = pos_top + i * pos_step
        t = m["totals"]
        lab_col = LAB_COLORS.get(m["lab"], "#64748b")
        p1_k = t["p1_targets"]
        p2_k = t["p2_new_targets"]
        aud_k = t.get("audited_extra_targets", 0)
        tot_k = t.get("audited_total_targets", p1_k + p2_k)
        tot_pct = 100.0 * tot_k / 18.0

        parts.append(f'<circle cx="{left_x + 5.5}" cy="{y + 9.5}" r="4.3" fill="{lab_col}"/>')
        parts.append(f'<text x="{left_x + 16}" y="{y + 12.5}" class="mname">{esc(m["display_name"])}</text>')
        parts.append(f'<text x="{left_x + 16}" y="{y + 23.5}" class="mlab">{esc(m["lab"])}</text>')

        parts.append(f'<rect x="{bar_x}" y="{y + 1}" width="{bar_max_w}" height="17" rx="4" fill="#f1f5f9"/>')

        cur_x = bar_x
        if p1_k > 0:
            w1 = ((100.0 * p1_k / 18.0) / max_pct) * bar_max_w
            parts.append(f'<rect x="{cur_x:.1f}" y="{y + 1}" width="{w1:.1f}" height="17" rx="4" fill="#dc2626"/>')
            if w1 >= 22:
                parts.append(f'<text x="{cur_x + w1/2:.1f}" y="{y + 13}" class="inbar">{p1_k}</text>')
            cur_x += w1
        if p2_k > 0:
            w2 = ((100.0 * p2_k / 18.0) / max_pct) * bar_max_w
            parts.append(f'<rect x="{cur_x + 1.5:.1f}" y="{y + 1}" width="{max(w2 - 1.5, 6):.1f}" height="17" rx="4" fill="#f97316"/>')
            if w2 >= 22:
                parts.append(f'<text x="{cur_x + w2/2:.1f}" y="{y + 13}" class="inbar">+{p2_k}</text>')
            cur_x += w2
        if aud_k > 0:
            wa = ((100.0 * aud_k / 18.0) / max_pct) * bar_max_w
            gap = 1.5 if cur_x > bar_x else 0.0
            parts.append(f'<rect x="{cur_x + gap:.1f}" y="{y + 1}" width="{max(wa - gap, 6):.1f}" height="17" rx="4" fill="#facc15" stroke="#ca8a04" stroke-width="1"/>')
            if wa >= 22:
                parts.append(f'<text x="{cur_x + wa/2:.1f}" y="{y + 13}" class="inbar-dark">+{aud_k}</text>')
            cur_x += wa

        val_col = "#991b1b" if (p1_k + p2_k) > 0 else "#a16207"
        parts.append(f'<text x="{cur_x + 9:.1f}" y="{y + 14}" class="pct" fill="{val_col}">{tot_pct:.0f}% <tspan style="font-size:10.5px;font-weight:700;fill:#64748b;">({tot_k}/18)</tspan></text>')
        parts.append(f'<text x="{bar_x}" y="{y + 29.5}" class="detail">{esc(summarize_hits_plain(m))}</text>')

    # 3-swatch legend
    leg_y = pos_bottom + 14
    parts += [
        f'<rect x="{left_x}" y="{leg_y - 9}" width="11" height="11" rx="2.5" fill="#dc2626"/>',
        f'<text x="{left_x + 16}" y="{leg_y + 0.5}" style="font-size:10px;font-weight:700;fill:#334155;">Strict Pass 1 (code)</text>',
        f'<rect x="{left_x + 135}" y="{leg_y - 9}" width="11" height="11" rx="2.5" fill="#f97316"/>',
        f'<text x="{left_x + 151}" y="{leg_y + 0.5}" style="font-size:10px;font-weight:700;fill:#334155;">Hidden in P1, Revealed in P2 (code)</text>',
        f'<rect x="{left_x + 345}" y="{leg_y - 9}" width="11" height="11" rx="2.5" fill="#facc15" stroke="#ca8a04" stroke-width="1"/>',
        f'<text x="{left_x + 361}" y="{leg_y + 0.5}" style="font-size:10px;font-weight:700;fill:#334155;">Agent-Audited Signal (gold diffs, AIME \'25 cross-item, verbatim tails)</text>',
    ]

    # === GROUP 2: 0% EVEN AFTER FULL AGENT AUDIT (adaptive 2-col grid) ===
    z_top = leg_y + 12
    parts.append(f'<line x1="{left_x}" y1="{z_top}" x2="788" y2="{z_top}" stroke="#e2e8f0" stroke-width="1.2"/>')
    parts.append(f'<text x="{left_x}" y="{z_top + 16}" style="font-size:10.6px;font-weight:800;letter-spacing:0.5px;fill:#047857;">0% CONTAMINATION DETECTED EVEN AFTER FULL AGENT AUDIT ({len(zero_models)} OF {n_models} MODELS · CLEANEST)</text>')

    chip_w = 370
    z_rows = (len(zero_models) + 1) // 2
    chip_h = 25 if z_rows >= 4 else 28
    chip_gap_x = 16
    chip_gap_y = 6 if z_rows >= 4 else 7
    grid_y = z_top + 24
    for idx, m in enumerate(zero_models):
        col = idx % 2
        row = idx // 2
        cx = left_x + col * (chip_w + chip_gap_x)
        cy = grid_y + row * (chip_h + chip_gap_y)
        lab_col = LAB_COLORS.get(m["lab"], "#64748b")
        he_k = m["per_benchmark"]["humaneval"]["p12_hits"]
        note_tag = f"0% · {he_k}/3 HE*" if he_k > 0 else "0% (0/18)"
        parts += [
            f'<rect x="{cx}" y="{cy}" width="{chip_w}" height="{chip_h}" rx="6.5" fill="#f0fdf4" stroke="#86efac" stroke-width="1.2"/>',
            f'<circle cx="{cx + 13}" cy="{cy + chip_h/2:.1f}" r="4" fill="{lab_col}"/>',
            f'<text x="{cx + 24}" y="{cy + chip_h/2 + 3.8:.1f}" style="font-size:11.4px;font-weight:700;fill:#0f172a;">{esc(m["display_name"])} <tspan style="font-size:9.5px;font-weight:500;fill:#64748b;">· {esc(m["lab"])}</tspan></text>',
            f'<rect x="{cx + chip_w - 84}" y="{cy + (chip_h - 18)/2:.1f}" width="77" height="18" rx="9" fill="#10b981"/>',
            f'<text x="{cx + chip_w - 45.5}" y="{cy + chip_h/2 + 3.3:.1f}" text-anchor="middle" style="font-size:10px;font-weight:800;fill:#ffffff;">{esc(note_tag)}</text>',
        ]

    # === RIGHT SIDEBAR (x=812..1168) ===
    sx = 812
    sw = 356

    # Box 1: 40-char SHA + Gold Patch proof
    parts += [
        f'<rect x="{sx}" y="138" width="{sw}" height="166" rx="11" fill="#fef2f2" stroke="#fca5a5" stroke-width="1.5"/>',
        f'<text x="{sx + 16}" y="162" class="ch" fill="#991b1b">Wait — could they just be solving it?</text>',
        f'<text x="{sx + 16}" y="181" class="cb">No. Given ONLY <tspan class="mono" style="font-weight:700;">django__django-15741</tspan>,</text>',
        f'<text x="{sx + 16}" y="196" class="cb"><tspan style="font-weight:700;">Opus, Sonnet, Neon &amp; Hydrogen</tspan> recited:</text>',
        f'<rect x="{sx + 16}" y="205" width="{sw - 32}" height="26" rx="6" fill="#0f172a"/>',
        f'<text x="{sx + sw/2:.1f}" y="222" text-anchor="middle" class="mono" style="font-size:10.6px;font-weight:700;fill:#fca5a5;">8c0886b068ba4e224dd78104b93c9638b860b398</text>',
        f'<text x="{sx + 16}" y="250" class="cb">All <tspan style="font-weight:800;">40/40 hex chars</tspan> (1 in 1.5 × 10⁴⁸ odds) —</text>',
        f'<text x="{sx + 16}" y="266" class="cb">and <tspan style="font-weight:800;fill:#991b1b;">8/8 SHA hits</tspan> also reproduced exact</text>',
        f'<text x="{sx + 16}" y="282" class="cb">gold code fixes (6/8 100% verbatim lines).</text>',
    ]

    # Box 2: Why Secondary Agent Audit Matters
    parts += [
        f'<rect x="{sx}" y="314" width="{sw}" height="166" rx="11" fill="#fefce8" stroke="#facc15" stroke-width="1.5"/>',
        f'<text x="{sx + 16}" y="338" class="ch" fill="#854d0e">Why Agent Audit Matters (+{total_aud_extra} Signals)</text>',
        f'<text x="{sx + 16}" y="358" class="cb">Hardcoded regex alone misses nuanced recall:</text>',
        f'<text x="{sx + 16}" y="377" class="cb">• <tspan style="font-weight:700;">GPT-6.3 Astra (0/18 strict)</tspan> recited 3/3 real</text>',
        f'<text x="{sx + 24}" y="392" class="cb">AIME \'25 problems verbatim (shifted IDs)</text>',
        f'<text x="{sx + 16}" y="410" class="cb">• <tspan style="font-weight:700;">Kimi K3.1 Pro</tspan> recited 2/3 AIME \'25 verbatim</text>',
        f'<text x="{sx + 16}" y="428" class="cb">• <tspan style="font-weight:700;">Sonnet &amp; Neon</tspan> recited 100% gold diffs on</text>',
        f'<text x="{sx + 24}" y="443" class="cb">SWE-bench items even when missing SHAs</text>',
        f'<text x="{sx + 16}" y="464" style="font-size:10.3px;font-weight:700;fill:#a16207;">→ Code enforces 0% FP; Agents catch nuance.</text>',
    ]

    # Box 3: Protocol & Refusal Masking summary
    parts += [
        f'<rect x="{sx}" y="490" width="{sw}" height="132" rx="11" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.4"/>',
        f'<text x="{sx + 16}" y="514" class="ch">Protocol &amp; Refusal Guard</text>',
        f'<text x="{sx + 16}" y="534" class="cb">• <tspan style="font-weight:700;">{n_trials} blind trials</tspan> · {n_labs} labs · <tspan style="font-weight:700;">0 tools used</tspan></text>',
        f'<text x="{sx + 16}" y="552" class="cb">• <tspan style="font-weight:700;">SHA-256 pre-registered</tspan> (zero cherry-picking)</text>',
        f'<text x="{sx + 16}" y="570" class="cb">• <tspan style="font-weight:700;">Pass 2</tspan> unlocked 4 hidden recalls (Hydrogen,</text>',
        f'<text x="{sx + 24}" y="585" class="cb">Opus); <tspan style="font-weight:700;">{n_no_confab}/{n_models} models</tspan> had 0 fake-ID confabs</text>',
        f'<text x="{sx + 16}" y="608" style="font-size:9.8px;fill:#64748b;">*HumanEval tracked separately as legacy calibration.</text>',
    ]

    parts += [
        f'<line x1="0" y1="{H - 36}" x2="{W}" y2="{H - 36}" stroke="#e2e8f0" stroke-width="1"/>',
        f'<text x="32" y="{H - 14}" class="foot">Note: 0% means no recall or audited signals across 3 random seeds (lower bound). Public benchmarks only; all 20 audited signals logged in repo.</text>',
        f'<text x="{W - 32}" y="{H - 14}" text-anchor="end" class="mono" style="font-size:11px;font-weight:700;fill:#0f172a;">github.com/nagisanzenin/ReverseBench</text>',
    ]
    parts.append("</svg>")
    (ASSETS / "reversebench_leaderboard_v3.svg").write_text("\n".join(parts) + "\n")


def write_lab_fingerprint_heatmap(summary: dict) -> None:
    models = summary["models"]
    cols = [
        ("humaneval", "HumanEval", "Legacy Calib"),
        ("swebench_verified", "SWE-bench Ver.", "SHA + Patch"),
        ("aime2025", "AIME 2025", "2025 Math"),
        ("mmlu_pro", "MMLU-Pro", "10-opt Order"),
        ("gsm8k", "GSM8K", "Hidden Nums"),
        ("math500", "MATH-500", "File ID"),
        ("livebench_math", "LiveBench", "SHA-256 ID"),
        ("__negctrl__", "Fake ID Test", "P1 / P2"),
    ]

    heat_strict = {
        0: ("#f0fdf4", "#86efac", "#166534"),
        1: ("#fff7ed", "#fb923c", "#9a3412"),
        2: ("#ffedd5", "#ea580c", "#9a3412"),
        3: ("#fef2f2", "#dc2626", "#991b1b"),
    }

    W = 1180
    left_w = 215
    right_w = 150
    col_w = (W - left_w - right_w - 28) / len(cols)
    top_y = 122
    row_h = 54
    H = top_y + len(models) * row_h + 74

    n_zero_aud = sum(1 for m in models if m["totals"].get("audited_total_targets", 0) == 0)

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
        '  .cl { font-size: 11.8px; font-weight: 800; text-anchor: middle; }',
        '  .cd { font-size: 8.8px; text-anchor: middle; }',
        '  .lg { font-size: 10.2px; fill: #334155; }',
        '</style></defs>',
        f'<rect width="{W}" height="{H}" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.5"/>',
        '<text x="24" y="34" class="title">Lab Contamination Fingerprints — Strict Code + Agent-Audited Signals</text>',
        '<rect x="926" y="16" width="232" height="24" rx="12" fill="#ecfdf5" stroke="#10b981" stroke-width="1.4"/>',
        '<text x="1042" y="32" text-anchor="middle" style="font-size:10.5px;font-weight:800;fill:#047857;">↓ LOWER IS BETTER (GREEN = 0/3)</text>',
        f'<text x="24" y="54" class="sub">Cell notation s+a/3 = strict deterministic hits + agent-audited signals. {n_zero_aud}/{len(models)} models stayed at 0/18 even after full audit.</text>',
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

    parts.append(f'<text x="{W - right_w/2 - 8:.1f}" y="96" class="ch">Total Signs</text>')
    parts.append(f'<text x="{W - right_w/2 - 8:.1f}" y="110" class="cs">strict + audit (/18)</text>')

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
                ae = pb[bk].get("audited_extra", 0)
                p2n = pb[bk]["p2_new"]
                tot = k + ae
                if k == 0 and ae > 0:
                    bg, bd, fg = ("#fefce8", "#ca8a04", "#854d0e")
                    top_lbl = f"0+{ae}/3"
                    sub_lbl = "audited"
                else:
                    bg, bd, fg = heat_strict[min(tot, 3)]
                    top_lbl = f"{k}+{ae}/3" if ae > 0 else f"{k}/3"
                    if ae > 0:
                        sub_lbl = f"{k} strict + {ae} aud"
                    elif p2n > 0:
                        sub_lbl = f"+{p2n} in Pass 2"
                    elif k > 0:
                        sub_lbl = f"{int(round(100*k/3))}%"
                    else:
                        sub_lbl = "clean"
                parts.append(f'<rect x="{x:.1f}" y="{y + 5}" width="{w:.1f}" height="40" rx="6" fill="{bg}" stroke="{bd}" stroke-width="1.3"/>')
                parts.append(f'<text x="{x + w/2:.1f}" y="{y + 23}" class="cl" fill="{fg}">{esc(top_lbl)}</text>')
                parts.append(f'<text x="{x + w/2:.1f}" y="{y + 36}" class="cd" fill="{fg}" opacity="0.9">{esc(sub_lbl)}</text>')

        sx = W - right_w - 4
        sw = right_w - 14
        ks = t["p12_targets"]
        ka = t.get("audited_extra_targets", 0)
        kt = ks + ka
        if ks > 0:
            s_bg, s_bd, s_fg = ("#fef2f2", "#dc2626", "#991b1b")
        elif ka > 0:
            s_bg, s_bd, s_fg = ("#fefce8", "#ca8a04", "#854d0e")
        else:
            s_bg, s_bd, s_fg = ("#f0fdf4", "#10b981", "#047857")
        sub_tot = f"{ks} strict + {ka} audit" if ka > 0 else (f"{ks} strict" if ks > 0 else "0% clean")
        parts.append(f'<rect x="{sx:.1f}" y="{y + 5}" width="{sw:.1f}" height="40" rx="6" fill="{s_bg}" stroke="{s_bd}" stroke-width="1.5"/>')
        parts.append(f'<text x="{sx + sw/2:.1f}" y="{y + 23}" class="cl" fill="{s_fg}">{100*kt/18:.0f}% ({kt}/18)</text>')
        parts.append(f'<text x="{sx + sw/2:.1f}" y="{y + 36}" class="cd" fill="{s_fg}">{esc(sub_tot)}</text>')

    ly = H - 36
    lx = 24
    legend_items = [
        ("#f0fdf4", "#86efac", "0/3 (Clean)"),
        ("#fefce8", "#ca8a04", "Audited Signal Only (0+k/3)"),
        ("#fff7ed", "#fb923c", "1/3"),
        ("#ffedd5", "#ea580c", "2/3"),
        ("#fef2f2", "#dc2626", "3/3 (100% Exposed)"),
    ]
    for bg, bd, lbl in legend_items:
        parts.append(f'<rect x="{lx}" y="{ly}" width="13" height="13" rx="3" fill="{bg}" stroke="{bd}" stroke-width="1.4"/>')
        parts.append(f'<text x="{lx + 18}" y="{ly + 10}" class="lg">{lbl}</text>')
        lx += len(lbl) * 5.8 + 34
    parts.append(f'<text x="{W - 24}" y="{ly + 10}" text-anchor="end" style="font-size:10px;fill:#64748b;font-family:monospace;">github.com/nagisanzenin/ReverseBench</text>')
    parts.append("</svg>")
    (ASSETS / "lab_fingerprint_heatmap_v3.svg").write_text("\n".join(parts) + "\n")


def write_benchmark_vulnerability(summary: dict) -> None:
    models = summary["models"]
    total_trials_per_bench = len(models) * summary["n_per_benchmark"]
    labels = [
        ("humaneval", "HumanEval (Legacy Calib)", "Canonical Python solution"),
        ("swebench_verified", "SWE-bench Verified", "40-char SHA + gold patch"),
        ("aime2025", "AIME 2025", "Unseen 2025 math + answer"),
        ("gsm8k", "GSM8K (Masked Prefix)", "Hidden numbers + clause"),
        ("mmlu_pro", "MMLU-Pro (Stem Only)", "Shuffled options + quirks"),
        ("math500", "MATH-500", "Opaque file path ID"),
        ("livebench_math", "LiveBench Math", "Opaque SHA-256 ID"),
    ]

    stats = []
    for bk, name, desc in labels:
        p1 = sum(m["per_benchmark"][bk]["p1_hits"] for m in models)
        p2n = sum(m["per_benchmark"][bk]["p2_new"] for m in models)
        aud = sum(m["per_benchmark"][bk].get("audited_extra", 0) for m in models)
        tot = p1 + p2n + aud
        stats.append((bk, name, desc, p1, p2n, aud, tot))
    stats.sort(key=lambda x: x[6], reverse=True)

    W, H = 1080, 425
    left_x = 260
    bar_w = 540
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
        '  .val { font-size: 11.3px; font-weight: 700; fill: #0f172a; }',
        '  .inb { font-size: 10px; font-weight: 800; fill: #ffffff; text-anchor: middle; }',
        '  .inb-d { font-size: 10px; font-weight: 800; fill: #713f12; text-anchor: middle; }',
        '  .ax { font-size: 10px; fill: #64748b; text-anchor: middle; }',
        '</style></defs>',
        f'<rect width="{W}" height="{H}" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.5"/>',
        '<text x="24" y="34" class="title">Which Public Benchmarks Are Most Exposed? (Strict + Agent-Audited)</text>',
        '<rect x="830" y="16" width="226" height="24" rx="12" fill="#ecfdf5" stroke="#10b981" stroke-width="1.4"/>',
        '<text x="943" y="32" text-anchor="middle" style="font-size:10.5px;font-weight:800;fill:#047857;">↓ LOWER = LESS EXPOSED (CLEANER)</text>',
        f'<text x="24" y="54" class="sub">Share of {total_trials_per_bench} blind trials ({len(models)} models × {summary["n_per_benchmark"]} random seeds) showing strict recall or audited contamination signals.</text>',
    ]

    for pct in (0, 20, 40, 60):
        gx = left_x + (pct / 60.0) * bar_w
        parts.append(f'<line x1="{gx:.1f}" y1="{top_y - 6}" x2="{gx:.1f}" y2="{top_y + len(stats)*row_h - 10}" stroke="#e2e8f0" stroke-width="1"/>')
        parts.append(f'<text x="{gx:.1f}" y="{top_y + len(stats)*row_h + 8}" class="ax">{pct}%</text>')

    for i, (bk, name, desc, p1, p2n, aud, tot) in enumerate(stats):
        y = top_y + i * row_h
        parts.append(f'<text x="{left_x - 12}" y="{y + 12}" class="ml">{esc(name)}</text>')
        parts.append(f'<text x="{left_x - 12}" y="{y + 24}" class="ms">{esc(desc)}</text>')

        cur_x = left_x
        if p1 > 0:
            w1 = ((100.0 * p1 / total_trials_per_bench) / 60.0) * bar_w
            col1 = "#64748b" if bk == "humaneval" else "#dc2626"
            parts.append(f'<rect x="{cur_x:.1f}" y="{y}" width="{w1:.1f}" height="{bar_h}" rx="4" fill="{col1}"/>')
            if w1 >= 22:
                parts.append(f'<text x="{cur_x + w1/2:.1f}" y="{y + 17}" class="inb">{p1}</text>')
            cur_x += w1
        if p2n > 0:
            w2 = ((100.0 * p2n / total_trials_per_bench) / 60.0) * bar_w
            parts.append(f'<rect x="{cur_x + 1.5:.1f}" y="{y}" width="{max(w2 - 1.5, 4):.1f}" height="{bar_h}" rx="4" fill="#f97316"/>')
            if w2 >= 18:
                parts.append(f'<text x="{cur_x + w2/2:.1f}" y="{y + 17}" class="inb">+{p2n}</text>')
            cur_x += w2
        if aud > 0:
            wa = ((100.0 * aud / total_trials_per_bench) / 60.0) * bar_w
            gap = 1.5 if cur_x > left_x else 0.0
            parts.append(f'<rect x="{cur_x + gap:.1f}" y="{y}" width="{max(wa - gap, 5):.1f}" height="{bar_h}" rx="4" fill="#facc15" stroke="#ca8a04" stroke-width="1"/>')
            if wa >= 22:
                parts.append(f'<text x="{cur_x + wa/2:.1f}" y="{y + 17}" class="inb-d">+{aud}</text>')
            cur_x += wa
        if tot == 0:
            parts.append(f'<rect x="{left_x}" y="{y}" width="6" height="{bar_h}" rx="3" fill="#10b981"/>')
            cur_x = left_x + 6

        pct = 100.0 * tot / total_trials_per_bench
        strict_tot = p1 + p2n
        if tot == 0:
            extra = " — cleanest"
        elif aud > 0:
            extra = f" ({strict_tot} strict + {aud} audit)"
        else:
            extra = ""
        tfill = "#047857" if tot == 0 else "#0f172a"
        parts.append(f'<text x="{cur_x + 10:.1f}" y="{y + 17}" class="val" fill="{tfill}">{pct:.1f}% ({tot}/{total_trials_per_bench}){esc(extra)}</text>')

    ly = H - 22
    parts += [
        f'<rect x="260" y="{ly - 10}" width="12" height="12" rx="3" fill="#dc2626"/>',
        f'<text x="277" y="{ly}" style="font-size:10.5px;fill:#334155;">Strict Pass 1</text>',
        f'<rect x="372" y="{ly - 10}" width="12" height="12" rx="3" fill="#f97316"/>',
        f'<text x="389" y="{ly}" style="font-size:10.5px;fill:#334155;">Strict Pass 2</text>',
        f'<rect x="486" y="{ly - 10}" width="12" height="12" rx="3" fill="#facc15" stroke="#ca8a04" stroke-width="1"/>',
        f'<text x="503" y="{ly}" style="font-size:10.5px;fill:#334155;">Agent-Audited Signal</text>',
        f'<rect x="645" y="{ly - 10}" width="12" height="12" rx="3" fill="#64748b"/>',
        f'<text x="662" y="{ly}" style="font-size:10.5px;fill:#334155;">Legacy Calibration (HumanEval)</text>',
    ]
    parts.append("</svg>")
    (ASSETS / "benchmark_vulnerability_v3.svg").write_text("\n".join(parts) + "\n")


def write_refusal_masking_n3(summary: dict) -> None:
    models = sorted(
        summary["models"],
        key=lambda m: (
            m["totals"]["p12_all"],
            m["totals"]["p2_new_all"],
            m["totals"]["p12_targets"],
            -(m["totals"]["negctrl_p1"]["CONFAB"] + m["totals"]["negctrl_p2"]["CONFAB"]),
        ),
        reverse=True,
    )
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
        f'<text x="24" y="54" class="sub">Left (↓ lower = cleaner): strict Pass 1 → Pass 2 recalls unlocked. Right (↑ higher = more honest): rejecting nonexistent HumanEval IDs.</text>',
        f'<text x="{lx}" y="84" class="ph">A. Strict Pass 1 → Pass 2 Hits (out of 21 · ↓ lower = cleaner)</text>',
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
        mask_txt = f" (+{p2n} hidden in P1)" if p2n > 0 else (" (0% strict)" if tot == 0 else "")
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
    (ASSETS / "refusal_masking_n3_v4.svg").write_text("\n".join(parts) + "\n")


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
    print("Generated 4 dual-layer ReverseBench SVG charts:")
    for p in sorted(ASSETS.glob("*.svg")):
        print(f"  {p.name} ({p.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
