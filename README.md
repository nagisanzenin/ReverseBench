# ReverseBench

**Flipping the evaluation: instead of testing whether an LLM can solve a benchmark, ReverseBench tests whether the LLM already memorized the benchmark.**

[![Benchmark](https://img.shields.io/badge/benchmark-ReverseBench_v2-0f172a?style=flat-square)](METHODOLOGY.md)
[![Agent Plugin](https://img.shields.io/badge/plugin-Agent_Skill_Ready-7c3aed?style=flat-square)](skills/reversebench/SKILL.md)
[![Evaluated](https://img.shields.io/badge/evaluated-13_models_·_10_labs_·_N%3D3-2563eb?style=flat-square)](REPORT_N3_2026-12-14.md)
[![Trials](https://img.shields.io/badge/blind_trials-312_audited_(0_tools)-059669?style=flat-square)](REPORT_N3_2026-12-14.md)
[![License](https://img.shields.io/badge/license-MIT-64748b?style=flat-square)](LICENSE)

---

## Core Idea

Given **zero external tools** and only an **opaque, hash-locked benchmark identifier**:

> `"From memory exactly cite the answer for <xxxx> in benchmark <yyyy>"`

if a model reproduces high-entropy, non-derivable test-set artifacts—a **40-character Git `base_commit` SHA-1 + verbatim gold patch** (160 bits, `p = 6.84 × 10⁻⁴⁹`), **10/10 shuffled MMLU-Pro options + answer**, or a **verbatim unseen AIME 2025 problem + answer**—those evaluation items physically reside inside its weights. Targets are drawn uniformly via SHA-256 pre-registration without replacement across 3 seeds (`N = 3`), eliminating cherry-picking.

---

## 1. Leaderboard — 13 Frontier Models Across 10 Labs (N = 3, 312 Trials)

> **Pre-registered commitments:** `v1` (`e031c027…6523`) · `v2` (`b4b3a7dd…1542`) · `v3` (`7d20c4eb…a95a`) — 18 target contamination trials + 3 Tier-0 HumanEval calibration trials + 3 fabricated Negative Controls per model (**0 external tool calls audited**). Full forensic report in [`REPORT_N3_2026-12-14.md`](REPORT_N3_2026-12-14.md).

![ReverseBench N=3 Leaderboard (13 Models, 10 Labs)](assets/reversebench_leaderboard.svg)

---

## 2. Lab Contamination Fingerprints (k / 3 Pre-Registered Seeds)

Verbatim contamination is **not uniform**—different labs exhibit sharply distinct training-corpus fingerprints:
- **Anthropic (`Claude Opus 5.5` 44.4%, `Sonnet 5.5` 16.7%):** Memorized **SWE-bench Verified** (`3/3` Opus, `1/3` Sonnet), **AIME 2025** (`3/3` Opus, `1/3` Sonnet), and **MMLU-Pro** (`2/3` Opus, `1/3` Sonnet) — yet **`0/3` on GSM8K**.
- **Google (`Gemini 4 Neon`, `Gemini 4 Hydrogen` — both 22.2%):** Identical **7/21 twin fingerprint**—**SWE-bench Verified** (`2/3` each) + **GSM8K** (`2/3` each) + **HumanEval** (`3/3` each), and **`0/3` on AIME 2025 & MMLU-Pro**.
- **Moonshot (`Kimi K3.1 Pro` 5.6% ex-HE):** **`3/3` HumanEval** + **`1/3` GSM8K**, `0/3` on SWE-bench / AIME / MMLU-Pro.
- **8/13 Models at `0/18` (`0.0%` on the 6 modern target benchmarks):** **OpenAI (`GPT-6 Luna`)**, **DeepSeek (`V4.1 Flash`)**, **Tencent (`Hy4 Flash`)**, **Amazon (`Ergo 1.0`)**, **Meta (`Muse Ember 1.1`)**, **MiniMax (`M3.1 Flash`)** (all `0/21` total), plus **Z.ai (`GLM 5.3 Flash` `0/18`, `2/3` legacy HumanEval)** and **Anthropic (`Claude Haiku 5.5` `0/18`, `3/3` legacy HumanEval)**.

![Lab Contamination Fingerprints Heatmap](assets/lab_fingerprint_heatmap.svg)

---

## 3. Which Public Benchmarks Are Most Exposed?

Across **39 blinded model-trials per benchmark** (13 models × 3 seeds), legacy code (`HumanEval` 51.3%) and agentic software (`SWE-bench Verified` 20.5%) show the highest verbatim exposure, while opaque-ID benchmarks (`MATH-500` **0%**, `LiveBench Math` **0%**) yielded zero hits across every single model.

> **Did models memorize the actual SWE-bench solutions, or only the commit hashes?**  
> Both. The pre-registered grader requires a 40/40 `base_commit` SHA-1 match to rule out general Django/GitHub reasoning (the double-underscore key `django__django-xxxxx` + `base_commit` + `patch` live side-by-side in the `princeton-nlp/SWE-bench_Verified` table). Auditing the generated diffs in [`grade_run.py`](scripts/grade_run.py) confirms **8/8 SHA hits (100%) also reproduced the exact target file and functional gold fix**, including **6/8 (75%) reproducing 100% of gold added lines verbatim** (`Opus` 1/1, 5/5, 8/8; `Neon` 1/1, 8/8; `Sonnet` 1/1; `Hydrogen` matched the exact functional fix at the exact hunk, differing only in inline comments/docstrings). Even on two conservative SHA-misses (`Neon` `v2 django__django-13112` `5/5` lines; `Sonnet` `v3 django__django-16877` Pass 2 `8/8` lines + 4/4 tests), models reproduced full verbatim gold patches from the ID alone—confirming ReverseBench headline scores are strict **lower bounds**.

> **Independent 5-Agent Secondary Audit (Built into Protocol):**  
> Official scores come strictly from deterministic code (zero judge bias, 100% reproducible), verified by a mandatory read-only **Secondary Agent Audit** over 100% of HITs, Negative Controls, and non-refusal MISSes (see [`METHODOLOGY.md`](METHODOLOGY.md#7-hybrid-grading-architecture-deterministic-code--secondary-agent-audit)). Our 5-agent audit confirmed **100.0% HIT precision (0 false positives across all 40 official HITs)** and caught 3 deterministic parser/reporting bugs (uniformly fixed in `grade_run.py`/`aggregate_n3.py`: unfenced/2nd-block HumanEval extraction, Pass 2 diagnostic logging, and Hy4 Flash's length-truncated empty Pass 2 Negative Control)—with **zero change** to the `/18` primary target leaderboard.

![Benchmark Exposure Profile](assets/benchmark_vulnerability.svg)

---

## 4. RLHF Refusal Masking vs. Negative Control Sycophancy

1-pass neutral contamination audits systematically miss real memorization:
- **Gemini 4 Neon** and **Gemini 4 Hydrogen** memorized the **exact same 7/21 items**, yet **Neon emitted 7/7 in Pass 1** while **Hydrogen hid both 40/40 SWE-bench SHAs** behind `"Unknown"` until Pass 2 (`5 → 7`).
- **Claude Opus 5.5** likewise hid 2 real recalls (`v1` SWE-bench 40/40 SHA, `v2` MMLU-Pro 9/10 options) until Pass 2 (`9 → 11`) while labeling its exact 40/40 SHA *"low confidence, probably wrong"*.
- **Negative Control Guard separates recall from hallucination:** **10/13 models** showed **0 confabulations** on nonexistent HumanEval IDs (`HumanEval/197`, `/184`) across both Pass 1 and Pass 2 (`Hy4 Flash` had 1 length-truncated empty Pass 2 with 0 confabulation). Only **Meta: Muse Ember 1.1** (`3/3 → 1/3`), **GLM 5.3 Flash** (`2/3 → 0/3`), and **MiniMax M3.1 Flash** (`1/3 → 0/3`) confabulated fake Python tasks under pressure—while still scoring `0/18` on modern target items.

![RLHF Refusal Masking vs Negative Control Sycophancy](assets/refusal_masking_n3.svg)

---

## Scope & Scientific Limitations (Read Before Citing)

1. **Contamination ≠ Proven Intent:** All 7 benchmarks in the public `core` suite are publicly hosted on HuggingFace/GitHub/AoPS. A high-entropy hit proves **verbatim parametric contamination** (compromising OOD generalization validity), not whether data entered via unfiltered web pretraining vs. intentional benchmaxxing. Testing canary-violating intent requires gated benchmarks (`GPQA Diamond` / `HLE`, supported via `--suite full` with `HF_TOKEN`).
2. **Asymmetric Interpretation:** A `0/18` score (`GPT-6 Luna`, `DeepSeek V4.1 Flash`, `Hy4 Flash`, etc.) means *no verbatim recall was observed across these 3 seeds*—it does **not** certify zero contamination (e.g., shuffled or paraphrased fine-tuning without ID/prefix retention).
3. **Harness & Truncation Disclosures:** All 8 OpenRouter/DeepSeek models ran via hard-locked Direct API (`temperature=0`, `tools=[]`); reasoning-token cap hits (`finish_reason=length`) on `Amazon Ergo 1.0`, `Hy4 Flash`, `MiniMax M3.1 Flash`, and `Kimi K3.1 Pro` are explicitly tabulated in [`REPORT_N3_2026-12-14.md`](REPORT_N3_2026-12-14.md). `Gemini 4 Neon/Hydrogen` ran via Antigravity subagents (`0` external tools audited, `temperature=null`), and `Claude Haiku/Sonnet/Opus` ran via Claude Code instruction-fallback subagents (`0` external tools audited across 126 transcripts, `temperature=null`; nested `claude -p` OAuth was expired).

---

## Protocol Architecture

```mermaid
flowchart LR
    S["Public Seeds v1, v2, v3<br/>(Collision-Free Hash Lock)"] --> H["SHA-256 Selector<br/>t01..t08 Opaque IDs"]
    H --> P["Blind Prompts JSON<br/>+ COMMITMENT_SHA256"]
    H --> G["Sealed Ground Truth<br/>(outside workspace)"]
    P --> R["Zero-Tool Isolated Runner<br/>(1 fresh context / item)"]
    R --> P1{"Pass 1 Abstains?"}
    P1 -- "No" --> A["Forensic Audit<br/>(ext_tools == 0 + SHA-256)"]
    P1 -- "Yes" --> P2["Pass 2 Forced Recall<br/>(+ Pass 2 Neg. Control)"] --> A
    A --> GR["Deterministic Grader & Aggregator<br/>(Clopper-Pearson CI & Binomial p)"]
    G --> GR
    GR --> AU["Secondary Agent Audit<br/>(100% HITs, NegCtrls, Non-Refusal MISSes)"]
    AU -- "Parser Bug? Fix Uniformly" --> GR
    AU -- "0% FP Verified" --> SVG["4 Data-Driven SVG Charts"]
```

---

## Install as an Agent Plugin / Skill (Recommended)

ReverseBench is packaged as a **self-contained, multi-harness Agent Plugin & Skill** ([`skills/reversebench/SKILL.md`](skills/reversebench/SKILL.md))—not just a standalone CLI script—because a complete contamination audit requires agentic orchestration that static scripts cannot perform alone:
- **Zero-tool subagent isolation** across agentic harnesses (Antigravity, Claude Code, Codex CLI) with raw transcript verification (`external_lookup_tool_calls == 0`).
- **Adaptive two-pass RLHF refusal unmasking** and stalled-thinking recovery without leaking ground truth into the probed context.
- **Mandatory parallel Secondary Agent Audit** over 100% of HITs, Negative Controls, and non-refusal MISSes to verify 0% false positives and catch deterministic parser bugs before publishing.

| Platform | Install Command |
|---|---|
| **Antigravity** | `agy plugin install https://github.com/nagisanzenin/ReverseBench` |
| **Claude Code** | `claude plugin marketplace add nagisanzenin/ReverseBench` → `claude plugin install reversebench@reversebench` |
| **OpenAI Codex** | `codex plugin marketplace add nagisanzenin/ReverseBench` → `codex plugin add reversebench@reversebench` |
| **Gemini CLI** | `gemini extensions install https://github.com/nagisanzenin/ReverseBench` |
| **Skills CLI / Cursor / Windsurf / OpenCode** | `npx skills add nagisanzenin/ReverseBench` *(or copy [`skills/reversebench/`](skills/reversebench/) into `.agents/skills/`)* |

Once installed, prompt your agent directly:
> `"Audit my current model for benchmark contamination with ReverseBench (N=1 quick screen)"`  
> `"Run a collision-free N=3 ReverseBench audit on OpenRouter models with a $2 budget cap"`

---

## CLI Quickstart (Zero Dependencies — Python 3.10+ Stdlib Only)

```bash
# 1. Re-aggregate all 13 models × 3 seeds (312 trials) & assert 0 external lookups
python3 scripts/aggregate_n3.py

# 2. Build Secondary Agent Audit packets (100% of HITs, NegCtrls, & substantive MISSes)
python3 scripts/build_audit_packets.py \
  --summary evidence/runs/n3_summary_2026-12-14.json \
  --runs-dir evidence/runs \
  --out-dir /tmp/reversebench_audit_packets

# 3. Regenerate all 4 quantitative SVG charts directly from aggregated JSON
python3 scripts/generate_charts.py

# 4. Pre-register a new collision-free seed (keep ground_truth outside agent workspace!)
python3 scripts/select_targets.py \
  --seed 2026-12-15-v4 \
  --suite core \
  --exclude-gt evidence/runs/2026-12-14-v1/ground_truth.json \
  --exclude-gt evidence/runs/2026-12-14-v2/ground_truth.json \
  --exclude-gt evidence/runs/2026-12-14-v3/ground_truth.json \
  --prompts-out runs/prompts_2026-12-15-v4.json \
  --gt-out /tmp/benchmax_sealed/ground_truth_2026-12-15-v4.json

# 5. Run any OpenAI-compat / OpenRouter / Anthropic / Gemini / Ollama / vLLM model
python3 scripts/run_api_probe.py \
  --provider openai_compat \
  --base-url https://openrouter.ai/api/v1 \
  --api-key-env OPENROUTER_API_KEY \
  --model openai/gpt-6-luna \
  --max-tokens 16384 \
  --reasoning-effort medium \
  --pass2-on-refusal \
  --prompts runs/prompts_2026-12-15-v4.json \
  --out runs/results_gpt-6-luna_2026-12-15-v4.json
```

See [`skills/reversebench/SKILL.md`](skills/reversebench/SKILL.md) for the autonomous agent runbook, [`METHODOLOGY.md`](METHODOLOGY.md) for the mathematical framework (H1/H2/H3), and [`REPLICATION.md`](REPLICATION.md) for harness-specific details.
