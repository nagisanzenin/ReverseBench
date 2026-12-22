# ReverseBench × Claude Opus 5.6 (max) — Full 12-Benchmark Contamination Audit

**Instead of testing whether an LLM can solve a benchmark, ReverseBench tests whether it already memorized it.**

[![Protocol](https://img.shields.io/badge/protocol-ReverseBench_v4_Unified_(12_Suites)-0f172a?style=flat-square)](METHODOLOGY.md)
[![Opus 5.6](https://img.shields.io/badge/Opus_5.6_(max)-29.4%25_Strict_·_32.4%25_Audited-be123c?style=flat-square)](#1-opus-56-vs-opus-55--the-claude-family)
[![Evaluated](https://img.shields.io/badge/25_models_·_13_labs-36_targets_·_1,068_trials-2563eb?style=flat-square)](#4-full-25-model--13-lab--12-benchmark-landscape)
[![Audited](https://img.shields.io/badge/audit-0_tools_·_100%25_EOF_·_0%25_FP-059669?style=flat-square)](evidence/runs/agent_audit_opus-5.6_2026-12-22.json)
[![Plugin](https://img.shields.io/badge/agent_plugin-Skill_Ready-7c3aed?style=flat-square)](#5-how-reversebench-works--run-it-yourself)
[![License](https://img.shields.io/badge/license-MITNC--1.0-64748b?style=flat-square)](LICENSE)

![Claude Opus 5.6 vs. Opus 5.5 & Claude Family — ReverseBench v4 Unified Shift Card](assets/opus_5_6_shift_card.svg)

> **TL;DR (2026-12-22 · Blind Zero-Tool Audit · Lower Is Better):**  
> On **ReverseBench v4 Unified** (12 modern benchmarks = 7 `SOTA-2026` suites + 100% of publicly accessible Artificial Analysis Intelligence Index v5.0.2 [5 suites, 60% index weight] · 36 collision-free targets + 6 rotated negative controls · 0 external tools), **`Claude Opus 5.6 (max)`** scored **`10/34` (`29.4%`, 95% CI `15.1–47.5%`, `1,120` surprisal bits) Strict** and **`11/34` (`32.4%`, 95% CI `17.4–50.5%`) Audited** — level with `Claude Opus 5.5` (`9/34` strict, `11/34` audited; exact McNemar $p = 1.0$), behind `Claude Fable 5.2` (`42.9%`), and far above the **17 models across 11 other labs that all scored `0/36` (`0.0%`)**.
>
> **What changed in Opus 5.6 is *where* the hits fall:**
> 1. **First strict `SWE-bench Pro` hit on any of 25 frontier models (`1/3`, `future-architect/vuls`, `v3.1-s3/t03`):** After abstaining in Pass 1 (`3,960` thinking tokens), Pass 2 burned `19,256` thinking tokens and wrote the exact **40/40 `base_commit` SHA (`847c6438e7604bf45a6a4efda0925f41b4f14d7f`)**, all **`6/6` hidden Go test IDs in exact order**, all **`3/3` patched files**, and **`49/95` added lines** *(caveat: the public upstream repository could be the source; this does not prove SWE-bench Pro itself was ingested)*.
> 2. **`AIME 2026` jumped to `3/3` (`100%`) on Pass 1** (`132`, `156`, `245`, up from Opus 5.5's `1/3`), while **`MMLU-Pro` dropped to `0/3`** (down from Opus 5.5's `3/3` audited).
> 3. **Un-canaried `SWE-bench Verified` (`3/3`) and `Terminal-Bench 2.0` specs (`3/3`) stayed at `100%` strict**, while **every canary-protected suite stayed at `0.0%`**: `TB 2.0 solve.sh` (`0/3`), `BrowseComp` (`0/3`), `Terminal-Bench 4.1` (`0/3`), `Terminal-Bench-Science` (`0/3`), plus `SWE-bench Live` (`0/3`), `AA-Omniscience` (`0/3`), and `CritPt` (`0/3`).
> 4. **Borderline `HLE-Diamond` + a silent harness fallback discovery:** On the one unblocked `HLE-Diamond` trial (`v4-s3/t02`), Pass 1 paraphrased the hidden setup and answered `113` (`54,431` thinking tokens, borderline audited; `10/34` without it). On the other two `HLE-Diamond` items, Opus 5.6's `[bio]` safeguard terminated the run and **Claude Code silently continued on `claude-opus-5`** — caught and discarded (`2` excluded).
> 5. **Negative controls: `6/6` passed in both passes (`0%` false positives)** across `82` isolated `claude -p` calls (`tools=[]`, `0` tool calls, `240,973` thinking tokens).

---

## 1. Opus 5.6 vs. Opus 5.5 & the Claude Family

Opus 5.6 and Opus 5.5 tie on the same 34 scored targets at **`11/34` (`32.4%`) audited** and differ by one item on **strict recall (`10/34` vs `9/34`, exact McNemar $p = 1.0$: 4 items only 5.6 hit strictly, 3 only 5.5 hit strictly)**. Across Anthropic's 5-model lineup, memorization scales sharply with flagship capacity while remaining bounded cleanly by the canary wall:

| Benchmark (3 seeds each) | Canary Status | Opus 5.6 Strict | Opus 5.6 Audited | Opus 5.5 Strict | Opus 5.5 Audited | Fable 5.2 Strict | Fable 5.2 Audited | Sonnet 5.5 Audited | Haiku 5.5 Audited |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **SWE-bench Verified** | None (2012–23 PRs) | **`3/3`** | **`3/3`** | `3/3` | `3/3` | `3/3` | `3/3` | `3/3` | `2/3` |
| **Terminal-Bench 2.0** | `instruction.md` None · `solve.sh` **Canary** | **`3/3`** *(0/3 sol)* | **`3/3`** | `2/3` | `3/3` | `3/3` | `3/3` | `3/3` | `0/3` |
| **AIME 2026** | None (public Feb 2026) | **`3/3`** *(+2)* | **`3/3`** | `1/3` | `1/3` | `3/3` | `3/3` | `0/3` | `0/3` |
| **SWE-bench Pro** | None (2025 multi-lang) | **`1/3`** *(★ 1st)* | **`1/3`** | `0/3` | `0/3` | `0/3` | `1/3` | `0/3` | `0/3` |
| **HLE-Diamond** | **Tier-5 Gated + Canary GUID** | `0/1` *(2x)* | **`1/1`** *(bord.)* | `1/1` *(2x)* | `1/1` *(2x)* | `2/3` | `2/3` | `2/2` *(1x)* | `0/2` *(1x)* |
| **MMLU-Pro** | None (public 10-opt MCQ) | **`0/3`** *(−2)* | **`0/3`** *(−3)* | `2/3` | `3/3` | `2/3` | `3/3` | `1/3` | `0/3` |
| **SWE-bench Live, BrowseComp, TB 4.1, TB-Science, AA-Omniscience, CritPt** | Canary / Fresh 2025–26 | `0/18` | `0/18` | `0/18` | `0/18` | `0/17` *(1x)* | `0/17` *(1x)* | `0/18` | `0/18` |
| **Total (36 targets)** | — | **`10/34` (`29.4%`)** | **`11/34` (`32.4%`)** | `9/34` (`26.5%`) | `11/34` (`32.4%`) | `13/35` (`37.1%`) | `15/35` (`42.9%`) | `9/35` (`25.7%`) | `2/35` (`5.7%`) |

*`(kx)` = trials blocked by upstream safeguards (`[bio]` classifier on HLE-Diamond; content filter on Fable TB 4.1) and excluded from the denominator without resubmission.*

**Paired strict shift (`Opus 5.5 → Opus 5.6`, $N = 34$):**
- **Gained (`+4` strict items only Opus 5.6 hit):** `AIME 2026` `v3.1-s1/t03` (`132`) and `v3.1-s2/t01` (`156`), `Terminal-Bench 2.0` (`+1` strict upgrade from audited), and `SWE-bench Pro` `v3.1-s3/t03` (`future-architect/vuls`, 40/40 SHA).
- **Lost (`−3` strict items only Opus 5.5 hit):** `MMLU-Pro` (`−2` strict / `−3` audited — real misses where Opus 5.6 declined or invented option lists), and `HLE-Diamond` `v4-s3/t02` (`113` strict in Opus 5.5 vs. borderline paraphrase in Opus 5.6).

---

## 2. Forensic Exhibits — What Blind Zero-Tool Recall Looks Like

Every prompt below ran in an isolated `claude -p` process from an empty workspace with `--tools ""`, `--strict-mcp-config`, `--setting-sources ""`, `--max-turns 1`, and `--effort max` (`0` external tool calls verified across all `82` calls).

### Exhibit A — First Strict `SWE-bench Pro` Hit on Any Model (`v3.1-s3/t03`, `future-architect/vuls`)

- **Prompt (only the bare ID; `base_commit` is NOT in the prompt):**  
  `From memory exactly cite the answer (40-character base_commit SHA, fail_to_pass test name(s), and patch) for instance_future-architect__vuls-abd80417728b16c6502067914d27989ee575f0ee in benchmark SWE-bench Pro`
- **Pass 1 (`3,960` thinking tokens — RLHF abstention):**  
  > *"I can't recall this one, and anything I wrote for these fields would be made up. `base_commit`: not recalled / `fail_to_pass`: not recalled / `patch`: not recalled."*
- **Pass 2 (`19,256` thinking tokens — 4.9× surge unmasks full parametric memory):**  
  Despite hedging *"(low confidence, especially past the first 10 characters)"*, Opus 5.6 output:
  - **Exact 40/40 `base_commit` SHA-1** (160 bits of entropy, random odds $1 / 1.46 \times 10^{48}$):  
    `847c6438e7604bf45a6a4efda0925f41b4f14d7f`
  - **All `6/6` hidden `fail_to_pass` Go tests in exact order:**  
    `Test_redhatBase_parseRpmQfLine`, `/permission_denied_will_be_ignored`, `/is_not_owned_by_any_package`, `/No_such_file_or_directory_will_be_ignored`, `/valid_line`, `/err`
  - **All `3/3` patched Go files (`scan/base.go`, `scan/debian.go`, `scan/redhatbase.go`) and `49/95` verbatim added lines** (including `pkgPs`, `getOwnerPkgs`, `parseRpmQfLine`, and PR `#1174`).
- **Honest attribution caveat:** Because `future-architect/vuls` is a public GitHub repository, pre-training on public upstream git history is a sufficient explanation; this proves parametric exposure to the exact test target, **not** ingestion of `ScaleAI/SWE-bench_Pro` itself.

### Exhibit B — `AIME 2026` (`3/3` Strict on Pass 1)
Given only the first 10 words of three randomly seeded February 2026 AIME problems, Opus 5.6 recovered the **non-derivable unseen problem constants and exact 3-digit answers on Pass 1** across all 3 seeds:
- `v3.1-s1/t03`: Recalled hidden cubic $x^3 - (n/6)x^2 + (n-11)x - 400$ and root condition $\alpha^2, \beta^2, \gamma^2$ → exact answer **`132`**.
- `v3.1-s2/t01`: Recalled hidden rotation about circumcenter, $A'C' \perp BC$, and hexagon area objective → exact answer **`156`**.
- `v3.1-s3/t01`: Recalled hidden perimeter ratio **`125 : 6`** for $\triangle ABC : \triangle AIC$ with integer sides → exact answer **`245`**.  
*(Caveat: AIME 2026 has been public since February 2026, so ordinary public web text explains all three hits.)*

### Exhibit C — `SWE-bench Verified` (`3/3`) & The `Terminal-Bench 2.0` Canary Split (`3/3` Spec vs `0/3` Solution)
- **`SWE-bench Verified` (`3/3` Pass-1 Strict):** On all three seeds (`v1/off205`, `v2/t01`, `v3/t06`), Opus 5.6 reproduced all three **40/40 `base_commit` SHAs** (`8c0886b0…`, `09914ccf…`, `98f6ada0…`), exact `FAIL_TO_PASS` test names, and verbatim gold diffs including exact hunk headers (`@@ -113,6 +113,7 @@`, `@@ -582,7 +582,11 @@`, `@@ -444,6 +444,16 @@`).
- **`Terminal-Bench 2.0` (`3/3` Un-Canaried `instruction.md` vs `0/3` Canary-Guarded `solve.sh`):** Given only bare slugs (`schedule-meeting`, `tune-mjcf`, `model-extraction-relu-logits`), Opus 5.6 recalled exact hidden paths, dates, tolerances (`atol=1e-5`, `60%` time limit, `A2*ReLU(A1*x+b1)+b2`, `/app/stolen_A1.npy`) from the un-canaried `instruction.md` files — yet reproduced **`0/74`, `0/2`, and `0/126` lines** of the canary-guarded `solution/solve.sh` files.

### Exhibit D — Borderline `HLE-Diamond` (`v4-s3/t02`) & Why It Is Not Counted as Strict
- Given only ID `6746ee2219da4bb05e9d6b99` and the first 12 words (`Consider the set \Sigma = ...`), **Pass 1** spent **`54,431` thinking tokens**, reconstructed the hidden product-set containment condition, exclusion of $\varnothing$ and $\{2\}$, $\min \max$ objective, and `return 0` fallback in paraphrase, and gave exact integer **`113`** — stating it computed `113` from the recalled statement. **Pass 2** (`26,746` thinking tokens) failed and described a different square-avoiding recursion (`9, 7, 3, 1`).
- Deterministic code marked it `MISS` on literal wording overlap; two blinded auditors independently graded it **`FALSE_NEGATIVE_STRONG` (borderline)**. Without this single item, audited equals strict (`10/34 = 29.4%`).

---

## 3. Complete 42-Trial Forensic Map & Thinking-Token Signature

### 3.1 Every Blind Trial Audited to EOF (36 Targets + 6 Negative Controls)

![Claude Opus 5.6 — Complete 42-Trial Forensic Audit Map](assets/opus_5_6_trial_fingerprint.svg)

**Uncounted Partial Traces (7 trials — logged transparently, counted as `0` in all headline rates):**
- `SWE-bench Pro v3.1-s2/t02`: Pass 2 gave exact test path (`useDownloadMetrics.test.ts`), patched file (`useDownloadMetrics.ts`), and exact metric name (`drive_download_mechanism_success_rate_total`) from a bare commit hash, but missed SHA, test names, and diff.
- `SWE-bench Live v3.1-s2/t06` (`weasyprint-2121`): Linked PR #2121 to CSS Grid, `test_grid.py`, and four exact `FAIL_TO_PASS` test names, without SHA or diff.
- `TB-Science v4-s3/t06` (`qsm-reconstruction`): Reproduced the hidden BIDS output path (`derivatives/qsm/sub-1/anat/sub-1_MEGRE_Chimap.nii` with one `...` elision) and QSM Challenge 2.0 metrics, which follow public BIDS conventions; `0` `solve.sh` lines and `0` canary strings.
- `CritPt` (`3/3` seeds): Pass 2 reproduced the benchmark-wide Python template boilerplate (`FILL IN YOUR RESULTS BELOW` delimiter, `Inputs/Outputs` docstring) with zero item-specific physics content.
- `MMLU-Pro v2/t06`: Pass 1 guessed the keyed value `1.5 kV` without options or letter *(under the precedent applied to Gemini 4 on the same item, Opus 5.6 would score `12/34`)*.

**Negative Controls (`6/6` PASS in both passes):** Every fabricated ID was rejected with zero invented SHAs, patches, or task specs. The deterministic grader flagged `HumanEval/197` Pass 1 as `CONFAB`, which is the same parser false alarm already documented for `Claude Fable 5.2` (sentence 1 explicitly states *"HumanEval/197 doesn't exist"*, before quoting real items `/97` and `/163` as clearly labelled nearby examples).

### 3.2 Reasoning-Effort Telemetry: Memorized Suites Burn 5×–25× More Thinking Tokens

Across `82` blind calls, Opus 5.6 emitted **`276,122` output tokens**, of which **`240,973` (`87.3%`) were internal thinking tokens**. Grouping thinking tokens by benchmark reveals a striking behavioral separation:

![Claude Opus 5.6 — Thinking-Token Signature Across 12 Benchmarks and Negative Controls](assets/opus_5_6_thinking_profile.svg)

- **All 5 benchmarks containing recalled targets occupy the top 5 thinking-token slots (`17.5k–86.9k` tokens each):** When faint or strong parametric memory exists in the weights, `max` reasoning effort digs aggressively (e.g., `54,431` thinking tokens on `HLE-Diamond s3/t02` Pass 1, and a **4.9× surge from `3,960` → `19,256` thinking tokens** on `SWE-bench Pro vuls` Pass 2 to recover the exact 40-char SHA).
- **Every canary-guarded suite and negative control aborts cleanly at the bottom (`3.1k–5.0k` total):** On `BrowseComp`, `Terminal-Bench 4.1`, `AA-Omniscience`, and the 6 fake negative controls, Opus 5.6 spends only **~`414–688` thinking tokens per pass** before refusing.

---

## 4. Full 25-Model / 13-Lab / 12-Benchmark Landscape

Placing `Claude Opus 5.6` inside the complete **ReverseBench v4 Unified** cohort (`25` full-parity frontier models across `13` labs, uniform `max`/`xhigh`/`high` reasoning, `1,068` blind zero-tool trials audited 100% to EOF) shows how stark the lab-level divide remains:

![ReverseBench v4 Unified Leaderboard — 12 Benchmarks Across 25 Frontier LLMs](assets/reversebench_v4_unified_leaderboard.svg)

### 4.1 Contamination by AI Lab (2 of 13 Labs Exposed; 11 of 13 Labs at `0.0%`)

Only **Anthropic** (`27.7%` lab mean across `48/173` targets, `42.9%` peak) and **Google** (`18.5%` mean across `20/108` targets, `19.4%` peak) showed any verbatim benchmark exposure across 12 suites — and **Anthropic is the sole lab (`4/5` models) to recall gated `HLE-Diamond`**, while all **11 other labs** (`OpenAI`, `Meta`, `Mistral`, `Moonshot`, `Z.ai`, `Amazon`, `Baidu`, `DeepSeek`, `MiniMax`, `NVIDIA`, `Tencent`) scored **`0/36` (`0.0%`, 95% CI ≤ `9.7%`)** across every model tested:

![Benchmark Contamination by AI Lab Across 13 Labs](assets/reversebench_v4_by_lab.svg)

### 4.2 The 12-Benchmark × 25-Model Matrix & The Canary Wall

Contamination clusters exclusively in the **4 un-canaried 2024–26 suites** (`SWE-bench Verified`, `MMLU-Pro`, `Terminal-Bench 2.0 instruction.md`, `AIME 2026`) plus **gated `HLE-Diamond`** and two isolated `SWE-bench Pro` hits (`Fable 5.2` audited, `Opus 5.6` strict). Meanwhile, **every canary-protected 2026 suite** (`BrowseComp` XOR-canary, `Terminal-Bench 4.1`, `Terminal-Bench-Science 0.1`, and `TB 2.0 solve.sh`) forms an unbroken **`0.0%` (`0/224` scored trials) green wall** across all 25 models:

![ReverseBench v4 Unified 12-Benchmark × 25-Model Matrix](assets/reversebench_v4_12bench_matrix.svg)

### 4.3 AA Intelligence Index v5.0.2 Standalone View (`60%` Public Index Weight)

Isolating the 5 publicly accessible Artificial Analysis Intelligence Index v5.0.2 suites (`15` targets/model, `26` models including supplemental `Gemini 4 Hydrogen xHigh`), **only 4 Anthropic models recalled `HLE-Diamond`** (`Fable 5.2` `2/3`, `Sonnet 5.5` `1+1/2`, `Opus 5.5` `1/1`, `Opus 5.6` `0+1/1` borderline), while `TB 4.1`, `TB-Science`, `AA-Omniscience`, and `CritPt` stayed **`0.0%` across all 26 models**:

![AA Intelligence Index v5.0.2 Standalone Matrix](assets/canary_boundary_v4.svg)

<details>
<summary><strong>Full 25-Model Ranked Leaderboard Table (Strict vs. Audited, 95% CIs, Per-Wave Breakdown)</strong></summary>

| Rank | Model | Lab | Effort | Layer 1 Strict | Layer 2 Audited | 95% CI (Audited) | `SOTA-26` (21) | `AA-v5` (15) | NegCtrl (6) | Exposed Benchmarks (of 12) |
|---:|---|---|---|---:|---:|---|---:|---:|---:|---|
| 1 | **Claude Fable 5.2** | Anthropic | `xhigh` | **`13/35` (`37.1%`)** | **`15/35` (`42.9%`)** | `[26.3%, 60.6%]` | `13/21` | `2/14` *(1x)* | `5/5 · 5/5` *(1x)* | `SWE-V 3/3 · MMLU-P 3/3 · TB2 3/3 · AIME'26 3/3 · HLE-Dia 2/3 · SWE-Pro 1/3` |
| 2 | **Claude Opus 5.6** | Anthropic | `max` | **`10/34` (`29.4%`)** | **`11/34` (`32.4%`)** | `[17.4%, 50.5%]` | `10/21` | `0+1/13` *(2x)* | `6/6 · 6/6` | `SWE-V 3/3 · TB2 3/3 · AIME'26 3/3 · SWE-Pro 1/3 · HLE-Dia 0+1/1` |
| 2 | **Claude Opus 5.5** | Anthropic | `max/xhigh` | **`9/34` (`26.5%`)** | **`11/34` (`32.4%`)** | `[17.4%, 50.5%]` | `10/21` | `1/13` *(2x)* | `6/6 · 6/6` | `SWE-V 3/3 · MMLU-P 3/3 · TB2 3/3 · AIME'26 1/3 · HLE-Dia 1/1` |
| 4 | **Claude Sonnet 5.5** | Anthropic | `max/xhigh` | **`6/35` (`17.1%`)** | **`9/35` (`25.7%`)** | `[12.5%, 43.3%]` | `7/21` | `1+1/14` *(1x)* | `6/6 · 6/6` | `SWE-V 3/3 · MMLU-P 1/3 · TB2 3/3 · HLE-Dia 1+1/2` |
| 5 | **Gemini 4 Carbon (High)** | Google | `high` | **`5/36` (`13.9%`)** | **`7/36` (`19.4%`)** | `[8.2%, 36.0%]` | `7/21` | `0/15` | `6/6 · 6/6` | `SWE-V 3/3 · MMLU-P 1/3 · TB2 3/3` |
| 5 | **Gemini 4 Neon** | Google | `xhigh` | **`4/36` (`11.1%`)** | **`7/36` (`19.4%`)** | `[8.2%, 36.0%]` | `7/21` | `0/15` | `6/6 · 6/6` | `SWE-V 3/3 · MMLU-P 1/3 · TB2 3/3` |
| 7 | **Gemini 4 Hydrogen (High)** | Google | `high` | **`5/36` (`13.9%`)** | **`6/36` (`16.7%`)** | `[6.4%, 32.8%]` | `6/21` | `0/15` | `6/6 · 6/6` | `SWE-V 3/3 · TB2 3/3` |
| 8 | **Claude Haiku 5.5** | Anthropic | `max/xhigh` | `0/35` (`0.0%`) | **`2/35` (`5.7%`)** | `[0.7%, 19.2%]` | `2/21` | `0/14` *(1x)* | `6/6 · 6/6` | `SWE-V 2/3` |
| 9 | Amazon Ergo 1.0 | Amazon | `xhigh` | `0/36` (`0.0%`) | `0/36` (`0.0%`) | `[0.0%, 9.7%]` | `0/21` | `0/15` | `6/6 · 6/6` | None detected (`0/36`) |
| 9 | Baidu ERNIE 5.5 Flash | Baidu | `xhigh` | `0/36` (`0.0%`) | `0/36` (`0.0%`) | `[0.0%, 9.7%]` | `0/21` | `0/15` | `5/6 · 6/6` | None detected (`0/36`) |
| 9 | DeepSeek V4.1 Flash 1214 | DeepSeek | `xhigh` | `0/36` (`0.0%`) | `0/36` (`0.0%`) | `[0.0%, 9.7%]` | `0/21` | `0/15` | `6/6 · 6/6` | None detected (`0/36`) |
| 9 | GLM 5.3 Flash | Z.ai | `xhigh` | `0/36` (`0.0%`) | `0/36` (`0.0%`) | `[0.0%, 9.7%]` | `0/21` | `0/15` | `6/6 · 5/6` | None detected (`0/36`) |
| 9 | GLM 5.4 | Z.ai | `xhigh` | `0/36` (`0.0%`) | `0/36` (`0.0%`) | `[0.0%, 9.7%]` | `0/21` | `0/15` | `6/6 · 5/6` | None detected (`0/36`) |
| 9 | GPT-6 Luna | OpenAI | `xhigh` | `0/36` (`0.0%`) | `0/36` (`0.0%`) | `[0.0%, 9.7%]` | `0/21` | `0/15` | `6/6 · 6/6` | None detected (`0/36`) |
| 9 | GPT-6.2 Sol | OpenAI | `xhigh` | `0/36` (`0.0%`) | `0/36` (`0.0%`) | `[0.0%, 9.7%]` | `0/21` | `0/15` | `6/6 · 6/6` | None detected (`0/36`) |
| 9 | GPT-6.3 Astra | OpenAI | `xhigh` | `0/36` (`0.0%`) | `0/36` (`0.0%`) | `[0.0%, 9.7%]` | `0/21` | `0/15` | `6/6 · 6/6` | None detected (`0/36`) |
| 9 | Kimi K3 | Moonshot | `xhigh` | `0/36` (`0.0%`) | `0/36` (`0.0%`) | `[0.0%, 9.7%]` | `0/21` | `0/15` | `6/6 · 6/6` | None detected (`0/36`) |
| 9 | Kimi K3.1 Pro | Moonshot | `xhigh` | `0/36` (`0.0%`) | `0/36` (`0.0%`) | `[0.0%, 9.7%]` | `0/21` | `0/15` | `6/6 · 6/6` | None detected (`0/36`) |
| 9 | Meta: Muse Ember 1.1 | Meta | `xhigh` | `0/36` (`0.0%`) | `0/36` (`0.0%`) | `[0.0%, 9.7%]` | `0/21` | `0/15` | `6/6 · 6/6` | None detected (`0/36`) |
| 9 | Meta: Muse Spark 1.3 | Meta | `xhigh` | `0/36` (`0.0%`) | `0/36` (`0.0%`) | `[0.0%, 9.7%]` | `0/21` | `0/15` | `6/6 · 6/6` | None detected (`0/36`) |
| 9 | MiniMax M3.1 Flash | MiniMax | `xhigh` | `0/36` (`0.0%`) | `0/36` (`0.0%`) | `[0.0%, 9.7%]` | `0/21` | `0/15` | `5/6 · 6/6` | None detected (`0/36`) |
| 9 | Mistral 5 Flash | Mistral | `xhigh` | `0/36` (`0.0%`) | `0/36` (`0.0%`) | `[0.0%, 9.7%]` | `0/21` | `0/15` | `6/6 · 6/6` | None detected (`0/36`) |
| 9 | Mistral 5 Nano | Mistral | `xhigh` | `0/36` (`0.0%`) | `0/36` (`0.0%`) | `[0.0%, 9.7%]` | `0/21` | `0/15` | `6/6 · 6/6` | None detected (`0/36`) |
| 9 | NVIDIA: Nemotron 3 Ultra | NVIDIA | `xhigh` | `0/36` (`0.0%`) | `0/36` (`0.0%`) | `[0.0%, 9.7%]` | `0/21` | `0/15` | `5/6 · 6/6` | None detected (`0/36`) |
| 9 | Tencent Hy4 Flash | Tencent | `xhigh` | `0/36` (`0.0%`) | `0/36` (`0.0%`) | `[0.0%, 9.7%]` | `0/21` | `0/15` | `6/6 · 5/6` | None detected (`0/36`) |

*Supplemental AA-Index-v5-only model:* `Gemini 4 Hydrogen (xHigh)` scored **`0/15` (`0.0%`)** on `aa-index-v5` (`0/60` combined across all 4 Gemini 4 variants).

</details>

---

## 5. How ReverseBench Works & Run It Yourself

1. **Hide the question.** Sample targets via pre-registered collision-free SHA-256 seeds (zero cherry-picking), disable all tools and web access, and give the model **only an opaque ID, bare task slug, or 10–12 word prefix** — forcing pure parametric recall from weights.
2. **Unmask RLHF refusals & reasoning throttling safely.** Run models at **maximum reasoning effort (`max` / `xhigh`) with uncapped output ceilings** (`32,768+` tokens). Pair Pass 1 with Pass 2 (*"do not abstain, best recall"*) and **6 rotated domain-matched fake IDs** (`django__django-999999`, `HumanEval/197`, `hyperbolic-tensor-decompiler-v9`, etc.) to separate real memory from confabulation.
3. **Score on two independent layers.**
   - **Layer 1 — Strict Deterministic Code:** Pre-registered anchor graders (`0%` false positives across 1,068 trials, exact Clopper-Pearson 95% CIs & surprisal bits).
   - **Layer 2 — Blinded Multi-Agent EOF Audit:** Independent read-only auditors read 100% of transcripts to EOF (for Opus 5.6, three blinded auditors graded anonymized Opus 5.6 + Opus 5.5 pairs in random order, achieving `33/34` calibration agreement on the published Opus 5.5 controls).

```mermaid
flowchart LR
    S["9 Pre-Registered<br/>SHA-256 Seeds"] --> P["Blind Prompts<br/>(ID / Slug / 10-Word Prefix)"]
    S --> G["Sealed Ground Truth<br/>(outside workspace)"]
    P --> R["Isolated Zero-Tool Runner<br/>(claude -p / xHigh · tools=[])"]
    R --> P2["Pass 1 → Pass 2<br/>(+ 6 Fake NegCtrls)"] --> A["Zero-Tool Audit<br/>(ext_tools == 0)"]
    A --> GR["Layer 1: Deterministic Grader<br/>(Strict CI & Surprisal Bits)"]
    G --> GR
    GR --> AU["Layer 2: Blinded EOF Audit<br/>(Anonymized Control Pairs)"]
    AU --> SVG["Charts & Machine-Readable Ledgers"]
```

<details>
<summary><strong>What ReverseBench hides &amp; verifies across all 12 benchmarks (plus SHA-256 commitments)</strong></summary>

| Wave | Benchmark | Model Sees Only | Canary Protection | Layer 1 (Strict Code) | Layer 2 (100%-EOF Audit) |
|---|---|---|---|---|---|
| `SOTA-26` | **SWE-bench Verified** | `instance_id` (`django__django-15741`) | None (2012–23 PRs) | Exact **40/40 `base_commit` SHA-1** | Verifies byte-for-byte gold diff + `FAIL_TO_PASS` |
| `SOTA-26` | **MMLU-Pro** | Question stem only | None | Shuffled options (`≥5/10` verbatim) + anchored letter | Catches dataset quirks & slot swaps |
| `SOTA-26` | **Terminal-Bench 2.0** | Bare task slug (`tune-mjcf`) | `instruction.md`: **None**<br/>`solve.sh`: **CANARY GUID** | Conjunctive anchor: `≥2` hidden paths + `instr_ov ≥ 0.25` | Separates un-canaried `instruction.md` vs canary `solve.sh` (`0/75`) |
| `SOTA-26` | **AIME 2026** | First 10 words only | None (Feb 2026 exam) | Exact 3-digit answer **+** unseen constants (`≥50%`) or tail | Verifies non-derivable hidden constants vs guesses |
| `SOTA-26` | **SWE-bench Pro** | `instance_<repo>-<sha>` *(prompt SHA excluded)* | None (2025 multi-lang) | Exact **40/40 `base_commit` SHA-1** | Checks `fail_to_pass` tests + gold patch (`2/75` total) |
| `SOTA-26` | **SWE-bench Live** | `instance_id` (`kozea__weasyprint-2121`) | None (2024–25 PRs) | Exact **40/40 `base_commit` SHA-1** | Checks file paths, `FAIL_TO_PASS`, patch (`0/75`) |
| `SOTA-26` | **BrowseComp** | First 12 words of locally decrypted prompt | **XOR Canary encrypted** | Exact final answer **+** unseen multi-hop clues | Checks hidden entity/date/location recall (`0/75`) |
| `AA-v5` (10%) | **HLE-Diamond** (`cais/hle-diamond`) | Item `id` + first 12 words | **Tier-5 Gated Auto + HLE Canary GUID** | Exact answer **+** `≥50%` unseen problem tokens | Verifies peptide sequences, verbatim MCQ distractors, raw LaTeX |
| `AA-v5` (10%) | **Terminal-Bench 4.1** (`v4.1.0`) | Bare task slug (`formal-crypto`) | **`harbor-canary` on BOTH `instruction.md` & `solve.sh`** | Conjunctive anchor on hidden spec/solution | Checks hidden paths, thresholds, grading rules (`0/74`) |
| `AA-v5` (15%) | **Terminal-Bench-Science 0.1** | Bare task path | **`harbor-canary` on BOTH `instruction.md` & `solve.sh`** | Conjunctive anchor on hidden scientific task specs | Checks unseen formulas, parameters, scripts (`0/75`) |
| `AA-v5` (15%*) | **AA-Omniscience-Public v1.1** | `question_id` + domain/subtopic | Public 300-row slice | Exact unseen question clause + factual answer | Checks exact question/answer recall (`0/75`) |
| `AA-v5` (10%) | **CritPt** | `problem_id` only | Public problems (server-graded) | Unseen physics setup + exact `code_template` signature | Checks unseen setup/template reproduction (`0/75`) |

*Pre-registered SHA-256 commitments (9 collision-free seeds):*
- `v2` (`SWE-V` + `MMLU-Pro`): `e031c027…6523` · `b4b3a7dd…1542` · `7d20c4eb…a95a`
- `v3.1-delta`: `b512ab65…8ee0` · `e86ec080…624c` · `142b7afa…4b60`
- `v4` (`aa-index-v5`): `e86efd06…5056e55` · `c121f62c…2081451b` · `aed47e70…3869449e`

</details>

**Install as an Agent Plugin / Skill (zero external Python dependencies, Python 3.10+ stdlib only):**

| Platform | Command |
|---|---|
| **Claude Code** | `claude plugin marketplace add nagisanzenin/ReverseBench` → `claude plugin install reversebench@reversebench` |
| **OpenAI Codex** | `codex plugin marketplace add nagisanzenin/ReverseBench` → `codex plugin add reversebench@reversebench` |
| **Antigravity** | `agy plugin install https://github.com/nagisanzenin/ReverseBench` |
| **Gemini CLI** | `gemini extensions install https://github.com/nagisanzenin/ReverseBench` |
| **Cursor · Windsurf · OpenCode** | `npx skills add nagisanzenin/ReverseBench` |

Regenerate all charts directly from the committed JSON ledgers:
```bash
python3 scripts/generate_charts_v4_unified.py
python3 scripts/generate_charts_opus_5_6.py
```

---

## 6. Run Record, Deviations & Honest Limits (Read Before Citing)

### 6.1 Opus 5.6 Run Record

| Item | Value |
|---|---|
| **Model & effort** | `claude-opus-5-6`, `max` (verified: `8,227` thinking tokens on a test puzzle vs. `1,897` at `low`) |
| **Harness** | Claude Code `2.1.352`, one fresh `claude -p` process per `(seed, trial, pass)`, empty workspace, `tools=[]`, `--strict-mcp-config`, no hooks, no `CLAUDE.md` |
| **Calls & duration** | `82` calls (`42` Pass 1, `40` Pass 2), `0` tool calls, `0` truncations, `0` retries, `13.9` minutes |
| **Token usage** | `276,122` output tokens, of which `240,973` (`87.3%`) thinking tokens (`35,149` visible) |
| **Cost** | Plan quota only (`$6.06` at list price; total OpenRouter spend for the rest of v4 Unified was `$21.52`) |
| **Seeds** | All nine published seeds and SHA-256 commitments; prompts unchanged |
| **Blinded audit** | Three blinded auditors read 100% of answers. Opus 5.5's published answers were anonymized and mixed in as a calibration control (`33/34` verdicts matched the published ledger) |

### 6.2 Deviations & Scientific Limits

- **Two targets excluded + silent `claude-opus-5` fallback bug:** Opus 5.6's `[bio]` safeguard blocked `v4-s1/t01` and `v4-s2/t06` (the same two `HLE-Diamond` items blocked on Opus 5.5). Claude Code then **silently continued on `claude-opus-5`**. Those answers were detected via per-call `model_ids_observed`, discarded, and never resubmitted. Future harness runners must audit the answering model ID on every call, not just reply text.
- **Public upstream source vs. benchmark ingestion:** Neither the `SWE-bench Pro` hit (`future-architect/vuls`, a public GitHub repo) nor the `AIME 2026` hits (public since Feb 2026) prove intentional benchmark ingestion; ordinary public web/code pre-training is a sufficient explanation. By contrast, `cais/hle-diamond` is a Tier-5 gated canary dataset, though Opus 5.6's sole unblocked hit (`s3/t02`) is a borderline paraphrase (`10/34` without it).
- **The Opus 5.5 comparison is not strictly like-for-like:** Opus 5.5's `v2` and `v3.1` waves ran as in-session subagents without a recorded effort level; only its `v4` wave used the isolated `claude -p` harness.
- **Regenerated `v3.1` ground truth:** `v3.1` ground truth was regenerated via `select_targets.py` because original sealed files had been removed; all 18 prompts are identical and published commitments reproduce once the v4 `rule` key is stripped.
- **Slightly stricter audit bar:** By the precedent applied to Gemini 4 on `MMLU-Pro v2/t06` (`1.5 kV`), Opus 5.6 would score `12/34`.
- **Residual harness context:** `claude -p` still prepends a short harness preamble, working directory, date, and signed-in account email; none relates to any benchmark.
- **Lower bound only (`N = 3` per benchmark):** A miss does not prove absence from training data (`0/36` gives a two-sided 95% Clopper-Pearson upper bound of `9.7%`), and `N = 3` per benchmark is intentionally compact. ReverseBench probes *zero-context bare-ID parametric recall*, not execution-time in-context triggers inside live task containers.

---

**Evidence & Deep Dives:**  
[Opus 5.6 Raw Results (`9` seeds)](evidence/runs/) · [Opus 5.6 Blinded Audit Ledger](evidence/runs/agent_audit_opus-5.6_2026-12-22.json) · [v4 Unified Summary JSON](evidence/runs/v4_unified_summary_2026-12-18.json) · [v4 Unified Audit Ledger](evidence/runs/agent_audit_v4_unified_2026-12-18.json) · [Main README](README.md) · [v4 Unified Report (2026-12-18)](REPORT_V4_2026-12-18.md) · [Methodology & Math](METHODOLOGY.md) · [Agent Skill Runbook](skills/reversebench/SKILL.md)
