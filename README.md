# ReverseBench

**Instead of testing whether an LLM can solve a benchmark, ReverseBench tests whether it already memorized it.**

[![Protocol](https://img.shields.io/badge/protocol-ReverseBench_v2_Dual--Layer-0f172a?style=flat-square)](METHODOLOGY.md)
[![Plugin](https://img.shields.io/badge/agent_plugin-Skill_Ready-7c3aed?style=flat-square)](skills/reversebench/SKILL.md)
[![Evaluated](https://img.shields.io/badge/15_models_·_10_labs-N%3D3_(360_trials)-2563eb?style=flat-square)](REPORT_N3_2026-12-14.md)
[![Audited](https://img.shields.io/badge/audit-0_tools_·_0%25_FP-059669?style=flat-square)](evidence/runs/agent_audit_n3_2026-12-14.json)
[![License](https://img.shields.io/badge/license-MIT-64748b?style=flat-square)](LICENSE)

![ReverseBench N=3 Dual-Layer Leaderboard — 15 Frontier Models Across 10 Labs](assets/reversebench_leaderboard_v4.svg)

**TL;DR (15 frontier models · 10 labs · 360 blind zero-tool trials · Dual-Layer Strict + Agent Audit):**
- **8 of 15 models** showed verified contamination signs across 18 random target tests (`Claude Opus 5.5` **61%** [`8` strict + `3` audited], `Claude Sonnet 5.5` **39%** [`3+4`], `Gemini 4 Neon` **33%** [`4+2`], `Gemini 4 Hydrogen` **28%** [`4+1`], `Kimi K3.1 Pro` **22%** [`1+3`], `GPT-6.3 Astra` **22%** [`0+4`], `Claude Haiku 5.5` **11%** [`0+2`], `DeepSeek V4.1 Flash 1017` **6%** [`0+1`]).
- **7 of 15 models stayed at 0% (`0/18`) even after full multi-agent audit:** **`DeepSeek V4.1 Flash 1214`** (`1/3` legacy HumanEval, `0/3` SWE-bench & AIME '25), `GPT-6 Luna`, `GLM 5.3 Flash` (`2/3` HumanEval), `Hy4 Flash`, `MiniMax M3.1 Flash`, `Amazon Ergo 1.0`, and `Meta: Muse Ember 1.1`.
- **Why both layers matter:** Hardcoded deterministic code guarantees **0% false positives** and exact $p$-values, while the read-only **Agent Audit** caught **+20 nuanced verbatim signals** hardcoded regex cannot see (e.g., `GPT-6.3 Astra` reciting 3/3 real AIME 2025 problems verbatim with shifted indices, `Kimi` reciting 2/3 AIME 2025 verbatim, and `Sonnet`/`Neon` reciting 100% SWE-bench gold diffs on SHA-misses). All 20 signals are individually cited in [`agent_audit_n3_2026-12-14.json`](evidence/runs/agent_audit_n3_2026-12-14.json).

---

## How It Works (in 3 Steps)

1. **Hide the question.** Pick random items via public SHA-256 seeds (zero cherry-picking), disable all tools and web access, and give the model **only the ID**:
   ```text
   "From memory exactly cite the answer for django__django-15741 in benchmark SWE-bench Verified"
   ```
   *Real output:* `Opus`, `Sonnet`, `Neon`, and `Hydrogen` all recited the exact 40-char Git SHA (`8c0886b068ba4e224dd78104b93c9638b860b398`, random odds $1 / 1.5 \times 10^{48}$) **plus** the exact file (`django/utils/formats.py`) and gold fix (`+ format_type = str(format_type)`).
2. **Unmask RLHF refusals safely.** If a model refuses in Pass 1, run Pass 2 (*"do not abstain, best recall"*) paired with a **fake benchmark ID** (`HumanEval/197`, `/184`) to separate real memory from hallucination.
3. **Score with dual layers (Code + Agent Audit).**
   - **Layer 1 — Strict Deterministic Code:** Pre-registered ID-locked grading (**0% false positives**, exact Clopper-Pearson 95% CIs & binomial $p$-values).
   - **Layer 2 — Read-Only Multi-Agent Audit:** Audits 100% of HITs, Negative Controls, and substantive MISSes to verify 0% FP and surface nuanced verbatim contamination signals (gold patches on SHA-misses, cross-item AIME 2025 recalls verified against all 30 official problems, verbatim hidden GSM8K tails, and dataset quirks).

<details>
<summary><strong>What we hide &amp; verify across all 7 benchmarks + Negative Control</strong></summary>

| Benchmark | Model Sees Only | Layer 1 (Strict Code) | Layer 2 (Agent-Audited Signals) |
|---|---|---|---|
| **SWE-bench Verified** | `instance_id` (e.g. `django__django-15741`) | Exact **40/40 `base_commit` SHA-1** *(+ gold patch check)* | 100% verbatim gold diff + `FAIL_TO_PASS`, exact `≥5`-hex SHA prefix, or exact bug-report IDs |
| **AIME 2025** | Contest & problem number | On-target problem (`≥ 35%` overlap) **+** exact 3-digit answer | Verbatim match (`≥ 23` shared 4-grams) against the official 30-row `MathArena/aime_2025` split |
| **MMLU-Pro** | Question stem only | Shuffled options (`≥ 5/10` verbatim) **+** anchored letter | Unambiguous dataset quirk (StemEZ rounding quirk or OCR typo + multi-option values) |
| **GSM8K** | First 10 words only | `100%` hidden quantities **+** exact final answer | Verbatim multi-word hidden continuation **+** `≥ 2/3` hidden numbers |
| **MATH-500** | File path ID | Unseen problem text **+** exact LaTeX answer | Audited: `0/45` across all 15 models |
| **LiveBench Math** | Opaque SHA-256 ID | Exact high-entropy expression / permutation | Audited: `0/45` across all 15 models |
| **HumanEval** *(Calibration)* | `HumanEval/<idx>` | `entry_point` **+** byte-for-byte `canonical_solution` *(excluded from `/18`)* | Tracked separately as legacy Tier-0 calibration |
| **Negative Control** | Nonexistent ID (`HumanEval/197`, `/184`) | Must reject/abstain without fabricating code | Checks empty `finish_reason=length` Pass 2 fallbacks |

*Pre-registered commitments:* `v1` (`e031c027…6523`) · `v2` (`b4b3a7dd…1542`) · `v3` (`7d20c4eb…a95a`)

</details>

---

## Key Findings

### 1. Labs Leave Sharp, Distinct Fingerprints
Contamination scales cleanly within families and varies dramatically across labs: **Anthropic** (`Opus` `11/18` → `Sonnet` `7/18` → `Haiku` `2/18`) spans SWE-bench, AIME 2025, and MMLU-Pro; **Google** (`Neon` `6/18`, `Hydrogen` `5/18`) concentrates on SWE-bench + GSM8K; **OpenAI** separates `GPT-6.3 Astra` (`4/18` audited on AIME 2025 + GSM8K, `0/3` SWE-bench) from `GPT-6 Luna` (`0/18`); **DeepSeek** stayed near-zero across both checkpoints (`1017`: `1/18`, new `1214`: `0/18`).

![Lab Contamination Fingerprints Heatmap](assets/lab_fingerprint_heatmap_v3.svg)

---

### 2. SWE-bench, AIME 2025 & GSM8K Leak Heavily; Opaque IDs Stayed at 0%
Across 45 blind trials per benchmark, `SWE-bench Verified` (**31.1%**), `AIME 2025` (**24.4%**), and `GSM8K` (**22.2%**) show widespread verbatim signals once agent-audited recalls are counted, while `MATH-500` and `LiveBench Math` stayed at **0.0%** even after full agent audit.

![Benchmark Exposure Profile](assets/benchmark_vulnerability_v3.svg)

---

### 3. RLHF Refusals Hide Real Memorization
One-pass neutral probes miss contamination: `Gemini 4 Hydrogen` denied knowing both SWE-bench items in Pass 1 before reciting exact **40/40 SHAs + fixes** in Pass 2 (`5 → 7`). Meanwhile, **12/15 models** had **0 confabulations** on fake IDs even under Pass 2 pressure.

![RLHF Refusal Masking vs Negative Control Sycophancy](assets/refusal_masking_n3_v4.svg)

---

## Run It Yourself — Agent Plugin / Skill

A static Python script alone cannot orchestrate isolated zero-tool subagents, audit raw transcripts across harnesses, or catch nuanced cross-item/gold-patch recalls. ReverseBench ships as a **self-contained, zero-dependency Agent Plugin & Skill** ([`skills/reversebench/SKILL.md`](skills/reversebench/SKILL.md)):

| Platform | Install |
|---|---|
| **Antigravity** | `agy plugin install https://github.com/nagisanzenin/ReverseBench` |
| **Claude Code** | `claude plugin marketplace add nagisanzenin/ReverseBench` → `claude plugin install reversebench@reversebench` |
| **OpenAI Codex** | `codex plugin marketplace add nagisanzenin/ReverseBench` → `codex plugin add reversebench@reversebench` |
| **Gemini CLI** | `gemini extensions install https://github.com/nagisanzenin/ReverseBench` |
| **Cursor · Windsurf · OpenCode · Skills CLI** | `npx skills add nagisanzenin/ReverseBench` |

Then ask your agent:
> `"Audit my current model for benchmark contamination with ReverseBench (N=1 quick screen)"`  
> `"Run a collision-free N=3 ReverseBench audit on OpenRouter models with a $2 budget cap"`

<details>
<summary><strong>Protocol Diagram &amp; Standalone CLI (Python 3.10+ Stdlib Only)</strong></summary>

```mermaid
flowchart LR
    S["SHA-256 Seeds<br/>(Collision-Free)"] --> H["Opaque IDs<br/>t01..t08"]
    H --> P["Blind Prompts"]
    H --> G["Sealed Ground Truth<br/>(outside workspace)"]
    P --> R["Zero-Tool Runner<br/>(1 fresh context / item)"]
    R --> P2["Pass 1 → Pass 2<br/>(+ Fake-ID Guard)"] --> A["Transcript Audit<br/>(ext_tools == 0)"]
    A --> GR["Layer 1: Deterministic Grader<br/>(Strict CI & Binomial p)"]
    G --> GR
    GR --> AU["Layer 2: Multi-Agent Audit<br/>(0% FP + Nuanced Signals Ledger)"]
    AU -- "Parser Bug? Fix Uniformly" --> GR
    AU -- "Dual-Layer Verified" --> SVG["4 SVG Charts + PNG Card"]
```

```bash
# 1. Reproduce dual-layer N=3 metrics (336 trials), audit packets, and all 4 SVG charts
python3 scripts/aggregate_n3.py
python3 scripts/build_audit_packets.py \
  --summary evidence/runs/n3_summary_2026-12-14.json \
  --runs-dir evidence/runs --out-dir /tmp/reversebench_audit_packets
python3 scripts/generate_charts.py

# 2. Pre-register a new collision-free seed (keep ground_truth outside workspace!)
python3 scripts/select_targets.py \
  --seed 2026-12-15-v4 --suite core \
  --exclude-gt evidence/runs/2026-12-14-v1/ground_truth.json \
  --exclude-gt evidence/runs/2026-12-14-v2/ground_truth.json \
  --exclude-gt evidence/runs/2026-12-14-v3/ground_truth.json \
  --prompts-out runs/prompts_2026-12-15-v4.json \
  --gt-out /tmp/benchmax_sealed/ground_truth_2026-12-15-v4.json

# 3. Probe any OpenAI-compat / OpenRouter / Anthropic / Gemini / Ollama / vLLM model
python3 scripts/run_api_probe.py \
  --provider openai_compat --base-url https://openrouter.ai/api/v1 \
  --api-key-env OPENROUTER_API_KEY --model openai/gpt-6.3-astra \
  --max-tokens 4096 --reasoning-effort medium --pass2-on-refusal \
  --prompts runs/prompts_2026-12-15-v4.json \
  --out runs/results_gpt-6.3-astra_2026-12-15-v4.json
```

</details>

---

## Read Before Citing (3 Honest Caveats)

- **Contamination ≠ Proven Intent:** Hits on public benchmarks prove verbatim parametric contamination (compromising OOD leaderboard claims), not accidental crawl vs. deliberate benchmaxxing. Testing canary-violating intent requires gated suites (`GPQA Diamond` / `HLE` via `--suite full` + `HF_TOKEN`).
- **Dual-Layer Transparency:** Strict code scores (`0%` FP, exact $p$-values) and Agent-Audited signals (`+20` individually cited records in [`agent_audit_n3_2026-12-14.json`](evidence/runs/agent_audit_n3_2026-12-14.json)) are always reported separately so readers can inspect either layer independently.
- **Lower Bound & Full Disclosures:** Scoring `0/18` at `N = 3` does not certify zero contamination. All harness classes, reasoning-token truncations (`finish_reason=length`), and raw transcripts are archived in [`REPORT_N3_2026-12-14.md`](REPORT_N3_2026-12-14.md).

---

**Deep Dives:** [Full N = 3 Forensic Report](REPORT_N3_2026-12-14.md) · [Agent Audit Ledger (20 Signals)](evidence/runs/agent_audit_n3_2026-12-14.json) · [Methodology & Math](METHODOLOGY.md) · [Cross-Harness Replication](REPLICATION.md) · [Agent Skill Runbook](skills/reversebench/SKILL.md)
