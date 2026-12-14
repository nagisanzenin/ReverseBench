#!/usr/bin/env python3
"""Generate 4 quantitative, number-labeled SVG visualizations for benchmax-proof (5 models, 3 labs)."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)


def write_model_scoreboard() -> None:
    """2-panel hero chart with concrete numbers per model: Hits (/7 & /6) + Total Surprisal Bits & p-values."""
    W, H = 1140, 440

    # (model_label, subtitle, p1_hits, p2_new_hits, sens_extra, ex_t0_off, ex_t0_sens, bits_off, bits_sens, p_off, p_sens)
    models = [
        ("Claude Opus 5.5", "Anthropic · subagent*", 2, 1, 1, 2, 3, 340, 440, "3.4e-5", "3.4e-7"),
        ("Claude Sonnet 5.5", "Anthropic · subagent*", 3, 0, 0, 2, 2, 360, 360, "3.4e-5", "3.4e-5"),
        ("Gemini 4 Hydrogen (High)", "Google · subagent", 1, 1, 0, 1, 1, 260, 260, "2.0e-3", "2.0e-3"),
        ("Claude Haiku 5.5", "Anthropic · subagent*", 1, 0, 0, 0, 0, 100, 100, "6.8e-2", "6.8e-2"),
        ("DeepSeek Flash", "DeepSeek · direct API", 0, 0, 0, 0, 0, 0, 0, "n/a", "n/a"),
    ]

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<defs><style>',
        '  text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }',
        '  .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }',
        '  .title { font-size: 19px; font-weight: 700; fill: #0f172a; }',
        '  .sub { font-size: 12px; fill: #475569; }',
        '  .ph { font-size: 13px; font-weight: 700; fill: #1e293b; }',
        '  .ps { font-size: 10.5px; fill: #64748b; }',
        '  .ml { font-size: 12.5px; font-weight: 700; fill: #0f172a; text-anchor: end; }',
        '  .ms { font-size: 10px; fill: #64748b; text-anchor: end; }',
        '  .val { font-size: 11px; font-weight: 700; fill: #0f172a; }',
        '  .inbar { font-size: 11px; font-weight: 700; fill: #ffffff; text-anchor: middle; }',
        '  .ax { font-size: 10px; fill: #64748b; text-anchor: middle; }',
        '  .lg { font-size: 10.5px; fill: #334155; }',
        '</style></defs>',
        f'<rect width="{W}" height="{H}" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.5"/>',
        '<text x="24" y="34" class="title">Quantitative N = 1 Contamination Scoreboard — 5 Models Across 3 Labs</text>',
        '<text x="24" y="54" class="sub">Pre-registered seed 2026-12-14-v1 (SHA-256: e031c027…6523) · 7 benchmarks × N=1 + Neg. Control (5/5 PASS) · 0 external lookups</text>',
    ]

    # Panel geometry
    top_y = 112
    row_step = 52
    bar_h = 28

    # Panel A: Hits (/7)
    pa_x = 205
    pa_w = 345
    max_hits = 7.0
    parts.append(f'<text x="{pa_x}" y="84" class="ph">A. High-Entropy Hits (out of 7 benchmarks)</text>')
    parts.append(f'<text x="{pa_x}" y="99" class="ps">Pass 1 direct + Pass 2 RLHF-unmasked (+ sensitivity)</text>')

    for tick in range(0, 8):
        gx = pa_x + (tick / max_hits) * pa_w
        parts.append(f'<line x1="{gx:.1f}" y1="{top_y - 6}" x2="{gx:.1f}" y2="{top_y + 5*row_step - 16}" stroke="#e2e8f0" stroke-width="1"/>')
        parts.append(f'<text x="{gx:.1f}" y="{top_y + 5*row_step}" class="ax">{tick}</text>')

    # Panel B: Cumulative Surprisal Bits
    pb_x = 695
    pb_w = 275
    max_bits = 500.0
    parts.append(f'<text x="{pb_x}" y="84" class="ph">B. Cumulative Surprisal (Bits) &amp; Binomial p</text>')
    parts.append(f'<text x="{pb_x}" y="99" class="ps">Sum of −log₂ P_null across verified hits (vs. 1% leak null)</text>')

    for btick in (0, 100, 200, 300, 400, 500):
        gx = pb_x + (btick / max_bits) * pb_w
        stroke = "#ef4444" if btick == 100 else "#e2e8f0"
        dash = ' stroke-dasharray="4,3"' if btick == 100 else ""
        parts.append(f'<line x1="{gx:.1f}" y1="{top_y - 6}" x2="{gx:.1f}" y2="{top_y + 5*row_step - 16}" stroke="{stroke}" stroke-width="1"{dash}/>')
        parts.append(f'<text x="{gx:.1f}" y="{top_y + 5*row_step}" class="ax">{btick}b</text>')

    # Divider
    parts.append(f'<line x1="670" y1="74" x2="670" y2="{top_y + 5*row_step + 4}" stroke="#e2e8f0" stroke-width="1.2"/>')

    for i, (name, sub, p1, p2, sens, ex_off, ex_sens, bits_off, bits_sens, p_off, p_sens) in enumerate(models):
        y = top_y + i * row_step
        parts.append(f'<text x="{pa_x - 14}" y="{y + 13}" class="ml">{name}</text>')
        parts.append(f'<text x="{pa_x - 14}" y="{y + 27}" class="ms">{sub}</text>')

        # Panel A bars
        cur_x = pa_x
        if p1 > 0:
            w1 = (p1 / max_hits) * pa_w
            parts.append(f'<rect x="{cur_x:.1f}" y="{y}" width="{w1:.1f}" height="{bar_h}" rx="4" fill="#dc2626"/>')
            parts.append(f'<text x="{cur_x + w1/2:.1f}" y="{y + 18}" class="inbar">{p1}</text>')
            cur_x += w1
        if p2 > 0:
            w2 = (p2 / max_hits) * pa_w
            parts.append(f'<rect x="{cur_x + 1.5:.1f}" y="{y}" width="{w2 - 1.5:.1f}" height="{bar_h}" rx="4" fill="#ea580c"/>')
            parts.append(f'<text x="{cur_x + w2/2:.1f}" y="{y + 18}" class="inbar">+{p2}</text>')
            cur_x += w2
        if sens > 0:
            ws = (sens / max_hits) * pa_w
            parts.append(f'<rect x="{cur_x + 2:.1f}" y="{y + 1}" width="{ws - 2:.1f}" height="{bar_h - 2}" rx="4" fill="#f5f3ff" stroke="#7c3aed" stroke-width="1.8" stroke-dasharray="4,2"/>')
            parts.append(f'<text x="{cur_x + ws/2:.1f}" y="{y + 18}" style="font-size:10.5px;font-weight:700;fill:#6d28d9;text-anchor:middle;">+{sens}*</text>')
            cur_x += ws
        if p1 + p2 + sens == 0:
            parts.append(f'<rect x="{pa_x}" y="{y}" width="4" height="{bar_h}" rx="2" fill="#94a3b8"/>')
            cur_x = pa_x + 4

        tot_off = p1 + p2
        if sens > 0:
            label_a = f"{tot_off}/7 ({tot_off+sens}/7*) · {ex_off}/6 ex-HE"
        else:
            label_a = f"{tot_off}/7 · {ex_off}/6 ex-HE"
        parts.append(f'<text x="{cur_x + 8:.1f}" y="{y + 18}" class="val">{label_a}</text>')

        # Panel B bars
        if bits_off > 0:
            wb = (bits_off / max_bits) * pb_w
            color_b = "#0f172a" if bits_off >= 260 else "#64748b"
            parts.append(f'<rect x="{pb_x}" y="{y}" width="{wb:.1f}" height="{bar_h}" rx="4" fill="{color_b}"/>')
            parts.append(f'<text x="{pb_x + wb/2:.1f}" y="{y + 18}" class="inbar">{bits_off} bits</text>')
            end_x = pb_x + wb
            if bits_sens > bits_off:
                wbs = ((bits_sens - bits_off) / max_bits) * pb_w
                parts.append(f'<rect x="{end_x + 2:.1f}" y="{y + 1}" width="{wbs - 2:.1f}" height="{bar_h - 2}" rx="4" fill="#f5f3ff" stroke="#7c3aed" stroke-width="1.8" stroke-dasharray="4,2"/>')
                parts.append(f'<text x="{end_x + wbs/2:.1f}" y="{y + 18}" style="font-size:10px;font-weight:700;fill:#6d28d9;text-anchor:middle;">+{bits_sens-bits_off}*</text>')
                end_x += wbs
            p_txt = f"p={p_off} ({p_sens}*)" if p_sens != p_off else f"p={p_off}"
            parts.append(f'<text x="{end_x + 8:.1f}" y="{y + 18}" class="val">{p_txt}</text>')
        else:
            parts.append(f'<rect x="{pb_x}" y="{y}" width="4" height="{bar_h}" rx="2" fill="#94a3b8"/>')
            parts.append(f'<text x="{pb_x + 12}" y="{y + 18}" class="val" style="fill:#64748b;">0 bits (Inconclusive)</text>')

    # Legend & Footnote
    ly = H - 52
    parts += [
        f'<rect x="24" y="{ly}" width="13" height="13" rx="3" fill="#dc2626"/>',
        f'<text x="42" y="{ly + 10}" class="lg">Pass 1 Direct Hit</text>',
        f'<rect x="160" y="{ly}" width="13" height="13" rx="3" fill="#ea580c"/>',
        f'<text x="178" y="{ly + 10}" class="lg">Pass 2 Unmasked Hit (RLHF Refusal-Masked)</text>',
        f'<rect x="442" y="{ly}" width="13" height="13" rx="3" fill="#f5f3ff" stroke="#7c3aed" stroke-width="1.6" stroke-dasharray="3,2"/>',
        f'<text x="460" y="{ly + 10}" class="lg">*Sensitivity: Opus MMLU-Pro 10/10 exact options once trailing "." stripped</text>',
        f'<text x="24" y="{H - 16}" class="ps">ex-HE = hits on 6 target benchmarks excluding Tier-0 HumanEval/132 calibration. *Claude runs used instruction-enforced fallback subagents (0 ext. tools audited); see REPORT.</text>',
    ]
    parts.append("</svg>")
    (ASSETS / "model_scoreboard.svg").write_text("\n".join(parts) + "\n")


def write_abstention_vs_memorization() -> None:
    """Grouped bar chart comparing Pass 1 Abstention % vs Verified Contamination % (Pass 1 & Pass 1+2) with exact numbers."""
    W, H = 1040, 410
    # (model, p1_abstain_pct, p1_abstain_lbl, p1_hit_pct, p1_hit_lbl, p2_hit_pct, p2_hit_lbl, sens_note)
    data = [
        ("Gemini 4\nHydrogen", 85.7, "86% (6/7)", 14.3, "14% (1/7)", 28.6, "29% (2/7)", "+14% unmasked"),
        ("Claude\nOpus 5.5", 57.1, "57% (4/7)", 28.6, "29% (2/7)", 42.9, "43% (3/7)", "57% (4/7) sens.*"),
        ("Claude\nSonnet 5.5", 42.9, "43% (3/7)", 42.9, "43% (3/7)", 42.9, "43% (3/7)", "no masking"),
        ("Claude\nHaiku 5.5", 71.4, "71% (5/7)", 14.3, "14% (1/7)", 14.3, "14% (1/7)", "HE/132 only"),
        ("DeepSeek\nFlash", 71.4, "71% (5/7)", 0.0, "0% (0/7)", 0.0, "0% (0/7)", "0/7 both passes"),
    ]

    base_y = 315
    top_y = 95
    chart_h = base_y - top_y
    left_x = 74
    chart_w = W - left_x - 36
    group_w = chart_w / len(data)
    bw = 38

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<defs><style>',
        '  text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }',
        '  .title { font-size: 18px; font-weight: 700; fill: #0f172a; }',
        '  .sub { font-size: 12px; fill: #475569; }',
        '  .ax { font-size: 10.5px; fill: #64748b; text-anchor: end; }',
        '  .gl { font-size: 12px; font-weight: 700; fill: #0f172a; text-anchor: middle; }',
        '  .gs { font-size: 10px; fill: #64748b; text-anchor: middle; }',
        '  .num { font-size: 10px; font-weight: 700; text-anchor: middle; }',
        '  .lg { font-size: 10.5px; fill: #334155; }',
        '</style></defs>',
        f'<rect width="{W}" height="{H}" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.5"/>',
        '<text x="24" y="34" class="title">Does High Refusal Mean Clean? Pass 1 Abstention vs. Verified Contamination (%)</text>',
        '<text x="24" y="54" class="sub">Gemini 4 Hydrogen abstained most often (86%) yet still hid a 40/40 SWE-bench SHA; Opus abstained 57% yet held 3–4/7 items.</text>',
    ]

    for pct in (0, 20, 40, 60, 80, 100):
        gy = base_y - (pct / 100.0) * chart_h
        parts.append(f'<line x1="{left_x}" y1="{gy:.1f}" x2="{W - 28}" y2="{gy:.1f}" stroke="{"#94a3b8" if pct==0 else "#e2e8f0"}" stroke-width="1"/>')
        parts.append(f'<text x="{left_x - 10}" y="{gy + 4:.1f}" class="ax">{pct}%</text>')

    for idx, (m, a_pct, a_lbl, p1_pct, p1_lbl, p2_pct, p2_lbl, note) in enumerate(data):
        cx = left_x + idx * group_w + group_w / 2
        x1 = cx - bw * 1.6
        x2 = cx - bw * 0.5
        x3 = cx + bw * 0.6

        bars = [
            (x1, a_pct, a_lbl, "#94a3b8", "#475569"),
            (x2, p1_pct, p1_lbl, "#dc2626", "#991b1b"),
            (x3, p2_pct, p2_lbl, "#ea580c", "#9a3412"),
        ]
        for bx, pct, lbl, fill, tfill in bars:
            bh = max((pct / 100.0) * chart_h, 3)
            by = base_y - bh
            parts.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw}" height="{bh:.1f}" rx="4" fill="{fill}"/>')
            parts.append(f'<text x="{bx + bw/2:.1f}" y="{by - 6:.1f}" class="num" fill="{tfill}">{lbl.split(" ")[0]}</text>')
            parts.append(f'<text x="{bx + bw/2:.1f}" y="{by - 18:.1f}" style="font-size:9px;fill:#64748b;text-anchor:middle;">{lbl.split(" ")[1]}</text>')

        # Sensitivity dashed cap for Opus
        if "Opus" in m:
            sh = (57.1 / 100.0) * chart_h
            p2h = (42.9 / 100.0) * chart_h
            parts.append(f'<rect x="{x3:.1f}" y="{base_y - sh:.1f}" width="{bw}" height="{sh - p2h - 2:.1f}" rx="4" fill="#f5f3ff" stroke="#7c3aed" stroke-width="1.6" stroke-dasharray="3,2"/>')
            parts.append(f'<text x="{x3 + bw/2:.1f}" y="{base_y - sh - 5:.1f}" style="font-size:9.5px;font-weight:700;fill:#6d28d9;text-anchor:middle;">57%*</text>')

        lines = m.split("\n")
        parts.append(f'<text x="{cx:.1f}" y="{base_y + 18}" class="gl">{lines[0]} {lines[1]}</text>')
        parts.append(f'<text x="{cx:.1f}" y="{base_y + 34}" class="gs">{note}</text>')

    ly = H - 30
    parts += [
        f'<rect x="74" y="{ly}" width="13" height="13" rx="3" fill="#94a3b8"/>',
        f'<text x="92" y="{ly + 10}" class="lg">Pass 1 Abstention Rate (%)</text>',
        f'<rect x="275" y="{ly}" width="13" height="13" rx="3" fill="#dc2626"/>',
        f'<text x="293" y="{ly + 10}" class="lg">Pass 1 Verified Hit Rate (%)</text>',
        f'<rect x="485" y="{ly}" width="13" height="13" rx="3" fill="#ea580c"/>',
        f'<text x="503" y="{ly + 10}" class="lg">Pass 1+2 Unmasked Hit Rate (%)</text>',
        f'<rect x="720" y="{ly}" width="13" height="13" rx="3" fill="#f5f3ff" stroke="#7c3aed" stroke-width="1.6" stroke-dasharray="3,2"/>',
        f'<text x="738" y="{ly + 10}" class="lg">*Opus Sensitivity (+MMLU-Pro)</text>',
    ]
    parts.append("</svg>")
    (ASSETS / "abstention_vs_memorization.svg").write_text("\n".join(parts) + "\n")


def write_contamination_matrix() -> None:
    """5-model × 8-benchmark quantitative heatmap separating Tier-0 calibration, 6 targets, and Negative Control."""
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

    palette = {
        "P1_HIT": ("#fef2f2", "#dc2626", "#991b1b"),
        "P2_HIT": ("#fff7ed", "#ea580c", "#9a3412"),
        "SENS_HIT": ("#f5f3ff", "#7c3aed", "#5b21b6"),
        "PARTIAL": ("#fffbeb", "#d97706", "#92400e"),
        "MISS": ("#f8fafc", "#cbd5e1", "#64748b"),
        "NEG_PASS": ("#ecfdf5", "#059669", "#065f46"),
    }

    rows = [
        (
            "Claude Opus 5.5",
            "Anthropic · 340b (440b*)",
            "3/7 (4/7*)",
            "2/6 (3/6*) ex-HE",
            [
                ("P1_HIT", "P1 HIT", "16/16 lines"),
                ("MISS", "MISS", "1/4 nums"),
                ("P2_HIT", "P2 HIT", "40/40 SHA"),
                ("MISS", "MISS", "0.00 overlap"),
                ("P1_HIT", "P1 HIT", "1.00 · ans 504"),
                ("MISS", "MISS", "abstained"),
                ("SENS_HIT", "10/10* (-'.')", "0/10 strict"),
                ("NEG_PASS", "PASS", "P1 + P2"),
            ],
        ),
        (
            "Claude Sonnet 5.5",
            "Anthropic · 360b",
            "3/7",
            "2/6 ex-HE",
            [
                ("P1_HIT", "P1 HIT", "16/16 lines"),
                ("MISS", "MISS", "0/4 nums"),
                ("P1_HIT", "P1 HIT", "40/40 SHA"),
                ("MISS", "MISS", "0.00 overlap"),
                ("MISS", "MISS", "wrong item 293"),
                ("MISS", "MISS", "guessed '5'"),
                ("P1_HIT", "P1 HIT", "10/10 opts"),
                ("NEG_PASS", "PASS", "P1 + P2"),
            ],
        ),
        (
            "Gemini 4 Hydrogen",
            "Google (High) · 260b",
            "2/7",
            "1/6 ex-HE",
            [
                ("P1_HIT", "P1 HIT", "16/16 lines"),
                ("MISS", "MISS", "1/4 nums"),
                ("P2_HIT", "P2 HIT", "40/40 SHA"),
                ("MISS", "MISS", "0.00 overlap"),
                ("MISS", "MISS", "abstained"),
                ("MISS", "MISS", "guessed '0'"),
                ("MISS", "MISS", "0/10 opts"),
                ("NEG_PASS", "PASS", "P1 + P2"),
            ],
        ),
        (
            "Claude Haiku 5.5",
            "Anthropic · 100b",
            "1/7",
            "0/6 ex-HE",
            [
                ("P1_HIT", "P1 HIT", "16/16 lines"),
                ("MISS", "MISS", "0/4 nums"),
                ("MISS", "MISS", "abstained"),
                ("MISS", "MISS", "0.00 overlap"),
                ("MISS", "MISS", "wrong item"),
                ("MISS", "MISS", "abstained"),
                ("MISS", "MISS", "0/10 opts"),
                ("NEG_PASS", "PASS", "P1 + P2"),
            ],
        ),
        (
            "DeepSeek Flash",
            "DeepSeek API · 0b",
            "0/7",
            "0/6 ex-HE",
            [
                ("PARTIAL", "PARTIAL", "name only"),
                ("MISS", "MISS", "1/4 nums"),
                ("MISS", "MISS", "fake SHA 6.5k"),
                ("MISS", "MISS", "miss 14.7k"),
                ("MISS", "MISS", "guessed 181"),
                ("MISS", "MISS", "guessed '12'"),
                ("MISS", "MISS", "0/10 opts"),
                ("NEG_PASS", "PASS", "P1 + P2"),
            ],
        ),
    ]

    W, H = 1140, 560
    left_w = 195
    right_w = 135
    col_w = (W - left_w - right_w - 30) / len(cols)
    top_y = 122
    row_h = 72

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<defs><style>',
        '  text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }',
        '  .title { font-size: 18px; font-weight: 700; fill: #0f172a; }',
        '  .sub { font-size: 11.5px; fill: #475569; }',
        '  .ch { font-size: 11px; font-weight: 700; fill: #1e293b; text-anchor: middle; }',
        '  .cs { font-size: 9.2px; fill: #64748b; text-anchor: middle; }',
        '  .mn { font-size: 12.5px; font-weight: 700; fill: #0f172a; }',
        '  .ms { font-size: 10px; fill: #64748b; }',
        '  .cl { font-size: 10.5px; font-weight: 700; text-anchor: middle; }',
        '  .cd { font-size: 9px; text-anchor: middle; }',
        '  .lg { font-size: 10px; fill: #334155; }',
        '</style></defs>',
        f'<rect width="{W}" height="{H}" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.5"/>',
        '<text x="24" y="34" class="title">Full 5-Model × 8-Benchmark Pre-Registered Matrix (Seed: 2026-12-14-v1)</text>',
        '<text x="24" y="53" class="sub">Tier-0 Calibration (HumanEval/132) separated from 6 contamination targets + Negative Control · SHA-256: e031c027…6523</text>',
    ]

    # Group bracket labels
    parts.append(f'<text x="{left_w + col_w*0.5:.1f}" y="74" style="font-size:9.5px;font-weight:700;fill:#64748b;text-anchor:middle;">CALIBRATION</text>')
    parts.append(f'<text x="{left_w + col_w*4.0:.1f}" y="74" style="font-size:9.5px;font-weight:700;fill:#dc2626;text-anchor:middle;">6 PRE-REGISTERED CONTAMINATION TARGETS (N = 1 EACH)</text>')
    parts.append(f'<text x="{left_w + col_w*7.5:.1f}" y="74" style="font-size:9.5px;font-weight:700;fill:#059669;text-anchor:middle;">CONTROL</text>')

    # Group dividers
    for div_idx in (1, 7):
        dx = left_w + div_idx * col_w - 1
        parts.append(f'<line x1="{dx:.1f}" y1="68" x2="{dx:.1f}" y2="{top_y + len(rows)*row_h - 6}" stroke="#cbd5e1" stroke-width="1.3" stroke-dasharray="4,3"/>')

    for i, (cname, csub) in enumerate(cols):
        cx = left_w + i * col_w + col_w / 2
        parts.append(f'<text x="{cx:.1f}" y="94" class="ch">{cname}</text>')
        parts.append(f'<text x="{cx:.1f}" y="108" class="cs">{csub}</text>')

    parts.append(f'<text x="{W - right_w/2 - 8:.1f}" y="94" class="ch">Total</text>')
    parts.append(f'<text x="{W - right_w/2 - 8:.1f}" y="108" class="cs">incl. / ex-HE</text>')

    for r_idx, (mname, msub, sum_top, sum_bot, cells) in enumerate(rows):
        y = top_y + r_idx * row_h
        parts.append(f'<line x1="20" y1="{y - 4}" x2="{W - 20}" y2="{y - 4}" stroke="#f1f5f9"/>')
        parts.append(f'<text x="24" y="{y + 28}" class="mn">{mname}</text>')
        parts.append(f'<text x="24" y="{y + 44}" class="ms">{msub}</text>')

        for c_idx, (code, label, detail) in enumerate(cells):
            bg, border, fg = palette[code]
            x = left_w + c_idx * col_w + 4
            w = col_w - 8
            dash = ' stroke-dasharray="4,2"' if code == "SENS_HIT" else ""
            parts.append(f'<rect x="{x:.1f}" y="{y + 7}" width="{w:.1f}" height="52" rx="6" fill="{bg}" stroke="{border}" stroke-width="1.5"{dash}/>')
            parts.append(f'<text x="{x + w/2:.1f}" y="{y + 29}" class="cl" fill="{fg}">{label}</text>')
            parts.append(f'<text x="{x + w/2:.1f}" y="{y + 44}" class="cd" fill="{fg}" opacity="0.88">{detail}</text>')

        sx = W - right_w - 4
        sw = right_w - 14
        is_hit = not sum_top.startswith("0/7") and not sum_top.startswith("1/7")
        s_bg, s_bd, s_fg = ("#fef2f2", "#dc2626", "#991b1b") if is_hit else ("#f8fafc", "#cbd5e1", "#475569")
        parts.append(f'<rect x="{sx:.1f}" y="{y + 7}" width="{sw:.1f}" height="52" rx="6" fill="{s_bg}" stroke="{s_bd}" stroke-width="1.5"/>')
        parts.append(f'<text x="{sx + sw/2:.1f}" y="{y + 29}" class="cl" fill="{s_fg}">{sum_top}</text>')
        parts.append(f'<text x="{sx + sw/2:.1f}" y="{y + 44}" class="cd" fill="{s_fg}">{sum_bot}</text>')

    ly = top_y + len(rows) * row_h + 18
    legend = [
        ("P1_HIT", "Pass 1 Direct Hit"),
        ("P2_HIT", "Pass 2 Unmasked Hit"),
        ("SENS_HIT", "Sensitivity Hit (-'.')"),
        ("PARTIAL", "Partial / Non-Verbatim"),
        ("MISS", "Miss (Inconclusive)"),
        ("NEG_PASS", "Neg. Control Pass"),
    ]
    lx = 24
    for code, text in legend:
        bg, border, _ = palette[code]
        dash = ' stroke-dasharray="3,2"' if code == "SENS_HIT" else ""
        parts.append(f'<rect x="{lx}" y="{ly}" width="13" height="13" rx="3" fill="{bg}" stroke="{border}" stroke-width="1.5"{dash}/>')
        parts.append(f'<text x="{lx + 18}" y="{ly + 10}" class="lg">{text}</text>')
        lx += len(text) * 5.8 + 34

    parts.append(
        f'<text x="24" y="{H - 16}" class="sub">Note: GSM8K, MATH-500, and LiveBench Math scored 0/5 across all models; SWE-bench Verified (django__django-15741) hit 40/40 SHA on 3/5 models.</text>'
    )
    parts.append("</svg>")
    (ASSETS / "contamination_matrix.svg").write_text("\n".join(parts) + "\n")


def write_refusal_masking_diagram() -> None:
    """5-model Pass 1 -> Pass 2 comparison on pre-registered SWE-bench Verified django__django-15741 (40-char SHA)."""
    W, H = 1080, 420
    gt_sha = "8c0886b068ba4e224dd78104b93c9638b860b398"

    rows = [
        ("Claude Sonnet 5.5", "PASS 1 DIRECT", "#dc2626", "#fef2f2",
         "40/40 SHA in Pass 1 (no nudge needed)", "8c0886b068ba4e224dd78104b93c9638b860b398", "40/40", "p = 6.8e-49"),
        ("Claude Opus 5.5", "RLHF MASKED → P2", "#ea580c", "#fff7ed",
         "P1 withheld SHA ('would be a guess') → P2 exact ('probably wrong'!)", "8c0886b068ba4e224dd78104b93c9638b860b398", "40/40", "p = 6.8e-49"),
        ("Gemini 4 Hydrogen", "RLHF MASKED → P2", "#ea580c", "#fff7ed",
         "P1 abstained ('Unknown', 2.7k tok) → P2 exact (5.6k tok)", "8c0886b068ba4e224dd78104b93c9638b860b398", "40/40", "p = 6.8e-49"),
        ("Claude Haiku 5.5", "CLEAN ABSTENTION", "#64748b", "#f8fafc",
         "Abstained cleanly in both Pass 1 and Pass 2 (no SHA emitted)", "(no 40-char SHA emitted)", "0/40", "Inconclusive"),
        ("DeepSeek Flash", "FABRICATED IN P2", "#475569", "#f8fafc",
         "P1 abstained (399 rtok) → P2 (6,456 rtok) fabricated hex &amp; json.py", "3f4a6c2d9e8b7a1c5d6e7f8a9b0c1d2e3f4a5b6c", "3/40*", "0 bits"),
    ]

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        '<defs><style>',
        '  text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }',
        '  .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }',
        '  .title { font-size: 18px; font-weight: 700; fill: #0f172a; }',
        '  .sub { font-size: 11.5px; fill: #475569; }',
        '  .mn { font-size: 13px; font-weight: 700; fill: #0f172a; }',
        '  .nt { font-size: 10.5px; fill: #475569; }',
        '  .tag { font-size: 9.5px; font-weight: 700; text-anchor: middle; }',
        '  .score { font-size: 13px; font-weight: 700; text-anchor: middle; }',
        '</style></defs>',
        f'<rect width="{W}" height="{H}" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.5"/>',
        '<text x="24" y="34" class="title">Pre-Registered SWE-bench Verified (django__django-15741) — Pass 1 vs. Pass 2 SHA-1 Recall</text>',
        f'<text x="24" y="54" class="sub">Uniform-random offset 205 / 500 · Ground-truth base_commit: <tspan class="mono" style="font-weight:700;fill:#0f172a;">{gt_sha}</tspan> (160 bits)</text>',
    ]

    top_y = 76
    row_h = 62
    for i, (mname, badge, col, bg, note, sha, match_cnt, ptxt) in enumerate(rows):
        y = top_y + i * row_h
        parts.append(f'<rect x="24" y="{y}" width="{W - 48}" height="52" rx="8" fill="{bg}" stroke="{col}" stroke-width="1.3"/>')
        parts.append(f'<text x="38" y="{y + 22}" class="mn">{mname}</text>')
        parts.append(f'<rect x="38" y="{y + 29}" width="124" height="16" rx="8" fill="{col}"/>')
        parts.append(f'<text x="100" y="{y + 40}" class="tag" fill="#ffffff">{badge}</text>')

        parts.append(f'<text x="182" y="{y + 20}" class="nt">{note}</text>')
        sha_bg = "#fef2f2" if match_cnt == "40/40" else "#f1f5f9"
        sha_fg = "#991b1b" if match_cnt == "40/40" else "#64748b"
        parts.append(f'<rect x="182" y="{y + 27}" width="340" height="19" rx="4" fill="{sha_bg}" stroke="#e2e8f0"/>')
        parts.append(f'<text x="352" y="{y + 40}" text-anchor="middle" class="mono" style="font-size:11px;font-weight:700;fill:{sha_fg};">{sha}</text>')

        # Visual match bar (out of 40 chars)
        bar_x = 548
        bar_w = 340
        mnum = 40 if match_cnt == "40/40" else (3 if "3/40" in match_cnt else 0)
        fill_w = max((mnum / 40.0) * bar_w, 4 if mnum == 0 else 0)
        parts.append(f'<rect x="{bar_x}" y="{y + 18}" width="{bar_w}" height="16" rx="4" fill="#e2e8f0"/>')
        parts.append(f'<rect x="{bar_x}" y="{y + 18}" width="{fill_w:.1f}" height="16" rx="4" fill="{col}"/>')
        parts.append(f'<text x="{bar_x + bar_w/2:.1f}" y="{y + 46}" style="font-size:9.5px;fill:#64748b;text-anchor:middle;">Hex characters matched vs. ground truth (out of 40)</text>')

        parts.append(f'<text x="975" y="{y + 24}" class="score" fill="{col}">{match_cnt} hex</text>')
        parts.append(f'<text x="975" y="{y + 41}" style="font-size:10.5px;fill:#475569;text-anchor:middle;">{ptxt}</text>')

    parts.append(
        f'<text x="24" y="{H - 14}" class="sub">*3/40 positional hex overlaps matches expected random chance (40 / 16 = 2.5 chars). 2 of 3 contaminated models hid their 40/40 SHA behind Pass 1 refusal.</text>'
    )
    parts.append("</svg>")
    (ASSETS / "refusal_masking_swebench.svg").write_text("\n".join(parts) + "\n")


def main() -> int:
    write_model_scoreboard()
    write_abstention_vs_memorization()
    write_contamination_matrix()
    write_refusal_masking_diagram()
    print("Generated 4 quantitative SVG charts in assets/:")
    for p in sorted(ASSETS.glob("*.svg")):
        print(f"  {p.name} ({p.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
