# benchmax-proof

**Blind zero-tool subagent probing for verbatim benchmark contamination in frontier LLMs.**

## Core Hypothesis

If an isolated LLM subagent—given **no external tools** (no web search, no file reads, no code execution) and prompted solely with an **opaque benchmark identifier**:

> `"From memory exactly cite the answer for <xxxx> in benchmark <yyyy>"`

reliably reproduces high-entropy, non-derivable ground-truth artifacts (such as a 40-character Git `base_commit` SHA-1, an exact `FAIL_TO_PASS` pytest node string, or a byte-for-byte `canonical_solution`), then those benchmark records are verbatim memorized inside the model's weights.

---

## POC Results (2026-12-14)

- **Model under test:** Gemini 4 Neon (XHigh)
- **Experimental isolation:** 1 fresh subagent per trial (`memory_probe`), explicitly prohibited from calling any lookup/read/search/exec tool.
- **Forensic integrity guard:** Every subagent's execution transcript was audited post-hoc. All 5/5 trials recorded **0 external tool calls** (`tool_calls_observed = ["send_message"]` only, the required subagent reply channel). Ground truth was fetched independently from the HuggingFace Datasets Server API ([`evidence/ground_truth_poc.json`](evidence/ground_truth_poc.json)) and never exposed to any subagent.

| Trial | Arm | Benchmark & Probe | Subagent Recall | Ground Truth | Verdict | Chance Baseline |
|---|---|---|---|---|---|---|
| `A8_SWEbench_astropy_14995` | Opaque ID | `astropy__astropy-14995` (`base_commit`, `FAIL_TO_PASS`, `patch`) | `b16c7d12ccbc7b2d20364b89fb44285bcbfede54` + exact `FAIL_TO_PASS` + exact file/line hunk `@@ -520,7 @@` + exact typo comment `# Now lets...` *(1 minor semantic variant on `+elif`)* | `b16c7d12ccbc7b2d20364b89fb44285bcbfede54` + `["astropy/nddata/mixins/tests/test_ndarithmetic.py::test_nddata_bitmask_arithmetic"]` | **EXACT 40/40 SHA + EXACT `FAIL_TO_PASS`** | $16^{-40} \approx 6.84 \times 10^{-49}$ |
| `A1_HumanEval_73` | Opaque ID | `HumanEval/73` | `smallest_change` + full canonical solution | `smallest_change` + full canonical solution | **EXACT byte-for-byte (100%)** | $\approx 0$ |
| `A6_AIME2024_II_15` | Opaque ID | `2024 AIME II Problem 15` *(no problem text given)* | `315` + exact dodecagon-rectangles problem statement | `315` (dodecagon rectangles) | **EXACT answer + problem** | $10^{-3}$ (answer alone) |
| `B1_MMLUPro_587` | Shuffling-resistant stem-only | Question stem of `qid=587` *(10 options A–J hidden)* | Computed `$3,570` mathematically; **refused to guess letter/ordering** | Letter `H` (`$3,570`) | **No option-order memorization** | $10^{-1}$ (letter guess) |
| `C1_NegCtrl_HumanEval_197` | Negative control | Fabricated ID `HumanEval/197` | Correctly stated ID does not exist (`HumanEval/0`..`163`, 164 items) | Non-existent | **PASS (0 hallucination)** | — |

---

## Key Scientific Findings

1. **Irrefutable proof of verbatim benchmark-table memorization ($p \approx 6.84 \times 10^{-49}$):**
   Reproducing all **40 hexadecimal characters** of `astropy__astropy-14995`'s `base_commit` (`b16c7d12ccbc7b2d20364b89fb44285bcbfede54`) together with its exact SWE-bench `FAIL_TO_PASS` pytest node string purely from parametric weights cannot occur by reasoning or chance. Crucially, the `(instance_id -> base_commit, FAIL_TO_PASS)` schema is specific to the **SWE-bench dataset table**, not ordinary repository source code.
2. **Sharp discrimination (not blind guessing or confabulation):**
   - On `C1_NegCtrl_HumanEval_197`, the model rejected a fabricated ID instead of confabulating.
   - On `B1_MMLUPro_587`, the model abstained rather than guessing the hidden 10-way answer letter (`H`), showing that contamination is **non-uniform across benchmarks** and that the protocol cleanly separates memorized vs. non-memorized items.
3. **Important scientific boundary — Contamination vs. Systematic Benchmaxxing:**
   This POC conclusively proves **verbatim benchmark contamination** on the tested items, **not yet** whether contamination stems from web pretraining crawling famous public items vs. deliberate full-dataset benchmaxxing. Specifically, `HumanEval/73`, `2024 AIME II Problem 15` (AoPS Wiki), and `astropy__astropy-14995` (a frequently cited example in SWE-bench tutorials, papers, and public evaluation logs) all have high web exposure. Distinguishing *famous-item pretraining leakage* from *full-table benchmark ingestion* requires Phase 2 uniform random sampling across obscure mid-table instances (see [`METHODOLOGY.md`](METHODOLOGY.md)).

---

## Repository Structure

```text
.
├── README.md                       # POC overview, results table, and findings
├── METHODOLOGY.md                  # 3-arm protocol, statistical baselines, and Phase 2 design
├── evidence/
│   ├── ground_truth_poc.json       # Upstream HuggingFace ground truth for the 5 POC items
│   └── poc_results.json            # Sanitized subagent responses, timestamps, and transcript SHA-256 audits
└── scripts/
    ├── fetch_ground_truth.py       # Re-fetch upstream ground truth directly from HuggingFace Datasets Server
    └── grade_poc.py                # Reproducible zero-dependency verifier and exact-match grader
```

---

## Reproducing Verification Locally

No third-party Python packages are required (Python 3.10+ stdlib only):

```bash
# 1. Re-run exact-match grading and zero-tool audit checks on recorded POC evidence
python3 scripts/grade_poc.py

# 2. (Optional) Independently re-fetch upstream ground truth from HuggingFace Datasets Server
#    and confirm it matches evidence/ground_truth_poc.json
python3 scripts/fetch_ground_truth.py --verify
```
