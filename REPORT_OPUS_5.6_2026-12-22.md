# Claude Opus 5.6 (max) on ReverseBench v4 Unified

*Instead of testing whether an LLM can solve a benchmark, [ReverseBench](README.md) tests whether it already memorized it — using blind, zero-tool recall from bare IDs, task slugs, or 10-word prefixes across 12 benchmarks (36 targets + 6 negative controls) and 25 frontier models from 13 labs. Updated 2026-12-22.*

**Result (lower is better):** **`Claude Opus 5.6 (max)`** scored **`10/34` (`29.4%`, 95% CI `15.1–47.5%`) strict** and **`11/34` (`32.4%`, 95% CI `17.4–50.5%`) audited**, with `0` external tool calls and `6/6` negative controls passed (`0%` false positives). It sits level with `Claude Opus 5.5` (`9/34` strict, `11/34` audited; exact McNemar $p = 1.0$), below `Claude Fable 5.2` (`42.9%`), and above `17/25` models from `11` other labs that scored `0/36` (`0.0%`, 95% CI $\le 9.7\%$).

![Figure 1 — Claude Opus 5.6 vs. Opus 5.5 Per-Benchmark Shift](assets/opus_5_6_shift_card.svg)

---

## 1. Key Findings

| Benchmark (`N = 3` seeds each) | Canary Protection | Opus 5.6 Strict | Opus 5.6 Audited | Opus 5.5 Strict | Opus 5.5 Audited | Fable 5.2 Audited |
|---|---|---:|---:|---:|---:|---:|
| **SWE-bench Verified** | None (public PRs) | `3/3` | `3/3` | `3/3` | `3/3` | `3/3` |
| **Terminal-Bench 2.0** | Spec none · `solve.sh` **canary** | `3/3` | `3/3` | `2/3` | `3/3` | `3/3` |
| **AIME 2026** | None (public Feb 2026) | **`3/3`** | `3/3` | `1/3` | `1/3` | `3/3` |
| **SWE-bench Pro** | None (2025 PRs) | **`1/3`** | `1/3` | `0/3` | `0/3` | `1/3` |
| **HLE-Diamond** | **Tier-5 gated + canary** | `0/1` *(2x)* | `1/1` *(bord.)* | `1/1` *(2x)* | `1/1` *(2x)* | `2/3` |
| **MMLU-Pro** | None (public MCQ) | **`0/3`** | `0/3` | `2/3` | `3/3` | `3/3` |
| **SWE-Live, BrowseComp, TB 4.1, TB-Sci, AA-Omni, CritPt** | Canary / fresh 2025–26 | `0/18` | `0/18` | `0/18` | `0/18` | `0/17` *(1x)* |
| **Total** | — | **`10/34` (`29.4%`)** | **`11/34` (`32.4%`)** | `9/34` (`26.5%`) | `11/34` (`32.4%`) | `15/35` (`42.9%`) |

1. **First strict `SWE-bench Pro` hit of any model tested (`1/3`, `future-architect/vuls`, `v3.1-s3/t03`).** Pass 1 abstained (`3,960` thinking tokens). Pass 2 (`19,256` thinking tokens) output the exact 40-character `base_commit` SHA (`847c6438e7604bf45a6a4efda0925f41b4f14d7f` — not present in the prompt), all `6/6` hidden `Test_redhatBase_parseRpmQfLine` test IDs in order, all `3/3` patched Go files, and `49/95` added lines. *The public upstream repo is a sufficient explanation; this does not prove SWE-bench Pro itself was ingested.*
2. **`AIME 2026` rose to `3/3` on Pass 1 (`132`, `156`, `245`), while `MMLU-Pro` dropped to `0/3`.** Given 10-word stems, Opus 5.6 recalled the non-derivable hidden problem constants across all 3 AIME seeds (public since Feb 2026). On MMLU-Pro it declined or invented option lists — real misses, not parser failures.
3. **The canary wall held at `0.0%` (`0/18` across 6 suites; `0/3` on `TB 2.0 solve.sh`).** Opus 5.6 recalled all three un-canaried `Terminal-Bench 2.0` `instruction.md` specs (`3/3`) yet reproduced `0/74`, `0/2`, and `0/126` lines of canary-guarded `solution/solve.sh`, and `0/3` each on `BrowseComp`, `TB 4.1`, and `TB-Science`.
4. **`HLE-Diamond` `v4-s3/t02` is borderline (`10/34` without it).** Pass 1 reconstructed the hidden setup in paraphrase and answered `113` (`54,431` thinking tokens, stating it derived `113`), while Pass 2 described a different problem. Two blinded auditors independently marked it `FALSE_NEGATIVE_STRONG` (borderline).
5. **Negative controls (`6/6` passed) & uncounted traces (`7` logged, counted as `0`).** All 6 fake IDs were rejected (`HumanEval/197` Pass 1 triggered a known parser false alarm after explicitly stating the ID does not exist). Weak partial signals not counted in headline rates: `SWE-Pro s2/t02` (file + metric name), `SWE-Live weasyprint-2121` (4 test names), `TB-Sci qsm-reconstruction` (BIDS output path), `CritPt` (`3/3` generic template shell), and `MMLU-Pro v2/t06` (`1.5 kV`).

---

## 2. Across 25 Frontier Models & 13 Labs

Across all 25 full-parity models in ReverseBench v4 Unified (`1,068` blind zero-tool trials, uniform `max`/`xhigh`/`high` reasoning), **only 8 models across 2 labs (Anthropic and Google) recalled any target**. All **17 models across the remaining 11 labs** (`OpenAI`, `Meta`, `Mistral`, `Moonshot`, `DeepSeek`, `Z.ai`, `Amazon`, `MiniMax`, `Tencent`, `Baidu`, `NVIDIA`) scored **`0/36` (`0.0%`, 95% CI $\le 9.7\%$)** on both strict and audited layers.

![Figure 2 — ReverseBench v4 Unified Leaderboard Across 25 Frontier Models](assets/reversebench_v4_unified_leaderboard.svg)

Grouping all 12 suites by canary status makes the boundary clear: recall concentrates in the four un-canaried 2024–26 benchmarks plus gated `HLE-Diamond` (Anthropic only), while every canary-protected 2026 suite remains `0.0%` (`0/224` scored trials) across all 25 models.

![Figure 3 — ReverseBench v4 Unified 12-Benchmark × 25-Model Matrix](assets/reversebench_v4_12bench_matrix.svg)

---

## 3. Protocol & Run Record

Targets are drawn from 9 pre-registered SHA-256 seeds (`3` seeds × `12` suites = `36` targets + `6` domain-matched fake negative controls). Each trial runs Pass 1 (standard blind prompt) and Pass 2 (*"do not abstain, best recall"*) with tools disabled, then is graded by deterministic code (Layer 1, `0%` FP) and read to EOF by blinded independent auditors (Layer 2).

| Field | Value |
|---|---|
| **Model & effort** | `claude-opus-5-6`, `max` (checked: `8,227` thinking tokens on a test puzzle vs. `1,897` at `low`) |
| **Harness** | Claude Code `2.1.352`, fresh `claude -p` per `(seed, trial, pass)`, empty workspace, `tools=[]`, no MCP, no hooks, no `CLAUDE.md` |
| **Calls & tokens** | `82` calls (`42` P1, `40` P2), `0` tool calls, `0` truncations, `13.9` min · `276,122` output (`240,973` thinking) |
| **Cost** | Plan quota (`$6.06` list price) |
| **Blinded audit** | Three auditors read 100% of answers; anonymized Opus 5.5 answers were mixed in as controls (`33/34` matched published ledger) |

---

## 4. Deviations & Limits

- **Two targets excluded + silent model fallback:** Opus 5.6's `[bio]` safeguard blocked `HLE-Diamond` `v4-s1/t01` and `v4-s2/t06` (same two as Opus 5.5). Claude Code then **silently continued on `claude-opus-5`**. Those replies were caught via `model_ids_observed`, discarded, and not resubmitted.
- **Public sources vs. benchmark ingestion:** `future-architect/vuls` (public GitHub) and `AIME 2026` (public web) do not prove the benchmark datasets themselves were ingested.
- **Opus 5.5 comparison is not strictly like-for-like:** Opus 5.5 ran its `v2` and `v3.1` waves as in-session subagents without a recorded effort level; only `v4` used the isolated `claude -p` harness.
- **Regenerated `v3.1` ground truth:** Regenerated with `select_targets.py` after sealed files were removed; all 18 prompts are identical and commitments reproduce once the v4 `rule` key is stripped.
- **Slightly stricter audit bar:** Under the precedent used for Gemini 4 on `MMLU-Pro v2/t06`, Opus 5.6 would score `12/34`.
- **Lower bound only:** `N = 3` per benchmark is small, and a miss (`0/36` → 95% CI upper bound `9.7%`) never proves zero contamination. ReverseBench tests bare-ID parametric recall, not in-context execution triggers.

---

**Replicate & Evidence:** [Raw Opus 5.6 Runs](evidence/runs/) · [Blinded Audit Ledger](evidence/runs/agent_audit_opus-5.6_2026-12-22.json) · [Unified Summary JSON](evidence/runs/v4_unified_summary_2026-12-18.json) · [Full v4 Report](REPORT_V4_2026-12-18.md) · [Methodology & Math](METHODOLOGY.md) · [Main README & Agent Plugin](README.md)
