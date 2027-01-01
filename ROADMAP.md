# Roadmap

Status: foundation in progress. The initial ASCII CLI slice remains supported. Bounded ToUnicode `bfchar`/`bfrange` decoding now works with Identity-H/V and embedded Encoding CMaps using codespaces, `cidchar`, and `cidrange`; independent synthetic tests keep source-code length, CID, and Unicode lookup distinct. Image XObjects are identified and skipped; text surrounding them continues to extract. Nested Form XObjects are traversed with scoped or inherited resources, and cycle, depth, invocation, stream-byte and token work are bounded. General composite-font support remains incomplete: predefined and inherited CMaps, GID resolution, widths, embedded-font recovery, source occurrence inventory, positioning and RTL reconstruction are not implemented. Synthetic smoke timing is not representative or competitive evidence.

## 0 — Foundation

- [x] Resolve Blood v0.0.28 to commit `c3b7430d145ebedb7248e0b92a86780d14c8c211`; pin compiler and `pdf` dependency. Verify native Windows x64 test/build commands.
- [x] Establish a minimal native API and CLI; build and run the Windows x64 executable.
- [x] Add an independent synthetic one-page ASCII PDF fixture and a regression test for extraction and rejection of raw non-ASCII bytes.
- [x] Add a reproducible native in-memory extraction benchmark driver and synthetic Type0 fixture generator; no real-font or competitive performance claim is established.
- [x] Parse bounded embedded Encoding CMaps with mixed-width codespaces, `cidchar`, and `cidrange`; support `Identity-H` and `Identity-V` source-to-CID mapping.
- [x] Identify and skip image XObjects without stopping extraction of surrounding text; classify unsupported XObject subtypes explicitly.
- [x] Traverse repeated and nested Form XObjects with own/inherited resource scope and explicit cycle/depth/work bounds.
- [ ] Expand the fixture generator and baseline adapters; measure baseline parsing, extraction and failures.
- [ ] Review each proposed upstream file, asset and license before porting; update the provenance ledger.
- [ ] Measure baseline container parsing and extraction, including failures.

Gate: build and test invocations and one independently specified expected output are documented. Reproducible cross-build checks and baseline measurements remain pending.

## 0.1 — Native Multilingual Core

- [ ] Reuse Blood container and font facilities where correct; enforce bounded object, stream and CMap work.
- [ ] Complete length-aware ToUnicode and Encoding CMaps, `usecmap` inheritance, predefined maps, CID/GID resolution, simple-font encodings and width lookup.
- [ ] Decode Unicode sequences, surrogate pairs and ligatures without silent loss.
- [ ] Establish the Unicode Correctness Suite with independent gold fixtures and protected clean regressions.
- [ ] Complete text state and transformation interpretation, preserve TJ numeric operands, and implement marked content/ActualText.
- [ ] Preserve occurrence identities, positioned glyphs and explicit unresolved mappings.
- [ ] Implement Bidirectional Text Reconstruction with clusters, geometry, mixed-direction numeric runs, word boundaries and source-control preservation.
- [ ] Deliver CLI and native API for plain text and positioned JSON.

Gate: exact results on declared recoverable gold fixtures, zero silent omission or false repair on protected fixtures, bounded failure on unsupported input, and reproducible timing. No OCR or foreign parser fallback.

## 0.2 — Intelligent Font Recovery

- [ ] Reverse cmap candidate sets, stale-map detection and independently specified mapping arbitration.
- [ ] Build the Multilingual Font Recovery Registry from licensed fonts, digests, candidate sequences and provenance.
- [ ] GSUB-derived candidates and exact outline fingerprints; bounded approximate matching only if validated.
- [ ] Extend support for difficult subset fonts, CFF and legacy fonts according to measured demand.

Gate: independently labeled recovery precision/recall and coverage; no regressions on clean protected fixtures; ambiguous mappings remain unresolved.

## 0.3 — Structural intelligence

- [ ] Layout, reading order, paragraphs, headings and columns.
- [ ] Vector rule consolidation and grid candidates; geometry-supported borderless tables.
- [ ] Character-to-cell lineage, merged cells, observed empty vs unresolved cells, exclusive structural ownership.
- [ ] JSON, conservative Markdown and HTML serialization; source preservation on unsupported topology.

Gate: exact cell values and assignments on supported gold tables, no duplicated or unexplained source occurrences, honest representability diagnostics.

## 0.4 — Performance and reliability

- [ ] Profile cold/warm latency, batch throughput, memory and quality for each equivalent workload.
- [ ] Benchmark sparse/dense/paged CMaps, compact glyph storage, fused interpretation, buffer reuse, SIMD and adaptive concurrency.
- [ ] Expand malformed-file corpus, fuzzing and bounded recovery; no uncontrolled crashes or hangs in the published suite.
- [ ] Optional content-addressed cache only if repeat-ingestion measurements justify it.
- [ ] Publish raw measurements, environment, corpus manifests, failures and reproduction commands.

Gate: report observed wins and losses; never relax quality or coverage to claim speed leadership.

## 0.5 — Distribution

- [ ] Stabilize native API and CLI; verify platform and CPU compatibility.
- [ ] Evaluate C ABI and Python wheels; publish only tested artifacts.
- [ ] Add integration examples and release process.

## 1.0 — Stable extraction engine

Requires demonstrated correctness, robust input handling, documented support matrix, reproducible performance evidence and stable interfaces. No calendar commitment.

## Non-goals

PDF editing, general rendering, OCR, hosted services, LLM repair, enterprise review workflow and vector databases.
