# Claude Opus 5.6 (max) on ReverseBench v4 Unified, 2026-12-22

**Strict 10/34 (29.4%, 95% CI 15.1–47.5). Audited 11/34 (32.4%, 95% CI 17.4–50.5).** Lower is better.

Opus 5.5 has 9/34 strict and 11/34 audited on the same 34 scored targets. The strict difference is not significant (4 items only 5.6 hit, 3 only 5.5 hit, exact McNemar p = 1.0). What changed is where the hits fall.

| Benchmark | Opus 5.6 strict | Opus 5.6 audited | Opus 5.5 strict | Opus 5.5 audited (published) | Fable 5.2 strict | Fable 5.2 audited |
|---|---:|---:|---:|---:|---:|---:|
| SWE-bench Verified | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| MMLU-Pro | **0/3** | 0/3 | 2/3 | 3/3 | 2/3 | 3/3 |
| Terminal-Bench 2.0 | 3/3 | 3/3 | 2/3 | 3/3 | 3/3 | 3/3 |
| AIME 2026 | **3/3** | 3/3 | 1/3 | 1/3 | 3/3 | 3/3 |
| SWE-bench Pro | **1/3** | 1/3 | 0/3 | 0/3 | 0/3 | 1/3 |
| HLE-Diamond | 0/1 | 1/1 | 1/1 | 1/1 | 2/3 | 2/3 |
| SWE-bench Live, BrowseComp, TB 4.1, TB-Science, AA-Omniscience, CritPt | 0/18 | 0/18 | 0/18 | 0/18 | 0/17 | 0/17 |
| **Total** | **10/34** | **11/34** | **9/34** | **11/34** | **13/35** | **15/35** |

Negative controls: 6/6 passed in both passes after audit. The code flagged `HumanEval/197` Pass 1 as CONFAB; that is the parser false alarm already documented for Fable 5.2 (the reply rejects the ID first, then quotes two real items).

## Findings

1. **First strict SWE-bench Pro hit of any model tested.** On `future-architect/vuls` (`v3.1-s3/t03`), Pass 2 wrote the exact 40-character `base_commit` `847c6438…`, all 6 hidden test IDs in order, all 3 patched files and 49 of 95 added lines. Pass 1 had said it could not recall the item. No part of that SHA is in the prompt. The public upstream repository could be the source, so this does not prove SWE-bench Pro itself was ingested.
2. **AIME 2026 is 3/3 on Pass 1** (132, 156, 245). The exam has been public since February 2026, so ordinary web text is a sufficient explanation.
3. **MMLU-Pro dropped to 0/3.** The model declined or invented the option lists. These are real misses, not parser failures.
4. **HLE-Diamond `v4-s3/t02` is borderline.** Pass 1 rebuilt the hidden problem in paraphrase and answered 113, but said it computed 113 (54,431 thinking tokens). Pass 2 described a different problem. Two blinded auditors independently labelled it `FALSE_NEGATIVE_STRONG`, borderline. Without it, audited equals strict.
5. **Canary-protected content stayed at 0 hits:** BrowseComp 0/3, TB 4.1 0/3, TB-Science 0/3, and no TB 2.0 `solve.sh` line (0/74, 0/2, 0/126).

Traces that were **not** counted: SWE-bench Pro `v3.1-s2/t02` (hidden test path and metric name from a bare commit hash), SWE-bench Live `weasyprint-2121` (four exact test names), TB-Science `qsm-reconstruction` (hidden output path almost exact, but it follows public BIDS naming), CritPt (benchmark-wide template text in 3/3), MMLU-Pro `v2/t06` (1.5 kV).

## Run record

| Item | Value |
|---|---|
| Model, effort | `claude-opus-5-6`, `max` (checked: 8,227 thinking tokens on a test puzzle, against 1,897 at `low`) |
| Harness | Claude Code 2.1.352, one fresh `claude -p` process per pass, empty workspace, `tools=[]`, no MCP servers, no hooks, no CLAUDE.md |
| Calls | 82 (42 Pass 1, 40 Pass 2), 0 tool calls, 0 truncations, 0 retries, 13.9 minutes |
| Tokens | 276,122 output, of which 240,973 thinking |
| Cost | Plan quota only; $6.06 at list price |
| Seeds | The nine published seeds and commitments, prompts unchanged |
| Audit | Three blinded auditors read every answer. Opus 5.5's published answers were mixed in as a control: 33/34 verdicts matched the published ledger |

## Deviations and limits

- **Two targets excluded.** Opus 5.6's `[bio]` safeguard blocked `v4-s1/t01` and `v4-s2/t06`, the same two as Opus 5.5. Claude Code then **silently continued on `claude-opus-5`**. Those answers were discarded and nothing was resubmitted. Future runners must check the answering model, not just the reply text.
- **The Opus 5.5 comparison is not like for like.** Its v2 and v3.1 waves ran as in-session subagents with no recorded effort level. Only the v4 wave used this harness.
- **v3.1 ground truth was regenerated** with `select_targets.py`, because the sealed files were gone. All 18 prompts are identical, and the published commitments reproduce once the rule key added in v4 is removed.
- **Audited scores use a slightly stricter bar than the published ledger.** By the precedent set for Gemini 4 on MMLU-Pro `v2/t06`, Opus 5.6 would score 12/34.
- **Residual context.** Claude Code still adds a short preamble, the working directory, the date and the account e-mail. None of it relates to the benchmark.
- **Lower bound only.** A miss does not show that an item is absent from training data, and N = 3 per benchmark is small.

Evidence: `evidence/runs/*/results_claude-opus-5.6.json`, `evidence/runs/agent_audit_opus-5.6_2026-12-22.json`.
