"""Exact-output development baseline for installed pypdf."""

from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
import time
from importlib.metadata import PackageNotFoundError, version
from io import BytesIO
from pathlib import Path

MASK64 = (1 << 64) - 1


def extract_bytes(data: bytes) -> bytes:
    """Extract plain page text and adapt only GlyphJet's page terminator."""
    from pypdf import PdfReader

    reader = PdfReader(BytesIO(data), strict=True)
    output = bytearray()
    for page in reader.pages:
        text = page.extract_text(extraction_mode="plain")
        if text:
            output.extend(text.encode("utf-8"))
        output.extend(b"\n\x0c")
    return bytes(output)


def output_signature(data: bytes) -> int:
    signature = len(data)
    if data:
        signature ^= data[0] << 32
        signature ^= data[-1] << 40
    return signature


def output_checksum(data: bytes) -> int:
    checksum = 0xCBF29CE484222325
    for byte in data:
        checksum = ((checksum << 5) | (checksum >> 59)) & MASK64
        checksum ^= byte
    return checksum


def first_mismatch(actual: bytes, expected: bytes) -> int:
    for index, (actual_byte, expected_byte) in enumerate(zip(actual, expected)):
        if actual_byte != expected_byte:
            return index
    return min(len(actual), len(expected))


def run(pdf_path: Path, gold_path: Path, samples: int, iterations: int) -> dict[str, object]:
    data = pdf_path.read_bytes()
    gold = gold_path.read_bytes()
    actual = extract_bytes(data)
    if actual != gold:
        raise ValueError(
            "pypdf output differs from gold "
            f"(actual_bytes={len(actual)}, gold_bytes={len(gold)}, "
            f"first_mismatch={first_mismatch(actual, gold)})"
        )

    expected_signature = output_signature(gold)
    extract_bytes(data)
    timings: list[float] = []
    for _ in range(samples):
        started = time.perf_counter_ns()
        for _ in range(iterations):
            output = extract_bytes(data)
            if output_signature(output) != expected_signature:
                raise RuntimeError("pypdf output changed between timed iterations")
        elapsed = time.perf_counter_ns() - started
        timings.append(elapsed / iterations)

    ordered = sorted(timings)
    p95_index = max(0, math.ceil(0.95 * len(ordered)) - 1)
    return {
        "engine": "pypdf",
        "engine_version": version("pypdf"),
        "mode": "strict plain text; append LF+form-feed per page",
        "input_bytes": len(data),
        "output_bytes": len(gold),
        "output_checksum": output_checksum(gold),
        "exact_gold": True,
        "warmup_iterations": 1,
        "samples": samples,
        "iterations_per_sample": iterations,
        "median_ns_per_iter": statistics.median(timings),
        "p95_ns_per_iter": ordered[p95_index],
        "sample_ns_per_iter": timings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Check and benchmark exact-output pypdf extraction."
    )
    parser.add_argument("pdf", type=Path)
    parser.add_argument("gold", type=Path)
    parser.add_argument("--samples", type=int, default=15)
    parser.add_argument("--iterations", type=int, default=16)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args(argv)
    if args.samples < 1 or args.iterations < 1:
        parser.error("--samples and --iterations must be positive")

    try:
        if args.check_only:
            data = args.pdf.read_bytes()
            gold = args.gold.read_bytes()
            actual = extract_bytes(data)
            if actual != gold:
                raise ValueError(
                    "pypdf output differs from gold "
                    f"(actual_bytes={len(actual)}, gold_bytes={len(gold)}, "
                    f"first_mismatch={first_mismatch(actual, gold)})"
                )
            result = {
                "engine": "pypdf",
                "engine_version": version("pypdf"),
                "input_bytes": len(data),
                "output_bytes": len(actual),
                "output_checksum": output_checksum(actual),
                "exact_gold": True,
            }
        else:
            result = run(args.pdf, args.gold, args.samples, args.iterations)
    except (OSError, ValueError, RuntimeError, PackageNotFoundError) as error:
        print(f"pypdf-baseline: {error}", file=sys.stderr)
        return 1
    except ModuleNotFoundError as error:
        if error.name == "pypdf":
            print("pypdf-baseline: install pypdf for development benchmarking", file=sys.stderr)
            return 2
        raise

    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
