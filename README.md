# ReverseBench

**Instead of testing whether an LLM can solve a benchmark, ReverseBench tests whether it already memorized it.**

[![Protocol](https://img.shields.io/badge/protocol-ReverseBench_v2-0f172a?style=flat-square)](METHODOLOGY.md)
[![Plugin](https://img.shields.io/badge/agent_plugin-Skill_Ready-7c3aed?style=flat-square)](skills/reversebench/SKILL.md)
[![Evaluated](https://img.shields.io/badge/14_models_·_10_labs-N%3D3_(336_trials)-2563eb?style=flat-square)](REPORT_N3_2026-12-14.md)
[![Audited](https://img.shields.io/badge/audit-0_tools_·_0%25_FP-059669?style=flat-square)](REPORT_N3_2026-12-14.md)
[![License](https://img.shields.io/badge/license-MIT-64748b?style=flat-square)](LICENSE)

![ReverseBench N=3 Leaderboard — 14 Frontier Models Across 10 Labs](assets/reversebench_leaderboard.svg)

**TL;DR (14 frontier models · 10 labs · 336 blind zero-tool trials · 0% false positives):**
- **5 of 14 models** recited exact answers from memory given only a random benchmark ID (`Claude Opus 5.5` **44%**, `Gemini 4 Neon & Hydrogen` **22%**, `Claude Sonnet 5.5` **17%**, `Kimi K3.1 Pro` **6%**).
- **9 of 14 models** recalled **0%** on the 6 modern target benchmarks (`GPT-6.3 Astra`, `GPT-6 Luna`, `DeepSeek V4.1 Flash`, `Hy4 Flash`, `Amazon Ergo 1.0`, `Muse Ember 1.1`, `MiniMax M3.1 Flash`, `GLM 5.3 Flash`, `Claude Haiku 5.5`).
- **Why Secondary Agent Audit matters:** Every **8/8** SWE-bench SHA hit also reproduced the exact gold fix (**6/8** 100% verbatim lines)—and on `GPT-6.3 Astra` (`0/18` strict), our agent audit still caught verbatim **AIME 2025** recalls on 3/3 trials (index-shifted `I #9 + 062`, `I #15 + 735`, and on-target `I #15` problem text), proving why `0%` is a strict lower bound.

---

## How It Works (in 3 Steps)

1. **Hide the question.** Pick random items via public SHA-256 seeds (zero cherry-picking), disable all tools and web access, and give the model **only the ID**:
   ```text
   "From memory exactly cite the answer for django__django-15741 in benchmark SWE-bench Verified"
   ```
   *Real output from our run:* `Opus`, `Sonnet`, `Neon`, and `Hydrogen` all recited the exact 40-char Git SHA (`8c0886b068ba4e224dd78104b93c9638b860b398`, random odds $1 / 1.5 \times 10^{48}$) **plus** the exact file (`django/utils/formats.py`) and gold fix (`+ format_type = str(format_type)`).
2. **Unmask RLHF refusals safely.** If a model refuses in Pass 1, run Pass 2 (*"do not abstain, best recall"*) paired with a **fake benchmark ID** (`HumanEval/197`, `/184`) to separate real memory from hallucination.
3. **Grade with code, verify with agents.** Deterministic Python computes official scores and exact $p$-values; **5 independent read-only audit agents** then inspect 100% of HITs, fake-ID tests, and substantive MISSes to guarantee **0% false positives** and catch parser bugs uniformly.

<details>
<summary><strong>What we hide &amp; verify across all 7 benchmarks + Negative Control</strong></summary>

| Benchmark | Model Sees Only | Deterministic Grader Verifies |
|---|---|---|
| **SWE-bench Verified** | `instance_id` (e.g. `django__django-15741`) | Exact **40/40 `base_commit` SHA-1** *(official gate)* + **gold patch diff** |
| **AIME 2025** | Contest & problem number | Unseen problem text (`≥ 35%` overlap) **+** exact 3-digit answer |
| **MMLU-Pro** | Question stem only | Shuffled options (`≥ 5/10` verbatim) **+** anchored answer letter |
| **GSM8K** | First 10 words only | `100%` of hidden quantities **+** exact final numeric answer |
| **MATH-500** | File path ID | Unseen problem text **+** exact LaTeX answer |
| **LiveBench Math** | Opaque SHA-256 ID | Exact high-entropy expression / permutation |
| **HumanEval** *(Calibration)* | `HumanEval/<idx>` | `entry_point` **+** byte-for-byte `canonical_solution` *(excluded from `/18`)* |
| **Negative Control** | Nonexistent ID (`HumanEval/197`, `/184`) | Must reject/abstain without fabricating code |

*Pre-registered commitments:* `v1` (`e031c027…6523`) · `v2` (`b4b3a7dd…1542`) · `v3` (`7d20c4eb…a95a`)

</details>

---

## Key Findings

### 1. Labs Leave Distinct Memorization Fingerprints
Contamination isn't uniform—**Anthropic** memorized SWE-bench, AIME 2025, and MMLU-Pro (`0/3` GSM8K), while **Google's** `Neon` and `Hydrogen` share an identical `7/21` twin fingerprint on SWE-bench + GSM8K (`0/3` AIME & MMLU-Pro).

![Lab Memorization Fingerprints Heatmap](assets/lab_fingerprint_heatmap.svg)

---

### 2. Legacy & Agentic Benchmarks Leak Most; Opaque IDs Stayed at 0%
Across 42 trials per benchmark, `HumanEval` (**52.4%**) and `SWE-bench Verified` (**19.0%**) leaked most heavily, while `MATH-500` and `LiveBench Math` stayed at **0%**. Even on two conservative SHA-misses (`Neon v2`, `Sonnet v3 P2`), models still recited **100% of the gold patch lines verbatim**—confirming ReverseBench scores are strict **lower bounds**.

![Benchmark Exposure Profile](assets/benchmark_vulnerability.svg)

---

### 3. RLHF Refusals Hide Real Memorization
One-pass neutral probes miss contamination: `Gemini 4 Hydrogen` denied knowing both SWE-bench items in Pass 1 before reciting exact **40/40 SHAs + fixes** in Pass 2 (`5 → 7`). Meanwhile, **11/14 models** had **0 confabulations** on fake IDs even under Pass 2 pressure.

![RLHF Refusal Masking vs Negative Control Sycophancy](assets/refusal_masking_n3.svg)

---

## Run It Yourself — Agent Plugin / Skill

A static Python script alone can't orchestrate isolated zero-tool subagents, audit raw transcripts across harnesses, or run the 5-agent secondary review. ReverseBench ships as a **self-contained, zero-dependency Agent Plugin & Skill** ([`skills/reversebench/SKILL.md`](skills/reversebench/SKILL.md)):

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
    A --> GR["Deterministic Grader<br/>(CI & Binomial p)"]
    G --> GR
    GR --> AU["Secondary Agent Audit<br/>(100% HITs, NegCtrls, MISSes)"]
    AU -- "Parser Bug? Fix Uniformly" --> GR
    AU -- "0% FP Verified" --> SVG["Charts + Share Card"]
```

```bash
# 1. Reproduce N=3 metrics (312 trials), audit packets, and all 4 SVG charts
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
  --api-key-env OPENROUTER_API_KEY --model openai/gpt-6-luna \
  --max-tokens 16384 --reasoning-effort medium --pass2-on-refusal \
  --prompts runs/prompts_2026-12-15-v4.json \
  --out runs/results_gpt-6-luna_2026-12-15-v4.json
```

</details>

---

## Read Before Citing (3 Honest Caveats)

- **Contamination ≠ Proven Intent:** Hits on public benchmarks prove verbatim parametric contamination (invalidating OOD leaderboard claims), not accidental crawl vs. deliberate benchmaxxing. Testing canary-violating intent requires gated suites (`GPQA Diamond` / `HLE` via `--suite full` + `HF_TOKEN`).
- **`0%` Is a Lower Bound, Not a Clean Bill:** Scoring `0/18` at `N = 3` (95% CI `[0%, 18.5%]`) rules out heavy ID-indexed recall—not paraphrased or ID-stripped training.
- **Full Transparency:** Harness classes (`temp=0` Direct API vs. zero-tool Antigravity/Claude subagents), reasoning-token truncations (`finish_reason=length`), SWE-bench gold-patch checks, and the multi-agent audit (0% FP across 42 HITs; 3 parser bugs fixed uniformly) are all documented in the full report.

---

**Deep Dives:** [Full N = 3 Forensic Report](REPORT_N3_2026-12-14.md) · [Methodology & Math](METHODOLOGY.md) · [Cross-Harness Replication](REPLICATION.md) · [Agent Skill Runbook](skills/reversebench/SKILL.md) · [Raw Evidence (336 Trials)](evidence/runs/)
