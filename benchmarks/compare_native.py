"""Interleaved exact-gold comparison of two GlyphJet native benchmark builds."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import statistics
import subprocess
import sys
from pathlib import Path


def output_checksum(data: bytes) -> int:
    checksum = 0xCBF29CE484222325
    for byte in data:
        checksum = ((checksum << 5) | (checksum >> 59)) & ((1 << 64) - 1)
        checksum ^= byte
    return checksum


def summarize_pairs(pairs: list[dict[str, object]]) -> dict[str, object]:
    ratios = sorted(float(pair["baseline_over_candidate"]) for pair in pairs)
    baseline_times = sorted(float(pair["baseline_ns"]) for pair in pairs)
    candidate_times = sorted(float(pair["candidate_ns"]) for pair in pairs)
    return {
        "pairs": len(pairs),
        "baseline_over_candidate_ratio_median": statistics.median(ratios),
        "ratio_p10": ratios[max(0, math.ceil(0.10 * len(ratios)) - 1)],
        "ratio_p90": ratios[max(0, math.ceil(0.90 * len(ratios)) - 1)],
        "baseline_process_median_ns": statistics.median(baseline_times),
        "candidate_process_median_ns": statistics.median(candidate_times),
        "baseline_allocs_per_iter_median": statistics.median(
            float(pair["baseline_allocs_per_iter"]) for pair in pairs
        ),
        "candidate_allocs_per_iter_median": statistics.median(
            float(pair["candidate_allocs_per_iter"]) for pair in pairs
        ),
        "baseline_heap_bytes_per_iter_median": statistics.median(
            float(pair["baseline_heap_bytes_per_iter"]) for pair in pairs
        ),
        "candidate_heap_bytes_per_iter_median": statistics.median(
            float(pair["candidate_heap_bytes_per_iter"]) for pair in pairs
        ),
    }


def run_process(binary: Path, pdf: Path, gold: Path, timeout: float) -> dict[str, object]:
    expected = gold.read_bytes()
    result = subprocess.run(
        [str(binary), str(pdf), str(gold)],
        capture_output=True,
        text=True,
        check=False,
        timeout=timeout,
    )
    if result.returncode:
        raise RuntimeError(f"benchmark process failed with exit status {result.returncode}")
    try:
        report = json.loads(result.stdout)
        stats = report["report"]["stats"]
        output_bytes = int(report["output_bytes"])
        checksum = int(report["output_checksum"])
        median_ns = float(stats["median_ns_per_iter"])
        allocs = float(stats["allocs_per_iter"])
        heap_bytes = float(stats["heap_bytes_per_iter"])
    except (KeyError, TypeError, ValueError, json.JSONDecodeError) as error:
        raise RuntimeError(f"{binary.name} returned an invalid benchmark report") from error

    if output_bytes != len(expected) or checksum != output_checksum(expected):
        raise RuntimeError("benchmark output signature differs from gold")
    return {
        "median_ns": median_ns,
        "allocs_per_iter": allocs,
        "heap_bytes_per_iter": heap_bytes,
        "output_bytes": output_bytes,
        "output_checksum": checksum,
    }


def compare_workload(
    pdf: Path,
    gold: Path,
    baseline: Path,
    candidate: Path,
    runs: int,
    timeout: float,
) -> dict[str, object]:
    pairs: list[dict[str, object]] = []
    for pair_index in range(runs):
        order = ("baseline", "candidate") if pair_index % 2 == 0 else ("candidate", "baseline")
        measured: dict[str, dict[str, object]] = {}
        for label in order:
            binary = baseline if label == "baseline" else candidate
            measured[label] = run_process(binary, pdf, gold, timeout)

        before = measured["baseline"]
        after = measured["candidate"]
        if (before["output_bytes"], before["output_checksum"]) != (
            after["output_bytes"],
            after["output_checksum"],
        ):
            raise RuntimeError("baseline and candidate output signatures differ")
        pairs.append(
            {
                "pair": pair_index + 1,
                "order": list(order),
                "baseline_ns": before["median_ns"],
                "candidate_ns": after["median_ns"],
                "baseline_over_candidate": before["median_ns"] / after["median_ns"],
                "baseline_allocs_per_iter": before["allocs_per_iter"],
                "candidate_allocs_per_iter": after["allocs_per_iter"],
                "baseline_heap_bytes_per_iter": before["heap_bytes_per_iter"],
                "candidate_heap_bytes_per_iter": after["heap_bytes_per_iter"],
                "output_bytes": after["output_bytes"],
                "output_checksum": after["output_checksum"],
            }
        )
    return {
        "workload": pdf.stem,
        "exact_gold_processes_per_binary": runs,
        **summarize_pairs(pairs),
        "raw_pairs": pairs,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Compare two native GlyphJet benchmark builds in alternating process pairs."
    )
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--workloads", type=Path, default=Path("build/hyperspeed-workloads"))
    parser.add_argument("--runs", type=int, default=20)
    parser.add_argument("--timeout", type=float, default=120.0)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    if args.runs < 1 or args.timeout <= 0:
        parser.error("--runs and --timeout must be positive")

    try:
        baseline = args.baseline.resolve(strict=True)
        candidate = args.candidate.resolve(strict=True)
        workloads = []
        for pdf in sorted(args.workloads.glob("*.pdf")):
            gold = Path(str(pdf) + ".gold")
            if gold.is_file():
                workloads.append(
                    compare_workload(pdf, gold, baseline, candidate, args.runs, args.timeout)
                )
        if not workloads:
            raise RuntimeError("no PDF workloads with gold files were found")
        result: dict[str, object] = {
            "baseline_binary_sha256": hashlib.sha256(baseline.read_bytes()).hexdigest(),
            "candidate_binary_sha256": hashlib.sha256(candidate.read_bytes()).hexdigest(),
            "python_version": platform.python_version(),
            "platform": platform.platform(),
            "runs_per_workload": args.runs,
            "workloads": workloads,
        }
        encoded = json.dumps(result, indent=2, sort_keys=True) + "\n"
        if args.output is None:
            sys.stdout.write(encoded)
        else:
            if args.output.exists():
                raise FileExistsError(f"refusing to overwrite {args.output}")
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(encoded, encoding="utf-8")
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        print(f"compare-native: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
