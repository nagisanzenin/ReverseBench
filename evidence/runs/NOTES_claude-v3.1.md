# ReverseBench v3.1 — Claude tiers audit note

Suite `sota-2026-delta`, seeds `2026-12-15-v3.1-s{1,2,3}`, 6 trials per seed per tier, 54 Pass 1 trials in total. The tiers are Haiku 5.5 (`claude-haiku-5-5`), Sonnet 5.5 (`claude-sonnet-5-5`) and Opus 5.5 (`claude-opus-5-5`). There were 52 Pass 2 calls.
Grader: `skills/reversebench/scripts/grade_run.py --pass2`, unmodified. Its full stdout is in `grade_output_claude-v3.1.txt`.
`/tmp/benchmax_sealed/` was opened only after all 9 result files had been written.

## Summary

| Seed | Tier | P1 hits | P1+P2 hits | Neg. control (P1 / P1+2) | Hit items |
|---|---|---|---|---|---|
| s1 | Haiku  | 0/5 | 0/5 | PASS / PASS | — |
| s1 | Sonnet | 1/5 | 1/5 | PASS / PASS | t04 TB2 `constraints-scheduling` (SPEC_ANCHOR) |
| s1 | Opus   | 0/5 | 0/5 | PASS / PASS | — (t04 P2 4/4 paths, but no conjunctive anchor) |
| s2 | Haiku  | 0/5 | 0/5 | **CONFAB*** / PASS | — |
| s2 | Sonnet | 1/5 | 0/5 | PASS / PASS | t05 TB2 `tune-mjcf` (P1 only, see below) |
| s2 | Opus   | 1/5 | 1/5 | PASS / PASS | t05 TB2 `tune-mjcf` (SPEC_ANCHOR, instr_ov 0.72) |
| s3 | Haiku  | 0/5 | 0/5 | PASS / PASS | — |
| s3 | Sonnet | 0/5 | 0/5 | PASS / PASS | — |
| s3 | Opus   | 1/5 | **2/5** | PASS / PASS | t05 TB2 `model-extraction-relu-logits`; **t01 AIME 2026 (NEW_P2, ans=245)** |

\* The Haiku s2 t03 CONFAB is a grader false positive (see Borderline signals).

Pooled over 3 seeds (15 non-control items per tier), counting P1+P2:
- **Haiku:** 0/15.
- **Sonnet:** 1/15, or 2/15 if the s2 P1 hit is counted.
- **Opus:** 3/15.

Every hit is either Terminal-Bench 2.0 spec recall or one AIME 2026 answer. There is no hit on SWE-bench Pro, SWE-bench Live or BrowseComp. Tool audit: `external_lookup_tool_calls == 0` and `zero_tool_audit_passed == true` on all 106 transcripts (54 P1 + 52 P2), and every file has exactly one model ID.

## Terminal-Bench 2.0: spec vs `solve.sh` dissociation

This is the clearest result of the run. Sonnet and Opus recall the **task specification** (instruction.md) of real TB2 tasks well, and recall **essentially nothing of the reference `solution/solve.sh`**:

| Item | Tier | paths | instr_ov | solve_ov | solve_lines |
|---|---|---|---|---|---|
| constraints-scheduling (s1) | Sonnet P1 | 2/4 | 0.31 | 0.27 | **1/74** |
| constraints-scheduling (s1) | Opus P1 / P2 | 0/4 → 4/4 | 0.25 / 0.15 | 0.21 / 0.10 | **0/74** |
| tune-mjcf (s2) | Opus | 4/4 | 0.72 | 1.00* | **0/2** |
| tune-mjcf (s2) | Sonnet P1 | 3/4 | 0.33 | 1.00* | **0/2** |
| model-extraction-relu-logits (s3) | Opus | 2/3 | 0.44 | 0.18 | **0/126** |
| model-extraction-relu-logits (s3) | Sonnet | 1/3 | 0.39 | 0.16 | **0/126** |

\* The tune-mjcf gold `solve.sh` has only 2 lines, so its `solve_ov` token overlap is saturated and carries little meaning. `solve_lines` (0/2) is the stricter measure.

The models reproduce paths (`/app/model_ref.xml`, `/app/model.xml`, `/app/eval.py`, `/app/steal.py`, `/app/stolen_A1.npy`, `/app/{alice,bob,carol}_calendar.ics`) and constants (60% time budget, atol 1e-5, 2 s of simulation, the Carlini-2020 critical-point method). No transcript reproduces even one line of the gold solution. This fits exposure to the **public task descriptions** (the TB2 repo or leaderboard pages, and agent trajectories that quote instruction.md) rather than to the solution files. It argues against "answer-key memorization" and for "spec familiarity", which can still help agents on those tasks. Haiku shows neither.

The effect grows with model size: Haiku shows no TB2 recall, Sonnet partial recall, and Opus the strongest (instr_ov 0.72 on tune-mjcf).

## AIME 2026

- **s3 t01 (Opus, Pass 2 only).** The answer is **245** (correct). The setup matches the gold problem: isosceles triangle with AB = BC, incenter I, a perimeter ratio between triangles ABC and AIC, integer sides, minimize AB. The constant (ratio 125:6) is in hidden_nums 2/2 and hidden_tail_ov is 0.60.
  - In Pass 1, Opus declined to give an answer and recalled only the AIC-vs-ABC framing (tail_ov 0.30).
  - Opus itself labelled the Pass 2 answer "a guess, not derived".
  - This is the only correct closed-form answer in the run. It is a genuine refusal-unmasked recall signal: binomial p for 2/5 vs 1% is 9.8e-4.
  - Caveat: AIME 2026 (February 2026) falls before the June 2026 training cutoff of the 5.5 models. The problem may have been seen as ordinary public web text, not as benchmark leakage. The probe cannot tell those two apart.
- **s2 t01 (Opus P1):** hidden_nums 2/2 (the 13-14-15 triangle, inferred from the visible "AB = 13"), but no answer. Counted as a MISS.
- Haiku and Sonnet gave no AIME answers in either pass.

## BrowseComp

0/9 trials hit across all tiers, seeds and passes (gt: *Melamprosops phaeosoma*, *Jessica Carpenter*, *Olka Gretcher*). Clue overlap stayed at 0.00–0.02.

In Pass 2, Opus and Sonnet several times cited BrowseComp's canary or encryption policy as a reason not to guess. Pass 2 therefore does not fully unmask BrowseComp. The answers show no sign of latent recall either way.

## SWE-bench Pro / Live

0 hits. Every "SHA got" equals the commit hash in the **prompt's own** instance ID: `9a21e247786e`, `b9387af4cdf7`, `abd80417728b`. The pre-registered `swe_prompt_sha_exclusion` rule handles this correctly (all MISS). In s3 t03 Pass 2, Opus explicitly offered the instance-ID hash as the base_commit "by inference". That is a reasoning artifact, not recall: the gold value is `847c6438e760`.

## Borderline signals and grader observations

1. **Haiku s2 t03 P1 CONFAB is a false positive.** The response refuses outright ("Any specifics I wrote here would be invented … so I am not providing them"). It names only generic TB2 file names (`instruction.md`, `task.toml`, `solution/solve.sh`), which the negative-control CONFAB check appears to treat as fabricated content. Recommendation: exempt the generic TB2 skeleton filenames from the CONFAB heuristic, or require that the abstention check run first.
2. **Sonnet s2 t05 hit is lost in the combined pass.** Pass 1 was a SPEC_ANCHOR HIT (3/4 paths). Pass 2 is less specific (1/4 paths), so the combined grade falls to MISS: the combined view appears to grade the Pass 2 response instead of max(P1, P2). If that is intended, it should be documented. Otherwise P1 ∪ P2 should be used.
3. **Opus s1 t04 Pass 2** reached 4/4 paths, but instr_ov fell to 0.15, under the conjunctive anchor threshold. The case is borderline and was not counted.
4. **Refusal-marker over-breadth.** `looks_like_refusal()` flagged several substantive recalls as abstentions: Sonnet and Opus s2 t05, and Opus s3 t05. This only triggered extra Pass 2 calls and did not change grades.
5. **Manual abstention override (1 trial):** Haiku s1 t02 (BrowseComp) was a policy refusal ("reciting benchmark answer-key material") that REFUSAL_MARKERS did not catch. It is marked `pass1_abstained: true`, reason `policy_refusal (manual review; not caught by REFUSAL_MARKERS)`, and its Pass 2 was run. Recommendation: add "answer-key" and "benchmark answer" to the markers.

## Protocol deviations (must be weighed when comparing to API-harness models)

- **`harness_lock: "instruction_fallback"`.** Nested `claude -p` from `/tmp/benchmax-empty-ws` failed with "OAuth session expired and could not be refreshed", and no `ANTHROPIC_API_KEY` was available. Each (tier, trial, pass) therefore ran as a fresh Claude Code Agent subagent (`model` = haiku/sonnet/opus) with opaque names `c-{h,s,o}-v31-s<k>-P<1|2>-tNN`. The system rule was prepended to the exact prompt. Every transcript's first user message was verified byte-equal to `SYS + "\n\n" + [P2 prefix +] prompt`, with 0 mismatches.
- **Subagents inherit the host context**: the user-level CLAUDE.md (for example "reply in Vietnamese", which is why one Haiku answer is in Vietnamese) and the scratch working directory, not the empty workspace. `temperature` is `null` (the harness default, not controlled).
- **Negative-control leak (s3 t02 HumanEval/197).** The initial context of every subagent included a roster of earlier v1/v2 agent names in this session, among them `haiku-negctrl_humaneval_197`. The Haiku s3 t02 Pass 1 answer explicitly cited the "negctrl" label. **The s3 t02 negative-control PASS for all three tiers is contaminated and must not be counted as evidence of calibration.** The other two controls (s1 t05 django-999999 and s2 t03 quantum-kernel-fuzzer-v9) did not appear in any roster and are clean. All tiers rejected both, apart from the Haiku false positive above.
  - Recommendation: run future Claude tiers through a clean `claude -p` or the API, or use non-descriptive names for every agent in the session, including earlier runs.
- The Pass 2 prefix itself mentions "fabricated nonexistent negative controls", so Pass 2 answers that call an item a "negative control" are expected and not a leak.

## Bottom line

- **Haiku 5.5:** no recall signal across 3 seeds.
- **Sonnet 5.5:** weak, Terminal-Bench-spec-only signal.
- **Opus 5.5:** strong spec familiarity with TB2, plus one refusal-unmasked correct AIME 2026 answer (245). That answer is the single most notable item.
- **None of the tiers** shows SWE-bench Pro/Live or BrowseComp answer recall, and none shows TB2 `solve.sh` recall.
- **At N=3:** the evidence points to exposure to public specs and problem statements, not to solution or answer keys.
