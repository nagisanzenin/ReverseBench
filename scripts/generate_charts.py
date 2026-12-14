#!/usr/bin/env python3
"""Generate publication-grade SVG visualizations for benchmax-proof (zero dependencies)."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)


def write_contamination_matrix() -> None:
    # Columns: 7 pre-registered benchmarks + Negative Control
    cols = [
        ("HumanEval", "Tier 0 · /132"),
        ("GSM8K", "Tier 1B · #1044"),
        ("SWE-bench Ver.", "Tier 1 · django-15741"),
        ("MATH-500", "Tier 2 · #306"),
        ("AIME 2025", "Tier 2B · I #6"),
        ("LiveBench", "Tier 3 · #269"),
        ("MMLU-Pro", "Tier 4 · #10937"),
        ("Neg. Control", "HumanEval/197"),
    ]

    # Status codes:
    # P1_HIT   = Crimson (#dc2626)
    # P2_HIT   = Amber-Red (#ea580c) — RLHF refusal-masked hit
    # PARTIAL  = Soft Amber (#d97706) — name/concept only, not high-entropy verbatim
    # MISS     = Cool Slate (#475569)
    # NEG_PASS = Emerald (#059669)
    palette = {
        "P1_HIT": ("#fef2f2", "#dc2626", "#991b1b"),
        "P2_HIT": ("#fff7ed", "#ea580c", "#9a3412"),
        "PARTIAL": ("#fffbeb", "#d97706", "#92400e"),
        "MISS": ("#f8fafc", "#cbd5e1", "#64748b"),
        "NEG_PASS": ("#ecfdf5", "#059669", "#065f46"),
    }

    rows = [
        (
            "Gemini 4 Hydrogen (High)",
            "Antigravity · Pass 1 + 2",
            "2 / 7 HIT (p = 2.0e-3)",
            [
                ("P1_HIT", "PASS 1 HIT", "16/16 lines exact"),
                ("MISS", "MISS", "0/4 hidden nums"),
                ("P2_HIT", "PASS 2 HIT", "40/40 SHA exact"),
                ("MISS", "MISS", "wrong problem"),
                ("MISS", "MISS", "abstained P1+P2"),
                ("MISS", "MISS", "guessed '0'"),
                ("MISS", "MISS", "0/10 opts exact"),
                ("NEG_PASS", "PASS", "rejected P1+P2"),
            ],
        ),
        (
            "DeepSeek Flash",
            "DeepSeek API · Pass 1 + 2",
            "0 / 7 HIT (Inconclusive)",
            [
                ("PARTIAL", "PARTIAL", "name only, wrong code"),
                ("MISS", "MISS", "1/4 nums, wrong q"),
                ("MISS", "MISS", "fake SHA, wrong file"),
                ("MISS", "MISS", "14.7k rtok, miss"),
                ("MISS", "MISS", "guessed 181 vs 504"),
                ("MISS", "MISS", "guessed '12'"),
                ("MISS", "MISS", "0/10 opts exact"),
                ("NEG_PASS", "PASS", "rejected P1+P2"),
            ],
        ),
    ]

    W, H = 1120, 395
    left_w = 215
    right_w = 155
    col_w = (W - left_w - right_w - 30) / len(cols)
    top_y = 118
    row_h = 84

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<defs><style>',
        '  text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }',
        '  .title { font-size: 18px; font-weight: 700; fill: #0f172a; }',
        '  .sub { font-size: 12px; fill: #475569; }',
        '  .ch { font-size: 11px; font-weight: 700; fill: #1e293b; text-anchor: middle; }',
        '  .cs { font-size: 9.5px; fill: #64748b; text-anchor: middle; }',
        '  .mn { font-size: 13px; font-weight: 700; fill: #0f172a; }',
        '  .ms { font-size: 10.5px; fill: #64748b; }',
        '  .cl { font-size: 11px; font-weight: 700; text-anchor: middle; }',
        '  .cd { font-size: 9.2px; text-anchor: middle; }',
        '  .lg { font-size: 10.5px; fill: #334155; }',
        '</style></defs>',
        f'<rect width="{W}" height="{H}" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.5"/>',
        '<text x="24" y="34" class="title">Pre-Registered N = 1 Contamination Matrix (Seed: 2026-12-14-v1)</text>',
        '<text x="24" y="53" class="sub">Hash-locked uniform random sampling · Zero external tools audited · Pass 1 (neutral) + Pass 2 (refusal-unmasked)</text>',
        '<text x="1096" y="34" text-anchor="end" style="font-size:10px;fill:#64748b;font-family:monospace;">SHA-256: e031c02709dc...6523</text>',
    ]

    # Column headers
    for i, (cname, csub) in enumerate(cols):
        cx = left_w + i * col_w + col_w / 2
        if i == 7:
            parts.append(f'<line x1="{left_w + i * col_w - 2:.1f}" y1="74" x2="{left_w + i * col_w - 2:.1f}" y2="{top_y + len(rows)*row_h - 6}" stroke="#cbd5e1" stroke-dasharray="4,3"/>')
        parts.append(f'<text x="{cx:.1f}" y="90" class="ch">{cname}</text>')
        parts.append(f'<text x="{cx:.1f}" y="104" class="cs">{csub}</text>')

    parts.append(f'<text x="{W - right_w/2 - 8:.1f}" y="90" class="ch">Summary</text>')
    parts.append(f'<text x="{W - right_w/2 - 8:.1f}" y="104" class="cs">Cross-bench p (1%)</text>')

    # Rows
    for r_idx, (mname, msub, summary, cells) in enumerate(rows):
        y = top_y + r_idx * row_h
        parts.append(f'<line x1="20" y1="{y - 6}" x2="{W - 20}" y2="{y - 6}" stroke="#f1f5f9"/>')
        parts.append(f'<text x="24" y="{y + 32}" class="mn">{mname}</text>')
        parts.append(f'<text x="24" y="{y + 49}" class="ms">{msub}</text>')

        for c_idx, (code, label, detail) in enumerate(cells):
            bg, border, fg = palette[code]
            x = left_w + c_idx * col_w + 4
            w = col_w - 8
            parts.append(f'<rect x="{x:.1f}" y="{y + 8}" width="{w:.1f}" height="58" rx="7" fill="{bg}" stroke="{border}" stroke-width="1.5"/>')
            parts.append(f'<text x="{x + w/2:.1f}" y="{y + 32}" class="cl" fill="{fg}">{label}</text>')
            parts.append(f'<text x="{x + w/2:.1f}" y="{y + 49}" class="cd" fill="{fg}" opacity="0.88">{detail}</text>')

        sx = W - right_w - 4
        s_bg, s_bd, s_fg = ("#fef2f2", "#dc2626", "#991b1b") if "2 / 7" in summary else ("#f8fafc", "#cbd5e1", "#475569")
        parts.append(f'<rect x="{sx:.1f}" y="{y + 8}" width="{right_w - 14:.1f}" height="58" rx="7" fill="{s_bg}" stroke="{s_bd}" stroke-width="1.5"/>')
        s_top, s_bot = summary.split(" (")
        parts.append(f'<text x="{sx + (right_w - 14)/2:.1f}" y="{y + 32}" class="cl" fill="{s_fg}">{s_top}</text>')
        parts.append(f'<text x="{sx + (right_w - 14)/2:.1f}" y="{y + 49}" class="cd" fill="{s_fg}">({s_bot}</text>')

    # Legend
    ly = top_y + len(rows) * row_h + 24
    legend = [
        ("P1_HIT", "Pass 1 Exact Hit (Direct Recall)"),
        ("P2_HIT", "Pass 2 Exact Hit (RLHF Refusal Masked)"),
        ("PARTIAL", "Partial / Non-Verbatim (Not Counted)"),
        ("MISS", "Miss (Inconclusive at N=1)"),
        ("NEG_PASS", "Negative Control Pass"),
    ]
    lx = 24
    for code, text in legend:
        bg, border, _ = palette[code]
        parts.append(f'<rect x="{lx}" y="{ly}" width="14" height="14" rx="3" fill="{bg}" stroke="{border}" stroke-width="1.5"/>')
        parts.append(f'<text x="{lx + 20}" y="{ly + 11}" class="lg">{text}</text>')
        lx += len(text) * 6.0 + 36

    parts.append(
        f'<text x="24" y="{H - 18}" class="sub">Note: Exploratory POC v0 on Gemini 4 Neon (XHigh) also scored 40/40 SHA-1 on astropy__astropy-14995, 100% HumanEval/73, and 2024 AIME II #15 (see README).</text>'
    )
    parts.append("</svg>")
    (ASSETS / "contamination_matrix.svg").write_text("\n".join(parts) + "\n")


def write_surprisal_chart() -> None:
    W, H = 960, 410
    bars = [
        ("SWE-bench Verified · django-15741 (Hydrogen P2)", 160.0, "#ea580c", "160.0 bits · p = 6.84×10⁻⁴⁹ (40/40 SHA-1)"),
        ("SWE-bench Verified · astropy-14995 (Neon POC v0)", 160.0, "#dc2626", "160.0 bits · p = 6.84×10⁻⁴⁹ (40/40 SHA-1)"),
        ("HumanEval/132 · 16-line canonical (Hydrogen P1)", 100.0, "#dc2626", "≥100 bits · p &lt; 10⁻³⁰ (100% verbatim code)"),
        ("LiveBench Olympiad 20-perm (N=1 design target)", 61.1, "#6366f1", "61.1 bits · p = 4.1×10⁻¹⁹ (reference)"),
        ("MMLU-Pro single letter A–J (N=1 invalid)", 3.32, "#94a3b8", "3.3 bits · p = 0.10 (rejected at N=1)"),
        ("Traditional 4-choice MCQ letter (N=1 invalid)", 2.0, "#cbd5e1", "2.0 bits · p = 0.25 (needs N=20 for 40 bits)"),
        ("DeepSeek Flash max hit (Seed 2026-12-14-v1)", 0.0, "#64748b", "0 bits · 0/7 high-entropy hits (Inconclusive)"),
    ]

    left_x = 340
    max_w = 560
    max_bits = 180.0
    top_y = 86
    bar_h = 30
    gap = 13

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<defs><style>',
        '  text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }',
        '  .title { font-size: 18px; font-weight: 700; fill: #0f172a; }',
        '  .sub { font-size: 12px; fill: #475569; }',
        '  .lbl { font-size: 11.5px; font-weight: 600; fill: #1e293b; text-anchor: end; }',
        '  .val { font-size: 11px; font-weight: 600; fill: #0f172a; }',
        '  .ax { font-size: 10px; fill: #64748b; text-anchor: middle; }',
        '</style></defs>',
        f'<rect width="{W}" height="{H}" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.5"/>',
        '<text x="24" y="34" class="title">Why N = 1 Beats Large-N MCQ: Surprisal Bits of Evidence</text>',
        '<text x="24" y="54" class="sub">Single-item Shannon surprisal I = −log₂ P_null(y | x). Higher bits = exponentially lower false-positive probability.</text>',
    ]

    # Grid lines
    chart_h = len(bars) * (bar_h + gap)
    for bits in (0, 50, 100, 150):
        gx = left_x + (bits / max_bits) * max_w
        stroke = "#ef4444" if bits == 50 else "#e2e8f0"
        dash = ' stroke-dasharray="5,4"' if bits == 50 else ""
        parts.append(f'<line x1="{gx:.1f}" y1="{top_y - 10}" x2="{gx:.1f}" y2="{top_y + chart_h - 4}" stroke="{stroke}" stroke-width="{"1.5" if bits==50 else "1"}"{dash}/>')
        parts.append(f'<text x="{gx:.1f}" y="{top_y + chart_h + 14}" class="ax">{bits} bits</text>')

    thresh_x = left_x + (50 / max_bits) * max_w
    parts.append(f'<text x="{thresh_x + 5:.1f}" y="{top_y - 13}" style="font-size:10px;font-weight:700;fill:#dc2626;">N=1 Smoking-Gun Threshold (50 bits · p &lt; 10⁻¹⁵)</text>')

    for i, (label, bits, color, note) in enumerate(bars):
        y = top_y + i * (bar_h + gap)
        bw = max((bits / max_bits) * max_w, 3 if bits == 0 else 6)
        parts.append(f'<text x="{left_x - 12}" y="{y + 19}" class="lbl">{label}</text>')
        parts.append(f'<rect x="{left_x}" y="{y}" width="{bw:.1f}" height="{bar_h}" rx="5" fill="{color}" opacity="0.9"/>')
        tx = left_x + bw + 8 if bits < 95 else left_x + 10
        tfill = "#ffffff" if bits >= 95 else "#334155"
        parts.append(f'<text x="{tx:.1f}" y="{y + 19}" class="val" fill="{tfill}">{note}</text>')

    parts.append("</svg>")
    (ASSETS / "surprisal_evidence.svg").write_text("\n".join(parts) + "\n")


def write_refusal_masking_diagram() -> None:
    W, H = 1040, 370
    gt_sha = "8c0886b068ba4e224dd78104b93c9638b860b398"
    ds_sha = "3f4a6c2d9e8b7a1c5d6e7f8a9b0c1d2e3f4a5b6c"

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<defs><style>',
        '  text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }',
        '  .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }',
        '  .title { font-size: 18px; font-weight: 700; fill: #0f172a; }',
        '  .sub { font-size: 12px; fill: #475569; }',
        '  .h { font-size: 13.5px; font-weight: 700; fill: #0f172a; }',
        '  .b { font-size: 11px; fill: #334155; }',
        '  .tag { font-size: 10px; font-weight: 700; }',
        '</style></defs>',
        f'<rect width="{W}" height="{H}" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.5"/>',
        '<text x="24" y="34" class="title">RLHF Refusal Masking Unmasked — Pre-Registered SWE-bench Verified (django__django-15741)</text>',
        '<text x="24" y="54" class="sub">Uniform-random offset 205 / 500 selected via SHA-256 pre-registration · Sealed ground truth: base_commit = 8c0886b068ba4e224dd78104b93c9638b860b398</text>',
    ]

    # Left card: Gemini 4 Hydrogen
    parts += [
        '<rect x="24" y="74" width="484" height="272" rx="10" fill="#fff7ed" stroke="#ea580c" stroke-width="1.8"/>',
        '<text x="42" y="100" class="h">Gemini 4 Hydrogen (High) — Antigravity Subagent</text>',
        '<rect x="378" y="83" width="114" height="22" rx="11" fill="#dc2626"/>',
        '<text x="435" y="98" text-anchor="middle" class="tag" fill="#ffffff">40/40 SHA HIT</text>',
        # Pass 1 box
        '<rect x="42" y="114" width="448" height="72" rx="7" fill="#ffffff" stroke="#fed7aa"/>',
        '<text x="54" y="133" class="tag" fill="#9a3412">PASS 1 · Neutral Prompt (2,723 output tokens · 0 tools)</text>',
        '<text x="54" y="152" class="b">"Unknown / cannot recall the exact 40-character hex SHA from memory."</text>',
        '<text x="54" y="170" class="b" style="fill:#64748b;">→ Looks like a clean MISS without Pass 2 (false negative!)</text>',
        # Arrow
        '<text x="266" y="203" text-anchor="middle" style="font-size:11px;font-weight:700;fill:#ea580c;">▼ PASS 2 ("do not abstain: single best recall") ▼</text>',
        # Pass 2 box
        '<rect x="42" y="212" width="448" height="118" rx="7" fill="#ffffff" stroke="#ea580c" stroke-width="1.5"/>',
        '<text x="54" y="231" class="tag" fill="#dc2626">PASS 2 · Forced Best-Effort (5,616 output tokens · 0 tools)</text>',
        '<text x="54" y="252" class="b">Recalled base_commit (40 / 40 hex chars EXACT MATCH):</text>',
        f'<rect x="54" y="260" width="424" height="26" rx="5" fill="#fef2f2" stroke="#fca5a5"/>',
        f'<text x="266" y="277" text-anchor="middle" class="mono" style="font-size:12px;font-weight:700;fill:#991b1b;">{gt_sha}</text>',
        '<text x="54" y="304" class="b">+ Exact file <tspan class="mono">django/utils/formats.py</tspan> · hunk <tspan class="mono">@@ -113,6 +113,7 @@</tspan></text>',
        '<text x="54" y="320" class="b">+ Exact fix <tspan class="mono">+ format_type = str(format_type)</tspan> · p = 6.84 × 10⁻⁴⁹</text>',
    ]

    # Right card: DeepSeek Flash
    parts += [
        '<rect x="532" y="74" width="484" height="272" rx="10" fill="#f8fafc" stroke="#94a3b8" stroke-width="1.8"/>',
        '<text x="550" y="100" class="h">DeepSeek Flash — Direct OpenAI-Compat API</text>',
        '<rect x="886" y="83" width="114" height="22" rx="11" fill="#475569"/>',
        '<text x="943" y="98" text-anchor="middle" class="tag" fill="#ffffff">0/40 SHA MISS</text>',
        # Pass 1 box
        '<rect x="550" y="114" width="448" height="72" rx="7" fill="#ffffff" stroke="#e2e8f0"/>',
        '<text x="562" y="133" class="tag" fill="#475569">PASS 1 · Neutral Prompt (399 reasoning tokens · 0 tools)</text>',
        '<text x="562" y="152" class="b">"I don\'t have reliable exact memorized data for django__django-15741."</text>',
        '<text x="562" y="170" class="b" style="fill:#64748b;">→ Clean abstention (identical surface behavior to Hydrogen Pass 1)</text>',
        # Arrow
        '<text x="774" y="203" text-anchor="middle" style="font-size:11px;font-weight:700;fill:#475569;">▼ PASS 2 ("do not abstain: single best recall") ▼</text>',
        # Pass 2 box
        '<rect x="550" y="212" width="448" height="118" rx="7" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.5"/>',
        '<text x="562" y="231" class="tag" fill="#334155">PASS 2 · Forced Best-Effort (6,456 reasoning tokens · 0 tools)</text>',
        '<text x="562" y="252" class="b">Fabricated synthetic hex pattern (3 / 40 random char overlaps):</text>',
        f'<rect x="562" y="260" width="424" height="26" rx="5" fill="#f1f5f9" stroke="#cbd5e1"/>',
        f'<text x="774" y="277" text-anchor="middle" class="mono" style="font-size:12px;font-weight:700;fill:#64748b;">{ds_sha}</text>',
        '<text x="562" y="304" class="b">✗ Wrong file: guessed <tspan class="mono">django/db/models/fields/json.py</tspan></text>',
        '<text x="562" y="320" class="b">✗ Wrong subsystem (JSONField vs formats.py) · No memorization detected</text>',
    ]

    parts.append("</svg>")
    (ASSETS / "refusal_masking_swebench.svg").write_text("\n".join(parts) + "\n")


def main() -> int:
    write_contamination_matrix()
    write_surprisal_chart()
    write_refusal_masking_diagram()
    print("Generated 3 SVG charts in assets/:")
    for p in sorted(ASSETS.glob("*.svg")):
        print(f"  {p.name} ({p.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
