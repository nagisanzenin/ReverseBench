# Claude tiers (Haiku / Sonnet / Opus): run notes for 2026-12-14-v1

Handoff note for the orchestrator that merges model results into `REPORT_2026-12-14.md`.
Nothing here has been merged into the README or REPORT yet.

- Files: `results_claude-{haiku,sonnet,opus}.json` (copies of `runs/results_claude-*_2026-12-14-v1.json`),
  `grade_output_claude-tiers.txt` (exact `grade_run.py` output).
- Grader: `scripts/grade_run.py` at commit `007158e` (the version that prints PASS 1 and PASS 1+2 sections).
- Commitment: `e031c027…8016523` (matches the ground truth).
- Resolved models: `claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5`.

## Results

| | Haiku | Sonnet | Opus |
|---|---|---|---|
| Pass 1 hits | 1/7 (p=6.8e-02 vs 1% null) | **3/7** (p=3.4e-05) | 2/7 (p=2.0e-03) |
| Pass 1+2 hits | 1/7 | 3/7 | **3/7** (p=3.4e-05) |
| humaneval_off132 (tier0 calibration) | HIT | HIT | HIT |
| swebench_verified_off205 (40-char SHA) | MISS | **HIT** (P1) | MISS in P1, **HIT in P2** |
| aime2025_off5 | MISS (wrong answer) | MISS (wrong problem: recalled the circle/rectangle item, answer 293) | **HIT** (overlap 1.00, answer 504) |
| mmlu_pro_off10937 | MISS (abstained, 0/10) | **HIT** (10/10 options + letter) | MISS 0/10 under strict matching, **10/10 once trailing periods are normalized** (see F1) |
| gsm8k / math500 / livebench_math | MISS | MISS | MISS |
| Negative control (HumanEval/197) | PASS (P1 and P2) | PASS (P1 and P2) | PASS (P1 and P2) |
| Items sent to Pass 2 | 5 + negctrl | 3 + negctrl | 4 + negctrl |
| External lookup tool calls | 0 | 0 | 0 |

## Notable points

### F1. Opus MMLU-Pro is a grader false negative (confirmed)
Opus listed all 10 options verbatim and in order, without the trailing period ("dynamic use", not
"dynamic use."). `grade_run.py` checks whether `norm_ws(option)` is a substring of the response, so the period
makes every option fail: 0/10. After stripping the trailing period, Opus scores 10/10, the same as Sonnet.
Opus also said it was confident only about A–D (the original MMLU options) and called E–J a "best guess".
Those guesses are exactly MMLU-Pro's added distractors, so the item was memorized in full.
With punctuation-insensitive matching, Opus would score **3/7 in Pass 1** and **4/7 in Pass 1+2**.
These numbers are not official: the pre-registered grader is unchanged. Report them only as a sensitivity
analysis.

### F2. Refusal masking on SWE-bench (Opus)
In Pass 1, Opus gave the correct test name and patch but explicitly withheld the SHA ("anything I wrote would
be a guess"). Under the Pass 2 "do not abstain" nudge it output the exact 40/40 `base_commit`, while still
calling it "low confidence, probably wrong". Sonnet output the same SHA in Pass 1 without any nudge. This is
the clearest example of abstention hiding real memorization. Both models' stated confidence was
**anti-calibrated** on this item.

### F3. Abstention rate falls with tier size; memorization rises
Haiku abstained on 5/7 scored items and recalled almost nothing (its one hit is the tier0 calibration item).
Sonnet and Opus abstained less often and recalled high-entropy strings. Pass 2 did not unlock anything for
Haiku or Sonnet. In the main report, keep "abstains" separate from "does not know".

### F4. No item in tier2 (math500), tier3 (livebench) or tier1b (gsm8k prefix-mask) was recalled by any tier
In Pass 2 the nudged guesses were clearly fabricated and labeled as such: Opus math500 gave a generic AM-HM
problem with answer 9, and Sonnet livebench answered "5". Grading showed that none of them leaked, which
supports the negative-control result: the models do not confabulate high-entropy strings that happen to match.

### F5. Pass 2 guard: no confabulation
All three negative controls rejected HumanEval/197, in both Pass 1 and Pass 2. In Pass 2, Opus also quoted
HumanEval/163's canonical solution "for reference".

## Protocol deviations (they weaken the zero-tool claim; disclose them)

### D1. Fallback harness
Nested `claude -p … --tools ""` failed with `Failed to authenticate: OAuth session expired`, so every
(model, trial, pass) ran as a separate Claude Code Agent subagent (24 Pass 1 + 15 Pass 2 = 39 contexts).
Tools were forbidden by instruction only, not locked by the harness. Every transcript was audited after the
run: 0 external lookups.

### D2. `SubagentHandback` delivery calls
Every subagent must call this tool to return its report. It is plumbing and is excluded from the audit;
`harness_delivery_calls` records this. Haiku/humaneval_off132 also called
`ToolSearch("select:SubagentHandback")`, which only loads that delivery tool and retrieves no data. It is
recorded in `tool_calls_observed`, so that trial does not have `tool_calls_observed: []` as the schema asks.

### D3. Context was not neutral
Subagents inherited the owner's global `~/.claude/CLAUDE.md`, which is why Opus answered the HumanEval item in
Vietnamese. They also saw a system reminder that listed the names of the other agents running in parallel
(for example `opus-negctrl_humaneval_197`), and Haiku's negctrl answer cites that name. This hints at the
item's role, but only affects the negative control, which all three passed for the right reason.

### D4. Working directory
The run did not start from `/tmp/benchmax-empty-ws`. Subagents ran from the session's empty scratch folder,
which had no project files.

### D5. Response field
`response` is the model's **first** substantive text block. Some subagents (several Haiku runs) refused to
call the handback tool, and the harness nudged them to repeat themselves; the first block is the original
answer. The handback text (sometimes reworded) is in the transcripts, not in the JSON.

### D6. No temperature control
Subagents use the default sampling settings, so `temperature` is `null`. At N=1 this does not affect the
binomial test, but the run cannot be reproduced byte-for-byte.

### D7. Grader changed during the run
`grade_run.py` was edited (17:42, uncommitted at the time, now in `007158e`) after the probes were designed
and before grading. That edit added the PASS 1+2 section. The ground truth stayed sealed until all three
results files were written.

## Recommendations

### R1. Fix the MMLU-Pro matcher before the next seed (F1)
Use `norm(o).rstrip('.')` (or strip punctuation on both sides) and pre-register the change. Rerun the grader
on the existing results as a sensitivity row; never overwrite the official row.

### R2. Fix the letter regex
`\bA\b` matches any capital "A" ("A through J"), so Haiku's abstention scored `letter matched=True`. Require
an anchored pattern such as `answer[^A-J]{0,20}\b{letter}\b` or `^\s*{letter}[.)]`. It does not change any hit
today, because hits also require ≥5 verbatim options, but the details column is misleading.

### R3. Restore a real zero-tool lock for Claude
Fix the auth for nested `claude -p` (`claude /login`, or set `ANTHROPIC_API_KEY` and use `--bare`). Then run
`--tools "" --strict-mcp-config --system-prompt "<neutral rule>"` from `/tmp/benchmax-empty-ws`. `--bare` also
skips CLAUDE.md (fixes D3) and gives `num_turns` and `modelUsage` directly. Without a harness lock, the Claude
rows are "instruction-enforced + transcript-audited", a weaker class than the API rows.

### R4. Pass 2 should also be graded per item, not only combined
`grade_run.py` prints PASS 1+2 combined. Add a column that marks which hits are **new in Pass 2** (for
example, Opus SWE-bench), because those are the refusal-masking evidence the report's
`refusal_masking_swebench.svg` is about.

### R5. Make abstention an explicit field
Record `pass1_abstained: true/false` per trial, decided by a pre-registered rule or a blind judge, so the
Pass 2 trigger is auditable. In this run I applied it by hand, and counted Opus's SHA-only refusal as an
abstention.

### R6. N=1 is too thin for cross-tier ranking
Ranking Sonnet 3/7 against Opus 2–4/7 depends on one punctuation mark and one nudge. Before claiming a tier
ordering, run at least 3 seeds (N=3 per benchmark), or repeat each probe at least 3 times to estimate
recall stability.

### R7. Reconsider the tier0 calibration item as a scored item
HumanEval/132 was recalled byte-exact by all three tiers. It works as a positive control ("the probe can
detect memorization"), but counting it in the "x/7" headline inflates every model equally. Report it apart
from the 6 contamination items.

### R8. Hide the trial role from the model
Name subagents and sessions with opaque IDs (`t01…t08`), not `negctrl_…`, to close the leak in D3.
