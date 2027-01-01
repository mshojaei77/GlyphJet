# Benchmark protocol

The native smoke driver has produced synthetic timings, and a partial exact-output pypdf comparison now covers 11 generated workloads. No independent real-corpus gold or competitive leaderboard exists yet. All targets are goals, not predictions.

## Competitive objective

The ambition is to compete for the fastest trustworthy PDF text extraction across qualified workload categories, not to optimize one synthetic case or stop at H14. The current contract is narrower than full layout extraction, so every result must name the exact output contract and support boundary. Correctness, coverage, and bounded failure behavior qualify a timing; missing or unsupported output is not a speed win.

Report small, medium, and large documents separately, along with cold-process and in-memory extraction, single-core and matched multicore execution, pages/s, input and decoded MB/s, allocations, and peak memory where measured. Keep latency percentiles and failure/coverage counts beside throughput. Do not collapse these into one weighted score until representative workloads and weights are justified. Continue searching for algorithmic and architectural opportunities beyond the initial H-series docket.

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

The deterministic generator creates a synthetic Type0/Identity-H PDF with a direct one-entry `/ToUnicode` map and an independent `.gold` sidecar. `--text-ops` splits the fixed number of mapped codes across multiple `Tj` operators, preserving the expected UTF-8 output:

```powershell
python .\benchmarks\generate_type0.py .\build\type0-1000.pdf --glyphs 1000
python .\benchmarks\generate_type0.py .\build\type0-many-shows.pdf --glyphs 1000 --text-ops 1000
blood build glyphjet.bench.main -o .\build\glyphjet-bench.exe --release
.\build\glyphjet-bench.exe .\build\type0-1000.pdf .\build\type0-1000.pdf.gold
```

This is a reproducible smoke workload, not a licensed-font fixture, real-world corpus, CLI-startup benchmark or competitor comparison. Do not use it to claim general extraction throughput.

### Deterministic supported-workload suite

Run the fixture generator and its standard-library tests with:

```powershell
python -m unittest discover -s benchmarks -p "test_*.py"
python .\benchmarks\generate_workloads.py .\build\hyperspeed-workloads
```

The suite writes expected-output sidecars for tiny simple-font text, long and highly fragmented literal operands, composite Type0 codes stored in literal strings, sparse and dense Type0 CMaps, one font used repeatedly, multiple font resources, compressed and uncompressed content, 128 repeated Form invocations, and 128 pages sharing one indirect resource dictionary. The bounded-rejection fixture exceeds the Form invocation limit by one; it has no output gold and is validated against the expected `ContentWorkLimit` CLI diagnostic rather than timed as successful extraction. These generated cases cover specific supported code paths, not real-world document diversity.

### Coarse stage profiling and decoded-text scratch

The benchmark accepts an opt-in `--profile` argument after the PDF and optional gold path. It runs 25 additional profiled extractions after the ordinary timed benchmark and verifies each profiled output against the ordinary output. The ordinary benchmark path remains the same extraction API. Timings are coarse: `content_interpretation_ns` includes nested Form work, and `text_operand_ns` is a subset of it; do not add these inclusive stages together.

On the 1,000-code, one-show Type0 fixture, the median of 25 profile samples was 17.1 μs total, 14.8 μs in content interpretation, and 13.0 μs in text operand decoding/output. This identifies the text-show path as the first synthetic hotspot, not a general PDF conclusion. A separate 10-pair interleaved comparison of ordinary extraction against the pre-instrumentation build had a median baseline/candidate ratio of 1.0008, with the same 41 allocations and 24,064 heap bytes per extraction. The small difference is within run-to-run noise; instrumentation was not accepted as a performance improvement.

The first isolated optimization reuses one document-local decode buffer instead of constructing a new `Bytes` buffer for every `Tj`/`TJ` string. Five interleaved release-process pairs per generated workload all matched the independent 2,002-byte gold. With 1,000 mapped codes split across 1, 10, 100, and 1,000 text-show operators, median allocations changed from 41 to 41, 65 to 38, 135 to 36, and 1,035 to 36, respectively. At 1,000 one-code shows, median latency changed from 51.896 μs to 41.707 μs (baseline/candidate ratio 1.230); heap allocation changed from 97,903 B to 25,975 B. The one-show case had identical allocation and heap counts; its five-pair latency sample is not used to claim a speedup. These results support this specific repeated-operand optimization only; they do not establish representative throughput or leadership.

The five ignored local PDFs were checked against their saved byte-for-byte output baselines after both accepted optimizations, with five of five exact matches. Those prior CLI outputs are regression references, not independent gold. Their paths, contents, and per-document measurements remain local and are not published.

### Cross-page font-decoder reuse

At page boundaries, the extractor keeps cache entries for a matching page resource scope and drops unrelated prior-page and Form scopes. Repeated indirect resource references are compared by object number and generation; distinct resource dictionaries remain isolated, and the existing entry/byte limits still apply.

For the generated 128-page fixture with one shared indirect resource dictionary and one Type0 font, the scratch-buffer build before this change was compared with the cache-reuse build in 20 interleaved release-process pairs. Every process matched the independent 512-byte gold. The median of the 20 process-level median latencies was 144.061 μs for the baseline and 93.433 μs for the candidate. Separately, the median of the 20 paired baseline/candidate latency ratios was 1.516; this is not the ratio of the two reported latency medians. Median allocations changed from 1,961 to 183 and allocated heap from 328,032 B to 231,512 B. In 25 profiled samples per build, font loads changed from 128 to 1, with median font-load time from 47.0 μs to 0.7 μs.

The other eight successful generated workloads were compared in five interleaved pairs each, also with an exact gold check in every process. Their paired median latency ratios ranged from 0.995 to 1.011, and allocation and heap counts were unchanged. This is evidence for the shared-resource multi-page case only; the small differences elsewhere are not treated as speedups or regressions. The bounded-rejection fixture was verified separately and has no timing claim.

### Resolved-font reuse across distinct resource scopes (H01 extension)

The font cache now separates resource-scope/name bindings from compiled decoders. A decoder is reused only when separate bindings resolve to the same document-local font object; the bindings remain scope-specific. Decoder slots are stable across pruning, including while a Form has saved its caller's active font. The cache stays bounded, and a regression test exercises stale Form-entry pruning before the parent resumes.

The final safety-checked candidate (`aeb5f8659b809d814d2d02dbd88f1dc9a91f1948eacd7dda23a17d8a17f13f3b`) and H03 baseline (`6711230ad52da8e6e9a47b36bebb8cb27bab8d98d86ab1113c7710b3ff030832`, source `fb7bb1ec3242dc893369fe80824d7a6d605178b2`) were compared on Windows x64, build 26300, an Intel Core i7-13650HX, Blood 0.0.28, LLVM 23.1.7, and Python 3.11.0. The comparison used 20 interleaved release-process pairs for each of 13 successful generated workloads. Every baseline and candidate process checked its full output against independent gold: **520 exact-gold process checks**. On the distinct-resource target, the paired median baseline/candidate ratio was **1.433** (p10–p90: **1.376–1.559**); process-median latencies were **168.105 μs** and **116.997 μs**. Median allocations changed from **1,834 to 183**, and allocated heap from **325,071 B to 231,783 B**. In separate 25-sample profile runs, decoder loads changed from **128 to 1**, median font-load stage time from **46.5 μs to 7.3 μs**, and content-interpretation time from **76.6 μs to 36.4 μs**.

Across the other 12 success workloads, paired median ratios ranged from **0.987 to 1.041**. A focused 50-pair rerun of fragmented literals, long literals, and the distinct-resource target again showed the tradeoff: ratios were **0.964** (9/50 pairs favored the candidate), **0.985** (18/50), and **1.416** (50/50), respectively. Every process in this focused rerun also matched independent gold. The H01 small-workload non-regression gate therefore remains open; this is not a broad speedup or leadership claim. An initial swap-compacting store was rejected after a nested-Form regression exposed a stale saved decoder index. Stable, non-moving slots fixed the issue, and the parent-Form regression passes. The decoder-size sum is checked with overflow-safe subtraction only when a decoder is compiled; a by-value per-show wrapper was rejected after it raised allocations from 55 to 567 on the large-pages fixture. An all-vector decoder store added one allocation (1,032 B) per extraction without a consistent timing gain, so the small inline slots were retained. The bounded-rejection fixture remains correctness-only.

The machine-readable final paired results are in the ignored local ledgers `benchmarks/local/h01-final-20270101.json` and `benchmarks/local/h01-focused-final-20270101-50pairs.json`; generated PDFs and benchmark artifacts remain local and are not committed.

### Borrowed spans for plain literal operands

The H02 path uses the scanner's existing literal walk to record whether an escape occurred. A closed literal with no backslash is passed to the existing ASCII or CMap decoder as a borrowed source span. Escaped literals and hexadecimal strings still decode into the reusable scratch buffer. The implementation selects the raw or decoded span before one mapping dispatch; it does not change newline, nesting, escape, code-width, or error behavior. A focused test confirms that borrowing leaves the decode scratch contents untouched. The public `ExtractionProfile` shape is unchanged.

The committed scratch-buffer build at `94d41d8` was compared with the borrowed-span build in 20 interleaved release-process pairs for each of 12 successful generated workloads. Every process checked its complete output against independent gold: 480 exact-gold passes. The median of paired baseline/candidate latency ratios was 1.200 for a 1,024-byte literal operand (process medians 4.156 μs to 3.408 μs), 1.054 for 1,024 one-byte literal operands (29.262 μs to 27.942 μs), and 1.040 for 128 two-byte Type0 codes in a literal (13.422 μs to 13.016 μs). The corresponding allocations changed 27→22, 23→22, and 435→432; allocated heap changed 18,670→16,646 B, 22,365→22,293 B, and 40,856→40,384 B. The other nine workload families had paired median ratios from 0.999 to 1.023; allocation and heap counts were unchanged except for the tiny simple-font literal, which changed 18→17 allocations and 11,230→11,158 B.

Two helper-based variants were rejected during a 10-pair screen. Both improved the long literal, but the forced-inline helper measured a baseline/candidate ratio of 0.827 on the sparse Type0 hexadecimal control and 0.951 on the Type0 literal. Keeping one mapping dispatch after selecting the borrowed or decoded span removed those observed regressions. These results apply to the generated Windows x64 workloads and do not establish general throughput or competitive leadership.

### Borrowed bytes for unfiltered content streams

The pinned PDF decoder materializes an owned copy even when a stream has no `/Filter` or an empty filter array. H03 borrows only from the stable original PDF input for those two cases. Filtered streams and streams whose data source is not the original input still use the existing PDF decoder. The borrowed path preserves the decoder's per-stream size error, the cumulative content-byte budget, and the same content interpreter and profiling byte counts.

On Windows 11 Pro x64 with an Intel Core i7-13650HX, Blood 0.0.28 and LLVM 23.1.7, the H02 build at `0643738` and the H03 candidate were compared in 20 alternating release-process pairs for each of the 12 successful generated workloads. Every process compared its complete extraction to independent gold: 480 exact-gold passes. The median paired baseline/candidate latency ratios ranged from 0.986 to 1.027; small differences are not treated as general speedups or regressions. On the 128-page shared-content workload, process medians were 94.952 μs and 92.737 μs (ratio 1.027); allocations changed from 183 to 55 and allocated heap from 231,512 B to 223,320 B. On 128 repeated Form invocations, medians were 38.628 μs and 38.133 μs (ratio 1.016), allocations changed from 420 to 291, and heap from 30,401 B to 21,177 B. The two 1,024-byte literal-stream workloads each dropped one allocation; their paired median ratios were 1.002 and 1.010, with heap changing from 16,646 B to 15,102 B and from 22,293 B to 15,102 B. Allocation counts fell in 11 workloads and were unchanged for compressed content. All five confidential local PDFs also matched their saved byte-for-byte outputs; those paths and records remain private and are not correctness gold.

Reproduce the paired comparison after building the baseline and candidate benchmark executables from their respective source revisions:

```powershell
python .\benchmarks\generate_workloads.py .\build\hyperspeed-workloads
python .\benchmarks\compare_native.py --baseline .\build\glyphjet-h02.exe --candidate .\build\glyphjet-h03.exe --workloads .\build\hyperspeed-workloads --runs 20 --output .\build\h03-stream-borrow.json
```

### First partial competitor baseline: pypdf

The installed pypdf 7.3.1 (BSD-3-Clause) baseline uses `PdfReader(strict=True)` and plain `PageObject.extract_text`, then appends GlyphJet's `LF + form-feed` page terminator. It does not normalize page text. This adapter matched independent gold for 11 of the 12 successful generated workloads. The repeated-Form workload produced 385 bytes against 258 gold bytes, so it was recorded as ineligible and not timed. No runtime dependency was added.

On Windows 11 Pro x64 with an Intel Core i7-13650HX, Python 3.11.0, Blood 0.0.28 and LLVM 23.1.7, 10 interleaved process pairs were run for each eligible workload. Every pypdf and GlyphJet process checked complete output against gold before timing; the timed region excludes process startup and file I/O and includes a fresh in-memory parse, extraction and output materialization. pypdf used 15 samples of 16 extractions per sample. The median of paired pypdf/GlyphJet process-median ratios ranged from 55.5× (dense Type0 CMap) to 646.6× (128 pages). Other ratios were 184.0× for tiny simple-font text, 181.3× for a long literal, 269.9× for fragmented literals, 59.6× for Type0 literal codes, 99.1× for sparse Type0, 106.7× for a shared font, 107.2× for multiple fonts, 100.5× for uncompressed content and 96.0× for compressed content.

These are local synthetic results for an exact-output subset, not a representative-corpus ranking or a leadership claim. The installed Poppler `pdftotext 26.09.0 -raw` was not timed because its tested output differed from gold, including a 78-byte result for the 1,024-byte literal and a directional control in Type0 text. Reproduce the pypdf comparison with:

```powershell
python .\benchmarks\generate_workloads.py .\build\hyperspeed-workloads
blood build glyphjet.bench.main -o .\build\glyphjet-bench.exe --release
python .\benchmarks\compare_pypdf.py --glyphjet .\build\glyphjet-bench.exe --workloads .\build\hyperspeed-workloads --runs 10 --samples 15 --iterations 16 --output .\build\pypdf-comparison.json
```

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
