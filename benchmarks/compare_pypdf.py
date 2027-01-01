"""Interleaved exact-output comparison of GlyphJet and the optional pypdf adapter."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import statistics
import subprocess
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

PYPDF_SCRIPT = Path(__file__).with_name("pypdf_baseline.py")


def _process_json(command: list[str], timeout: float, label: str) -> dict[str, object]:
    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=False,
        timeout=timeout,
    )
    if result.returncode:
        raise RuntimeError(f"{label} exited with status {result.returncode}: {result.stderr.strip()}")
    try:
        value = json.loads(result.stdout)
    except json.JSONDecodeError as error:
        raise RuntimeError(f"{label} did not return valid JSON") from error
    if not isinstance(value, dict):
        raise RuntimeError(f"{label} returned a non-object JSON value")
    return value


def summarize_pairs(pairs: list[dict[str, object]]) -> dict[str, object]:
    ratios = sorted(float(pair["pypdf_over_glyphjet"]) for pair in pairs)
    pypdf_times = sorted(float(pair["pypdf_ns"]) for pair in pairs)
    glyphjet_times = sorted(float(pair["glyphjet_ns"]) for pair in pairs)
    return {
        "pairs": len(pairs),
        "pypdf_over_glyphjet_ratio_median": statistics.median(ratios),
        "ratio_p10": ratios[max(0, math.ceil(0.10 * len(ratios)) - 1)],
        "ratio_p90": ratios[max(0, math.ceil(0.90 * len(ratios)) - 1)],
        "pypdf_process_median_ns": statistics.median(pypdf_times),
        "glyphjet_process_median_ns": statistics.median(glyphjet_times),
    }


def compare_workload(
    pdf: Path,
    gold: Path,
    glyphjet: Path,
    runs: int,
    samples: int,
    iterations: int,
    timeout: float,
) -> dict[str, object]:
    workload = pdf.stem
    pypdf_base = [
        sys.executable,
        str(PYPDF_SCRIPT),
        str(pdf),
        str(gold),
    ]
    preflight = subprocess.run(
        [*pypdf_base, "--check-only"],
        capture_output=True,
        text=True,
        check=False,
        timeout=timeout,
    )
    if preflight.returncode:
        return {
            "workload": workload,
            "eligible": False,
            "diagnostic": preflight.stderr.strip(),
        }

    pairs: list[dict[str, object]] = []
    for pair_index in range(runs):
        order = ("pypdf", "glyphjet") if pair_index % 2 == 0 else ("glyphjet", "pypdf")
        measured: dict[str, dict[str, object]] = {}
        for engine in order:
            if engine == "pypdf":
                result = _process_json(
                    [*pypdf_base, "--samples", str(samples), "--iterations", str(iterations)],
                    timeout,
                    f"{workload} pypdf",
                )
                measured[engine] = {
                    "ns": float(result["median_ns_per_iter"]),
                    "bytes": int(result["output_bytes"]),
                    "checksum": int(result["output_checksum"]),
                }
            else:
                result = _process_json(
                    [str(glyphjet), str(pdf), str(gold)],
                    timeout,
                    f"{workload} GlyphJet",
                )
                measured[engine] = {
                    "ns": float(result["report"]["stats"]["median_ns_per_iter"]),
                    "bytes": int(result["output_bytes"]),
                    "checksum": int(result["output_checksum"]),
                }

        pypdf_run = measured["pypdf"]
        glyphjet_run = measured["glyphjet"]
        if (pypdf_run["bytes"], pypdf_run["checksum"]) != (
            glyphjet_run["bytes"],
            glyphjet_run["checksum"],
        ):
            raise RuntimeError(f"{workload} output signatures differ after gold checks")
        pairs.append(
            {
                "pair": pair_index + 1,
                "order": list(order),
                "pypdf_ns": pypdf_run["ns"],
                "glyphjet_ns": glyphjet_run["ns"],
                "pypdf_over_glyphjet": pypdf_run["ns"] / glyphjet_run["ns"],
                "output_bytes": glyphjet_run["bytes"],
                "output_checksum": glyphjet_run["checksum"],
            }
        )

    return {
        "workload": workload,
        "eligible": True,
        "exact_gold_processes_per_engine": runs,
        **summarize_pairs(pairs),
        "raw_pairs": pairs,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Compare exact-output pypdf and GlyphJet extraction in interleaved pairs."
    )
    parser.add_argument("--glyphjet", type=Path, required=True)
    parser.add_argument("--workloads", type=Path, default=Path("build/hyperspeed-workloads"))
    parser.add_argument("--runs", type=int, default=10)
    parser.add_argument("--samples", type=int, default=15)
    parser.add_argument("--iterations", type=int, default=16)
    parser.add_argument("--timeout", type=float, default=120.0)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    if min(args.runs, args.samples, args.iterations) < 1 or args.timeout <= 0:
        parser.error("--runs, --samples, --iterations, and --timeout must be positive")

    try:
        engine_version = version("pypdf")
        workloads = []
        for pdf in sorted(args.workloads.glob("*.pdf")):
            gold = Path(str(pdf) + ".gold")
            if pdf.stem == "bounded-rejection" or not gold.is_file():
                continue
            workloads.append(
                compare_workload(
                    pdf,
                    gold,
                    args.glyphjet.resolve(),
                    args.runs,
                    args.samples,
                    args.iterations,
                    args.timeout,
                )
            )
        eligible = sum(1 for workload in workloads if workload["eligible"])
        result: dict[str, object] = {
            "engine": "pypdf",
            "engine_version": engine_version,
            "adapter_mode": "strict plain text; append LF+form-feed per page",
            "python_version": platform.python_version(),
            "platform": platform.platform(),
            "glyphjet_binary_sha256": hashlib.sha256(args.glyphjet.read_bytes()).hexdigest(),
            "runs_per_workload": args.runs,
            "pypdf_samples_per_process": args.samples,
            "pypdf_iterations_per_sample": args.iterations,
            "eligible_workloads": eligible,
            "total_successful_workloads": len(workloads),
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
    except (OSError, RuntimeError, PackageNotFoundError, subprocess.TimeoutExpired) as error:
        print(f"compare-pypdf: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
