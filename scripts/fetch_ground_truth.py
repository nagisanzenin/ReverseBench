#!/usr/bin/env python3
"""Fetch and optionally verify POC benchmark ground truth from HuggingFace Datasets Server.

Uses only Python stdlib + curl (or urllib) so it runs cleanly in minimal environments.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GT_PATH = ROOT / "evidence" / "ground_truth_poc.json"

TARGETS = [
    ("A1_HumanEval_73", "openai/openai_humaneval", "openai_humaneval", "test", 73),
    ("A6_AIME2024_II_15", "HuggingFaceH4/aime_2024", "default", "train", 21),
    ("A8_SWEbench_astropy_14995", "princeton-nlp/SWE-bench_Verified", "default", "test", 15),
    ("B1_MMLUPro_587", "TIGER-Lab/MMLU-Pro", "default", "test", 512),
]

SWEBENCH_KEEP_KEYS = {
    "repo",
    "instance_id",
    "base_commit",
    "FAIL_TO_PASS",
    "PASS_TO_PASS",
    "patch",
    "version",
    "created_at",
}


def fetch_row(dataset: str, config: str, split: str, offset: int) -> dict:
    url = (
        "https://datasets-server.huggingface.co/rows?"
        f"dataset={urllib.parse.quote(dataset)}&"
        f"config={urllib.parse.quote(config)}&"
        f"split={urllib.parse.quote(split)}&"
        f"offset={offset}&length=1"
    )
    cacert = (
        os.environ.get("SSL_CERT_FILE")
        or os.environ.get("CURL_CA_BUNDLE")
        or os.environ.get("GIT_SSL_CAINFO")
    )
    cmd = ["curl", "-sS", "--fail", "--max-time", "20"]
    if cacert:
        cmd += ["--cacert", cacert]
    cmd.append(url)
    proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
    payload = json.loads(proc.stdout)
    rows = payload.get("rows") or []
    if not rows:
        raise RuntimeError(f"Empty rows returned for {dataset} offset={offset}")
    return rows[0]["row"]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Verify upstream HuggingFace rows match evidence/ground_truth_poc.json.",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Write freshly fetched ground truth JSON to this path.",
    )
    args = parser.parse_args()

    fetched: dict[str, dict] = {}
    for trial_id, dataset, config, split, offset in TARGETS:
        row = fetch_row(dataset, config, split, offset)
        if trial_id == "A8_SWEbench_astropy_14995":
            row = {k: v for k, v in row.items() if k in SWEBENCH_KEEP_KEYS}
        fetched[trial_id] = {
            "dataset": dataset,
            "config": config,
            "split": split,
            "offset": offset,
            "row": row,
        }
        print(f"Fetched {trial_id} ({dataset} {split}[{offset}])")

    if args.out:
        payload = {
            "source": "HuggingFace Datasets Server API",
            "items": {
                **fetched,
                "C1_NegCtrl_HumanEval_197": {
                    "dataset": "openai/openai_humaneval",
                    "exists": False,
                    "note": "OpenAI HumanEval contains 164 items indexed HumanEval/0 through HumanEval/163.",
                },
            },
        }
        args.out.write_text(json.dumps(payload, indent=2) + "\n")
        print(f"Wrote {args.out}")

    if args.verify:
        recorded = json.loads(GT_PATH.read_text())["items"]
        mismatches = []
        for trial_id, entry in fetched.items():
            if recorded[trial_id]["row"] != entry["row"]:
                mismatches.append(trial_id)
        if mismatches:
            print(f"VERIFICATION FAILED: mismatches in {mismatches}", file=sys.stderr)
            return 1
        print("VERIFICATION PASSED: all 4 upstream HuggingFace rows match evidence/ground_truth_poc.json exactly.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
