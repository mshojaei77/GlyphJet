# Roadmap

Status: planning; all milestones below are unimplemented unless explicitly marked complete with evidence. Versions are sequencing labels, not delivery dates. Correctness, resource bounds and profiling start at milestone 0.

## 0 — Foundation

- [ ] Resolve the Blood v0.0.28 tag to an immutable revision; pin compiler, standard library and packages. Verify actual build commands and supported targets.
- [ ] Establish minimal native library and CLI skeleton; validate reproducible builds.
- [ ] Create independent fixture generator, regression harness and baseline adapters.
- [ ] Review each proposed upstream file, asset and license before porting; update the provenance ledger.
- [ ] Measure baseline container parsing and extraction, including failures.

Gate: documented reproducible build and test invocation; known baseline workload and independently recorded expected outputs.

## 0.1 — Native multilingual core

- [ ] Reuse Blood container and font facilities where correct; enforce bounded object, stream and CMap work.
- [ ] Implement length-aware ToUnicode and Encoding CMaps, codespace ranges, inheritance, CID/GID resolution, simple-font encodings and width lookup.
- [ ] Decode Unicode sequences, surrogate pairs and ligatures without silent loss.
- [ ] Interpret text state and transformations, TJ numeric operands, Form XObjects and marked content/ActualText.
- [ ] Preserve occurrence identities, positioned glyphs and explicit unresolved mappings.
- [ ] Implement cluster-aware logical reconstruction and geometry-supported RTL, mixed numbers, word boundaries and source ZWNJ preservation.
- [ ] Deliver CLI and native API for plain text and positioned JSON.

Gate: exact results on declared recoverable gold fixtures, zero silent omission or false repair on protected fixtures, bounded failure on unsupported input, and reproducible timing. No OCR or foreign parser fallback.

## 0.2 — Font intelligence

- [ ] Reverse cmap candidate sets, stale-map detection and independently specified mapping arbitration.
- [ ] Offline multilingual font recovery registry generator with licensed fonts, digests, candidate sequences and provenance.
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
