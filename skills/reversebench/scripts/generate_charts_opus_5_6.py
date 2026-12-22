#!/usr/bin/env python3
"""Generate clean, publication-grade Figure 1 for Claude Opus 5.6 (max) on ReverseBench v4 Unified.

Reads directly from evidence/runs/v4_unified_summary_2026-12-18.json and produces a single
calm, Tufte-style scientific comparison chart:
  - assets/opus_5_6_shift_card.svg (1040x480)
"""

from __future__ import annotations

import argparse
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


def fmt_score(cell: dict) -> str:
    st, au, sc = cell["strict"], cell["audited"], cell["scored"]
    tr = au - st
    if tr > 0 and st > 0:
        return f"{st}+{tr}/{sc}"
    if tr > 0:
        return f"0+{tr}/{sc}"
    return f"{st}/{sc}"


def write_shift_figure(summary: dict, assets: Path) -> None:
    """1040x480 calm, single-panel scientific figure comparing Opus 5.5 vs Opus 5.6."""
    W, H = 1040, 480
    by_slug = {m["slug"]: m for m in summary["models"]}
    m56 = by_slug["claude-opus-5.6"]
    m55 = by_slug["claude-opus"]

    rows = [
        ("SWE-bench Verified", "Public 2012–23 PRs", m55["per_benchmark"]["swebench_verified"], m56["per_benchmark"]["swebench_verified"], "unchanged (40/40 SHAs + diffs)", "#64748b"),
        ("Terminal-Bench 2.0", "Un-canaried spec only", m55["per_benchmark"]["terminal_bench_2"], m56["per_benchmark"]["terminal_bench_2"], "+1 strict · 0/3 canary solve.sh", "#991b1b"),
        ("AIME 2026", "Public Feb 2026 exam", m55["per_benchmark"]["aime2026"], m56["per_benchmark"]["aime2026"], "+2 on Pass 1 (132, 156, 245)", "#991b1b"),
        ("SWE-bench Pro", "2025 multi-lang PRs", m55["per_benchmark"]["swebench_pro"], m56["per_benchmark"]["swebench_pro"], "first strict hit (vuls 40/40 SHA)", "#991b1b"),
        ("HLE-Diamond", "Gated canary · 2 [bio] excl.", m55["per_benchmark"]["hle_diamond"], m56["per_benchmark"]["hle_diamond"], "borderline paraphrase (113)", "#b45309"),
        ("MMLU-Pro", "Public 10-option MCQ", m55["per_benchmark"]["mmlu_pro"], m56["per_benchmark"]["mmlu_pro"], "dropped from 3/3 to 0/3", "#047857"),
        ("6 Canary / Fresh Suites", "Live, BrowseC, TB4.1, Sci, Omni, CritPt", {"strict": 0, "audited": 0, "scored": 18}, {"strict": 0, "audited": 0, "scored": 18}, "0/18 · canary wall held", "#047857"),
    ]

    pad_x = 34
    bar_x = 248
    bar_w = 340
    col_55_x = 618
    col_56_x = 696
    col_note_x = 774

    top_y = 132
    row_h = 41
    plot_bottom = top_y + len(rows) * row_h

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        "<defs><style>",
        '  text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }',
        '  .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }',
        '  .kicker { font-size: 9.8px; font-weight: 700; letter-spacing: 0.75px; fill: #64748b; }',
        '  .title { font-size: 19px; font-weight: 800; fill: #0f172a; letter-spacing: -0.3px; }',
        '  .sub { font-size: 11.4px; fill: #475569; }',
        '  .hdr { font-size: 9.2px; font-weight: 700; letter-spacing: 0.55px; fill: #64748b; }',
        '  .bname { font-size: 11.8px; font-weight: 700; fill: #0f172a; }',
        '  .bsub { font-size: 9.2px; fill: #64748b; }',
        '  .ax { font-size: 9.4px; font-weight: 600; fill: #94a3b8; text-anchor: middle; }',
        '  .leg { font-size: 10.4px; font-weight: 600; fill: #334155; }',
        '  .note { font-size: 10.4px; font-weight: 600; }',
        '  .foot { font-size: 9.6px; fill: #475569; }',
        "</style></defs>",
        f'<rect width="{W}" height="{H}" rx="10" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.2"/>',
        f'<text x="{pad_x}" y="29" class="kicker">FIGURE 1  ·  CLAUDE OPUS 5.6 (MAX) VS. OPUS 5.5  ·  BLIND ZERO-TOOL RECALL (LOWER IS BETTER)</text>',
        f'<text x="{pad_x}" y="54" class="title">Same Headline Rate (32.4% Audited), Different Benchmark Profile</text>',
        f'<text x="{pad_x}" y="73" class="sub">Opus 5.6 scores 10/34 strict (29.4%, 95% CI 15.1–47.5%) vs. Opus 5.5 at 9/34 (26.5%; exact McNemar p = 1.00).</text>',
        # Minimal inline legend
        f'<rect x="{pad_x}" y="89" width="12" height="8" rx="2" fill="#be123c"/>',
        f'<text x="{pad_x + 18}" y="96.5" class="leg">Opus 5.6 strict</text>',
        f'<rect x="{pad_x + 122}" y="89" width="12" height="8" rx="2" fill="#d97706"/>',
        f'<text x="{pad_x + 140}" y="96.5" class="leg">Opus 5.6 audited (+)</text>',
        f'<rect x="{pad_x + 278}" y="89" width="12" height="8" rx="2" fill="#94a3b8"/>',
        f'<text x="{pad_x + 296}" y="96.5" class="leg">Opus 5.5 strict</text>',
        f'<rect x="{pad_x + 402}" y="89" width="12" height="8" rx="2" fill="#cbd5e1"/>',
        f'<text x="{pad_x + 420}" y="96.5" class="leg">Opus 5.5 audited (+)</text>',
        f'<circle cx="{pad_x + 560}" cy="93" r="3.6" fill="#059669"/>',
        f'<text x="{pad_x + 570}" y="96.5" class="leg">0% detected</text>',
        # Table headers
        f'<text x="{pad_x}" y="121" class="hdr">BENCHMARK</text>',
        f'<text x="{bar_x}" y="121" class="hdr">RECALL RATE (0% – 100%)</text>',
        f'<text x="{col_55_x}" y="121" class="hdr">OPUS 5.5</text>',
        f'<text x="{col_56_x}" y="121" class="hdr">OPUS 5.6</text>',
        f'<text x="{col_note_x}" y="121" class="hdr">SHIFT / FINDING</text>',
        f'<line x1="{pad_x}" y1="127" x2="{W - pad_x}" y2="127" stroke="#cbd5e1" stroke-width="1"/>',
    ]

    # Subtle vertical gridlines
    for pct, lbl in [(0.0, "0%"), (33.333, "33%"), (66.667, "67%"), (100.0, "100%")]:
        gx = bar_x + (pct / 100.0) * bar_w
        stroke = "#cbd5e1" if pct == 0 else "#e2e8f0"
        dash = "" if pct == 0 else ' stroke-dasharray="2,3"'
        parts.append(f'<line x1="{gx:.1f}" y1="{top_y}" x2="{gx:.1f}" y2="{plot_bottom:.1f}" stroke="{stroke}" stroke-width="1"{dash}/>')
        parts.append(f'<text x="{gx:.1f}" y="{plot_bottom + 15:.1f}" class="ax">{lbl}</text>')

    for idx, (name, sub, c55, c56, note, ncol) in enumerate(rows):
        y = top_y + idx * row_h
        if idx == 6:
            parts.append(f'<line x1="{pad_x}" y1="{y}" x2="{W - pad_x}" y2="{y}" stroke="#cbd5e1" stroke-width="1" stroke-dasharray="4,3"/>')
        elif idx > 0:
            parts.append(f'<line x1="{pad_x}" y1="{y}" x2="{W - pad_x}" y2="{y}" stroke="#f1f5f9" stroke-width="1"/>')

        parts.append(f'<text x="{pad_x}" y="{y + 17}" class="bname">{esc(name)}</text>')
        parts.append(f'<text x="{pad_x}" y="{y + 31}" class="bsub">{esc(sub)}</text>')

        # Opus 5.6 upper bar (height 10)
        sc56 = max(c56["scored"], 1)
        st56, tr56 = c56["strict"], c56["audited"] - c56["strict"]
        by56 = y + 9
        cx = bar_x
        if st56 > 0:
            w1 = (st56 / sc56) * bar_w
            parts.append(f'<rect x="{cx:.1f}" y="{by56}" width="{w1:.1f}" height="10" rx="2.5" fill="#be123c"/>')
            cx += w1
        if tr56 > 0:
            w2 = (tr56 / sc56) * bar_w
            gap = 1.5 if st56 > 0 else 0.0
            parts.append(f'<rect x="{cx + gap:.1f}" y="{by56}" width="{max(w2 - gap, 6):.1f}" height="10" rx="2.5" fill="#d97706"/>')
        if st56 + tr56 == 0:
            parts.append(f'<circle cx="{bar_x + 5}" cy="{by56 + 5}" r="3.4" fill="#059669"/>')

        # Opus 5.5 lower bar (height 7)
        sc55 = max(c55["scored"], 1)
        st55, tr55 = c55["strict"], c55["audited"] - c55["strict"]
        by55 = y + 23
        cx = bar_x
        if st55 > 0:
            w1 = (st55 / sc55) * bar_w
            parts.append(f'<rect x="{cx:.1f}" y="{by55}" width="{w1:.1f}" height="7" rx="2" fill="#94a3b8"/>')
            cx += w1
        if tr55 > 0:
            w2 = (tr55 / sc55) * bar_w
            gap = 1.5 if st55 > 0 else 0.0
            parts.append(f'<rect x="{cx + gap:.1f}" y="{by55}" width="{max(w2 - gap, 6):.1f}" height="7" rx="2" fill="#cbd5e1"/>')
        if st55 + tr55 == 0:
            parts.append(f'<circle cx="{bar_x + 5}" cy="{by55 + 3.5}" r="2.6" fill="#cbd5e1"/>')

        # Clean tabular scores
        s55 = fmt_score(c55)
        s56 = fmt_score(c56)
        c56_col = "#991b1b" if st56 > 0 else ("#b45309" if tr56 > 0 else "#047857")
        parts.append(f'<text x="{col_55_x}" y="{y + 24}" class="mono" style="font-size:11px;font-weight:600;fill:#64748b;">{esc(s55)}</text>')
        parts.append(f'<text x="{col_56_x}" y="{y + 24}" class="mono" style="font-size:11.4px;font-weight:800;fill:{c56_col};">{esc(s56)}</text>')
        parts.append(f'<text x="{col_note_x}" y="{y + 24}" class="note" style="fill:{ncol};">{esc(note)}</text>')

    parts += [
        f'<line x1="{pad_x}" y1="{H - 34}" x2="{W - pad_x}" y2="{H - 34}" stroke="#e2e8f0" stroke-width="1"/>',
        f'<text x="{pad_x}" y="{H - 14}" class="foot">Zero tools · 6/6 negative controls passed · 3 blinded auditors (33/34 agreement on mixed Opus 5.5 controls). Public upstream repos may explain SWE-Pro &amp; AIME.</text>',
        f'<text x="{W - pad_x}" y="{H - 14}" text-anchor="end" class="mono" style="font-size:9.8px;font-weight:700;fill:#0f172a;">ReverseBench</text>',
        "</svg>",
    ]
    (assets / "opus_5_6_shift_card.svg").write_text("\n".join(parts) + "\n")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-dir", type=Path, default=None)
    args = ap.parse_args()
    root = resolve_root()
    summary = json.loads((root / "evidence" / "runs" / "v4_unified_summary_2026-12-18.json").read_text())
    assets = args.out_dir or (root / "assets")
    assets.mkdir(parents=True, exist_ok=True)
    write_shift_figure(summary, assets)
    p = assets / "opus_5_6_shift_card.svg"
    print(f"Generated {p.name} ({p.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
