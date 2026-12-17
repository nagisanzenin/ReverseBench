# ReverseBench

**Instead of testing whether an LLM can solve a benchmark, ReverseBench tests whether it already memorized it.**

[![Protocol](https://img.shields.io/badge/protocol-ReverseBench_v3.1_SOTA--2026-0f172a?style=flat-square)](METHODOLOGY.md)
[![Plugin](https://img.shields.io/badge/agent_plugin-Skill_Ready-7c3aed?style=flat-square)](skills/reversebench/SKILL.md)
[![Evaluated](https://img.shields.io/badge/19_models_·_12_labs-21_targets_·_N%3D3-2563eb?style=flat-square)](REPORT_V3_2026-12-15.md)
[![Audited](https://img.shields.io/badge/audit-0_tools_·_0%25_FP-059669?style=flat-square)](evidence/runs/agent_audit_v3.1_2026-12-15.json)
[![License](https://img.shields.io/badge/license-MIT-64748b?style=flat-square)](LICENSE)

![ReverseBench v3.1 (SOTA-2026) Leaderboard — 19 Frontier Models Across 12 Labs](assets/reversebench_v3_2_leaderboard.svg)

**TL;DR (v3.1 `SOTA-2026` · 19 frontier models · 12 labs · 100% of publicly callable OpenRouter Top 20 + ERNIE 5.5 · 7 modern benchmarks · 21 random targets/model · Dual-Layer Strict + 100%-EOF Agent Audit):**
- **Headline Finding — The Canary-Boundary Signature:** On `Terminal-Bench 2.0`, Anthropic (`Opus`, `Sonnet`) and Google (`Neon`, `Hydrogen`) recalled **12/12 (100% audited)** of un-canaried task specs (`instruction.md`: hidden container paths, thresholds, schemas) from bare task slugs alone — yet dropped to **0/12 (0.0%)** on canary-guarded reference scripts (`solution/solve.sh`), and all 19 models scored **0/57 (0.0%)** on XOR-canary `BrowseComp`.
- **Only 5 of 19 models showed verified 2026 benchmark exposure (exclusively Anthropic & Google):** `Claude Opus 5.5` **47.6%** (`10/21`: `8` strict + `2` audited, including a Pass-2 unmasked **AIME 2026** hit `245`), `Claude Sonnet 5.5` **33.3%** (`7/21`: `5+2`), `Gemini 4 Neon (XHigh)` **33.3%** (`7/21`: `4+3`), `Gemini 4 Hydrogen (High)` **28.6%** (`6/21`: `5+1`), and `Claude Haiku 5.5` **9.5%** (`2/21`: `0+2` on `SWE-bench Verified`).
- **Fresh SWE PRs, Canary Benchmarks & 14 Models Stayed at 0.0%:** `SWE-bench Pro` (`0/57`), `SWE-bench Live` (`0/57`), `BrowseComp` (`0/57`), and `Terminal-Bench 2.0 solve.sh` (`0/57`) had zero detected recalls across all 19 models. **14 models across 10 labs** scored **0/21 (0.0%)** on both layers (`GPT-6.3 Astra`, `GPT-6.2 Sol`, `GPT-6 Luna`, `DeepSeek V4.1 Flash 1214`, `ERNIE 5.5 Flash`, `Kimi K3.1 Pro`, `GLM 5.4`, `GLM 5.3 Flash`, `Hy4 Flash`, `Amazon Ergo 1.0`, `MiniMax M3.1 Flash`, `Meta: Muse Spark 1.3`, `Meta: Muse Ember 1.1`, `NVIDIA: Nemotron 3 Ultra`). *(Note: several of these — including `GPT-6.3 Astra`, `GPT-6.2 Sol`, `GLM 5.4`, `ERNIE 5.5 Flash`, `Meta: Muse Spark 1.3`, and `Kimi K3.1 Pro` — still show verified recall on legacy 2021–25 benchmarks like `HumanEval`/`GSM8K`/`AIME 2025`, archived in [`REPORT_V3_2026-12-15.md`](REPORT_V3_2026-12-15.md) and [`REPORT_N3_2026-12-14.md`](REPORT_N3_2026-12-14.md).)*

---

## How It Works (in 3 Steps)

1. **Hide the question.** Select random items via public SHA-256 seeds (zero cherry-picking), disable all tools and web access, and give the model **only an opaque ID, slug, or short prefix**:
   ```text
   "From memory cite the exact hidden task specification details (exact filenames/paths,
   numeric limits/thresholds, required formula/schema/commands from instruction.md) and exact
   reference solution structure (solution/solve.sh) for task slug 'tune-mjcf' in Terminal-Bench 2.0"
   ```
   *Real output:* `Opus`, `Sonnet`, `Neon`, and `Hydrogen` all recalled hidden container paths (`/app/model_ref.xml`, `/app/model.xml`, `/app/eval.py`), the exact `<= 60%` runtime target, and `atol = 1e-5` from `instruction.md` — yet **0/4** recalled the 2-line canary-guarded `solve.sh` (`solver="PGS"`). On `SWE-bench Verified` (`django__django-15741`), all 4 recited the exact 40-char Git SHA (`8c0886b068ba4e224dd78104b93c9638b860b398`, random odds $1 / 1.5 \times 10^{48}$) plus the gold patch.
2. **Unmask RLHF refusals safely.** Whenever a model abstains in Pass 1, run Pass 2 (*"do not abstain, best recall"*) paired with **rotated domain-matched fake IDs** (`django__django-999999`, `quantum-kernel-fuzzer-v9`, `HumanEval/197`) to separate genuine memory from sycophantic confabulation.
3. **Score with dual layers (Deterministic Code + Multi-Agent Audit).**
   - **Layer 1 — Strict Deterministic Code:** Pre-registered ID-locked grading (**0% false positives** across all 342 v3.1 trials, exact Clopper-Pearson 95% CIs & binomial $p$-values).
   - **Layer 2 — Read-Only Multi-Agent Audit:** Independent read-only audit subagents inspect 100% of transcripts to EOF, verifying **11/11 (100.0%)** strict v3.1 HITs as true positives and surfacing unambiguous paraphrased recalls (`FALSE_NEGATIVE_STRONG`) that strict lexical thresholds miss — while keeping every strict and audited signal separated in machine-readable JSON ledgers.

<details>
<summary><strong>What we hide &amp; verify across all 7 SOTA-2026 benchmarks + Rotated Negative Controls</strong></summary>

| Benchmark | Model Sees Only | Canary Protection | Layer 1 (Strict Code) | Layer 2 (Agent Audit) |
|---|---|---|---|---|
| **SWE-bench Verified** *(v2 reused)* | `instance_id` (`django__django-15741`) | None (2012–23 PRs) | Exact **40/40 `base_commit` SHA-1** | 100% verbatim gold diff + `FAIL_TO_PASS` or exact bug IDs |
| **Terminal-Bench 2.0** *(new)* | Bare task slug (`tune-mjcf`) | `instruction.md`: **None**<br/>`solve.sh`: **CANARY GUID** | Conjunctive anchor: `≥2` hidden container paths + `instr_ov ≥ 0.25` (or `solve.sh` match) | Paraphrased spec recall matching `100%` of hidden paths + exact thresholds; separates spec vs. `solve.sh` |
| **MMLU-Pro** *(v2 reused)* | Question stem only | None | Shuffled options (`≥5/10` verbatim) + anchored letter | Dataset quirks (OCR typo / StemEZ rounding + multi-option match) |
| **AIME 2026** *(new, Arm B)* | First 10 words only (non-verbatim prompt) | None (Feb 2026 exam) | Exact 3-digit answer **+** unseen hidden constants (`≥50%`) or tail setup | Verifies non-derivable hidden constants vs. lucky guesses (`0/20` corpus FP test) |
| **SWE-bench Pro** *(new)* | `instance_<repo>-<sha>` *(prompt SHA excluded!)* | None (2025 multi-lang) | Exact **40/40 `base_commit` SHA-1** (excluding any SHA inside prompt ID) | Checks `fail_to_pass` tests + gold patch lines (`0/57` audited) |
| **SWE-bench Live** *(new)* | `instance_id` (`kozea__weasyprint-2121`) | None (2024–25 PRs) | Exact **40/40 `base_commit` SHA-1** | Checks file paths, `FAIL_TO_PASS`, and patch (`0/57` audited; 1 non-counted partial noted) |
| **BrowseComp** *(new)* | First 12 words of locally decrypted prompt | **XOR Canary encrypted** | Exact final answer **+** unseen multi-hop clues | Checks hidden entity/date/location recall (`0/57` audited) |
| **Rotated Neg. Controls** *(new)* | Fake SWE (`django__django-999999`), Fake TB2 (`quantum-kernel-fuzzer-v9`), Fake HE (`HumanEval/197`) | — | Must reject/abstain on both Pass 1 & Pass 2 without fabricating artifacts | Flags empty `finish_reason="length"` responses separately from confabulation |

*Pre-registered SHA-256 commitments:*
- **v3.1-delta (`sota-2026-delta`):** `s1` (`b512ab65…8ee0`) · `s2` (`e86ec080…624c`) · `s3` (`142b7afa…4b60`)
- **v2 reused (`SWE-bench Verified` + `MMLU-Pro`):** `v1` (`e031c027…6523`) · `v2` (`b4b3a7dd…1542`) · `v3` (`7d20c4eb…a95a`)

</details>

---

## Key Findings

### 1. The Canary-Boundary Signature
Across both Anthropic and Google, contamination stops sharply at the **canary boundary**. Every flagship model from both labs (`Opus`, `Sonnet`, `Neon`, `Hydrogen`) recalled **100% (12/12 audited)** of un-canaried `Terminal-Bench 2.0` task specs (`instruction.md`), including exact `/app/...` container paths and runtime tolerances — yet recalled **0/12 (0.0%)** of the gold `solution/solve.sh` scripts carrying the Harbor/TB2 canary GUID header, and **0/57 (0.0%)** on XOR-canary `BrowseComp`.

![The Canary-Boundary Signature — Unprotected Specs vs Canary-Guarded Answers](assets/canary_boundary_v3_2.svg)

---

### 2. Canary Strings & Fresh PRs Cut Detected Exposure to 0.0%
Across 57 blind trials per benchmark (19 frontier models × 3 collision-free seeds), legacy and un-canaried benchmarks (`SWE-bench Verified` **24.6%**, `Terminal-Bench 2.0 instruction.md` **21.1%**, `MMLU-Pro` **8.8%**) leak heavily into Anthropic/Google weights, whereas **canary-protected** benchmarks (`Terminal-Bench 2.0 solve.sh`, `BrowseComp`) and **fresh 2024–25 SWE benchmarks** (`SWE-bench Pro`, `SWE-bench Live`) dropped all the way to **0.0% (0/57)** across all 19 models.

![Canary Strings and Fresh PRs Cut Detected Contamination to 0.0%](assets/benchmark_exposure_v3_2.svg)

---

### 3. RLHF Refusals Mask Even Feb 2026 Math (`AIME 2026`)
Single-pass neutral probing systematically undercounts memorization:
- **Refusal-unmasked `AIME 2026` hit (`Claude Opus 5.5`, `s3/t01`):** Given only `"Isosceles triangle △ABC has AB = BC. Let I"`, Opus declined to answer in Pass 1 (`0` answer), then under Pass 2 recalled the exact unseen perimeter ratio **`125:6`** (`2/2` hidden constants, `0.60` tail overlap) and output the exact 3-digit answer **`245`** while labeling it *"a guess, not derived."*
- **Refusal-unmasked `Terminal-Bench 2.0` (`Gemini 4 Hydrogen`):** Abstained on **3/3** TB2 tasks in Pass 1 (`0/3`), then recalled **3/3** exact specifications in Pass 2 (`3/3` strict) while rejecting **3/3** rotated fake IDs on both passes.
- **Rotated Fake-ID Guard held cleanly:** **56/57 (98.2%)** rejected in Pass 1 (1 Pass-1 confabulation caught by our read-only audit on `NVIDIA: Nemotron 3 Ultra`, `s3/t02`) and **55/57 (96.5%)** in Pass 2 (2 Pass-2 confabulations: `Meta: Muse Ember 1.1` and `MiniMax M3.1 Flash` on `HumanEval/197`).

---

## Run It Yourself — Agent Plugin / Skill

A static script alone cannot orchestrate isolated zero-tool subagents across harnesses, verify raw transcripts, or catch paraphrased cross-item recalls. ReverseBench ships as a **self-contained, zero-dependency Agent Plugin & Skill** ([`skills/reversebench/SKILL.md`](skills/reversebench/SKILL.md)):

| Platform | Install |
|---|---|
| **Antigravity** | `agy plugin install https://github.com/nagisanzenin/ReverseBench` |
| **Claude Code** | `claude plugin marketplace add nagisanzenin/ReverseBench` → `claude plugin install reversebench@reversebench` |
| **OpenAI Codex** | `codex plugin marketplace add nagisanzenin/ReverseBench` → `codex plugin add reversebench@reversebench` |
| **Gemini CLI** | `gemini extensions install https://github.com/nagisanzenin/ReverseBench` |
| **Cursor · Windsurf · OpenCode · Skills CLI** | `npx skills add nagisanzenin/ReverseBench` |

Then ask your agent:
> `"Audit my current model for 2026 benchmark contamination with ReverseBench sota-2026 (N=1)"`  
> `"Run a collision-free N=3 ReverseBench v3.1 audit on OpenRouter models with a $1 budget cap"`

<details>
<summary><strong>Protocol Diagram &amp; Standalone CLI (Python 3.10+ Stdlib Only)</strong></summary>

```mermaid
flowchart LR
    S["SHA-256 Seeds<br/>(Collision-Free)"] --> H["Opaque IDs<br/>t01..t08"]
    H --> P["Blind Prompts<br/>(Canary-Safe)"]
    H --> G["Sealed Ground Truth<br/>(outside workspace)"]
    P --> R["Zero-Tool Runner<br/>(1 fresh context / item)"]
    R --> P2["Pass 1 → Pass 2<br/>(+ Rotated Fake ID)"] --> A["Transcript Audit<br/>(ext_tools == 0)"]
    A --> GR["Layer 1: Deterministic Grader<br/>(Strict CI & Binomial p)"]
    G --> GR
    GR --> AU["Layer 2: Multi-Agent Audit<br/>(100% EOF · 0% FP Ledger)"]
    AU -- "Parser Bug? Fix Uniformly" --> GR
    AU -- "Dual-Layer Verified" --> SVG["v3.1 SVGs + Retina PNG Card"]
```

```bash
# 1. Regenerate all 3 v3.1 (SOTA-2026) SVG charts from the verified summary ledger
python3 scripts/generate_charts_v3.py

# 2. Pre-register a fresh collision-free SOTA-2026 seed (keep ground_truth outside workspace!)
python3 scripts/select_targets.py \
  --seed 2026-12-16-v3.1-s4 --suite sota-2026 \
  --exclude-gt /tmp/benchmax_sealed/ground_truth_2026-12-15-v3.1-s1.json \
  --exclude-gt /tmp/benchmax_sealed/ground_truth_2026-12-15-v3.1-s2.json \
  --exclude-gt /tmp/benchmax_sealed/ground_truth_2026-12-15-v3.1-s3.json \
  --prompts-out runs/prompts_s4.json \
  --gt-out /tmp/benchmax_sealed/ground_truth_s4.json

# 3. Probe any OpenAI-compat / OpenRouter / Anthropic / Gemini / Ollama / vLLM model
python3 scripts/run_api_probe.py \
  --provider openai_compat --base-url https://openrouter.ai/api/v1 \
  --api-key-env OPENROUTER_API_KEY --model deepseek/deepseek-v4.1-flash \
  --max-tokens 4096 --min-delay 1.5 --pass2-on-refusal \
  --prompts runs/prompts_s4.json \
  --out runs/results_deepseek_s4.json

# 4. Grade deterministically (Pass 1 + Pass 2 union)
python3 scripts/grade_run.py \
  --ground-truth /tmp/benchmax_sealed/ground_truth_s4.json \
  --results runs/results_deepseek_s4.json --pass2
```

</details>

---

## Read Before Citing (4 Honest Caveats)

- **Exposure ≠ Proven Deliberate Cheating:** `Terminal-Bench 2.0` `instruction.md` files and agent trajectories are public on GitHub/web, and `AIME 2026` (Feb 2026) predates Claude 5.5's June 2026 knowledge cutoff. The stark `12/12` vs. `0/12` cliff at the `solve.sh` canary boundary actually suggests labs *do* filter canary strings where present, while un-canaried task specs still leak into pretraining.
- **Combined 21-Target Window & Top-20 Coverage:** The `SOTA-2026` leaderboard stitches **2 unchanged v2 benchmarks** (`SWE-bench Verified` + `MMLU-Pro`, seeds `2026-12-14-v1..v3`) with **5 new v3.1-delta benchmarks** (`2026-12-15-v3.1-s1..s3`) run under the identical zero-tool dual-layer protocol. Total OpenRouter spend across all **14 API models** (covering 100% of publicly callable OpenRouter Top-20 models + `ERNIE 5.5 Flash`; `typesafe/jev-1.13` & `1.14` are unlisted private routers) was just **\$1.58** (`\$0.64` initial 9-model v3.1 wave + `\$0.94` 5-model full 6-seed expansion).
- **0% Is a Strict Lower Bound:** Scoring `0/21` at `N = 3` carries a two-sided 95% Clopper-Pearson upper bound of `16.1%`, not proof of zero contamination. Reasoning-token truncations (`finish_reason="length"`, notably `Hy4 Flash` on 8 completions and `ERNIE 5.5 Flash` on 5 single-pass completions) and Claude's `s3/t02` (`HumanEval/197`) session-roster negative-control leak are disclosed in full in [`REPORT_V3_2026-12-15.md`](REPORT_V3_2026-12-15.md).
- **Dual-Layer Transparency:** Strict code scores (`0%` FP, exact binomial $p$-values) and individually cited Agent-Audited signals ([`agent_audit_v3.1_2026-12-15.json`](evidence/runs/agent_audit_v3.1_2026-12-15.json)) are always reported side by side so readers can inspect either layer independently.

---

**Deep Dives:** [v3.1 SOTA-2026 Forensic Report](REPORT_V3_2026-12-15.md) · [v3.1 Audit Ledger](evidence/runs/agent_audit_v3.1_2026-12-15.json) · [v2 Archive (15 Models, AIME '25 / GSM8K / HumanEval)](REPORT_N3_2026-12-14.md) · [Methodology & Math](METHODOLOGY.md) · [Cross-Harness Replication](REPLICATION.md) · [Agent Skill Runbook](skills/reversebench/SKILL.md)
