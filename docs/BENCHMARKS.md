# Benchmark protocol

The native smoke driver has produced a synthetic timing, but no real-corpus performance results or competitive leaderboard exist yet. All targets are goals, not predictions.

## Workloads

Separate metadata, raw content-order text, logical text, positioned text, layout, tables, Markdown and batch ingestion. Compare only equivalent outputs and supported input features. Native API, binding overhead and CLI startup are separate measurements. Cache hits never count as extraction speed.

Baseline candidates: PyMuPDF/MuPDF, pdf_oxide, pdf-inspector, docling-pdf (or verified current equivalent), pdfblood and other Blood-native extractors. Also consider Poppler, PDFium and Hayro for appropriate workloads; qpdf/pikepdf for structural recovery and ICU/HarfBuzz/FontTools for differential Unicode/font tests. Pin all revisions and record licenses; external tools are development-only.

## Corpus

Use independently generated gold fixtures, held-out public native PDFs, large manuals and diverse real-world layouts. Report results by script, writing direction and document complexity; see the [Unicode correctness suite](UNICODE_BENCH.md). Select relevant subsets of veraPDF, Mozilla PDF.js, Stressful PDF Corpus, SafeDocs and structured benchmarks such as OmniDocBench or OpenDataLoader. Verify corpus licenses before downloading or redistributing; record source, digest, page count, characteristics and ground-truth provenance. Do not tune against held-out data. No confidential documents.

## Quality gates

- Exact output on supported, unambiguous synthetic gold fixtures; zero false repair on protected clean fixtures.
- Report strict CER/WER, numeric exact match, logical order, boundary precision/recall, recovery precision/recall, source coverage, unresolved and unsupported rates.
- Positioned output: declared geometry tolerances. Tables: cell assignment, topology, spans, text and occurrence conservation.
- Count crashes, timeouts, missing pages and rejected documents. A failed or incomplete extraction is not a performance win; coverage is part of eligibility.
- Independently ambiguous fixtures require explicit uncertainty, not invented gold.

## Measurement protocol

Pin engine/compiler versions, build flags, CPU model/features, OS, memory, thread limits, affinity policy, corpus hashes, extraction options and output format. Record cold process, warm process and I/O/cache conditions separately. Fully materialize and validate outputs; avoid dead-code elimination. Use repeated samples, randomized or interleaved order, medians and p95/p99 with sample counts. Publish raw runs and variance; avoid comparing unrelated hardware. Distinguish wall time, CPU time, RSS, allocation counts, pages/s, glyphs/s and input/decoded MB/s. Report speed and quality across corpus categories, not just aggregate winners.

## Native smoke driver

`benchmarks/native.blood` runs repeated in-memory `extract_text` calls on one PDF. It reads the PDF and optional gold file before timing, performs one untimed exact-output check when gold is supplied, then reports Blood `std.perf` timing and allocation statistics as JSON. The timed region excludes process startup and file I/O; it includes PDF parsing, extraction and output construction. The per-iteration guard checks output length and edge bytes, while the full output checksum is computed outside the timed region.

The deterministic generator creates a synthetic Type0/Identity-H PDF with a direct one-entry `/ToUnicode` map and an independent `.gold` sidecar:

```powershell
python .\benchmarks\generate_type0.py .\build\type0-1000.pdf --glyphs 1000
blood build glyphjet.bench.main -o .\build\glyphjet-bench.exe --release
.\build\glyphjet-bench.exe .\build\type0-1000.pdf .\build\type0-1000.pdf.gold
```

This is a reproducible smoke workload, not a licensed-font fixture, real-world corpus, CLI-startup benchmark or competitor comparison. Do not use it to claim general extraction throughput.

### Recorded smoke run

Five release-process runs on Windows x64 with Blood 0.0.28 and LLVM 23.1.7, using an Intel 13th Gen Core i7-13650HX, each collected 15 internal samples (256 iterations/sample for run one, 512 for runs two through five). The generated PDF was 4,963 bytes (1,000 repeated two-byte Type0 codes); its 2,002-byte CLI output matched the generator's gold file exactly. Per-process medians were 17.543, 17.614, 17.588, 17.586 and 17.678 μs/extraction; the median of those five medians was 17.588 μs. Corresponding p95 values were 17.918, 18.714, 18.526, 18.033 and 18.538 μs/extraction. Each run reported 40 allocations and 23,744 heap bytes per extraction.

These figures describe only this synthetic workload and machine. They are not representative throughput, cross-machine comparisons, or evidence of a speedup.

### Encoding-CMap validation slice

After adding Identity-H/V and bounded embedded Encoding-CMap source-to-CID validation, five more release-process runs used the same 4,963-byte generator PDF and 2,002-byte gold. The output matched gold in every run. Per-process medians were 17.272, 17.048, 17.701, 17.246 and 17.169 μs/extraction; the median of those five medians was 17.246 μs. The corresponding p95 values were 24.403, 17.384, 18.650, 18.016 and 17.328 μs. Each run reported 41 allocations and 24,064 heap bytes per extraction; peak RSS ranged from 4,599,808 to 4,624,384 bytes.

This small synthetic sample does not establish a speedup over the earlier 17.588 μs median: the difference is within this workload's run-to-run variation, and the new path adds one allocation and 320 heap bytes per extraction. A generic shared decoder experiment measured 20.038 μs median and was rejected; the fixed-width Identity decoder was restored after this regression. Raw machine-readable runs are kept in the ignored local benchmark directory.

### Bounded Form traversal and content budget

After adding nested Form traversal, document-wide token accounting and a cumulative decoded-content budget, five more release-process runs used the same 4,963-byte PDF and 2,002-byte exact gold. Per-process medians were 16.747, 18.916, 17.304, 17.435 and 16.935 μs/extraction; the median of those medians was 17.304 μs. The corresponding p95 values were 17.423, 20.652, 18.607, 17.966 and 17.584 μs. All runs reported 41 allocations and 24,064 heap bytes per extraction.

The median is 0.3% higher than the preceding 17.246 μs sample, on a fixture that does not invoke a Form. This is an observed difference between small sequential samples, not a paired attribution or a general performance conclusion. The output still matched gold in every run; raw results remain ignored locally.

### Reproduced HyperSpeed starting baseline

At commit `4cdeba2`, the same generated fixture and independent gold were run in five fresh release processes on Windows x64 with Blood 0.0.28 and LLVM 23.1.7, on an Intel Core i7-13650HX. Each process collected 15 timed samples at 512 iterations per sample (7,680 timed extractions). All outputs matched the 2,002-byte gold exactly.

Per-process medians were 17.187, 17.292, 17.471, 17.147 and 17.125 μs/extraction; the median of those five medians was **17.187 μs**. Every process reported **41 allocations and 24,064 heap bytes per extraction**. Peak working set across the five benchmark processes was 4.61–4.62 MB.

This reproduces the workload and resource-count baseline; it does not establish an improvement over the earlier 17.304 μs run, representative throughput, or competitive leadership. The PDF has no embedded font and repeats one mapping. Raw synthetic process reports are kept locally and ignored by Git.

Project HyperSpeed is now the performance-only MVP. The timed contract remains the existing supported content-order UTF-8 extraction path; no feature expansion is included in the timed workload. Existing output, failure behavior, and resource limits remain required. Private-corpus performance and output-equivalence records are local only and are not independent correctness evidence.

## Optimization experiments

| Experiment | Compare | Measure |
| --- | --- | --- |
| CMap lookup | sorted, dense, paged, intervals | ns/code, memory, init |
| Font cache | lazy/eager, shared/worker-local | repeated decoding, cold time |
| Glyph storage | compact records, SoA, run storage | allocations, cache misses |
| Stream decoding | scalar, native accelerated | MB/s, correctness |
| Interpreter | materialized tokens, fused traversal | cycles/byte, glyphs/s |
| Geometry | general vs proven simple matrix path | instructions/glyph |
| BiDi | unconditional vs evidence-gated fast path | accuracy, latency |
| Recovery | dynamic vs precompiled registry | coverage, false repairs |
| Scheduling | serial, page, document, adaptive | throughput, RSS |
| Output | intermediate vs direct serialization | latency, allocations |

Accept changes only after correctness and held-out regression checks. Keep a scalar reference where needed. Record rejected experiments too.

## Reporting

Publish machine-readable results with command lines, commit IDs, hashes, raw times, quality outputs and failures. Compare matched workloads at equal CPU budgets. Do not publish a world's-fastest claim unless the exact scope, competitors and reproducible evidence support it.
