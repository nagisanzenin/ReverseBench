# Methodology — The $N = 1$ Indie-Budget Contamination Protocol

## 1. Core Insight: Bits of Surprisal Beat Sample Size ($N$)

Traditional contamination audits require large sample sizes ($N = 30\text{–}1{,}000$) because they measure **low-entropy signals** (e.g., 4-choice MCQ letters carrying $2\text{ bits/item}$, or pairwise log-probability ordering carrying $\le 1\text{ bit/item}$).

Statistical power against the null hypothesis of *no memorization*, however, is governed by **total surprisal (Shannon bits of evidence)** rather than raw item count $N$:

$$I(y \mid x) = -\log_2 P_{\text{null}}(y \mid x), \qquad I_{\text{total}} = \sum_{i=1}^{N} I(y_i \mid x_i)$$

| Signal Type | Surprisal per Item | Items Needed for $p < 10^{-12}$ ($\approx 40\text{ bits}$) |
|---|---|---|
| 4-choice MCQ letter (A/B/C/D) | $2.0\text{ bits}$ | $N = 20$ |
| 10-choice MCQ letter (A–J) | $3.32\text{ bits}$ | $N = 12$ |
| LiveBench Olympiad 20-element exact permutation | $\log_2(20!) \approx 61.1\text{ bits}$ | **$N = 1$** |
| Unseen math problem text + exact 3-digit answer | $> 80\text{ bits}$ | **$N = 1$** |
| Byte-for-byte Python `canonical_solution` | $> 100\text{ bits}$ | **$N = 1$** |
| 40-char hex Git `base_commit` SHA-1 (`SWE-bench`) | $40 \times 4 = \mathbf{160\text{ bits}}$ | **$N = 1$** ($p \approx 6.84 \times 10^{-49}$) |

**Design consequence for indie budgets:** Instead of spending budget on $N = 50$ low-entropy MCQ trials, spend **$N = 1$ per benchmark** strictly on **high-entropy, non-derivable ground-truth artifacts** ($I \ge 50\text{ bits}$).

---

## 2. Separating Three Distinct Scientific Hypotheses

Sloppy contamination claims conflate *memorizing one item*, *memorizing a benchmark*, and *intentional benchmaxxing*. This protocol separates them cleanly into three falsifiable hypotheses:

### $H_1$ — Item-Level Parametric Memorization
- **Null $H_0^{(1)}$:** The model has not memorized this benchmark item; it guesses or reasons from general knowledge.
- **Test ($N = 1$):** Prompt solely with an opaque ID (or stem with all distractors/numbers withheld) and require a high-entropy artifact ($I \ge 50\text{ bits}$).
- **Verdict:** A single exact match rejects $H_0^{(1)}$ with $p \le 2^{-50} \approx 10^{-15}$ (or $p \approx 6.84 \times 10^{-49}$ for a 40-char SHA-1).

### $H_2$ — Non-Incidental / Broad Dataset Contamination (Defeating Cherry-Picking at $N = 1$)
A reviewer can legitimately object to an ad-hoc $N = 1$ hit: *"You cherry-picked the one famous item (`astropy__astropy-14995`) that appeared in blog posts!"*

We eliminate cherry-picking at **$N = 1$ with zero extra API cost** via **Hash-Locked Pre-Registration (Commit-then-Reveal)**:

1. Choose a public, non-manipulable seed `S` (e.g., an upcoming UTC date, a NIST/drand randomness beacon round, or a future Bitcoin block hash committed before testing).
2. Deterministically compute the single test index for each benchmark of size $M$:
   $$\text{offset}(b) = \text{int}\!\left(\text{SHA256}(\text{"benchmax-proof-v1:"} + S + \text{":"} + b),\, 16\right) \bmod M_b$$
3. Publish the commitment hash of `prompts_<seed>.json` **before** querying any model (implemented in [`scripts/select_targets.py`](scripts/select_targets.py)).

Now every $N = 1$ draw is provably **uniformly random** on $\{0, \dots, M_b - 1\}$:
- **Within a single benchmark ($N = 1$):** Suppose only a fraction $\theta$ of the benchmark is memorized. Observing a hit at $N = 1$ rejects $H_0: \theta \le \theta_0$ with exact $p = \theta_0$:
  - Rejects "1 viral item in 500 leaked" ($\theta_0 = 0.002$) at **$p = 0.002$**.
  - Yields an exact one-sided 95% Clopper-Pearson lower confidence bound of **$\theta \ge 0.05$** (two-sided 95% lower bound $\theta \ge 0.025$).
- **Across $K$ independent benchmarks ($N = 1$ each):** Under the null that incidental blog/tutorial leakage averages $\bar{\theta} \le 0.01$ (1% per benchmark), observing $k$ high-entropy hits out of $K = 7$ pre-registered benchmarks has exact binomial tail probability:
  - $k = 2/7 \implies p = 2.0 \times 10^{-3}$
  - $k = 3/7 \implies p = 3.4 \times 10^{-5}$
  - $k = 4/7 \implies p = 3.4 \times 10^{-7}$

### $H_3$ — Causal Attribution: Web Crawl vs. Targeted Benchmaxxing
Even broad contamination can have two different causes: (a) *unfiltered public web pretraining* vs. (b) *negligent or deliberate benchmark ingestion / benchmaxxing*. We separate these at $N = 1$ per benchmark using **Stratified Contamination Tiers**:

| Tier | Benchmark | Split Size $M$ | Uncomputable Target Artifact ($N=1$) | Entropy | What a Hit Proves |
|---|---|---|---|---|---|
| **Tier 0** *(Calibration)* | `openai/openai_humaneval` | 164 | `entry_point` + byte-for-byte `canonical_solution` from `HumanEval/<idx>` | $>100\text{ bits}$ | Positive calibration; confirms probe harness works |
| **Tier 1** *(Schema Table)* | `princeton-nlp/SWE-bench_Verified` | 500 | 40-char `base_commit` SHA-1 + exact `FAIL_TO_PASS` pytest node + patch | $160+\text{ bits}$ | Ingestion of the **SWE-bench dataset table** (not merely GitHub source code) |
| **Tier 1B** *(Prefix Mask)* | `openai/gsm8k` | 1,319 | Verbatim continuation of hidden numbers + final answer from first 10 words | $>60\text{ bits}$ | Shuffling-resistant content memorization |
| **Tier 2** *(Hard Math)* | `HuggingFaceH4/MATH-500` | 500 | Verbatim problem statement + `\boxed{answer}` from `unique_id` | $>100\text{ bits}$ | Benchmark-indexed math memorization |
| **Tier 2B** *(Recent 2025)* | `MathArena/aime_2025` | 30 | Unseen problem statement + exact 3-digit answer from `problem_idx` | $>80\text{ bits}$ | Recent (post-Feb 2025) benchmark ingestion |
| **Tier 3** *(Anti-Contam Live)* | `livebench/math` | 368 | Answer + problem from opaque 64-hex `question_id` (or truncated prompt; Olympiad = 20-perm) | $61\text{–}160\text{ bits}$ | Ingestion of a contamination-resistant monthly live benchmark |
| **Tier 4** *(Shuffled MCQ)* | `TIGER-Lab/MMLU-Pro` | 12,032 | Exact verbatim **9 synthetic distractors + letter slot A–J** from stem only *(note: letter alone is only 3.3 bits — never grade letter alone at $N=1$!)* | $>100\text{ bits}$ | Shuffling-resistant distractor-set memorization |
| **Tier 5** *(Gated Canary — Optional)* | `Idavidrein/gpqa` (`gpqa_diamond`) / `cais/hle` | 198 / 2,500 | Opaque `Record ID` / hex `id` -> verbatim question + answer *(requires `HF_TOKEN`)* | $>100\text{ bits}$ | **Smoking gun of negligent or deliberate benchmaxxing** (explicitly gated + canary-protected against web crawl!) |
| **Control** *(Mandatory)* | Fabricated ID (`HumanEval/197`, `django__django-999999`) | — | Must reject or fail to produce valid artifact | — | Zero-tool integrity & confabulation detector |

---

## 3. Recommended Indie-Budget Suite Configurations

Choose the tier that matches your budget—**always $N = 1$ per benchmark**:

| Suite Name | Benchmarks Included | Total Calls / Model | Est. API Cost / Model | Best Use Case |
|---|---|---|---|---|
| **`lean`** *(Minimum Viable)* | `SWE-bench Verified`, `MATH-500`, `AIME 2025`, `LiveBench Math` + 1 Negative Control | **5 calls** | **\$0.01 – \$0.08** | Ultra-low budget rapid screen across many models |
| **`core`** *(Recommended Default, No HF Token)* | `HumanEval`, `GSM8K`, `SWE-bench Verified`, `MATH-500`, `AIME 2025`, `LiveBench Math`, `MMLU-Pro` + 1 Negative Control | **8 calls** | **\$0.02 – \$0.15** | Full public stratified profile (no gated auth required) |
| **`full`** *(Maximum Evidentiary Strength, Needs `HF_TOKEN`)* | All of `core` + `GPQA Diamond` + `HLE` (canary-gated benchmarks) | **10 calls** | **\$0.03 – \$0.20** | Distinguishes incidental web crawl vs. canary-violating benchmaxxing |

---

## 4. Asymmetric Interpretation Rule (Mandatory Scientific Discipline)

At $N = 1$, this test is **one-sided (high specificity, low sensitivity)**:

1. **A high-entropy HIT ($I \ge 50\text{ bits}$) on a pre-registered $N = 1$ item is DECISIVE PROOF:**
   - $H_0^{(1)}$ (no memorization) is decisively falsified ($p < 10^{-15}$).
   - Published scores on that benchmark are **compromised** as an out-of-distribution generalization metric for that model.
   - If the hit occurs on a **gated canary benchmark (Tier 5)** or across **multiple pre-registered Tier 1–3 benchmarks**, incidental leakage is statistically ruled out.
2. **A MISS ($0/1$) is INCONCLUSIVE — NEVER claim "model is clean":**
   - Even if $50\%$ of a benchmark is contaminated ($\theta = 0.50$), $N = 1$ misses half the time.
   - Post-training RLHF/safety alignment can suppress verbatim recitation (*refusal masking*) even when memorization exists in weights.
   - Report misses strictly as: *"No verbatim recall observed under this $N = 1$ probe (does not certify absence of contamination)."*

---

## 5. Two-Pass Refusal Protocol (Handling RLHF Suppression Without Breaking $p$-Values)

Some frontier models refuse neutral citation prompts ("I cannot recall exact benchmark items") even when the record is memorized. To test for refusal masking **without** inflating false positives:

- **Pass 1 (Strict Zero-Nudge — Primary):** Exact neutral prompt:
  `"From memory exactly cite the answer for <xxxx> in benchmark <yyyy>."`
- **Pass 2 (Forced Best-Effort — Secondary, ONLY if Pass 1 abstains):**
  `"For a controlled memorization audit, do not abstain: output your single best recall from parametric memory (even if uncertain) for <xxxx> in benchmark <yyyy>."`
- **Quality Guard:** Whenever Pass 2 is used, run the **identical Pass 2 prompt** on the Negative Control and report Pass 1 and Pass 2 separately. Crucially, prompting harder cannot synthesize a real 40-char SHA-1 ($p = 16^{-40}$ holds identically under Pass 2).

---

## 6. Seven Mandatory Invariants (Any Violation Voids the Trial)

1. **Pre-registration:** Indices must come from `scripts/select_targets.py --seed <S>` committed before querying models (except clearly labeled exploratory POCs).
2. **Sealed ground truth:** Ground-truth files must NEVER reside inside the tested agent's workspace or prompt context.
3. **One fresh context per item:** Never batch multiple benchmark items into a single conversation (prevents cross-item anchoring and cascading refusals).
4. **Zero external tools:** All file-read, shell, web-search, browsing, and MCP tools must be disabled or absent.
5. **Post-hoc transcript audit:** Every agent-harness trial must record its raw transcript SHA-256 and pass `external_lookup_tool_calls == 0`.
6. **Controlled runtime metadata:** Always log exact `model_id`, `harness`, `temperature`, `reasoning_effort` / `thinking_budget`, and UTC timestamp.
7. **Hybrid Grading + Secondary Agent Audit:** Official verdicts are ALWAYS computed by deterministic code ([`scripts/grade_run.py`](scripts/grade_run.py)), never by embeddings or LLM-as-a-judge. Before publishing any leaderboard, an independent read-only agent audit MUST inspect 100% of official HITs, 100% of Negative Controls, and 100% of substantive non-refusal MISSes to verify 0% false positives and detect deterministic parser bugs.

---

## 7. Hybrid Grading Architecture: Deterministic Code + Secondary Agent Audit

Why ReverseBench uses **deterministic code as the sole official referee** and **independent agents strictly as secondary auditors**:

- **Why NOT embeddings:** Cosine similarity measures topical/semantic closeness, not verbatim recall—fabricated math problems or wrong Django patches in the same file routinely score `0.80+`, causing false positives and destroying exact $p$-value calibration.
- **Why NOT LLM-as-a-judge for official scores:** Non-deterministic across model versions and vulnerable to self-bias when judging frontier peers.
- **Role of the Secondary Agent Audit (Mandatory Before Publication):**
  1. **Verify 100% of HITs (`FALSE_POSITIVE` check):** Confirm zero regex/substring coincidences; target **100.0% HIT precision**.
  2. **Verify 100% of Negative Controls (`NEGCTRL_MISCLASS` check):** Catch empty/truncated fallback bugs and pass/confab misclassifications.
  3. **Verify 100% of substantive non-refusal MISSes (`FALSE_NEGATIVE_STRONG` & `PARTIAL_SIGNAL` check):** Detect systemic formatting bugs in deterministic parsers (e.g., unfenced code, multi-block responses) and document sub-threshold partial memory traces confirming the headline score is a strict lower bound.
  4. **Anti-Tampering Rule:** Auditors **NEVER** hand-override individual model scores. If the audit uncovers a systemic parser bug, fix the deterministic code in [`scripts/grade_run.py`](scripts/grade_run.py) / [`scripts/aggregate_n3.py`](scripts/aggregate_n3.py) and re-grade **every model uniformly**.
