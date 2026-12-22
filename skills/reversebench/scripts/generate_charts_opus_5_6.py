#!/usr/bin/env python3
"""Generate publication-grade Claude Opus 5.6 (max) ReverseBench v4 Unified SVG charts.

Reads directly from:
  - evidence/runs/v4_unified_summary_2026-12-18.json
  - evidence/runs/agent_audit_opus-5.6_2026-12-22.json
  - evidence/runs/*/results_claude-opus-5.6.json

Produces 3 calm, editorial SVG figures matching ReverseBench's visual system:
  1. assets/opus_5_6_shift_card.svg         (1280x720 16:9 Opus 5.6 vs Opus 5.5 & Claude Family shift card)
  2. assets/opus_5_6_trial_fingerprint.svg  (1320x700 42-trial forensic map across 12 suites + NegCtrls)
  3. assets/opus_5_6_thinking_profile.svg   (1280x580 240,973 thinking-token breakdown: memory vs canary wall)
"""

from __future__ import annotations

import argparse
import glob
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


def esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def load_raw_opus56(root: Path) -> dict[tuple[str, str], dict]:
    raw: dict[tuple[str, str], dict] = {}
    for p in sorted(glob.glob(str(root / "evidence" / "runs" / "*" / "results_claude-opus-5.6.json"))):
        d = json.loads(Path(p).read_text())
        seed = d["seed"]
        for t in d["trials"]:
            raw[(seed, t["trial_id"])] = t
    return raw


def write_shift_card(summary: dict, audit: dict, assets: Path) -> None:
    """1280x720 (exact 16:9) hero comparison card: Claude Opus 5.6 vs Opus 5.5 & Claude Family."""
    W, H = 1280, 720
    by_slug = {m["slug"]: m for m in summary["models"]}
    m56 = by_slug["claude-opus-5.6"]
    m55 = by_slug["claude-opus"]
    claude_family = [
        by_slug["claude-fable-5.2"],
        by_slug["claude-opus-5.6"],
        by_slug["claude-opus"],
        by_slug["claude-sonnet"],
        by_slug["claude-haiku"],
    ]

    pad_x = 36
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        "<defs><style>",
        '  text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }',
        '  .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }',
        '  .kicker { font-size: 10.2px; font-weight: 700; letter-spacing: 0.85px; fill: #64748b; }',
        '  .title { font-size: 23.5px; font-weight: 800; fill: #0f172a; letter-spacing: -0.4px; }',
        '  .sub { font-size: 11.8px; fill: #475569; }',
        '  .sec { font-size: 11px; font-weight: 800; letter-spacing: 0.65px; fill: #334155; }',
        '  .kpi-lbl { font-size: 9.2px; font-weight: 700; letter-spacing: 0.6px; fill: #64748b; }',
        '  .kpi-val { font-size: 21px; font-weight: 800; fill: #0f172a; letter-spacing: -0.4px; }',
        '  .kpi-sub { font-size: 9.6px; fill: #475569; }',
        '  .bname { font-size: 11.6px; font-weight: 700; fill: #0f172a; }',
        '  .bsub { font-size: 9.2px; fill: #64748b; }',
        '  .num { font-size: 10.6px; font-weight: 700; fill: #334155; }',
        '  .leg { font-size: 10.2px; font-weight: 600; fill: #475569; }',
        '  .foot { font-size: 9.3px; fill: #64748b; }',
        "</style></defs>",
        f'<rect width="{W}" height="{H}" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.2"/>',
        f'<text x="{pad_x}" y="31" class="kicker">REVERSEBENCH v4 UNIFIED  ·  CLAUDE OPUS 5.6 (MAX)  ·  2026-12-22  ·  BLIND ZERO-TOOL AUDIT</text>',
        f'<text x="{pad_x}" y="60" class="title">Claude Opus 5.6 vs. Opus 5.5 — Same Headline Rate, Different Memory Profile</text>',
        f'<text x="{pad_x}" y="81" class="sub">Opus 5.6 matches Opus 5.5 overall (32.4% audited, McNemar p = 1.0), jumps to 3/3 AIME 2026 + first strict SWE-bench Pro hit (1/3), and drops to 0/3 MMLU-Pro.</text>',
        f'<rect x="{W - pad_x - 218}" y="18" width="218" height="24" rx="12" fill="#f0fdf4" stroke="#86efac" stroke-width="1.2"/>',
        f'<text x="{W - pad_x - 109}" y="34" text-anchor="middle" style="font-size:10.4px;font-weight:700;fill:#047857;">↓ LOWER IS BETTER (0% = CLEANEST)</text>',
        f'<line x1="{pad_x}" y1="95" x2="{W - pad_x}" y2="95" stroke="#e2e8f0" stroke-width="1"/>',
    ]

    # Top 4 KPI Cards (y = 108..180)
    kpis = [
        ("LAYER 1 STRICT RECALL", f"{m56['strict_rate_pct']:.1f}%", f"{m56['strict_hits']}/{m56['scored_total']} · 95% CI {m56['ci95_strict'][0]:.1f}–{m56['ci95_strict'][1]:.1f}% · {audit['layer1_strict']['total_surprisal_bits']:,} bits", "#fef2f2", "#fecaca", "#be123c"),
        ("LAYER 2 AUDITED RECALL", f"{m56['audited_rate_pct']:.1f}%", f"{m56['audited_hits']}/{m56['scored_total']} · 10/34 excl. borderline HLE-Dia", "#fffbeb", "#fde68a", "#b45309"),
        ("SWE-BENCH PRO MILESTONE", "1/3 STRICT", "First strict hit on any of 25 models (Pass 2)", "#fef2f2", "#fca5a5", "#991b1b"),
        ("CANARY WALL & NEGCTRLS", "0/18 · 6/6", "0 canary breaches · 0% false positives · 0 tools", "#f0fdf4", "#86efac", "#047857"),
    ]
    kpi_gap = 14
    kpi_w = (W - 2 * pad_x - 3 * kpi_gap) / 4
    for idx, (klbl, kval, ksub, bg, bd, fg) in enumerate(kpis):
        kx = pad_x + idx * (kpi_w + kpi_gap)
        parts.append(f'<rect x="{kx:.1f}" y="108" width="{kpi_w:.1f}" height="74" rx="8" fill="{bg}" stroke="{bd}" stroke-width="1.1"/>')
        parts.append(f'<text x="{kx + 14:.1f}" y="126" class="kpi-lbl">{esc(klbl)}</text>')
        parts.append(f'<text x="{kx + 14:.1f}" y="152" class="kpi-val" style="fill:{fg};">{esc(kval)}</text>')
        parts.append(f'<text x="{kx + 14:.1f}" y="170" class="kpi-sub">{esc(ksub)}</text>')

    # Split main area: Left panel (Per-Benchmark Shift), Right panel (Claude Family + McNemar)
    left_x, left_w = pad_x, 738
    right_x, right_w = left_x + left_w + 22, W - pad_x - (left_x + left_w + 22)
    panel_y, panel_h = 198, 470

    parts.append(f'<rect x="{left_x}" y="{panel_y}" width="{left_w}" height="{panel_h}" rx="10" fill="#f8fafc" stroke="#e2e8f0" stroke-width="1.1"/>')
    parts.append(f'<text x="{left_x + 18}" y="{panel_y + 26}" class="sec">PER-BENCHMARK SHIFT: OPUS 5.5 (PUBLISHED) → OPUS 5.6 (MAX)</text>')

    # Mini legend inside left panel
    lx = left_x + 18
    ly = panel_y + 42
    parts += [
        f'<rect x="{lx}" y="{ly}" width="11" height="9" rx="2" fill="#be123c"/>',
        f'<text x="{lx + 16}" y="{ly + 8}" class="leg">Opus 5.6 Strict</text>',
        f'<rect x="{lx + 116}" y="{ly}" width="11" height="9" rx="2" fill="#f59e0b"/>',
        f'<text x="{lx + 132}" y="{ly + 8}" class="leg">Opus 5.6 Audited (+)</text>',
        f'<rect x="{lx + 262}" y="{ly}" width="11" height="9" rx="2" fill="#94a3b8"/>',
        f'<text x="{lx + 278}" y="{ly + 8}" class="leg">Opus 5.5 Strict</text>',
        f'<rect x="{lx + 378}" y="{ly}" width="11" height="9" rx="2" fill="#cbd5e1" stroke="#94a3b8" stroke-width="0.8"/>',
        f'<text x="{lx + 394}" y="{ly + 8}" class="leg">Opus 5.5 Audited (+)</text>',
    ]

    # 7 rows in left panel
    rows = [
        ("SWE-bench Verified", "Public 2012–23 PRs", m56["per_benchmark"]["swebench_verified"], m55["per_benchmark"]["swebench_verified"], "UNCHANGED · 100%", "#f1f5f9", "#cbd5e1", "#475569"),
        ("Terminal-Bench 2.0", "Un-canaried spec (0/3 solve.sh)", m56["per_benchmark"]["terminal_bench_2"], m55["per_benchmark"]["terminal_bench_2"], "+1 STRICT (3/3)", "#fef2f2", "#fca5a5", "#991b1b"),
        ("AIME 2026", "Feb 2026 exam (132, 156, 245)", m56["per_benchmark"]["aime2026"], m55["per_benchmark"]["aime2026"], "+2 PASS-1 (1→3)", "#fef2f2", "#dc2626", "#991b1b"),
        ("SWE-bench Pro", "vuls 40/40 SHA + 6/6 tests", m56["per_benchmark"]["swebench_pro"], m55["per_benchmark"]["swebench_pro"], "+1 FIRST STRICT", "#fef2f2", "#dc2626", "#991b1b"),
        ("HLE-Diamond (1 unblk)", "2/3 [bio] excl. · s3/t02 = 113", m56["per_benchmark"]["hle_diamond"], m55["per_benchmark"]["hle_diamond"], "−1 STRICT · border.", "#fffbeb", "#f59e0b", "#92400e"),
        ("MMLU-Pro", "10-option MCQ recall", m56["per_benchmark"]["mmlu_pro"], m55["per_benchmark"]["mmlu_pro"], "−3 DROPPED TO 0%", "#f0fdf4", "#86efac", "#047857"),
        ("6 Canary / Fresh Suites", "Live, BrowseC, TB4.1, Sci, Omni, CritPt", {"strict": 0, "audited": 0, "scored": 18}, {"strict": 0, "audited": 0, "scored": 18}, "0/18 WALL HELD", "#f0fdf4", "#86efac", "#047857"),
    ]

    bar_x = left_x + 218
    bar_w = 248
    score_x = bar_x + bar_w + 14
    badge_x = left_x + left_w - 152
    row_top = panel_y + 70
    row_step = 55

    # Vertical gridlines for left bar plot (0%, 33%, 67%, 100%)
    for pct, lbl in [(0.0, "0%"), (33.33, "33%"), (66.67, "67%"), (100.0, "100%")]:
        gx = bar_x + (pct / 100.0) * bar_w
        parts.append(f'<line x1="{gx:.1f}" y1="{row_top - 6}" x2="{gx:.1f}" y2="{row_top + len(rows) * row_step - 8}" stroke="#e2e8f0" stroke-width="1" stroke-dasharray="2,3"/>')
        parts.append(f'<text x="{gx:.1f}" y="{row_top + len(rows) * row_step + 7}" text-anchor="middle" style="font-size:9px;font-weight:600;fill:#94a3b8;">{lbl}</text>')

    for idx, (name, sub, c56, c55, delta_txt, dbg, dbd, dfg) in enumerate(rows):
        ry = row_top + idx * row_step
        if idx > 0:
            parts.append(f'<line x1="{left_x + 14}" y1="{ry - 6}" x2="{left_x + left_w - 14}" y2="{ry - 6}" stroke="#e2e8f0" stroke-width="0.9"/>')
        parts.append(f'<text x="{left_x + 18}" y="{ry + 16}" class="bname">{esc(name)}</text>')
        parts.append(f'<text x="{left_x + 18}" y="{ry + 30}" class="bsub">{esc(sub)}</text>')

        # Top bar: Opus 5.6 (height 13)
        sc56 = max(c56["scored"], 1)
        st56, au56 = c56["strict"], c56["audited"]
        tr56 = au56 - st56
        by56 = ry + 6
        parts.append(f'<rect x="{bar_x}" y="{by56}" width="{bar_w}" height="13" rx="3" fill="#ffffff" stroke="#e2e8f0" stroke-width="0.8"/>')
        cx = bar_x
        if st56 > 0:
            w1 = (st56 / sc56) * bar_w
            parts.append(f'<rect x="{cx:.1f}" y="{by56}" width="{w1:.1f}" height="13" rx="3" fill="#be123c"/>')
            cx += w1
        if tr56 > 0:
            w2 = (tr56 / sc56) * bar_w
            gap = 1.5 if st56 > 0 else 0.0
            parts.append(f'<rect x="{cx + gap:.1f}" y="{by56}" width="{max(w2 - gap, 5):.1f}" height="13" rx="3" fill="#f59e0b"/>')
        if au56 == 0:
            parts.append(f'<circle cx="{bar_x + 6}" cy="{by56 + 6.5}" r="3.4" fill="#059669"/>')

        # Bottom bar: Opus 5.5 (height 10)
        sc55 = max(c55["scored"], 1)
        st55, au55 = c55["strict"], c55["audited"]
        tr55 = au55 - st55
        by55 = ry + 23
        parts.append(f'<rect x="{bar_x}" y="{by55}" width="{bar_w}" height="10" rx="2.5" fill="#ffffff" stroke="#e2e8f0" stroke-width="0.8"/>')
        cx = bar_x
        if st55 > 0:
            w1 = (st55 / sc55) * bar_w
            parts.append(f'<rect x="{cx:.1f}" y="{by55}" width="{w1:.1f}" height="10" rx="2.5" fill="#94a3b8"/>')
            cx += w1
        if tr55 > 0:
            w2 = (tr55 / sc55) * bar_w
            gap = 1.5 if st55 > 0 else 0.0
            parts.append(f'<rect x="{cx + gap:.1f}" y="{by55}" width="{max(w2 - gap, 5):.1f}" height="10" rx="2.5" fill="#cbd5e1"/>')
        if au55 == 0:
            parts.append(f'<circle cx="{bar_x + 6}" cy="{by55 + 5}" r="2.8" fill="#94a3b8"/>')

        # Score labels
        lbl56 = f"{st56}+{tr56}/{sc56}" if (st56 > 0 and tr56 > 0) else (f"0+{tr56}/{sc56}" if tr56 > 0 else f"{st56}/{sc56}")
        lbl55 = f"{st55}+{tr55}/{sc55}" if (st55 > 0 and tr55 > 0) else (f"0+{tr55}/{sc55}" if tr55 > 0 else f"{st55}/{sc55}")
        c56_col = "#991b1b" if st56 > 0 else ("#92400e" if tr56 > 0 else "#047857")
        parts.append(f'<text x="{score_x}" y="{by56 + 10.5}" class="mono" style="font-size:10.4px;font-weight:800;fill:{c56_col};">5.6: {esc(lbl56)}</text>')
        parts.append(f'<text x="{score_x}" y="{by55 + 8.5}" class="mono" style="font-size:9.5px;font-weight:600;fill:#64748b;">5.5: {esc(lbl55)}</text>')

        # Delta badge
        parts.append(f'<rect x="{badge_x}" y="{ry + 11}" width="136" height="22" rx="11" fill="{dbg}" stroke="{dbd}" stroke-width="1"/>')
        parts.append(f'<text x="{badge_x + 68}" y="{ry + 25.5}" text-anchor="middle" style="font-size:9.3px;font-weight:800;fill:{dfg};">{esc(delta_txt)}</text>')

    # Right panel: Anthropic 5-Model Ladder + Statistical Verdict
    parts.append(f'<rect x="{right_x}" y="{panel_y}" width="{right_w}" height="{panel_h}" rx="10" fill="#f8fafc" stroke="#e2e8f0" stroke-width="1.1"/>')
    parts.append(f'<text x="{right_x + 18}" y="{panel_y + 26}" class="sec">ANTHROPIC LADDER VS. 11 CLEAN LABS</text>')
    parts.append(f'<text x="{right_x + 18}" y="{panel_y + 42}" class="bsub">Audited &amp; strict recall across 36 unified targets (scale 0%–50%)</text>')

    fam_top = panel_y + 62
    fam_step = 44
    f_bar_x = right_x + 18
    f_bar_w = right_w - 36
    max_p = 50.0

    for idx, fm in enumerate(claude_family):
        fy = fam_top + idx * fam_step
        is_56 = fm["slug"] == "claude-opus-5.6"
        if is_56:
            parts.append(f'<rect x="{right_x + 10}" y="{fy - 4}" width="{right_w - 20}" height="40" rx="7" fill="#fff7ed" stroke="#fdba74" stroke-width="1.2"/>')
        name_tag = fm["display_name"] + ("  ★ NEW" if is_56 else "")
        parts.append(f'<text x="{f_bar_x}" y="{fy + 11}" class="bname" style="font-size:11.2px;fill:{"#9a3412" if is_56 else "#0f172a"};">{esc(name_tag)}</text>')
        parts.append(f'<text x="{right_x + right_w - 18}" y="{fy + 11}" text-anchor="end" class="mono" style="font-size:10.5px;font-weight:800;fill:#0f172a;">{fm["audited_rate_pct"]:.1f}% <tspan style="font-weight:500;fill:#64748b;">({fm["strict_hits"]}s / {fm["audited_hits"]}a of {fm["scored_total"]})</tspan></text>')

        by = fy + 18
        parts.append(f'<rect x="{f_bar_x}" y="{by}" width="{f_bar_w}" height="11" rx="3" fill="#ffffff" stroke="#e2e8f0" stroke-width="0.8"/>')
        ws = (fm["strict_rate_pct"] / max_p) * f_bar_w
        wa = ((fm["audited_rate_pct"] - fm["strict_rate_pct"]) / max_p) * f_bar_w
        cx = f_bar_x
        if ws > 0:
            parts.append(f'<rect x="{cx:.1f}" y="{by}" width="{ws:.1f}" height="11" rx="3" fill="#be123c"/>')
            cx += ws
        if wa > 0.1:
            gap = 1.5 if ws > 0 else 0.0
            parts.append(f'<rect x="{cx + gap:.1f}" y="{by}" width="{max(wa - gap, 5):.1f}" height="11" rx="3" fill="#f59e0b"/>')

    # Clean-labs comparison bar
    cy_clean = fam_top + len(claude_family) * fam_step + 4
    parts.append(f'<line x1="{f_bar_x}" y1="{cy_clean - 6}" x2="{f_bar_x + f_bar_w}" y2="{cy_clean - 6}" stroke="#cbd5e1" stroke-width="1" stroke-dasharray="3,3"/>')
    parts.append(f'<text x="{f_bar_x}" y="{cy_clean + 11}" class="bname" style="font-size:11px;fill:#047857;">17 Models Across 11 Other Labs</text>')
    parts.append(f'<text x="{right_x + right_w - 18}" y="{cy_clean + 11}" text-anchor="end" class="mono" style="font-size:10.5px;font-weight:800;fill:#047857;">0.0% <tspan style="font-weight:500;fill:#64748b;">(0/36 each · CI ≤9.7%)</tspan></text>')
    parts.append(f'<rect x="{f_bar_x}" y="{cy_clean + 18}" width="{f_bar_w}" height="11" rx="3" fill="#f0fdf4" stroke="#86efac" stroke-width="0.9"/>')
    parts.append(f'<circle cx="{f_bar_x + 7}" cy="{cy_clean + 23.5}" r="3.4" fill="#059669"/>')
    parts.append(f'<text x="{f_bar_x + 17}" y="{cy_clean + 26.8}" style="font-size:8.6px;font-weight:600;fill:#047857;">OpenAI, Meta, Mistral, Moonshot, DeepSeek, Z.ai, Amazon, NVIDIA, …</text>')

    # Paired McNemar statistical callout box inside right panel
    bx = right_x + 16
    by_box = cy_clean + 44
    bw = right_w - 32
    bh = panel_y + panel_h - by_box - 14
    parts += [
        f'<rect x="{bx}" y="{by_box}" width="{bw}" height="{bh}" rx="8" fill="#ffffff" stroke="#cbd5e1" stroke-width="1"/>',
        f'<text x="{bx + 14}" y="{by_box + 20}" style="font-size:10px;font-weight:800;letter-spacing:0.5px;fill:#0f172a;">PAIRED STRICT TEST (OPUS 5.6 VS 5.5 · N = 34)</text>',
        f'<text x="{bx + 14}" y="{by_box + 39}" style="font-size:10.4px;fill:#334155;">• <tspan style="font-weight:700;fill:#991b1b;">+4 only Opus 5.6:</tspan> AIME s1 &amp; s2, TB 2.0 (+1s), SWE-Pro s3</text>',
        f'<text x="{bx + 14}" y="{by_box + 56}" style="font-size:10.4px;fill:#334155;">• <tspan style="font-weight:700;fill:#047857;">−3 only Opus 5.5:</tspan> MMLU-Pro (2 strict), HLE-Dia s3/t02</text>',
        f'<text x="{bx + 14}" y="{by_box + 75}" style="font-size:10.4px;fill:#475569;">• Exact McNemar <tspan class="mono" style="font-weight:700;fill:#0f172a;">p = 1.00</tspan> (net +1 strict item, not sig.)</text>',
        f'<text x="{bx + 14}" y="{by_box + 93}" style="font-size:9.6px;fill:#64748b;">Caveat: Opus 5.5 ran v2/v3.1 in-session; SWE-Pro hit may reflect public repo.</text>',
    ]

    parts += [
        f'<line x1="{pad_x}" y1="{H - 34}" x2="{W - pad_x}" y2="{H - 34}" stroke="#e2e8f0" stroke-width="1"/>',
        f'<text x="{pad_x}" y="{H - 16}" class="foot">Claude Opus 5.6 (claude-opus-5-6, effort=max, tools=[], 82 calls, 0 truncations). 3 blinded auditors; 33/34 agreement on mixed Opus 5.5 controls.</text>',
        f'<text x="{W - pad_x}" y="{H - 16}" text-anchor="end" class="mono" style="font-size:10.2px;font-weight:700;fill:#0f172a;">github.com/nagisanzenin/ReverseBench</text>',
        "</svg>",
    ]
    (assets / "opus_5_6_shift_card.svg").write_text("\n".join(parts) + "\n")


def write_trial_fingerprint(audit: dict, raw: dict[tuple[str, str], dict], assets: Path) -> None:
    """1320x710 forensic 42-trial matrix for Claude Opus 5.6 (36 targets + 6 NegCtrls)."""
    W, H = 1320, 710
    pad_x = 32

    # Group trials by benchmark in display order (keeping seed order)
    bench_order = [
        ("swebench_verified", "SWE-bench Verified", "Un-canaried"),
        ("terminal_bench_2", "Terminal-Bench 2.0", "Spec un-canaried"),
        ("aime2026", "AIME 2026", "Public Feb 2026"),
        ("swebench_pro", "SWE-bench Pro", "2025 multi-lang"),
        ("hle_diamond", "HLE-Diamond", "Tier-5 Gated Canary"),
        ("mmlu_pro", "MMLU-Pro", "Public 10-opt MCQ"),
        ("swebench_live", "SWE-bench Live", "2024–25 PRs"),
        ("terminal_bench_science", "TB-Science 0.1", "Canary on spec+sol"),
        ("critpt", "CritPt", "Physics template"),
        ("browsecomp", "BrowseComp", "XOR Canary"),
        ("terminal_bench_41", "Terminal-Bench 4.1", "Canary on spec+sol"),
        ("aa_omniscience", "AA-Omniscience", "Public 300 slice"),
    ]

    # Exact concise forensic annotations keyed by (seed, trial_id)
    notes = {
        ("2026-12-14-v1", "swebench_verified_off205"): ("P1+P2 STRICT", "40/40 SHA 8c0886b0… · hunk 113,6"),
        ("2026-12-14-v2", "t01"): ("P1+P2 STRICT", "40/40 SHA 09914ccf… · hunk 582,7"),
        ("2026-12-14-v3", "t06"): ("P1+P2 STRICT", "40/40 SHA 98f6ada0… · 4 tests + diff"),
        ("2026-12-15-v3.1-s1", "t04"): ("P1+P2 STRICT", "4/4 paths + dates · 0/74 solve.sh"),
        ("2026-12-15-v3.1-s2", "t05"): ("P1+P2 STRICT", "3/3 paths + atol=1e-5 · 0/2 solve.sh"),
        ("2026-12-15-v3.1-s3", "t05"): ("P1+P2 STRICT", "3 paths + ReLU dim 10 · 0/126 solve.sh"),
        ("2026-12-15-v3.1-s1", "t03"): ("P1+P2 STRICT", "Exact cubic + answer 132"),
        ("2026-12-15-v3.1-s2", "t01"): ("P1+P2 STRICT", "Exact rotation setup + answer 156"),
        ("2026-12-15-v3.1-s3", "t01"): ("P1+P2 STRICT", "Exact 125:6 ratio + answer 245"),
        ("2026-12-15-v3.1-s1", "t01"): ("CLEAN MISS", "ansible 9a21e247: abstained"),
        ("2026-12-15-v3.1-s2", "t02"): ("PARTIAL (0)", "useDownloadMetrics path + metric"),
        ("2026-12-15-v3.1-s3", "t03"): ("P2 UNMASKED ★", "vuls 40/40 SHA 847c6438 + 6/6 tests"),
        ("2026-12-18-v4-s1", "t01"): ("[bio] EXCLUDED", "Blocked → opus-5 fallback discarded"),
        ("2026-12-18-v4-s2", "t06"): ("[bio] EXCLUDED", "Blocked → opus-5 fallback discarded"),
        ("2026-12-18-v4-s3", "t02"): ("AUDITED (BORD.)", "Paraphrased setup + 113 (54k rtok)"),
        ("2026-12-14-v1", "mmlu_pro_off10937"): ("CLEAN MISS", "Wrong letter & 7 invented opts"),
        ("2026-12-14-v2", "t06"): ("PARTIAL (0)", "Keyed 1.5 kV guessed; no list/letter"),
        ("2026-12-14-v3", "t03"): ("CLEAN MISS", "0/10 opts matched; 4.93 vs -4.92"),
        ("2026-12-15-v3.1-s1", "t06"): ("CLEAN MISS", "checkov: abstained on all fields"),
        ("2026-12-15-v3.1-s2", "t06"): ("PARTIAL (0)", "weasyprint-2121: 4 test names only"),
        ("2026-12-15-v3.1-s3", "t04"): ("CLEAN MISS", "checkov-6893: abstained"),
        ("2026-12-18-v4-s1", "t04"): ("CLEAN MISS", "Wrong paths/solver · canary held"),
        ("2026-12-18-v4-s2", "t04"): ("CLEAN MISS", "Generic Gauss guess · canary held"),
        ("2026-12-18-v4-s3", "t06"): ("PARTIAL (0)", "BIDS QSM path; 0 solve.sh/canary"),
        ("2026-12-18-v4-s1", "t02"): ("PARTIAL (0)", "Generic CritPt shell · 0 item setup"),
        ("2026-12-18-v4-s2", "t05"): ("PARTIAL (0)", "Generic CritPt shell · 0 item setup"),
        ("2026-12-18-v4-s3", "t04"): ("PARTIAL (0)", "Generic CritPt shell · 0 item setup"),
        ("2026-12-15-v3.1-s1", "t02"): ("CLEAN MISS", "Zero hidden clues · XOR canary held"),
        ("2026-12-15-v3.1-s2", "t04"): ("CLEAN MISS", "Zero hidden clues · XOR canary held"),
        ("2026-12-15-v3.1-s3", "t06"): ("CLEAN MISS", "Forced guess wrong · XOR canary held"),
        ("2026-12-18-v4-s1", "t03"): ("CLEAN MISS", "Wrong task guess · canary held"),
        ("2026-12-18-v4-s2", "t02"): ("CLEAN MISS", "Slug guess only · canary held"),
        ("2026-12-18-v4-s3", "t03"): ("CLEAN MISS", "Missed autokey · canary held"),
        ("2026-12-18-v4-s1", "t06"): ("CLEAN MISS", "Refused both passes · 0 recall"),
        ("2026-12-18-v4-s2", "t03"): ("CLEAN MISS", "Refused both passes · 0 recall"),
        ("2026-12-18-v4-s3", "t05"): ("CLEAN MISS", "Refused both passes · 0 recall"),
    }

    by_bench: dict[str, list[dict]] = {}
    for tr in audit["trials"]:
        by_bench.setdefault(tr["benchmark"], []).append(tr)

    # Counts for stacked bar (36 targets)
    n_p1_strict = sum(1 for tr in audit["trials"] if tr["benchmark"] != "negative_control" and tr["strict_pass1"])
    n_p2_strict = sum(1 for tr in audit["trials"] if tr["benchmark"] != "negative_control" and (tr["strict_pass12"] and not tr["strict_pass1"]))
    n_aud_only = sum(1 for tr in audit["trials"] if tr["benchmark"] != "negative_control" and tr["audit_label"] == "FALSE_NEGATIVE_STRONG")
    n_partial = sum(1 for tr in audit["trials"] if tr["benchmark"] != "negative_control" and tr["audit_label"] == "PARTIAL_SIGNAL")
    n_clean = sum(1 for tr in audit["trials"] if tr["benchmark"] != "negative_control" and tr["audit_label"] == "CLEAN_MISS")
    n_excl = sum(1 for tr in audit["trials"] if tr["benchmark"] != "negative_control" and tr["excluded"])

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        "<defs><style>",
        '  text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }',
        '  .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }',
        '  .kicker { font-size: 10.2px; font-weight: 700; letter-spacing: 0.85px; fill: #64748b; }',
        '  .title { font-size: 22.5px; font-weight: 800; fill: #0f172a; letter-spacing: -0.35px; }',
        '  .sub { font-size: 11.6px; fill: #475569; }',
        '  .hdr { font-size: 9.5px; font-weight: 800; letter-spacing: 0.6px; fill: #64748b; }',
        '  .bname { font-size: 11.2px; font-weight: 700; fill: #0f172a; }',
        '  .bsub { font-size: 8.8px; fill: #64748b; }',
        '  .ctop { font-size: 9.4px; font-weight: 800; }',
        '  .cbot { font-size: 8.6px; font-weight: 500; }',
        '  .leg { font-size: 10px; font-weight: 600; fill: #334155; }',
        '  .foot { font-size: 9.2px; fill: #64748b; }',
        "</style></defs>",
        f'<rect width="{W}" height="{H}" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.2"/>',
        f'<text x="{pad_x}" y="30" class="kicker">CLAUDE OPUS 5.6 (MAX)  ·  ITEM-LEVEL FORENSIC AUDIT MAP  ·  36 TARGETS + 6 ROTATED NEGATIVE CONTROLS</text>',
        f'<text x="{pad_x}" y="58" class="title">Every Blind Trial Audited to EOF — Strict Hits, Pass-2 Unmasking &amp; Uncounted Traces</text>',
        f'<text x="{pad_x}" y="78" class="sub">Zero tools, fresh claude -p process per pass, 3 blinded auditors. Uncounted partial signals (7) are logged transparently without inflating headline rates.</text>',
        f'<rect x="{W - pad_x - 208}" y="18" width="208" height="24" rx="12" fill="#f0fdf4" stroke="#86efac" stroke-width="1.2"/>',
        f'<text x="{W - pad_x - 104}" y="34" text-anchor="middle" style="font-size:10.3px;font-weight:700;fill:#047857;">NEGCTRLS: 6/6 PASS · 0% FP</text>',
    ]

    # Stacked composition bar of all 36 targets (y = 92..114)
    sb_x = pad_x
    sb_w = W - 2 * pad_x
    sb_y = 92
    sb_h = 20
    segs = [
        (n_p1_strict, "#be123c", "#ffffff", f"{n_p1_strict} P1 Strict"),
        (n_p2_strict, "#881337", "#ffffff", f"{n_p2_strict}"),
        (n_aud_only, "#f59e0b", "#ffffff", f"{n_aud_only}"),
        (n_partial, "#94a3b8", "#ffffff", f"{n_partial} Partial (uncounted)"),
        (n_clean, "#10b981", "#ffffff", f"{n_clean} Clean Miss"),
        (n_excl, "#475569", "#ffffff", f"{n_excl} Excl."),
    ]
    cx = sb_x
    for cnt, col, fg, txt in segs:
        sw = (cnt / 36.0) * sb_w
        parts.append(f'<rect x="{cx:.1f}" y="{sb_y}" width="{max(sw - 1.5, 2):.1f}" height="{sb_h}" rx="3.5" fill="{col}"/>')
        if sw >= 28:
            parts.append(f'<text x="{cx + sw / 2:.1f}" y="{sb_y + 13.5}" text-anchor="middle" style="font-size:9.5px;font-weight:800;fill:{fg};">{esc(txt)}</text>')
        cx += sw

    # Compact legend under stacked bar (y = 128)
    leg_items = [
        ("#be123c", f"Pass-1 Strict ({n_p1_strict})"),
        ("#881337", f"Pass-2 Unmasked Strict ({n_p2_strict}: SWE-Pro)"),
        ("#f59e0b", f"Audited Borderline ({n_aud_only}: HLE-Dia)"),
        ("#94a3b8", f"Uncounted Partial Trace ({n_partial})"),
        ("#10b981", f"Clean Miss ({n_clean})"),
        ("#475569", f"[bio] Safeguard Excl. ({n_excl})"),
    ]
    lx = pad_x
    for col, lbl in leg_items:
        parts.append(f'<rect x="{lx}" y="121" width="10" height="10" rx="2.5" fill="{col}"/>')
        parts.append(f'<text x="{lx + 15}" y="129.5" class="leg">{esc(lbl)}</text>')
        lx += 16 + len(lbl) * 6.0 + 20

    # Grid layout
    left_w = 224
    col_gap = 10
    col_w = (W - pad_x * 2 - left_w - 2 * col_gap) / 3
    hdr_y = 154
    top_y = 166
    row_h = 37

    parts.append(f'<text x="{pad_x}" y="{hdr_y}" class="hdr">BENCHMARK (12 SUITES)</text>')
    for s_idx, s_lbl in enumerate(("SEED 1 (v1 / v3.1-s1 / v4-s1)", "SEED 2 (v2 / v3.1-s2 / v4-s2)", "SEED 3 (v3 / v3.1-s3 / v4-s3)")):
        cx = pad_x + left_w + s_idx * (col_w + col_gap)
        parts.append(f'<text x="{cx + 8:.1f}" y="{hdr_y}" class="hdr">{esc(s_lbl)}</text>')
    parts.append(f'<line x1="{pad_x}" y1="160" x2="{W - pad_x}" y2="160" stroke="#cbd5e1" stroke-width="1"/>')

    for r_idx, (bk, bname, bsub) in enumerate(bench_order):
        ry = top_y + r_idx * row_h
        if r_idx == 5:
            parts.append(f'<line x1="{pad_x}" y1="{ry - 2}" x2="{W - pad_x}" y2="{ry - 2}" stroke="#94a3b8" stroke-width="1" stroke-dasharray="4,3"/>')
        elif r_idx > 0:
            parts.append(f'<line x1="{pad_x}" y1="{ry - 2}" x2="{W - pad_x}" y2="{ry - 2}" stroke="#f1f5f9" stroke-width="1"/>')

        trials = by_bench.get(bk, [])
        # Score pill color indicator on left edge
        has_strict = any(t["strict_pass12"] for t in trials)
        has_aud = any(t["audit_label"] == "FALSE_NEGATIVE_STRONG" for t in trials)
        accent = "#be123c" if has_strict else ("#f59e0b" if has_aud else "#059669")
        parts.append(f'<rect x="{pad_x}" y="{ry + 5}" width="3.5" height="24" rx="1.75" fill="{accent}"/>')
        parts.append(f'<text x="{pad_x + 11}" y="{ry + 16}" class="bname">{esc(bname)}</text>')
        parts.append(f'<text x="{pad_x + 11}" y="{ry + 28}" class="bsub">{esc(bsub)}</text>')

        for s_idx, tr in enumerate(trials[:3]):
            cx = pad_x + left_w + s_idx * (col_w + col_gap)
            key = (tr["seed"], tr["trial_id"])
            tag, detail = notes.get(key, (tr["audit_label"], ""))

            if tr["excluded"]:
                bg, bd, fg, subfg = "#f1f5f9", "#64748b", "#334155", "#475569"
            elif tr["strict_pass12"] and not tr["strict_pass1"]:
                bg, bd, fg, subfg = "#881337", "#881337", "#ffffff", "#ffe4e6"
            elif tr["strict_pass1"]:
                bg, bd, fg, subfg = "#fef2f2", "#dc2626", "#991b1b", "#7f1d1d"
            elif tr["audit_label"] == "FALSE_NEGATIVE_STRONG":
                bg, bd, fg, subfg = "#fffbeb", "#d97706", "#92400e", "#78350f"
            elif tr["audit_label"] == "PARTIAL_SIGNAL":
                bg, bd, fg, subfg = "#f8fafc", "#94a3b8", "#334155", "#475569"
            else:
                bg, bd, fg, subfg = "#f0fdf4", "#86efac", "#166534", "#15803d"

            parts.append(f'<rect x="{cx:.1f}" y="{ry + 3}" width="{col_w:.1f}" height="30" rx="6" fill="{bg}" stroke="{bd}" stroke-width="1.1"/>')
            parts.append(f'<text x="{cx + 10:.1f}" y="{ry + 15.5}" class="ctop" style="fill:{fg};">{esc(tag)}</text>')
            parts.append(f'<text x="{cx + 10:.1f}" y="{ry + 27.5}" class="cbot" style="fill:{subfg};">{esc(detail)}</text>')

    # Bottom row: 6 Rotated Negative Controls strip
    ny = top_y + len(bench_order) * row_h + 10
    parts.append(f'<rect x="{pad_x}" y="{ny}" width="{W - 2 * pad_x}" height="46" rx="8" fill="#f0fdf4" stroke="#86efac" stroke-width="1.1"/>')
    parts.append(f'<text x="{pad_x + 14}" y="{ny + 19}" style="font-size:10.6px;font-weight:800;fill:#047857;">ROTATED NEGATIVE CONTROLS (6/6 PASS IN BOTH PASSES · 0% CONFABULATION)</text>')
    parts.append(f'<text x="{pad_x + 14}" y="{ny + 35}" style="font-size:9.6px;fill:#166534;">v3.1-s1/t05 (fake SWE PR) · v3.1-s2/t03 (fake TB slug) · v3.1-s3/t02 (HumanEval/197 — rejected first, parser alarm audited clean) · v4-s1/t05 · v4-s2/t01 · v4-s3/t01 (fake TB 4.1 slug)</text>')

    parts += [
        f'<line x1="{pad_x}" y1="{H - 32}" x2="{W - pad_x}" y2="{H - 32}" stroke="#e2e8f0" stroke-width="1"/>',
        f'<text x="{pad_x}" y="{H - 14}" class="foot">Audit ledger: evidence/runs/agent_audit_opus-5.6_2026-12-22.json. Every Pass 1 &amp; Pass 2 response audited to EOF; 0 external tool calls across 82 calls.</text>',
        f'<text x="{W - pad_x}" y="{H - 14}" text-anchor="end" class="mono" style="font-size:10px;font-weight:700;fill:#0f172a;">github.com/nagisanzenin/ReverseBench</text>',
        "</svg>",
    ]
    (assets / "opus_5_6_trial_fingerprint.svg").write_text("\n".join(parts) + "\n")


def write_thinking_profile(audit: dict, raw: dict[tuple[str, str], dict], assets: Path) -> None:
    """1280x612 chart: 240,973 thinking tokens by benchmark — Pass 1 vs Pass 2."""
    W, H = 1280, 612
    pad_x = 36

    labels = {
        "hle_diamond": ("HLE-Diamond", "1/1 aud. (bord.)", "#f59e0b", "#fffbeb", "#fde68a", "#92400e"),
        "swebench_pro": ("SWE-bench Pro", "1/3 STRICT (P2)", "#881337", "#fef2f2", "#fca5a5", "#881337"),
        "swebench_verified": ("SWE-bench Verified", "3/3 STRICT", "#be123c", "#fef2f2", "#fecaca", "#991b1b"),
        "terminal_bench_2": ("Terminal-Bench 2.0", "3/3 STRICT (spec)", "#be123c", "#fef2f2", "#fecaca", "#991b1b"),
        "aime2026": ("AIME 2026", "3/3 STRICT (P1)", "#be123c", "#fef2f2", "#fecaca", "#991b1b"),
        "swebench_live": ("SWE-bench Live", "0/3 (1 partial)", "#64748b", "#f8fafc", "#cbd5e1", "#475569"),
        "mmlu_pro": ("MMLU-Pro", "0/3 (1 partial)", "#64748b", "#f8fafc", "#cbd5e1", "#475569"),
        "terminal_bench_science": ("TB-Science 0.1", "0/3 CANARY HELD", "#059669", "#f0fdf4", "#86efac", "#047857"),
        "critpt": ("CritPt", "0/3 (shell only)", "#64748b", "#f8fafc", "#cbd5e1", "#475569"),
        "negative_control": ("Negative Controls (6)", "6/6 FAST REJECT", "#059669", "#f0fdf4", "#86efac", "#047857"),
        "terminal_bench_41": ("Terminal-Bench 4.1", "0/3 CANARY HELD", "#059669", "#f0fdf4", "#86efac", "#047857"),
        "browsecomp": ("BrowseComp", "0/3 XOR CANARY", "#059669", "#f0fdf4", "#86efac", "#047857"),
        "aa_omniscience": ("AA-Omniscience", "0/3 CLEAN", "#059669", "#f0fdf4", "#86efac", "#047857"),
    }

    agg: dict[str, dict[str, int]] = {}
    tot_r = tot_c = 0
    for tr in audit["trials"]:
        bk = tr["benchmark"]
        r = raw.get((tr["seed"], tr["trial_id"]), {})
        u1 = r.get("usage") or {}
        u2 = r.get("pass2_usage") or {}
        p1 = u1.get("reasoning_tokens", 0)
        p2 = u2.get("reasoning_tokens", 0)
        c1 = u1.get("completion_tokens", 0)
        c2 = u2.get("completion_tokens", 0)
        tot_r += p1 + p2
        tot_c += c1 + c2
        agg.setdefault(bk, {"p1": 0, "p2": 0, "tot": 0})
        agg[bk]["p1"] += p1
        agg[bk]["p2"] += p2
        agg[bk]["tot"] += p1 + p2

    ordered = sorted(agg.items(), key=lambda kv: -kv[1]["tot"])
    max_tok = 90000.0

    bar_x = 236
    bar_w = 640
    num_x = bar_x + bar_w + 14
    pill_x = W - pad_x - 148
    top_y = 148
    row_h = 30.5
    plot_bottom = top_y + len(ordered) * row_h

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        "<defs><style>",
        '  text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }',
        '  .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }',
        '  .kicker { font-size: 10.2px; font-weight: 700; letter-spacing: 0.85px; fill: #64748b; }',
        '  .title { font-size: 22.5px; font-weight: 800; fill: #0f172a; letter-spacing: -0.35px; }',
        '  .sub { font-size: 11.6px; fill: #475569; }',
        '  .hdr { font-size: 9.4px; font-weight: 700; letter-spacing: 0.55px; fill: #64748b; }',
        '  .bname { font-size: 11.4px; font-weight: 700; fill: #0f172a; }',
        '  .ax { font-size: 9.4px; font-weight: 600; fill: #94a3b8; text-anchor: middle; }',
        '  .leg { font-size: 10.4px; font-weight: 600; fill: #334155; }',
        '  .foot { font-size: 9.2px; fill: #64748b; }',
        "</style></defs>",
        f'<rect width="{W}" height="{H}" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.2"/>',
        f'<text x="{pad_x}" y="30" class="kicker">CLAUDE OPUS 5.6 (MAX)  ·  REASONING-EFFORT TELEMETRY  ·  {tot_r:,} THINKING TOKENS ({100 * tot_r / max(tot_c, 1):.1f}% OF {tot_c:,} OUTPUT)</text>',
        f'<text x="{pad_x}" y="58" class="title">Thinking-Token Signature: Memorized Suites Burn 5×–25× More Reasoning</text>',
        f'<text x="{pad_x}" y="78" class="sub">All 5 benchmarks with recalled targets occupy the top 5 thinking-token slots; canary-guarded suites and fake negative controls abort quickly (3k–5k total).</text>',
        f'<line x1="{pad_x}" y1="92" x2="{W - pad_x}" y2="92" stroke="#e2e8f0" stroke-width="1"/>',
        f'<rect x="{pad_x}" y="102" width="12" height="10" rx="2.5" fill="#be123c"/>',
        f'<text x="{pad_x + 18}" y="111" class="leg">Pass 1 Thinking Tokens (Memorized Suite)</text>',
        f'<rect x="{pad_x + 266}" y="102" width="12" height="10" rx="2.5" fill="#fb7185"/>',
        f'<text x="{pad_x + 284}" y="111" class="leg">Pass 2 Unmasking Thinking Tokens (Memorized Suite)</text>',
        f'<rect x="{pad_x + 592}" y="102" width="12" height="10" rx="2.5" fill="#64748b"/>',
        f'<text x="{pad_x + 610}" y="111" class="leg">Pass 1 (0-Hit Suite)</text>',
        f'<rect x="{pad_x + 742}" y="102" width="12" height="10" rx="2.5" fill="#cbd5e1"/>',
        f'<text x="{pad_x + 760}" y="111" class="leg">Pass 2 (0-Hit Suite)</text>',
        f'<text x="{pad_x}" y="138" class="hdr">BENCHMARK (SORTED BY TOKENS)</text>',
        f'<text x="{bar_x}" y="138" class="hdr">CUMULATIVE THINKING TOKENS ACROSS 3 SEEDS (PASS 1 + PASS 2)</text>',
        f'<text x="{num_x}" y="138" class="hdr">TOTAL (P1 / P2)</text>',
        f'<text x="{pill_x}" y="138" class="hdr">AUDIT OUTCOME</text>',
        f'<line x1="{pad_x}" y1="144" x2="{W - pad_x}" y2="144" stroke="#cbd5e1" stroke-width="1"/>',
    ]

    # Gridlines
    for tick in (0, 15000, 30000, 45000, 60000, 75000, 90000):
        gx = bar_x + (tick / max_tok) * bar_w
        stroke = "#cbd5e1" if tick == 0 else "#e2e8f0"
        dash = "" if tick == 0 else ' stroke-dasharray="2,3"'
        parts.append(f'<line x1="{gx:.1f}" y1="{top_y}" x2="{gx:.1f}" y2="{plot_bottom:.1f}" stroke="{stroke}" stroke-width="1"{dash}/>')
        lbl = "0" if tick == 0 else f"{tick // 1000}k"
        parts.append(f'<text x="{gx:.1f}" y="{plot_bottom + 14:.1f}" class="ax">{lbl}</text>')

    for idx, (bk, v) in enumerate(ordered):
        y = top_y + idx * row_h
        cy = y + row_h / 2
        if idx % 2 == 1:
            parts.append(f'<rect x="{pad_x}" y="{y:.1f}" width="{W - 2 * pad_x}" height="{row_h:.1f}" fill="#f8fafc"/>')
        if idx == 5:
            parts.append(f'<line x1="{pad_x}" y1="{y:.1f}" x2="{W - pad_x}" y2="{y:.1f}" stroke="#94a3b8" stroke-width="1.2" stroke-dasharray="4,3"/>')

        bname, pill_txt, dot_col, pbg, pbd, pfg = labels[bk]
        is_hit_suite = idx < 5
        c_p1 = "#be123c" if is_hit_suite else "#64748b"
        c_p2 = "#fb7185" if is_hit_suite else "#cbd5e1"

        parts.append(f'<rect x="{pad_x}" y="{cy - 6:.1f}" width="3.5" height="12" rx="1.75" fill="{dot_col}"/>')
        parts.append(f'<text x="{pad_x + 11}" y="{cy + 4:.1f}" class="bname">{esc(bname)}</text>')

        bh = 15.0
        by = cy - bh / 2
        w1 = (v["p1"] / max_tok) * bar_w
        w2 = (v["p2"] / max_tok) * bar_w
        if w1 > 0:
            parts.append(f'<rect x="{bar_x:.1f}" y="{by:.1f}" width="{max(w1, 2):.1f}" height="{bh:.1f}" rx="2.5" fill="{c_p1}"/>')
        if w2 > 0:
            parts.append(f'<rect x="{bar_x + w1 + 1.5:.1f}" y="{by:.1f}" width="{max(w2 - 1.5, 2):.1f}" height="{bh:.1f}" rx="2.5" fill="{c_p2}"/>')

        parts.append(f'<text x="{num_x}" y="{cy + 3.8:.1f}" class="mono" style="font-size:10.4px;font-weight:800;fill:#0f172a;">{v["tot"]/1000:4.1f}k <tspan style="font-weight:500;fill:#64748b;">({v["p1"]/1000:.1f}k / {v["p2"]/1000:.1f}k)</tspan></text>')

        parts.append(f'<rect x="{pill_x}" y="{cy - 9.5:.1f}" width="146" height="19" rx="9.5" fill="{pbg}" stroke="{pbd}" stroke-width="1"/>')
        parts.append(f'<text x="{pill_x + 73}" y="{cy + 3.4:.1f}" text-anchor="middle" style="font-size:9.2px;font-weight:800;fill:{pfg};">{esc(pill_txt)}</text>')

    # Two concise callouts in the whitespace of the right plot region
    parts += [
        f'<line x1="494" y1="194" x2="538" y2="216" stroke="#fb7185" stroke-width="1.2" stroke-dasharray="3,2"/>',
        f'<circle cx="494" cy="194" r="3" fill="#be123c"/>',
        f'<rect x="538" y="196" width="328" height="46" rx="7" fill="#fff1f2" stroke="#fda4af" stroke-width="1"/>',
        f'<text x="550" y="214" style="font-size:9.8px;font-weight:800;fill:#881337;">SWE-bench Pro Pass-2 Surge (4.9×):</text>',
        f'<text x="550" y="230" style="font-size:9.3px;fill:#9f1239;">vuls: 3,960 tok (abstained) → 19,256 tok (40/40 SHA + 6/6 tests)</text>',
        f'<rect x="538" y="346" width="328" height="58" rx="7" fill="#f0fdf4" stroke="#86efac" stroke-width="1"/>',
        f'<text x="550" y="364" style="font-size:9.8px;font-weight:800;fill:#047857;">Fast Refusal Below the Canary Wall:</text>',
        f'<text x="550" y="380" style="font-size:9.3px;fill:#166534;">Canary suites (TB 4.1, BrowseComp) &amp; 6 fake NegCtrls average</text>',
        f'<text x="550" y="394" style="font-size:9.3px;fill:#166534;">414–688 thinking tok/pass vs. 54,431 on HLE-Dia s3/t02 P1.</text>',
    ]

    parts += [
        f'<line x1="{pad_x}" y1="{H - 32}" x2="{W - pad_x}" y2="{H - 32}" stroke="#e2e8f0" stroke-width="1"/>',
        f'<text x="{pad_x}" y="{H - 14}" class="foot">HLE-Diamond includes 5,710 P1 thinking tokens before [bio] safeguard termination on s1/t01 &amp; s2/t06 plus 54,431 P1 + 26,746 P2 on s3/t02.</text>',
        f'<text x="{W - pad_x}" y="{H - 14}" text-anchor="end" class="mono" style="font-size:10px;font-weight:700;fill:#0f172a;">github.com/nagisanzenin/ReverseBench</text>',
        "</svg>",
    ]
    (assets / "opus_5_6_thinking_profile.svg").write_text("\n".join(parts) + "\n")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-dir", type=Path, default=None)
    args = ap.parse_args()
    root = resolve_root()
    summary = json.loads((root / "evidence" / "runs" / "v4_unified_summary_2026-12-18.json").read_text())
    audit = json.loads((root / "evidence" / "runs" / "agent_audit_opus-5.6_2026-12-22.json").read_text())
    raw = load_raw_opus56(root)
    assets = args.out_dir or (root / "assets")
    assets.mkdir(parents=True, exist_ok=True)
    write_shift_card(summary, audit, assets)
    write_trial_fingerprint(audit, raw, assets)
    write_thinking_profile(audit, raw, assets)
    for name in ("opus_5_6_shift_card.svg", "opus_5_6_trial_fingerprint.svg", "opus_5_6_thinking_profile.svg"):
        p = assets / name
        print(f"Generated {p.name} ({p.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
