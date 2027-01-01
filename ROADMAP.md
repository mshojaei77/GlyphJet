# Roadmap

## Active objective — Project HyperSpeed

**This is the only active development objective.** Project HyperSpeed is an ongoing performance-leadership program; the current implementation slice remains the existing native, content-order text extraction path. Its ambition is to compete for the fastest trustworthy PDF text extraction across qualified workload categories, including small, medium, and large documents and single-core and multicore execution where supported. This is an engineering objective, not an achieved claim.

Freeze feature expansion while optimizing this path. Preserve all implemented behavior, diagnostics, tests, and resource/safety limits. Do not claim reading-order reconstruction, layout, tables, OCR, font recovery, or equivalent capabilities.

H00–H14 are the initial experiment docket, not a completion condition or ceiling. Continue profiling, benchmarking, and testing architectural alternatives after H14. Do not stop because one milestone, speedup, test count, or competitor comparison has been reached. Every performance comparison remains bounded by independently verified support, equivalent output, equal resource budgets, and complete failure accounting. Report categories separately; do not invent a single aggregate winner before its workload weights are justified.

### Baseline and execution

- [x] Reproduce the synthetic 1,000-code Type0 baseline on Windows x64 with Blood 0.0.28 and LLVM 23.1.7: 4,963 input bytes, 2,002 output bytes, five-process median of process medians 17.187 μs, 41 allocations, and 24,064 heap bytes per extraction.
- [x] Preserve the starting CLI output bytes for all five confidential local PDFs and collect three in-memory benchmark runs per PDF. These are private regression baselines, not independent gold or public performance evidence.
- [x] Establish coarse opt-in stage costs and identify the first repeatable hotspot. Record unavailable hardware counters and profiling limitations; do not guess at a hotspot.
- [x] Add deterministic public workloads for tiny/simple text, fixed-width Type0, sparse/dense CMaps, shared/multiple fonts, compressed/uncompressed streams, repeated Forms, large page counts, and bounded rejection. The rejection fixture is correctness-checked, not included in successful-extraction timings. Held-out generated combinations remain open.
- [x] Attribute and remove two measured sources of repeated work while preserving behavior and safety: per-show decoded-text buffers and repeated font-decoder compilation across pages sharing an indirect resource dictionary or referencing one font through distinct indirect resource dictionaries.
- [x] Complete the first measured, isolated optimization: reuse one document-local decoded-text scratch buffer across text-show operands. Exact-output and repeated-operator evidence is recorded in `docs/BENCHMARKS.md`; continue with the next hotspot only after the remaining workload matrix is established.
- [x] Implement the second isolated optimization: retain scoped name bindings separately from a document-local decoder store keyed by resolved font identity, compare indirect resource references by object number and generation, and drop unrelated prior-page/Form bindings at page boundaries. Stable decoder slots protect saved parent-Form handles; the combined font-size check is overflow-safe and runs only when compiling a new decoder.
- [ ] Close the H01 small-workload non-regression gate before declaring the cache optimization accepted. The distinct-resource 128-page workload has a repeatable gain, but current paired runs show small losses on fragmented and long-literal workloads; see `docs/BENCHMARKS.md`.
- [x] Complete H02: borrow closed, escape-free literal spans while retaining the existing decoder path for escaped literals and hex strings. Exact output, scratch-path, allocation, and paired workload evidence is recorded in `docs/BENCHMARKS.md`.
- [x] Complete H03: borrow stable main-file bytes for unfiltered content streams while retaining the PDF decoder for filtered streams and non-main sources. Preserve stream-size and cumulative-content limits; exact-output, private-regression, allocation, and paired-workload evidence is recorded in `docs/BENCHMARKS.md`.
- [ ] Evaluate the supported Windows compiler/CPU configurations and available single-core/multicore paths only where measurements justify the work.
- [ ] Run pinned, closest-equivalent native extraction modes in available competitor adapters; publish only independently validated and reproducible comparisons.
- [ ] Publish verified release artifacts and exact benchmark scope only after the performance and output-equivalence evidence supports them.

### Performance targets (not results)

| Tier | Synthetic latency | Allocations | Allocated heap |
| --- | ---: | ---: | ---: |
| Starting reference | 17.304 μs historical; 17.187 μs reproduced | 41 | 24,064 B |
| Target 1 | < 12 μs | < 20 | < 16 KiB |
| Target 2 | < 8 μs | < 10 | < 8 KiB |
| Target 3 | < 5 μs | — | — |
| Stretch | < 3 μs | < 5 | Approach necessary storage floor |

The reproduced measurement matches the independent synthetic gold. It does not establish representative throughput, a speedup, or leadership. Every accepted optimization must pass existing regressions and safety checks, preserve private starting outputs byte-for-byte unless an independently verified correctness fix is approved, and beat repeated-run noise without meaningful regressions on other supported workloads.

## Deferred post-MVP roadmap

The items below preserve the broader product roadmap. They are frozen, not canceled; none is an active task until the user explicitly authorizes feature development. Existing implementations remain intact.

### Foundation — existing support

- [x] Pin Blood v0.0.28 and the `pdf` dependency; verify the native Windows x64 build/test path.
- [x] Provide a minimal native API and CLI.
- [x] Support simple-font 7-bit ASCII and a bounded Type0/CID path with direct ToUnicode maps, Identity-H/V, and embedded Encoding-CMap codespaces, `cidchar`, and `cidrange`.
- [x] Skip image XObjects while continuing surrounding text.
- [x] Traverse repeated and nested Forms with own/inherited resources and explicit cycle, depth, invocation, token, and decoded-byte limits.
- [x] Keep independent synthetic regressions for supported behavior and bounded failures.

### Native multilingual core — deferred

- [ ] Complete ToUnicode and Encoding CMaps, including inheritance and predefined maps; add simple-font encodings, CID/GID resolution, and width lookup.
- [ ] Decode Unicode sequences, surrogate pairs, and ligatures without silent loss.
- [ ] Establish independent multilingual gold fixtures and protected clean-map regressions.
- [ ] Interpret full text state and transformations; preserve TJ numeric operands and implement marked content/ActualText.
- [ ] Preserve source occurrence identities, positioned glyphs, and explicit unresolved mappings.
- [ ] Implement logical/visual RTL reconstruction with clusters, geometry, mixed-direction numeric runs, boundaries, and source controls.
- [ ] Expand the native API/CLI output contract beyond current content-order UTF-8.

### Intelligent font recovery — deferred

- [ ] Add reverse-cmap candidate sets, stale-map detection, and independently specified mapping arbitration.
- [ ] Build a licensed multilingual font registry with digests, versions, GIDs, candidate sequences, metrics, fingerprints, and provenance.
- [ ] Evaluate GSUB-derived candidates and exact outline fingerprints; allow approximate matching only with independent validation.
- [ ] Add difficult subset, CFF, and legacy font support according to measured demand.

### Structural intelligence — deferred

- [ ] Add layout, reading order, paragraphs, headings, and columns.
- [ ] Add vector-rule consolidation, grid candidates, and geometry-supported borderless tables.
- [ ] Track character-to-cell lineage, merged cells, observed-empty versus unresolved cells, and exclusive structural ownership.
- [ ] Add JSON, conservative Markdown, and HTML serialization without fabricating unsupported topology.

### Reliability and distribution — deferred

- [ ] Expand malformed-file fuzzing and bounded recovery without weakening current safeguards.
- [ ] Publish raw non-confidential performance data, environment, failures, and reproduction commands as equivalent-output evidence becomes available.
- [ ] Stabilize and verify cross-platform API/CLI behavior; evaluate C ABI, Python bindings/wheels, Node.js bindings, and WASM.
- [ ] Add integration examples and a release process.

## Stable extraction engine

The longer-term stable-engine milestone requires independently demonstrated correctness, robust input handling, a documented support matrix, reproducible performance evidence, and stable interfaces. No calendar commitment.

## Non-goals

PDF editing, general rendering, OCR, hosted services, LLM repair, enterprise review workflows, and vector databases.
