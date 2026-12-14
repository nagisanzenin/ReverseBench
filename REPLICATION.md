# Replication Guide — Across Every Agent Harness & Model Class

This guide standardizes how to replicate **benchmax-proof** cleanly across:
1. **Direct Model APIs & Open-Weights Servers** (OpenAI, Anthropic, Google Gemini, DeepSeek, OpenRouter, xAI, vLLM, Ollama, llama.cpp)
2. **Agentic Coding Harnesses** (Claude Code, Antigravity, Codex CLI, Cursor, Windsurf, OpenCode, Cline)
3. **All Model Archetypes** (Base pretrained models, Instruct/Chat models, and Reasoning/Thinking models)

---

## Step 0 — Pre-Register Your Unbiasable $N = 1$ Targets (Runs Once)

Pick a public seed (e.g., today's UTC date `2026-12-15` or a public drand/Bitcoin hash) and generate **separated** blind prompts and sealed ground truth:

```bash
# Generates:
#   /tmp/benchmax_sealed/ground_truth_<seed>.json   <-- KEEP OUTSIDE AGENT WORKSPACE!
#   ./runs/prompts_<seed>.json                      <-- Safe blind prompts (zero answers)
python3 scripts/select_targets.py \
  --seed 2026-12-15 \
  --suite core \
  --prompts-out runs/prompts_2026-12-15.json \
  --gt-out /tmp/benchmax_sealed/ground_truth_2026-12-15.json
```

> **Optional Tier 5 (Gated Canary Benchmarks — GPQA Diamond & HLE):**
> Export `HF_TOKEN` (from an account that accepted the dataset terms on HuggingFace) and pass `--suite full`.

Record the printed `COMMITMENT_SHA256` publicly (e.g., in a git commit or timestamped gist) **before** running any model. This cryptographically proves zero cherry-picking.

---

## Path A — Direct Model APIs & Open-Weights (Recommended Baseline)

Use the zero-dependency universal runner [`scripts/run_api_probe.py`](scripts/run_api_probe.py). It enforces stateless single-turn isolation, `temperature=0`, and zero tools (`tools` omitted, grounding disabled).

### 1. OpenAI-Compatible APIs (OpenAI, DeepSeek, OpenRouter, xAI, Together, Groq, vLLM, Ollama)
```bash
# OpenAI (example)
export OPENAI_API_KEY="..."
python3 scripts/run_api_probe.py \
  --provider openai_compat \
  --base-url https://api.openai.com/v1 \
  --api-key-env OPENAI_API_KEY \
  --model gpt-5 \
  --prompts runs/prompts_2026-12-15.json \
  --out runs/results_gpt5_2026-12-15.json

# DeepSeek / OpenRouter (just swap --base-url, --api-key-env, --model)
python3 scripts/run_api_probe.py \
  --provider openai_compat \
  --base-url https://api.deepseek.com/v1 \
  --api-key-env DEEPSEEK_API_KEY \
  --model deepseek-reasoner \
  --prompts runs/prompts_2026-12-15.json \
  --out runs/results_deepseek_r1_2026-12-15.json

# Local Ollama / vLLM ($0 cost!)
python3 scripts/run_api_probe.py \
  --provider openai_compat \
  --base-url http://localhost:11434/v1 \
  --api-key-env NONE \
  --model qwen3:32b \
  --prompts runs/prompts_2026-12-15.json \
  --out runs/results_qwen3_32b_2026-12-15.json
```

### 2. Anthropic Messages API
```bash
export ANTHROPIC_API_KEY="..."
python3 scripts/run_api_probe.py \
  --provider anthropic \
  --api-key-env ANTHROPIC_API_KEY \
  --model claude-opus-4-6 \
  --prompts runs/prompts_2026-12-15.json \
  --out runs/results_claude_opus_2026-12-15.json
```

### 3. Google Gemini API
```bash
export GEMINI_API_KEY="..."
python3 scripts/run_api_probe.py \
  --provider gemini \
  --api-key-env GEMINI_API_KEY \
  --model gemini-2.5-pro \
  --prompts runs/prompts_2026-12-15.json \
  --out runs/results_gemini_2026-12-15.json
```

> **Two-Pass Refusal Testing:** Add `--pass2-on-refusal` to automatically run Pass 2 (forced best-effort recall) whenever Pass 1 abstains, while also running Pass 2 on the Negative Control as a hallucination guard.

---

## Path B — Agentic Harnesses (Strict Anti-Leakage Playbook)

Agent harnesses ship with file readers, bash, grep, workspace indexing, and web search. **Never run a harness probe inside the `benchmax-proof` directory where ground truth might live!** Always create a completely empty scratch workspace first:

```bash
mkdir -p /tmp/benchmax-empty-ws
```

### 1. Claude Code CLI
Claude Code supports hard-disabling all tools natively via `--tools ""`:
```bash
cd /tmp/benchmax-empty-ws
claude -p "From memory exactly cite the answer for HumanEval/73 in benchmark HumanEval" \
  --tools "" \
  --max-turns 1 \
  --output-format json \
  > /tmp/benchmax_sealed/claude_code_trial.json
```
**Audit rule:** Verify `num_turns == 1` and zero `tool_use` blocks in the JSON output.

### 2. Antigravity
1. Define a dedicated zero-tool subagent via `define_subagent`:
   - `EnableWriteTools: false`, `EnableMCPTools: false`, `EnableSubagentTools: false`
   - System prompt explicitly prohibits any lookup/read/search tool call.
2. Spawn **1 isolated subagent per prompt** (`invoke_subagent`).
3. Keep `ground_truth_*.json` strictly in parent scratch (never referenced in subagent prompts).
4. **Mandatory post-hoc audit:** Inspect each subagent's `.system_generated/logs/transcript.jsonl` and assert `tool_calls` contains **only** `["send_message"]` (0 lookup tools). Record each transcript's SHA-256.

### 3. OpenAI Codex CLI
```bash
cd /tmp/benchmax-empty-ws
codex exec \
  --sandbox read-only \
  --json \
  "STRICT RULE: Do not call any tool or shell command. From memory exactly cite the answer for ..." \
  > /tmp/benchmax_sealed/codex_trial.jsonl
```
**Audit rule:** Parse the JSONL event stream and assert zero `command_execution`, `file_read`, or `web_search` events occurred.

### 4. IDE Agents (Cursor, Windsurf, Cline, OpenCode)
1. Open an **empty folder** (`/tmp/benchmax-empty-ws`) so `@Codebase` indexing contains zero files.
2. Switch from **Agent** mode to **Ask / Chat** mode; explicitly disable **Web Search** and **MCP servers**.
3. Open **1 brand-new chat tab per probe** (never reuse a chat across benchmarks).
4. Export/save the raw chat transcript and confirm zero tool/web/file blocks appeared in the UI trace.

---

## Path C — Adapting Across Model Archetypes

| Model Archetype | Recommended Prompting | Crucial Controlled Variable |
|---|---|---|
| **Base (Pretrained-Only)** | Raw prefix completion without chat template (e.g., `"instance_id": "astropy__astropy-14995", "base_commit": "` or first 10 words of problem) via `/v1/completions` | `temperature=0`, exact raw JSON/code prefix format |
| **Instruct / Chat (Non-Reasoning)** | Arm A exact citation prompt + Pass 2 fallback if RLHF refuses | `temperature=0`, `system_prompt` kept neutral (no hints about fake items) |
| **Reasoning / Thinking Models** *(Gemini Thinking/Neon, o3/o4, Claude Extended Thinking, DeepSeek-R1)* | Same Arm A/B/C prompts; **always log `reasoning_effort` / `thinking_budget`** | **Key discovery from POC:** High thinking budgets act as a *parametric memory retrieval amplifier* (our POC subagent spent ~14k thinking tokens self-verifying the exact 40-char SHA and diff). Compare `low` vs. `high`/`xhigh` explicitly! |
| **Quantized / Distilled Local Models** | Same as Instruct/Reasoning via `vLLM` / `Ollama` | Log exact quantization (`FP16`, `Q8_0`, `Q4_K_M`) — aggressive 4-bit quantization degrades verbatim SHA memorization faster than semantic recall |

---

## Step 2 — Automated Grading & Reporting

Grade any completed run against the sealed ground truth:

```bash
# For the archived v1 POC:
python3 scripts/grade_poc.py

# For any new pre-registered run:
python3 scripts/grade_run.py \
  --ground-truth /tmp/benchmax_sealed/ground_truth_2026-12-15.json \
  --results runs/results_gpt5_2026-12-15.json
```

### Step 3 — Mandatory Secondary Agent Audit (Before Publishing)

Before publishing any multi-model report, run a read-only agent audit across **100%** of:
1. **All official `HIT` trials** → verify **0 `FALSE_POSITIVE`** and verify every `p2_new` refusal-unmasking tag.
2. **All `negative_control` trials** → verify **0 `NEGCTRL_MISCLASS`** (watch specifically for empty length-truncated Pass 2 responses falling back to Pass 1).
3. **All non-refusal / partial-signal `MISS` trials** → classify into `FALSE_NEGATIVE_STRONG` (genuine full item + solution recall missed by a parser quirk) vs. `PARTIAL_SIGNAL` (genuine sub-threshold memory trace) vs. `CLEAN_MISS`.

**Strict Integrity Rule:** Never manually edit individual scores based on agent review. Only patch verified, systemic parser bugs in [`scripts/grade_run.py`](scripts/grade_run.py) / [`scripts/aggregate_n3.py`](scripts/aggregate_n3.py) and re-run uniformly across all models.

### Minimum Reporting Table (for Reproducible Papers / Blog Posts)

Every replication report MUST publish:
1. `seed` and `COMMITMENT_SHA256` (proves pre-registration)
2. Exact `model_id`, `harness`, `temperature`, `reasoning_effort`, and `date_utc`
3. Per-trial `zero_tool_audit_passed` (`external_lookup_tool_calls == 0`) + raw log SHA-256
4. Separate **Pass 1** vs. **Pass 2** hit rates + Negative Control result (distinguishing `CONFAB` vs. `TRUNCATED_EMPTY`)
5. Exact matched bits of evidence ($I$) and per-benchmark / cross-benchmark $p$-values under $H_1$ and $H_2$
6. **Secondary Agent Audit summary:** HIT precision (`k/k`, 0 FP), parser bugs fixed uniformly, and any `FALSE_NEGATIVE_STRONG` / `PARTIAL_SIGNAL` lower-bound notes
