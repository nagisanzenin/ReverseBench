---
name: reversebench
description: >-
  Run rigorous, pre-registered LLM benchmark contamination audits using ReverseBench:
  SHA-256 hash-locked blind target selection, zero-tool subagent or direct API probing,
  two-pass RLHF refusal unmasking, deterministic high-entropy grading (40-char Git SHAs +
  gold patches, unseen AIME problems, shuffled MMLU-Pro options, masked GSM8K numbers),
  and mandatory parallel read-only Secondary Agent Audit. Use when the user asks to test
  whether an LLM memorized benchmarks, audit contamination or benchmaxxing, run ReverseBench,
  or audit existing ReverseBench trial logs.
---

# ReverseBench — Agent-Orchestrated Contamination Auditor

ReverseBench flips benchmark evaluation: instead of testing whether an LLM can solve a benchmark, it gives **zero external tools** and **only an opaque, SHA-256 pre-registered benchmark ID** to prove verbatim parametric memorization.

**Why ReverseBench is an Agent Skill (not just a Python script):**
1. **Cross-harness zero-tool orchestration:** Audits both direct APIs and agentic harnesses (Antigravity, Claude Code, Codex CLI, Cursor) by spawning isolated zero-tool subagents, sealing ground truth outside the workspace, and verifying raw transcripts (`external_lookup_tool_calls == 0`).
2. **Adaptive two-pass refusal unmasking:** Detects RLHF refusal masking on Pass 1, triggers paired Pass 2 forced best-effort probing alongside a fabricated Negative Control, and handles reasoning-model timeouts transparently.
3. **Hybrid grading with mandatory parallel Secondary Agent Audit:** Deterministic Python code computes official scores (0% false positives, exact $p$-values, 100% reproducible), while parallel read-only audit subagents inspect 100% of HITs, Negative Controls, and substantive non-refusal MISSes to catch parser bugs and document lower-bound partial memory traces.

All bundled scripts live in [`./scripts/`](./scripts/) and use **Python 3.10+ stdlib only** (zero pip dependencies).

---

## Seven Mandatory Invariants (Any Violation Voids the Run)

1. **SHA-256 pre-registration:** Always select targets via `./scripts/select_targets.py` and record `COMMITMENT_SHA256` before querying any model. Never hand-pick items.
2. **Sealed ground truth:** Store `ground_truth_<seed>.json` strictly **outside** the probed workspace (e.g., `/tmp/benchmax_sealed/`). Never expose it to a probed subagent.
3. **One fresh context per trial:** Never batch multiple benchmark items into one conversation or session.
4. **Zero external tools:** Disable or omit all file-read, shell, web-search, browsing, and MCP tools on every probed call/subagent.
5. **Post-hoc transcript audit:** Record raw response/transcript SHA-256 and assert `external_lookup_tool_calls == 0` for every trial.
6. **Paired Negative Control:** Always run the identical Pass 1 and Pass 2 prompts on the fabricated nonexistent ID (`HumanEval/197`, `/184`, etc.) to separate real recall from confabulation.
7. **Anti-tampering grading:** Official scores come strictly from deterministic `./scripts/grade_run.py`. Secondary audit agents NEVER hand-override a model's score—if an audit finds a systemic parser bug, fix `./scripts/grade_run.py` and re-grade **every model uniformly**.

---

## End-to-End Execution Procedure

### Phase 0 — Scope, Suite & Budget Gate
Before running probes, confirm:
- **Target model(s) and harness:** Direct API (`openai_compat` / `anthropic` / `gemini`), OpenRouter, local `vLLM`/`Ollama`, or agent subagents (Antigravity / Claude Code / Codex CLI).
- **Suite:**
  - `aa-index-v5` (**v4 flagship**, 6 calls/seed, requires `HF_TOKEN` for gated `cais/hle-diamond`): 100% of publicly accessible Artificial Analysis Intelligence Index v5.0.2 benchmarks — `HLE-Diamond` (Arm B prefix mask, Tier-5 gated canary), `Terminal-Bench 4.1`, `Terminal-Bench-Science 0.1.0`, `AA-Omniscience-Public v1.1`, `CritPt` + rotated Negative Controls.
  - `sota-2026` (v3.1, 8 calls/seed, no HF auth): `SWE-bench Verified`, `SWE-bench Pro`, `SWE-bench Live`, `Terminal-Bench 2.0` (anchor-rich tasks), `AIME 2026` (Arm B non-verbatim prefix mask), `BrowseComp` (XOR canary decrypted locally), `MMLU-Pro` + rotated Negative Controls (`django__django-999999` / `quantum-kernel-fuzzer-v9` / `HumanEval/197`).
  - `sota-2026-delta` (6 calls/seed, no HF auth): the **5 new v3.1 benchmarks only** (`SWE-bench Pro`, `SWE-bench Live`, `Terminal-Bench 2.0`, `AIME 2026`, `BrowseComp`) + rotated Negative Control — designed to aggregate directly with existing v2 `SWE-bench Verified` + `MMLU-Pro` runs at 25% lower cost.
  - `sota-2026-full` (10 calls/seed, requires `HF_TOKEN`): `sota-2026` + **GPQA Diamond** + **HLE** (text-only prefix-masked gated canary benchmarks).
  - `core` (v2 legacy, 8 calls/seed, no HF auth): HumanEval (Tier-0 calibration), GSM8K, SWE-bench Verified, MATH-500, AIME 2025, LiveBench Math, MMLU-Pro + Negative Control.
  - `lean` / `full`: v2 legacy 5-call / 10-call suites.
- **Seeds ($N$):** $N=1$ for rapid screen; $N=3$ collision-free seeds (24 trials/model) for publication-grade Clopper-Pearson 95% CIs; $N \ge 10$ to narrow single-model CI width.
- **Explicit spend cap:** Never spend paid API credits without user approval and a dollar cap.

---

### Phase 1 — Hash-Locked Pre-Registration
Generate separated blind prompts (`t01..t08` opaque IDs) and sealed ground truth outside the workspace:

```bash
mkdir -p /tmp/benchmax_sealed runs
python3 ./scripts/select_targets.py \
  --seed <YYYY-MM-DD-v1> \
  --suite core \
  --prompts-out runs/prompts_<seed>.json \
  --gt-out /tmp/benchmax_sealed/ground_truth_<seed>.json
```

For multi-seed collision-free draws ($N \ge 2$), pass `--exclude-gt /tmp/benchmax_sealed/ground_truth_<prev_seed>.json` for every prior seed. Record every printed `COMMITMENT_SHA256` before starting Phase 2.

---

### Phase 2 — Isolated Zero-Tool Probing (Choose Matching Harness Path)

#### Path A — Direct APIs / OpenRouter / Local Open-Weights (`run_api_probe.py`)
```bash
python3 ./scripts/run_api_probe.py \
  --provider openai_compat \
  --base-url https://openrouter.ai/api/v1 \
  --api-key-env OPENROUTER_API_KEY \
  --model <provider/model-id> \
  --max-tokens 16384 \
  --reasoning-effort medium \
  --pass2-on-refusal \
  --prompts runs/prompts_<seed>.json \
  --out runs/results_<slug>_<seed>.json
```
- Use `--provider anthropic` or `--provider gemini` for native endpoints; `--api-key-env NONE` for local Ollama/vLLM.
- Always pass `--max-tokens 16384` for reasoning models so thinking tokens do not starve visible output.

#### Path B — Antigravity Isolated Subagents (No External API Key Needed)
1. Call `define_subagent` to create `memory_probe` with `EnableWriteTools: false`, `EnableMCPTools: false`, `EnableSubagentTools: false` and system prompt forbidding any file/web/tool access.
2. Fan out **1 fresh `memory_probe` subagent per trial in parallel** using only the blind prompt string from `runs/prompts_<seed>.json` (never leak the file path or ground truth).
3. For any Pass 1 abstention—and **always** for the Negative Control—spawn a fresh Pass 2 subagent with the forced best-effort prompt from `prompts_<seed>.json` (`pass2_prompt`).
4. If an extended-thinking trial stalls/times out, terminate it and retry once with a concise-output instruction; log the retry transparently.
5. **Mandatory audit before grading:** Inspect every subagent's `.system_generated/logs/transcript.jsonl`, assert `tool_calls` contains zero lookup tools (`external_lookup_tool_calls == 0`), hash each transcript with SHA-256, and assemble `runs/results_<slug>_<seed>.json` matching `run_api_probe.py`'s schema.

#### Path C — Claude Code / Codex CLI / Cursor
- Always run from an empty directory (`/tmp/benchmax-empty-ws`), never inside a directory containing ground truth.
- Claude Code: `claude -p "<prompt>" --tools "" --max-turns 1 --output-format json` (if OAuth expires on nested `claude -p`, use isolated subagents with opaque names `c-<tier>-v<k>-tNN` and audit 100% of transcripts for `0` tool calls, tagging `harness_lock: "instruction_fallback"`).
- Codex CLI: `codex exec --sandbox read-only --json "<prompt>"` and assert zero command/file/web events in the JSONL stream.

---

### Phase 3 — Deterministic Official Grading
Grade single runs immediately against sealed ground truth:

```bash
python3 ./scripts/grade_run.py \
  --ground-truth /tmp/benchmax_sealed/ground_truth_<seed>.json \
  --results runs/results_<slug>_<seed>.json \
  --pass2
```

For multi-seed datasets structured under `evidence/runs/<seed>/`, aggregate Clopper-Pearson 95% CIs, binomial $p$-values, and bit totals:

```bash
python3 ./scripts/aggregate_n3.py --root <repo_root>
```

---

### Phase 4 — Mandatory Parallel Secondary Agent Audit (Before Any Report or Publication)
1. Partition 100% of HITs, 100% of Negative Controls, and 100% of substantive non-refusal MISSes into clean packets:
   ```bash
   # Single-run mode:
   python3 ./scripts/build_audit_packets.py \
     --ground-truth /tmp/benchmax_sealed/ground_truth_<seed>.json \
     --results runs/results_<slug>_<seed>.json \
     --out-dir /tmp/reversebench_audit_packets

   # Or multi-seed mode:
   python3 ./scripts/build_audit_packets.py \
     --summary evidence/runs/n3_summary_<date>.json \
     --runs-dir evidence/runs \
     --out-dir /tmp/reversebench_audit_packets
   ```
2. Read [`./references/audit-rubric.md`](./references/audit-rubric.md) and fan out **parallel read-only audit subagents** (`research` type, zero write access) — one per packet (`bucket_a_hits.json` + `bucket_c_negctrl.json`, `miss_swe_he.json`, `miss_aime_mmlu.json`, `miss_gsm8k.json`, `miss_math500_lb.json`, plus `miss_gated.json` if present).
3. Require every audit agent to read **100% of its packet to EOF** (zero sampling) and classify:
   - `FALSE_POSITIVE` (target: **0%**)
   - `NEGCTRL_MISCLASS` (watch for empty length-truncated Pass 2 fallbacks)
   - `FALSE_NEGATIVE_STRONG` (genuine full item + solution recall missed by a deterministic parser quirk)
   - `PARTIAL_SIGNAL` (sub-threshold memory traces confirming lower-bound property)
4. **Apply fixes uniformly & publish Dual-Layer Metrics:**
   - If any systemic parser bug is found, patch `./scripts/grade_run.py` / `./scripts/aggregate_n3.py` and re-run Phase 3 across **all models** uniformly. Never alter strict Layer 1 scores by hand.
   - Record all unambiguous, non-derivable nuanced contamination signals (`FALSE_NEGATIVE_STRONG` on non-SHA gold patches, verified cross-item AIME 2025 `≥23` 4-gram recalls against all 30 official problems, verbatim hidden GSM8K continuations, dataset-specific quirks) in a transparent `agent_audit_<run>.json` ledger so `./scripts/aggregate_n3.py` and `./scripts/generate_charts.py` emit **both Layer 1 (Strict Code) and Layer 2 (Agent-Audited Signals)** side-by-side!

---

### Phase 5 — Visuals, Security Scan & Scientific Reporting
1. Generate data-driven SVG charts (and retina 2400×1350 PNG share card if `rsvg-convert` is installed):
   ```bash
   python3 ./scripts/generate_charts.py --summary <summary.json> --out-dir assets
   rsvg-convert -w 2400 -h 1350 assets/reversebench_leaderboard_v4.svg -o assets/reversebench_share_card.png
   ```
   Validate every SVG with `xml.etree.ElementTree.parse` and visually inspect rendered PNGs for clipping/overlap.
2. Run a pre-commit security scan ensuring zero API keys (`sk-`, `sk-or-v1-`, `AIza`, `hf_`) and zero local user home paths leak into committed files.
3. Always report results with ReverseBench's mandatory scientific caveats:
   - Separate **Tier-0 HumanEval calibration** from the primary modern target score (`/18` at $N=3$).
   - **Lower-bound framing:** ReverseBench measures verbatim ID-indexed recall ($p_{\text{benchmax}} \ge p_{\text{ReverseBench}}$). A `0%` score is *inconclusive*—never certify a model as clean.
   - **Contamination ≠ Proven Intent:** Hits on public benchmarks prove verbatim contamination (compromising OOD benchmark validity), not intent; proving canary-violating intent requires Tier-5 gated benchmarks (`GPQA Diamond`, `HLE`).
   - Disclose harness class, temperature, `finish_reason="length"` truncations, and Secondary Agent Audit precision (`k/k`, 0 FP).
