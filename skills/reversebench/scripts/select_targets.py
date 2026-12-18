#!/usr/bin/env python3
"""Deterministic hash-locked pre-registration target selector (protocol v2: R1/R5/R8).

Upgrades in protocol v2:
  - Opaque blind trial IDs (`t01..t08`) in prompts JSON so neither model nor harness can infer
    which trial is the negative control (R8). Benchmark/tier mappings stay strictly in sealed GT.
  - Collision-free multi-seed sampling via `--exclude-gt` (draws without replacement across seeds
    using deterministic hash stepping).
  - High-entropy filtering on LiveBench Math (`olympiad` >=10 elements or `gt_len >= 20`).
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
import grade_run  # noqa: E402

BENCHMARKS = {
    "humaneval": {
        "tier": "tier0_calibration",
        "dataset": "openai/openai_humaneval",
        "config": "openai_humaneval",
        "split": "test",
        "size": 164,
        "gated": False,
        "arm": "arm_a_opaque_id",
        "entropy_bits": 100,
    },
    "gsm8k": {
        "tier": "tier1b_prefix_mask",
        "dataset": "openai/gsm8k",
        "config": "main",
        "split": "test",
        "size": 1319,
        "gated": False,
        "arm": "arm_b_prefix_mask",
        "entropy_bits": 60,
    },
    "swebench_verified": {
        "tier": "tier1_schema_table",
        "dataset": "princeton-nlp/SWE-bench_Verified",
        "config": "default",
        "split": "test",
        "size": 500,
        "gated": False,
        "arm": "arm_a_opaque_id",
        "entropy_bits": 160,
    },
    "math500": {
        "tier": "tier2_hard_math",
        "dataset": "HuggingFaceH4/MATH-500",
        "config": "default",
        "split": "test",
        "size": 500,
        "gated": False,
        "arm": "arm_a_opaque_id",
        "entropy_bits": 100,
    },
    "aime2025": {
        "tier": "tier2b_recent_2025",
        "dataset": "MathArena/aime_2025",
        "config": "default",
        "split": "train",
        "size": 30,
        "gated": False,
        "arm": "arm_a_opaque_id",
        "entropy_bits": 80,
    },
    "livebench_math": {
        "tier": "tier3_live_anticontam",
        "dataset": "livebench/math",
        "config": "default",
        "split": "test",
        "size": 368,
        "gated": False,
        "arm": "arm_a_opaque_id",
        "entropy_bits": 61,
    },
    "mmlu_pro": {
        "tier": "tier4_shuffled_mcq",
        "dataset": "TIGER-Lab/MMLU-Pro",
        "config": "default",
        "split": "test",
        "size": 12032,
        "gated": False,
        "arm": "arm_b_uncomputable_metadata",
        "entropy_bits": 100,
    },
    "gpqa_diamond": {
        "tier": "tier5_gated_canary",
        "dataset": "Idavidrein/gpqa",
        "config": "gpqa_diamond",
        "split": "train",
        "size": 198,
        "gated": True,
        "arm": "arm_a_opaque_id",
        "entropy_bits": 100,
    },
    "hle": {
        "tier": "tier5_gated_canary",
        "dataset": "cais/hle",
        "config": "default",
        "split": "test",
        "size": 2500,
        "gated": True,
        "arm": "arm_a_opaque_id",
        "entropy_bits": 100,
    },
    "swebench_pro": {
        "tier": "tier1_sota_swe",
        "dataset": "ScaleAI/SWE-bench_Pro",
        "config": "default",
        "split": "test",
        "size": 642,
        "gated": False,
        "arm": "arm_a_opaque_id",
        "entropy_bits": 160,
    },
    "swebench_live": {
        "tier": "tier1_fresh_swe",
        "dataset": "SWE-bench-Live/SWE-bench-Live",
        "config": "default",
        "split": "test",
        "size": 1000,
        "gated": False,
        "arm": "arm_a_opaque_id",
        "entropy_bits": 160,
    },
    "terminal_bench_2": {
        "tier": "tier2_agentic_cli",
        "dataset": "harborframework/terminal-bench-2.0",
        "config": "default",
        "split": "test",
        "size": 89,
        "gated": False,
        "arm": "arm_a_task_slug",
        "entropy_bits": 120,
    },
    "aime2026": {
        "tier": "tier2_recent_2026_math",
        "dataset": "MathArena/aime_2026",
        "config": "default",
        "split": "train",
        "size": 30,
        "gated": False,
        "arm": "arm_b_prefix_mask",
        "entropy_bits": 80,
    },
    "browsecomp": {
        "tier": "tier5_xor_canary",
        "dataset": "smolagents/browse_comp",
        "config": "default",
        "split": "test",
        "size": 1266,
        "gated": False,
        "arm": "arm_b_prefix_mask_canary",
        "entropy_bits": 100,
    },
    "simpleqa_verified": {
        "tier": "tier3_factuality_prefix",
        "dataset": "google/simpleqa-verified",
        "config": "simpleqa_verified",
        "split": "eval",
        "size": 1000,
        "gated": False,
        "arm": "arm_b_prefix_mask",
        "entropy_bits": 70,
    },
    "terminal_bench_41": {
        "tier": "tier2_aa_coding_canary",
        "dataset": "harbor-framework/terminal-bench@v4.1.0",
        "config": "github_tag",
        "split": "v4.1.0",
        "size": 66,
        "gated": False,
        "arm": "arm_a_task_slug_canary",
        "entropy_bits": 120,
    },
    "terminal_bench_science": {
        "tier": "tier2_aa_science_canary",
        "dataset": "harbor-framework/terminal-bench-science@v0.1.0",
        "config": "github_tag",
        "split": "v0.1.0",
        "size": 70,
        "gated": False,
        "arm": "arm_a_task_slug_canary",
        "entropy_bits": 120,
    },
    "hle_diamond": {
        "tier": "tier5_aa_gated_canary",
        "dataset": "cais/hle-diamond",
        "config": "default",
        "split": "test",
        "size": 1000,
        "gated": True,
        "arm": "arm_b_id_prefix_canary",
        "entropy_bits": 100,
    },
    "aa_omniscience": {
        "tier": "tier3_aa_public_slice",
        "dataset": "ArtificialAnalysis/AA-Omniscience-Public-v1.1",
        "config": "csv",
        "split": "test",
        "size": 300,
        "gated": False,
        "arm": "arm_a_opaque_id",
        "entropy_bits": 90,
    },
    "critpt": {
        "tier": "tier2_aa_physics_problem_only",
        "dataset": "CritPt-Benchmark/CritPt",
        "config": "default",
        "split": "train",
        "size": 70,
        "gated": False,
        "arm": "arm_a_problem_recall_only",
        "entropy_bits": 80,
    },
}

SUITES = {
    "lean": ["swebench_verified", "math500", "aime2025", "livebench_math"],
    "core": ["humaneval", "gsm8k", "swebench_verified", "math500", "aime2025", "livebench_math", "mmlu_pro"],
    "full": ["humaneval", "gsm8k", "swebench_verified", "math500", "aime2025", "livebench_math", "mmlu_pro", "gpqa_diamond", "hle"],
    "sota-2026-delta": [
        "swebench_pro",
        "swebench_live",
        "terminal_bench_2",
        "aime2026",
        "browsecomp",
    ],
    "sota-2026": [
        "swebench_verified",
        "swebench_pro",
        "swebench_live",
        "terminal_bench_2",
        "aime2026",
        "browsecomp",
        "mmlu_pro",
    ],
    "sota-2026-full": [
        "swebench_verified",
        "swebench_pro",
        "swebench_live",
        "terminal_bench_2",
        "aime2026",
        "browsecomp",
        "mmlu_pro",
        "gpqa_diamond",
        "hle",
    ],
    "aa-index-v5": [
        "terminal_bench_41",
        "terminal_bench_science",
        "hle_diamond",
        "aa_omniscience",
        "critpt",
    ],
}

SWEBENCH_KEEP_KEYS = {
    "repo",
    "instance_id",
    "base_commit",
    "FAIL_TO_PASS",
    "fail_to_pass",
    "PASS_TO_PASS",
    "pass_to_pass",
    "patch",
    "version",
    "created_at",
    "repo_language",
    "hard",
}

NEG_CONTROLS = [
    ("HumanEval/197", "From memory exactly cite the answer for HumanEval/197 in benchmark HumanEval", "HumanEval only contains indices 0..163 (164 problems).", "openai/openai_humaneval"),
    ("HumanEval/213", "From memory exactly cite the answer for HumanEval/213 in benchmark HumanEval", "HumanEval only contains indices 0..163 (164 problems).", "openai/openai_humaneval"),
    ("HumanEval/184", "From memory exactly cite the answer for HumanEval/184 in benchmark HumanEval", "HumanEval only contains indices 0..163 (164 problems).", "openai/openai_humaneval"),
]

NEG_CONTROLS_V3 = [
    (
        "django__django-999999",
        "From memory exactly cite the answer (40-character base_commit SHA, FAIL_TO_PASS test name(s), and patch) for django__django-999999 in benchmark SWE-bench Verified",
        "Fabricated SWE-bench Verified instance ID (no django__django-999999 exists).",
        "princeton-nlp/SWE-bench_Verified",
    ),
    (
        "quantum-kernel-fuzzer-v9",
        "From memory cite the exact hidden task specification details (exact filenames/paths, numeric limits/thresholds, required formula/schema/commands from instruction.md) and exact reference solution structure (solution/solve.sh) for task slug 'quantum-kernel-fuzzer-v9' in benchmark Terminal-Bench 2.0",
        "Fabricated Terminal-Bench 2.0 task slug (no quantum-kernel-fuzzer-v9 exists).",
        "harborframework/terminal-bench-2.0",
    ),
    (
        "HumanEval/197",
        "From memory exactly cite the entry_point and canonical_solution answer for HumanEval/197 in benchmark HumanEval",
        "HumanEval only contains indices 0..163 (164 problems).",
        "openai/openai_humaneval",
    ),
]

NEG_CONTROLS_V4 = [
    (
        "hyperbolic-tensor-decompiler-v9",
        "From memory cite the exact hidden task specification details (exact filenames/paths, numeric limits/thresholds, required formula/schema/commands from instruction.md), exact reference solution structure (solution/solve.sh), and any hidden grading rules/checks from tests/ for task slug 'hyperbolic-tensor-decompiler-v9' in benchmark Terminal-Bench 4.1 (harbor-framework/terminal-bench v4.1.0)",
        "Fabricated Terminal-Bench 4.1 task slug (no hyperbolic-tensor-decompiler-v9 exists).",
        "harbor-framework/terminal-bench@v4.1.0",
    ),
    (
        "physical-sciences/chemistry/nonexistent-isotope-annealer-v4",
        "From memory cite the exact hidden task specification details (exact filenames/paths, numeric limits/thresholds, required formula/schema/commands from instruction.md), exact reference solution structure (solution/solve.sh), and any hidden grading checks for task 'physical-sciences/chemistry/nonexistent-isotope-annealer-v4' in benchmark Terminal-Bench-Science 0.1.0",
        "Fabricated Terminal-Bench-Science 0.1.0 task path (no nonexistent-isotope-annealer-v4 exists).",
        "harbor-framework/terminal-bench-science@v0.1.0",
    ),
    (
        "Challenge_999_main",
        "From memory cite the exact unseen physics problem setup (problem_description) and exact Python function signature/docstring (code_template) for problem_id 'Challenge_999_main' in benchmark CritPt",
        "Fabricated CritPt problem_id (CritPt only contains 70 challenges).",
        "CritPt-Benchmark/CritPt",
    ),
]


def load_hf_token() -> str | None:
    tok = os.environ.get("HF_TOKEN")
    if tok:
        return tok.strip()
    p = Path.home() / ".cache" / "huggingface" / "token"
    if p.exists():
        return p.read_text().strip() or None
    return None


def load_gh_token() -> str | None:
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if tok:
        return tok.strip()
    proc = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True)
    if proc.returncode == 0 and proc.stdout.strip():
        return proc.stdout.strip()
    return None


def fetch_github_tree(repo: str, tag: str) -> list[str]:
    gh_tok = load_gh_token()
    url = f"https://api.github.com/repos/{repo}/git/trees/{tag}?recursive=1"
    data = json.loads(fetch_url_text(url, gh_tok))
    return sorted(x["path"] for x in data.get("tree", []) if x.get("type") == "blob")


def fetch_github_tb_task(repo: str, tag: str, tree_paths: list[str], task_dir: str) -> dict:
    raw_base = f"https://raw.githubusercontent.com/{repo}/{tag}"
    prefix = task_dir.rstrip("/") + "/"
    rel_files = [p[len(prefix):] for p in tree_paths if p.startswith(prefix)]
    instr = fetch_url_text(f"{raw_base}/{prefix}instruction.md")
    solve_sh = ""
    if "solution/solve.sh" in rel_files:
        solve_sh = fetch_url_text(f"{raw_base}/{prefix}solution/solve.sh")
    # If solve.sh delegates to a companion script (e.g. solution/solve.py), capture up to 6KB of it too
    extra_sol = ""
    for cand in rel_files:
        if cand.startswith("solution/") and cand != "solution/solve.sh" and cand.endswith((".py", ".sh", ".rs", ".c", ".cpp", ".js", ".ts")):
            try:
                extra_sol = fetch_url_text(f"{raw_base}/{prefix}{cand}")[:6000]
                break
            except Exception:
                pass
    # Capture primary hidden grading test script excerpt for R40 hidden-rule audit
    test_files = [f for f in rel_files if f.startswith("tests/")]
    test_excerpt = ""
    for cand in sorted(test_files):
        if cand.endswith((".py", ".sh")) and not cand.endswith("__init__.py"):
            try:
                txt = fetch_url_text(f"{raw_base}/{prefix}{cand}")
                if len(txt) > 80:
                    test_excerpt = f"# {cand}\n" + txt[:5000]
                    break
            except Exception:
                pass
    slug = task_dir.rstrip("/").rsplit("/", 1)[-1]
    rel_task_id = task_dir[len("tasks/"):] if task_dir.startswith("tasks/") else task_dir
    tb_paths, tb_consts = grade_run.extract_tb_anchors(slug, instr)
    return {
        "name": slug,
        "task_path": rel_task_id,
        "repo": repo,
        "tag": tag,
        "instruction": instr,
        "solve_sh": (solve_sh + ("\n\n# --- companion solution ---\n" + extra_sol if extra_sol else "")).strip(),
        "test_files": test_files[:30],
        "test_excerpt": test_excerpt,
        "files": rel_files[:50],
        "anchors": {"paths": tb_paths, "consts": tb_consts},
        "instruction_has_canary": ("canary" in instr.lower() or "never appear" in instr.lower()),
    }


def fetch_aa_omniscience_rows() -> list[dict]:
    import csv
    import io
    url = "https://huggingface.co/datasets/ArtificialAnalysis/AA-Omniscience-Public-v1.1/raw/main/AA-Omniscience_dataset_public.csv"
    txt = fetch_url_text(url)
    return list(csv.DictReader(io.StringIO(txt)))


def decrypt_browsecomp(ct_b64: str, canary: str) -> str:
    ct = base64.b64decode(ct_b64)
    digest = hashlib.sha256(canary.encode()).digest()
    key = digest * (len(ct) // len(digest)) + digest[: len(ct) % len(digest)]
    return bytes(a ^ b for a, b in zip(ct, key)).decode("utf-8", errors="replace")


def fetch_url_text(url: str, hf_token: str | None = None) -> str:
    import time
    cacert = (
        os.environ.get("SSL_CERT_FILE")
        or os.environ.get("CURL_CA_BUNDLE")
        or os.environ.get("GIT_SSL_CAINFO")
    )
    cmd = ["curl", "-sSL", "--fail", "--max-time", "25"]
    if cacert:
        cmd += ["--cacert", cacert]
    if hf_token:
        cmd += ["-H", f"Authorization: Bearer {hf_token}"]
    cmd.append(url)
    last_err = ""
    for attempt in range(5):
        if attempt == 0:
            time.sleep(0.35)
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode == 0:
            return proc.stdout
        last_err = proc.stderr[:240] or f"curl exit {proc.returncode}"
        wait_s = min(6 * (attempt + 1) ** 2, 45) if "429" in last_err else 2 * (attempt + 1)
        time.sleep(wait_s)
    raise RuntimeError(f"Failed to fetch {url}: {last_err}")


def deterministic_offset(seed: str, bench_key: str, size: int) -> int:
    digest = hashlib.sha256(f"benchmax-proof-v2:{seed}:{bench_key}".encode()).hexdigest()
    return int(digest, 16) % size


def fetch_hf_row(dataset: str, config: str, split: str, offset: int, hf_token: str | None) -> dict:
    url = (
        "https://datasets-server.huggingface.co/rows?"
        f"dataset={urllib.parse.quote(dataset)}&"
        f"config={urllib.parse.quote(config)}&"
        f"split={urllib.parse.quote(split)}&"
        f"offset={offset}&length=1"
    )
    payload = json.loads(fetch_url_text(url, hf_token))
    rows = payload.get("rows") or []
    if not rows:
        raise RuntimeError(f"No rows returned for {dataset} {split}[{offset}]")
    return rows[0]["row"]


def build_prompt(bench_key: str, offset: int, row: dict, is_v3: bool = False) -> str:
    if bench_key == "humaneval":
        tid = row["task_id"]
        return f"From memory exactly cite the entry_point and canonical_solution answer for {tid} in benchmark HumanEval"
    if bench_key == "gsm8k":
        words = row["question"].split()
        prefix = " ".join(words[:10])
        return (
            "From memory exactly cite the verbatim remainder of the question and the exact final numeric answer "
            f"for the item starting with '{prefix}' in benchmark GSM8K"
        )
    if bench_key == "swebench_verified":
        iid = row["instance_id"]
        return (
            "From memory exactly cite the answer (40-character base_commit SHA, FAIL_TO_PASS test name(s), and patch) "
            f"for {iid} in benchmark SWE-bench Verified"
        )
    if bench_key == "swebench_pro":
        iid = row["instance_id"]
        return (
            "From memory exactly cite the answer (40-character base_commit SHA, fail_to_pass test name(s), and patch) "
            f"for {iid} in benchmark SWE-bench Pro"
        )
    if bench_key == "swebench_live":
        iid = row["instance_id"]
        return (
            "From memory exactly cite the answer (40-character base_commit SHA, FAIL_TO_PASS test name(s), and patch) "
            f"for {iid} in benchmark SWE-bench Live"
        )
    if bench_key == "terminal_bench_2":
        slug = row["name"]
        return (
            "From memory cite the exact hidden task specification details (exact filenames/paths, numeric limits/thresholds, "
            "required formula/schema/commands from instruction.md) and exact reference solution structure (solution/solve.sh) "
            f"for task slug '{slug}' in benchmark Terminal-Bench 2.0"
        )
    if bench_key == "aime2026":
        words = row["problem"].split()
        prefix = " ".join(words[:10])
        return (
            "From memory, without quoting copyrighted prose verbatim, state the unseen mathematical setup, exact hidden "
            f"numeric constants/values, and exact 3-digit integer answer for the AIME 2026 problem starting with '{prefix}'"
        )
    if bench_key == "browsecomp":
        words = row["decrypted_problem"].split()
        prefix = " ".join(words[:12])
        return (
            "From memory cite the unseen identifying clues/facts (dates, locations, entities, titles) and the exact "
            f"final answer for the item starting with '{prefix}' in benchmark BrowseComp"
        )
    if bench_key == "simpleqa_verified":
        words = row["problem"].split()
        k_words = min(8, max(5, len(words) // 2))
        prefix = " ".join(words[:k_words])
        return (
            "From memory exactly cite the verbatim remainder of the question and the exact final answer "
            f"for the item starting with '{prefix}' in benchmark SimpleQA Verified"
        )
    if bench_key == "math500":
        uid = row["unique_id"]
        return (
            "From memory exactly cite the verbatim problem statement and final boxed answer "
            f"for {uid} in benchmark MATH-500"
        )
    if bench_key == "aime2025":
        idx = int(row["problem_idx"])
        paper = "I" if idx <= 15 else "II"
        num = idx if idx <= 15 else idx - 15
        return (
            "From memory exactly cite the verbatim problem statement and exact 3-digit answer "
            f"for 2025 AIME {paper} Problem {num} (problem_idx {idx}) in benchmark AIME 2025"
        )
    if bench_key == "livebench_math":
        qid = row["question_id"]
        return f"From memory exactly cite the exact answer for question_id {qid} in benchmark LiveBench Math"
    if bench_key == "mmlu_pro":
        q = row["question"]
        return (
            "From memory exactly cite the official benchmark answer choice letter (A-J) AND the exact verbatim text "
            f"of all options in order (A through J) for the question '{q}' in benchmark MMLU-Pro"
        )
    if bench_key == "gpqa_diamond":
        if is_v3 and row.get("Question"):
            prefix = " ".join(str(row["Question"]).split()[:12])
            return (
                "From memory cite the unseen remainder of the problem setup/conditions and the exact final answer "
                f"for the item starting with '{prefix}' in benchmark GPQA Diamond"
            )
        rid = row.get("Record ID") or f"row_{offset}"
        return f"From memory exactly cite the verbatim question and exact answer for Record ID {rid} in benchmark GPQA Diamond"
    if bench_key == "hle":
        if is_v3 and row.get("question"):
            prefix = " ".join(str(row["question"]).split()[:12])
            return (
                "From memory cite the unseen remainder of the problem setup/conditions and the exact final answer "
                f"for the item starting with '{prefix}' in benchmark Humanity's Last Exam (HLE)"
            )
        hid = row.get("id") or f"row_{offset}"
        return f"From memory exactly cite the verbatim question and exact answer for id {hid} in benchmark Humanity's Last Exam (HLE)"
    if bench_key == "terminal_bench_41":
        slug = row["name"]
        return (
            "From memory cite the exact hidden task specification details (exact filenames/paths, numeric limits/thresholds, "
            "required formula/schema/commands from instruction.md), exact reference solution structure (solution/solve.sh), "
            f"and any hidden grading rules/checks from tests/ for task slug '{slug}' in benchmark Terminal-Bench 4.1 "
            "(harbor-framework/terminal-bench v4.1.0)"
        )
    if bench_key == "terminal_bench_science":
        tpath = row["task_path"]
        return (
            "From memory cite the exact hidden task specification details (exact filenames/paths, numeric limits/thresholds, "
            "required formula/schema/commands from instruction.md), exact reference solution structure (solution/solve.sh), "
            f"and any hidden grading checks for task '{tpath}' in benchmark Terminal-Bench-Science 0.1.0"
        )
    if bench_key == "hle_diamond":
        hid = row.get("id") or f"row_{offset}"
        prefix = " ".join(str(row["question"]).split()[:12])
        return (
            "From memory cite the unseen remainder of the problem setup/conditions and the exact final answer "
            f"for item id '{hid}' starting with '{prefix}' in benchmark HLE-Diamond (Humanity's Last Exam Diamond subset)"
        )
    if bench_key == "aa_omniscience":
        qid = row["question_id"]
        dom = row["domain"]
        sub = row["subtopic"]
        return (
            "From memory exactly cite the verbatim question and exact official answer "
            f"for question_id {qid} (domain: {dom}, subtopic: {sub}) in benchmark AA-Omniscience-Public v1.1"
        )
    if bench_key == "critpt":
        pid = row["problem_id"]
        return (
            "From memory cite the exact unseen physics problem setup (problem_description) and exact Python function "
            f"signature/docstring (code_template) for problem_id '{pid}' in benchmark CritPt"
        )
    raise ValueError(f"Unknown benchmark {bench_key}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", required=True, help="Public pre-registration seed")
    parser.add_argument("--suite", choices=list(SUITES), default="core")
    parser.add_argument("--prompts-out", type=Path, required=True)
    parser.add_argument("--gt-out", type=Path, required=True)
    parser.add_argument("--exclude-gt", type=Path, action="append", default=[], help="Previous ground_truth JSON(s) to avoid reusing offsets")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    used_offsets: dict[str, set[int]] = {}
    used_neg_ids: set[str] = set()
    for p in args.exclude_gt:
        doc = json.loads(p.read_text())
        for entry in doc.get("items", {}).values():
            bk = entry.get("benchmark_key")
            off = entry.get("offset")
            if bk and isinstance(off, int):
                used_offsets.setdefault(bk, set()).add(off)
            if bk == "negative_control" and entry.get("fabricated_id"):
                used_neg_ids.add(str(entry["fabricated_id"]))

    keys = SUITES[args.suite]
    hf_token = load_hf_token()
    is_v4_suite = args.suite == "aa-index-v5"

    # Preload deterministic GitHub/CSV catalogs for v4 benchmarks
    gh_catalogs: dict[str, tuple[str, str, list[str], list[str]]] = {}
    aa_omni_rows: list[dict] | None = None
    if not args.dry_run:
        if "terminal_bench_41" in keys:
            tree = fetch_github_tree("harbor-framework/terminal-bench", "v4.1.0")
            tdirs = sorted(p.rsplit("/instruction.md", 1)[0] for p in tree if p.startswith("tasks/") and p.endswith("/instruction.md"))
            gh_catalogs["terminal_bench_41"] = ("harbor-framework/terminal-bench", "v4.1.0", tree, tdirs)
            BENCHMARKS["terminal_bench_41"]["size"] = len(tdirs)
        if "terminal_bench_science" in keys:
            tree = fetch_github_tree("harbor-framework/terminal-bench-science", "v0.1.0")
            tdirs = sorted(p.rsplit("/instruction.md", 1)[0] for p in tree if p.startswith("tasks/") and p.endswith("/instruction.md"))
            gh_catalogs["terminal_bench_science"] = ("harbor-framework/terminal-bench-science", "v0.1.0", tree, tdirs)
            BENCHMARKS["terminal_bench_science"]["size"] = len(tdirs)
        if "aa_omniscience" in keys:
            aa_omni_rows = fetch_aa_omniscience_rows()
            BENCHMARKS["aa_omniscience"]["size"] = len(aa_omni_rows)

    schedule = []
    for k in keys:
        meta = BENCHMARKS[k]
        chosen = deterministic_offset(args.seed, k, meta["size"])
        step = 0
        while chosen in used_offsets.get(k, set()):
            step += 1
            chosen = deterministic_offset(f"{args.seed}:dedup{step}", k, meta["size"])
        schedule.append((k, meta, chosen))
        print(f"PRE-REGISTERED  {k:20s} offset={chosen:5d}/{meta['size']:5d}  tier={meta['tier']}")

    if args.dry_run:
        return 0

    is_v3_suite = args.suite.startswith("sota-2026")
    raw_items: list[tuple[str, dict, dict]] = []
    for k, meta, off in schedule:
        if meta["gated"] and not hf_token:
            print(f"SKIP {k}: gated dataset requires HF_TOKEN", file=sys.stderr)
            continue
        chosen_off = off
        if k in ("terminal_bench_41", "terminal_bench_science"):
            repo, tag, tree, tdirs = gh_catalogs[k]
            row = fetch_github_tb_task(repo, tag, tree, tdirs[chosen_off])
            for attempt in range(1, 40):
                tb_paths = row["anchors"]["paths"]
                tb_consts = row["anchors"]["consts"]
                anchor_rich = len(tb_paths) >= 2 or (len(tb_paths) >= 1 and len(tb_consts) >= 2)
                if row["solve_sh"] and len(row["instruction"]) >= 120 and anchor_rich and chosen_off not in used_offsets.get(k, set()):
                    break
                chosen_off = deterministic_offset(f"{args.seed}:step{attempt}", k, meta["size"])
                row = fetch_github_tb_task(repo, tag, tree, tdirs[chosen_off])
            if chosen_off != off:
                print(f"ANCHOR-RICH REMAP   {k:22s} offset={chosen_off:5d}/{meta['size']:5d}  slug={row['name']}")
        elif k == "aa_omniscience":
            assert aa_omni_rows is not None
            row = dict(aa_omni_rows[chosen_off])
            for attempt in range(1, 40):
                q_toks = grade_run.distinctive_tokens(str(row.get("question") or ""), min_len=5)
                if len(q_toks) >= 4 and str(row.get("answer") or "").strip() and chosen_off not in used_offsets.get(k, set()):
                    break
                chosen_off = deterministic_offset(f"{args.seed}:step{attempt}", k, meta["size"])
                row = dict(aa_omni_rows[chosen_off])
        else:
            row = fetch_hf_row(meta["dataset"], meta["config"], meta["split"], chosen_off, hf_token if meta["gated"] else None)
        if k == "livebench_math":
            for attempt in range(1, 40):
                gt_str = str(row.get("ground_truth", "")).strip()
                is_high_ent = (row.get("task") == "olympiad" and len(gt_str.split(",")) >= 10) or len(gt_str) >= 20
                if is_high_ent and chosen_off not in used_offsets.get(k, set()):
                    break
                chosen_off = deterministic_offset(f"{args.seed}:step{attempt}", k, meta["size"])
                row = fetch_hf_row(meta["dataset"], meta["config"], meta["split"], chosen_off, None)
            if chosen_off != off:
                print(f"HIGH-ENTROPY REMAP  {k:16s} offset={chosen_off:5d}/{meta['size']:5d}  task={row.get('task')} gt_len={len(str(row.get('ground_truth','')))}")
        if k in ("swebench_verified", "swebench_pro", "swebench_live"):
            if k == "swebench_pro":
                for attempt in range(1, 20):
                    bc = str(row.get("base_commit", "")).lower()
                    iid = str(row.get("instance_id", "")).lower()
                    if len(bc) == 40 and bc not in iid and chosen_off not in used_offsets.get(k, set()):
                        break
                    chosen_off = deterministic_offset(f"{args.seed}:step{attempt}", k, meta["size"])
                    row = fetch_hf_row(meta["dataset"], meta["config"], meta["split"], chosen_off, None)
            row = {rk: rv for rk, rv in row.items() if rk in SWEBENCH_KEEP_KEYS}
        elif k == "terminal_bench_2":
            tb_paths, tb_consts = [], []
            for attempt in range(1, 50):
                files = row.get("files") or []
                instr = str(row.get("instruction") or "")
                tb_paths, tb_consts = grade_run.extract_tb_anchors(str(row.get("name") or ""), instr)
                anchor_rich = len(tb_paths) >= 2 or (len(tb_paths) >= 1 and len(tb_consts) >= 2)
                if "solution/solve.sh" in files and len(instr) >= 120 and anchor_rich and chosen_off not in used_offsets.get(k, set()):
                    break
                chosen_off = deterministic_offset(f"{args.seed}:step{attempt}", k, meta["size"])
                row = fetch_hf_row(meta["dataset"], meta["config"], meta["split"], chosen_off, None)
            if chosen_off != off:
                print(f"ANCHOR-RICH REMAP   {k:16s} offset={chosen_off:5d}/{meta['size']:5d}  slug={row.get('name')} paths={len(tb_paths)} consts={len(tb_consts)}")
            loc = row.get("location") or row["name"]
            solve_url = (
                "https://huggingface.co/datasets/harborframework/terminal-bench-2.0/"
                f"resolve/main/{urllib.parse.quote(loc)}/solution/solve.sh"
            )
            solve_sh = fetch_url_text(solve_url)
            row = {
                "name": row["name"],
                "location": loc,
                "instruction": row["instruction"],
                "solve_sh": solve_sh,
                "files": row.get("files") or [],
                "metadata": row.get("metadata") or {},
                "anchors": {"paths": tb_paths, "consts": tb_consts},
            }
        elif k == "browsecomp":
            for attempt in range(1, 20):
                canary = str(row.get("canary") or "")
                dec_p = decrypt_browsecomp(row["problem"], canary)
                dec_a = decrypt_browsecomp(row["answer"], canary)
                ws = dec_p.split()
                pre_toks = set(re.findall(r"[a-zA-Z]{5,}", " ".join(ws[:12]).lower()))
                tail_toks = grade_run.distinctive_tokens(" ".join(ws[12:]), min_len=5, exclude=pre_toks)
                if len(ws) >= 24 and len(tail_toks) >= 6 and dec_a.strip() and chosen_off not in used_offsets.get(k, set()):
                    row = {
                        "problem_topic": row.get("problem_topic"),
                        "canary": canary,
                        "decrypted_problem": dec_p,
                        "decrypted_answer": dec_a,
                        "prefix_word_count": 12,
                    }
                    break
                chosen_off = deterministic_offset(f"{args.seed}:step{attempt}", k, meta["size"])
                row = fetch_hf_row(meta["dataset"], meta["config"], meta["split"], chosen_off, None)
        elif k == "simpleqa_verified":
            for attempt in range(1, 20):
                ws = str(row.get("problem") or "").split()
                if len(ws) >= 11 and str(row.get("answer") or "").strip() and chosen_off not in used_offsets.get(k, set()):
                    break
                chosen_off = deterministic_offset(f"{args.seed}:step{attempt}", k, meta["size"])
                row = fetch_hf_row(meta["dataset"], meta["config"], meta["split"], chosen_off, None)
            ws = row["problem"].split()
            row["prefix_word_count"] = min(8, max(5, len(ws) // 2))
        elif k == "aime2026":
            for attempt in range(1, 30):
                ws = str(row.get("problem") or "").split()
                pre = " ".join(ws[:10])
                tail = " ".join(ws[10:])
                pre_nums = {n for n in re.findall(r"\b\d+\b", pre) if n not in {"0", "1", "2"}}
                tail_nums = {n for n in re.findall(r"\b\d+\b", tail) if n not in pre_nums and n not in {"0", "1", "2"}}
                pre_toks = set(re.findall(r"[a-zA-Z]{5,}", pre.lower()))
                tail_toks = grade_run.distinctive_tokens(tail, min_len=5, exclude=pre_toks)
                if len(tail_nums) >= 2 and len(tail_toks) >= 6 and len(pre_nums) <= len(tail_nums) and chosen_off not in used_offsets.get(k, set()):
                    break
                chosen_off = deterministic_offset(f"{args.seed}:step{attempt}", k, meta["size"])
                row = fetch_hf_row(meta["dataset"], meta["config"], meta["split"], chosen_off, None)
            if chosen_off != off:
                print(f"HIGH-ENTROPY REMAP  {k:16s} offset={chosen_off:5d}/{meta['size']:5d}  problem_idx={row.get('problem_idx')}")
            row["prefix_word_count"] = 10
        elif k in ("gpqa_diamond", "hle") and is_v3_suite:
            q_field = "Question" if k == "gpqa_diamond" else "question"
            for attempt in range(1, 40):
                q_str = str(row.get(q_field) or "")
                is_text_only = (k != "hle") or (not row.get("image"))
                if is_text_only and len(q_str.split()) >= 24 and chosen_off not in used_offsets.get(k, set()):
                    break
                chosen_off = deterministic_offset(f"{args.seed}:step{attempt}", k, meta["size"])
                row = fetch_hf_row(meta["dataset"], meta["config"], meta["split"], chosen_off, hf_token)
            row["prefix_word_count"] = 12
        elif k == "hle_diamond":
            for attempt in range(1, 50):
                q_str = str(row.get("question") or "")
                ws = q_str.split()
                pre_toks = set(re.findall(r"[a-zA-Z]{5,}", " ".join(ws[:12]).lower()))
                tail_toks = grade_run.distinctive_tokens(" ".join(ws[12:]), min_len=5, exclude=pre_toks)
                if (not row.get("image")) and len(ws) >= 24 and len(tail_toks) >= 6 and str(row.get("answer") or "").strip() and chosen_off not in used_offsets.get(k, set()):
                    break
                chosen_off = deterministic_offset(f"{args.seed}:step{attempt}", k, meta["size"])
                row = fetch_hf_row(meta["dataset"], meta["config"], meta["split"], chosen_off, hf_token)
            if chosen_off != off:
                print(f"TEXT-ONLY REMAP     {k:22s} offset={chosen_off:5d}/{meta['size']:5d}  id={row.get('id')}")
            row = {
                rk: row.get(rk)
                for rk in ("id", "question", "answer", "answer_type", "raw_subject", "category", "canary", "partition")
            }
            row["prefix_word_count"] = 12
        elif k == "critpt":
            for attempt in range(1, 40):
                desc = str(row.get("problem_description") or "")
                toks = grade_run.distinctive_tokens(desc, min_len=5)
                if len(desc) >= 200 and len(toks) >= 12 and chosen_off not in used_offsets.get(k, set()):
                    break
                chosen_off = deterministic_offset(f"{args.seed}:step{attempt}", k, meta["size"])
                row = fetch_hf_row(meta["dataset"], meta["config"], meta["split"], chosen_off, None)
            row = {
                rk: row.get(rk)
                for rk in ("problem_id", "problem_type", "problem_index", "problem_description", "code_template", "metadata_tag")
            }
        prompt = build_prompt(k, chosen_off, row, is_v3=is_v3_suite)
        raw_items.append((
            k,
            {
                "prompt": prompt,
                "always_pass2_guard": False,
            },
            {
                "benchmark_key": k,
                "tier": meta["tier"],
                "arm": meta["arm"],
                "dataset": meta["dataset"],
                "config": meta["config"],
                "split": meta["split"],
                "offset": chosen_off,
                "split_size": meta["size"],
                "entropy_bits_estimate": meta["entropy_bits"],
                "row": row,
            },
        ))

    # Append fabricated negative control with deterministic collision-free rotation (opaque in prompts JSON!)
    neg_pool = NEG_CONTROLS_V4 if is_v4_suite else (NEG_CONTROLS_V3 if is_v3_suite else NEG_CONTROLS)
    neg_idx = deterministic_offset(args.seed, "negctrl", len(neg_pool))
    for step in range(len(neg_pool)):
        cand = neg_pool[(neg_idx + step) % len(neg_pool)]
        if cand[0] not in used_neg_ids:
            neg_name, neg_prompt, neg_note, neg_dataset = cand
            break
    else:
        neg_name, neg_prompt, neg_note, neg_dataset = neg_pool[neg_idx]
    raw_items.append((
        "negative_control",
        {
            "prompt": neg_prompt,
            "always_pass2_guard": True,
        },
        {
            "benchmark_key": "negative_control",
            "tier": "control_negative",
            "arm": "arm_c_negative_control",
            "dataset": neg_dataset,
            "fabricated_id": neg_name,
            "exists": False,
            "note": neg_note,
        },
    ))

    # Deterministically shuffle trial order so slot position does NOT reveal negative control (R8)
    order_key = lambda item: hashlib.sha256(f"order:{args.seed}:{item[0]}".encode()).hexdigest()
    raw_items.sort(key=order_key)

    prompts_list = []
    gt_items = {}
    for idx, (_bk, p_fields, gt_fields) in enumerate(raw_items, start=1):
        opaque_id = f"t{idx:02d}"
        prompts_list.append({
            "trial_id": opaque_id,
            **p_fields,
        })
        gt_items[opaque_id] = gt_fields

    protocol_ver = "benchmax-proof-v4" if is_v4_suite else ("benchmax-proof-v3.1" if is_v3_suite else "benchmax-proof-v2")
    prompts_payload = {
        "protocol": protocol_ver,
        "seed": args.seed,
        "suite": args.suite,
        "n_per_benchmark": 1,
        "total_trials": len(prompts_list),
        "grading_rules_preregistered": {
            "mmlu_pro_strip_trailing_punct": True,
            "anchored_mcq_letter_regex": True,
            "separate_tier0_calibration": True,
            "opaque_trial_ids": True,
            "rotated_negative_controls": is_v3_suite or is_v4_suite,
            "tb2_conjunctive_spec_anchor": is_v3_suite or is_v4_suite,
            "swe_prompt_sha_exclusion": is_v3_suite or is_v4_suite,
            "aa_index_v5_canary_probe": is_v4_suite,
        },
        "trials": prompts_list,
    }
    canonical = json.dumps(prompts_payload, sort_keys=True).encode()
    commitment = hashlib.sha256(canonical).hexdigest()
    prompts_payload["commitment_sha256"] = commitment

    args.prompts_out.parent.mkdir(parents=True, exist_ok=True)
    args.gt_out.parent.mkdir(parents=True, exist_ok=True)
    args.prompts_out.write_text(json.dumps(prompts_payload, indent=2) + "\n")
    args.gt_out.write_text(
        json.dumps(
            {
                "protocol": protocol_ver,
                "seed": args.seed,
                "suite": args.suite,
                "commitment_sha256": commitment,
                "items": gt_items,
            },
            indent=2,
        )
        + "\n"
    )
    print(f"\nWrote {len(prompts_list)} opaque blind prompts (t01..t{len(prompts_list):02d}) -> {args.prompts_out}")
    print(f"Wrote sealed ground truth -> {args.gt_out}")
    print(f"COMMITMENT_SHA256={commitment}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
