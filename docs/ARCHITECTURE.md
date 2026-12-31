# Architecture

This document is a design contract, not an inventory of implemented features.

## Constraints

Pure Blood extraction runtime; reuse official container and font packages when verified. No runtime foreign-language PDF parser, OCR, external model or service. Development tools may use Python, Rust, C/C++ and other engines. Keep modules small; add no framework without a demonstrated need.

## Pipeline

1. Borrow or read PDF bytes. Resolve xrefs, incremental revisions, objects, streams, page trees and scoped resources lazily; maintain checked offsets and work budgets.
2. Resolve font resources into document-local immutable compiled maps. Keep character code (including byte length), CID, GID and Unicode sequence distinct. Decode codespaces independently of whether a mapping exists.
3. Interpret content in one traversal. Track text/line matrices, CTM, font, size, Tc/Tw/Tz/TL/Ts/Tr, Tj/TJ and quote operators, q/Q/cm, gs, Do and marked content. Traverse nested Forms with invocation identity and resource scope. Handle ActualText and exclusions explicitly.
4. Emit compact positioned glyph observations with source occurrence IDs. Retain intrinsic advance, effective displacement, TJ events and bounds separately. Do not represent every TJ adjustment as a space.
5. Reconstruct logical lines using clusters, source order, geometry, Unicode levels and word-boundary evidence. Bypass expensive recovery only when evidence supports the fast path.
6. Optionally reconstruct structural regions and assign exclusive ownership to source occurrences. Serialize faithful output and diagnostics from the same inventory.

## Mapping and recovery

Use a simple sorted record + shared sequence pool initially; measure dense arrays, paged lookups and intervals before adopting. Support multi-unit UTF-16BE, range arrays, inheritance and malformed input. Never silently drop unmapped codes or malformed destinations.

A valid ToUnicode map may be wrong. Compare it with independently established embedded-font evidence, retaining multiple reverse-cmap candidates. Do not infer CID=GID or CID=Unicode from Identity-H. Font-wide disagreement is a signal, not sufficient authorization to replace every code. Preserve or recover at code level; keep unresolved conflicts visible.

Offline font registry generation may use FontTools and HarfBuzz. Registry entries include source digest, face/version, GID, candidate sequences, metrics, fingerprints and provenance. Use exact identity first, outline evidence later. Approximate shape similarity is not proof of Unicode. No unlicensed font redistribution.

## Text and direction

Distinguish original source observations, evidence-supported logical transcription and optional normalized search projection. Preserve established digit scripts, punctuation, ZWNJ/ZWJ, combining marks and ligatures. Do not automatically NFKC or rewrite script-specific characters in faithful output.

Use forward UAX #9 with independent conformance tests. PDF inverse visual-to-logical ordering is not unique: compare source, spatial and bounded inverse candidates, validate against geometry and forward ordering, and flag remaining ambiguity. No unconditional reversal per operator. Preserve source controls without placeholder collisions. Word boundaries require source spaces, spacing adjustments, font metrics and cluster evidence, not a blanket script-based rule.

## Compact source inventory

Occurrence identity includes page, stream occurrence, nested Form invocation path, operator offset, operand/code offset, scoped font and original code. Store shared metadata once and use integer references/page-local buffers. A glyph can emit multiple Unicode scalars and ActualText can represent multiple occurrences. Do not equate Unicode length with glyph count.

Conservation: observed = represented + intentionally excluded + unresolved (disjoint occurrence categories). Full lineage export may be optional; accounting is not. Track page/stream traversal coverage separately so accounting cannot hide unvisited content.

## Structural output

Use native transformed vector rules, sorted intersections and disjoint sets for grid proposals; verify gutters, geometry and unique occurrence-to-cell ownership. Retain spans and distinguish observed empty cells from unresolved cells. Conservation is necessary but not sufficient for correct assignments. Separate transcription correctness, structural correctness and output representability. Unsupported Markdown topology remains available in JSON/HTML or source-linked diagnostics; never fabricate a rectangular table.

## Safety and diagnostics

Use checked arithmetic, bounds and cumulative budgets for xref chains, decompression, object streams, font tables, CMap ranges, Form recursion and recovery candidates. Explicitly distinguish strict parsing from bounded repair. Every repair is reported; structural recovery does not imply transcription success. Never execute embedded actions, scripts or launch instructions.

## Performance

Measure before specializing: document-local font caches, zero-copy slices where safe, reusable scratch storage, compact records, fused traversal, direct serialization and bounded page/document parallelism. Avoid nested pools and tiny-document scheduling overhead. Portable scalar reference paths must agree with optimized paths. Validate compiler flags against the pinned toolchain.

Optional future persistent cache keys include source digest, build identity, options, schema, Unicode data and font-registry digest. Validate artifact digests and commit atomically; no missing identity fields accepted. Benchmark cache hits separately.

## Proposed layout

```text
src/         container, cmap, font, interpreter, glyph, bidi, words, recovery, extract, cli
data/        versioned Unicode, Adobe and font-registry assets
tools/       offline fixture and registry generation
tests/       mapping, multilingual, geometry, structural, malformed
benchmarks/  adapters, kernels, corpus manifests, raw results
```

Only create modules as needed. See [roadmap](../ROADMAP.md).
