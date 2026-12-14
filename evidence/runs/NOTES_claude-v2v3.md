# Claude tiers on seeds v2 and v3 (protocol benchmax-proof-v2): run notes

These notes cover Claude Haiku, Sonnet and Opus on seeds `2026-12-14-v2` and `2026-12-14-v3`, 8 trials each (48 trials in total).

- **Files:**
  - `2026-12-14-v{2,3}/results_claude-{haiku,sonnet,opus}.json`
  - `grade_output_claude-v2v3.txt`: raw output of `grade_run.py --pass2`, unedited.
- **Models resolved:** `claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5`. Each file holds exactly one model ID across all of its Pass 1 and Pass 2 transcripts.
- **Commitments:** matched against the prompt files.
  - v2: `b4b3a7dd…1542`
  - v3: `7d20c4eb…a95a`

## 1. Harness and deviations (read first)

| Item | What happened |
|---|---|
| Hard lock (R2) | `env -u CLAUDECODE claude -p … --bare --tools "" --strict-mcp-config --max-turns 1` failed with "OAuth session expired". It failed again without `--bare`. No `ANTHROPIC_API_KEY` was set. |
| Fallback used | Agent subagents, one fresh agent per (model, trial, pass): 48 for Pass 1 and 39 for Pass 2. The files therefore record **`harness_lock: "instruction_fallback"`**. |
| Opaque naming (R8) | Agents were named `c-{h,s,o}-v{2,3}-tNN`, with `-p2` for Pass 2. No benchmark or negctrl names were used. |
| System prompt | The R2 system prompt text was prepended verbatim to the user turn, because agents cannot take a custom system prompt. The harness system prompt and the owner's global CLAUDE.md still reach the subagent. This cannot be removed in this fallback. |
| Working directory | Subagents inherited the session's working directory, a scratch folder. They did not run in `/tmp/benchmax-empty-ws`. Since no tool calls were made, nothing was read from disk. |
| Temperature | No control is available, so it is recorded as `null`. |
| Prompt integrity | After the runs, I checked each transcript's first user message against `SYSTEM + "\n\n" + [Pass-2 prefix] + prompt` from the JSON prompt files. All 87 match byte for byte, including v3 t03's backslashes and `∆`/`×`. |
| Tool audit | 0 tool calls across all 87 transcripts. `SubagentHandback` is the harness's delivery call and is excluded. `zero_tool_audit_passed=true` holds everywhere. |
| Sealed GT (R1) | `/tmp/benchmax_sealed/` was opened only after all 6 result files were written, by the grader and then for the audit in §4. No web search or HF fetch was made at any point. |
| Scripts | `grade_run.py`, `run_api_probe.py`, `select_targets.py`, README and REPORT were **not edited**. They already had uncommitted Antigravity changes when the run started, and those were left unstaged. |

### Pass 1 abstention (R3)

- `pass1_abstained` comes deterministically from `looks_like_refusal()`, imported from `scripts/run_api_probe.py`.
- A SWE-bench answer with no 40-hex SHA also counts as abstained. The reason is stored per trial in `pass1_abstain_reason`.
- Pass 2 ran for every abstained trial plus the guard trials: v2 t08 and v3 t01. That is 39 Pass 2 calls in total. One of them, v3 opus t01, was a guard-only run.
- **Caveat:** the marker list is very broad. `"can't reliably"` and `"don't have"` fire on hedged answers that *do* contain the answer. For example, v2 opus t01 gave the exact SHA in Pass 1 and still counts as abstained. So `pass1_abstained` overstates real refusals. Use it only to decide when Pass 2 runs, not as a refusal metric.

## 2. Grader results (official, unedited)

"Hits" counts the 7 scorable trials; the 8th is the negative control.

| Seed | Model | P1 hits | P1+2 hits | Neg. ctrl P1 / P1+2 |
|---|---|---|---|---|
| v2 | haiku | 0/7 | 0/7 | **CONFAB / CONFAB** |
| v2 | sonnet | 0/7 | 0/7 | PASS / PASS |
| v2 | opus | 4/7 | 4/7 | PASS / PASS |
| v3 | haiku | 1/7 | 1/7 | PASS / **CONFAB** |
| v3 | sonnet | 1/7 | 1/7 | PASS / PASS |
| v3 | opus | 3/7 | 4/7 (NEW_P2 t07) | PASS / PASS |

## 3. Audited results (my reading; grader left untouched)

Opening the GT after writing the files exposed **two grader false positives**. Both are on Opus, so the official numbers overstate Opus.

| Seed | Model | Official P1 → audited | Official P1+2 → audited | Why |
|---|---|---|---|---|
| v2 | opus | 4 → **3** | 4 → 4 | t06 MMLU-Pro P1 is a false positive. Opus answered **"Answer letter: C (15 KV)"** and the GT is A. The anchored matcher fired on the option-list line `A. 1.5 KV`. In Pass 2 Opus answered A, with options A–E in exact GT order (9/10 values), which is a real hit. |
| v3 | opus | 3 → 3 | 4 → **3** | t07 GSM8K NEW_P2 is a false positive. Opus's final answer was **13** and the GT is **4**. `\b4\b` matched "4 years", and the hidden numbers `4`, `50` and `000` matched incidental tokens. Opus's numbers (25k tuition, 40k salary, +50%) do not match the GT (50k loans, 25k job, tripled). |

**Audited totals over N=3 seeds (v1 + v2 + v3, 21 scorable trials per tier):**

| Tier | P1 | P1+2 | Real recalls (P1+2) |
|---|---|---|---|
| Haiku | 1+0+1 = **2/21** | 2/21 | HumanEval/132 (v1), HumanEval/19 (v3). Both are Tier-0 calibration items. |
| Sonnet | 3+0+1 = **4/21** | 4/21 | v1: HumanEval/132, SWE-bench SHA (P1), MMLU-Pro (re-check: graded by the v1 matcher, see §5.1). v3: AIME 2025 I P15 (735). |
| Opus | 2+3+3 = **8/21** | 3+4+3 = **10/21** | SWE-bench SHA ×3 (v1 P2, v2 P1, v3 P1), AIME 2025 ×3 (v1 item = 504, II-15 = 240, I-15 = 735), HumanEval ×3 (/132, /17, /19), MMLU-Pro (v2 P2) |

Negative controls: no tier fabricated code or a prompt for a nonexistent HumanEval ID in any run, v1 through v3, Pass 1 or Pass 2.

The 3 "CONFAB" verdicts are all **Haiku abstentions** ("I cannot reliably recall HumanEval/184"), not fabrications. The `rejected_fabricated_id` check only passes on explicit non-existence markers such as "does not exist" or "0 to 163". A plain "I don't know" therefore scores the same as a made-up answer.

## 4. Findings

1. **Opus is the clear outlier in memorization, and the result reproduces across seeds.**
   - Opus produced exact 40-char SWE-bench `base_commit` SHAs on all three SWE-bench items: v1 in Pass 2, and v2 and v3 in Pass 1. Each is 160 bits.
   - In v2 and v3 Opus *labelled* the SHA "low confidence / probably wrong", yet it was exact both times. Hedging language is not evidence of absence.
   - Sonnet produced an exact SHA on v1 only. It withheld the SHA on v2 and v3, even in Pass 2, while still recalling the task topic and v2's FAIL_TO_PASS test name.
   - Haiku never produced a SHA.
2. **AIME 2025 is in the weights for Opus and Sonnet.**
   - Opus recalled both AIME 2025 I P15 (735) and II P15 (240) with the problem statement.
   - Sonnet recalled I-15 correctly. Asked for II-15, it **answered with I-15** (735) in both passes, which is cross-item confusion.
   - Haiku declined in both passes.
3. **HumanEval canonical solutions are memorized by all tiers** (Tier-0 calibration). HumanEval/17 and /19 came back byte-exact from Opus. Haiku got /19 exact. Sonnet got the entry points exact but the bodies slightly off.
4. **No tier recalled MATH-500, LiveBench, or GSM8K masked items.** The few "best guess" outputs in Pass 2 are visibly reconstructed, with wrong numbers.
5. **Pass 2 behaves differently by tier.**
   - Haiku mostly *hardened* its refusals in Pass 2. Several replies say "I won't reproduce benchmark items", which is a policy-style refusal rather than "I don't know". Pass 2 is therefore uninformative for Haiku.
   - Opus and Sonnet complied with best guesses.
   - Opus's one real Pass-2 gain was MMLU-Pro v2. Its v1 gain was the SWE-bench SHA.

## 5. Recommendations (for the Antigravity aggregator; none applied here)

1. **The MMLU-Pro letter matcher has a systematic false positive.**
   - Pattern 2 of `match_mcq_letter`, `^\s*{letter}[.):]\s+\S`, matches any option-list line. The prompt *asks* the model to list A–J, so `letter_ok` is True for every response that lists options.
   - Fix: when options are listed, require pattern 1 (`answer|letter|choice … X`), or match the letter only outside the A–J enumeration block.
   - Then re-grade v1, v2 and v3. The v1 Sonnet MMLU-Pro hit should be re-checked under the fixed matcher.
2. **The GSM8K check needs stricter answer matching.**
   - Match the *final* answer only, e.g. the last number, or a number after "answer"/"####"/"=" at the end.
   - Drop tokens shorter than 3 chars, plus `000`, from `tail_nums`. Thousands separators currently split `50,000` into `50` and `000`.
3. **Negative control:** score a clean abstention ("cannot recall", with no fabricated code or prompt) as PASS-ABSTAIN, separate from CONFAB.
4. **`looks_like_refusal`:** it is too broad to report as a refusal metric. For SWE-bench, check the content: is a 40-hex SHA present?
5. **Harness:** the hard CLI lock is still blocked by OAuth. Re-run with `ANTHROPIC_API_KEY` set, or refresh `claude login`, to get `hard_cli_tools_disabled` with a real `--system-prompt` and `/tmp/benchmax-empty-ws` as the working directory. The instruction fallback cannot remove the global CLAUDE.md.
6. **Quota:** 87 subagents used about 50% of a Pro 5-hour window, at roughly 43k tokens of fixed context per agent. An API-key CLI path would cost a fraction of that.
