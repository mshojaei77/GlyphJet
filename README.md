# GlyphJet

**Native speed. Native precision.**

A performance-first, multilingual PDF extraction engine being built entirely in [Blood](https://github.com/anomalyco/blood).

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Language: Blood](https://img.shields.io/badge/language-Blood-b91c1c)](https://github.com/anomalyco/blood)
[![Status: Pre-alpha](https://img.shields.io/badge/status-pre--alpha-orange)](ROADMAP.md)

> **Status:** Project HyperSpeed is the active, performance-only MVP. Feature expansion is frozen; existing behavior and safety checks remain in scope. The current CLI supports a limited native content-order extraction path. A partial generated pypdf baseline is recorded, but no representative corpus comparison or performance-leadership claim has been established. No binaries or bindings are released.

The CLI uses the pinned Blood package for PDF container, page and stream primitives, then runs GlyphJet's native content reader. It emits UTF-8 in content-stream traversal order for supported simple-font ASCII and Type0/CID text with a direct `/ToUnicode` map. Type0 source codes are segmented using `Identity-H`, `Identity-V`, or a bounded embedded Encoding CMap and validated against CIDs. Image XObjects are skipped; nested Forms use scoped or inherited resources and bounded traversal. Missing or malformed mappings fail explicitly. This is not logical reading-order reconstruction, OCR, layout, table extraction, or font recovery. See [the verified build and support boundary](docs/BUILDING.md).

The MVP optimizes only this existing supported extraction contract. It must not become faster by omitting decoding, validation, traversal, diagnostics, or resource limits.

## HyperSpeed MVP

The engineering goal is the fastest native PDF text extraction available within independently verified support and byte-for-byte output-equivalence boundaries. This is an ambition, not a current result.

The reproduced synthetic starting workload is a generated Type0 PDF with 1,000 repeated two-byte codes and an independent UTF-8 gold file:

| Measure | Reproduced baseline |
| --- | ---: |
| Input / output | 4,963 / 2,002 bytes |
| Median of five process medians | 17.187 μs per in-memory extraction |
| Allocations / heap bytes | 41 / 24,064 per extraction |

The output matched the generator's independent gold in all five release-process runs. The earlier 17.304 μs result remains historical; this small rerun does not establish an improvement. Input reading and process startup are excluded. The workload has no embedded font and is not representative throughput evidence. See [the benchmark protocol and raw measurement details](docs/BENCHMARKS.md).

Internal performance targets are **not achieved results**: below 12 μs, fewer than 20 allocations, and below 16 KiB allocated per synthetic extraction for the first target tier; more aggressive tiers are recorded in the roadmap. No competitor leaderboard or equivalent-output leadership evidence exists yet.

The five confidential local PDFs are used only for profiling and protected output-regression comparisons. Their files, outputs, names, metadata, hashes, and measurements remain under ignored `benchmarks/data/` and `benchmarks/local/`; they are not independent correctness gold.

## Deferred post-MVP roadmap

The following work is preserved for a later, explicitly authorized phase and is not an active development objective:

- Broader Unicode/CMap support, predefined and inherited maps, additional fonts, widths, GID resolution, font recovery, and multilingual font registries.
- Positioned glyphs, text-state event preservation, logical RTL/BiDi reconstruction, source-occurrence accounting, marked content, and `ActualText`.
- Layout, reading order, tables, Markdown, HTML, and additional structured output.
- Expanded fuzzing and malformed-document recovery beyond maintaining current safety behavior.
- Python, Node.js, WASM, cross-platform packaging, and other distribution work.

The runtime has no OCR, LLM, or foreign-language PDF parser fallback. Development tools may be used for performance measurement and equivalent-output comparisons. Image-only pages do not yield recognized text.

## Longer-term design direction

This diagram describes deferred architecture, not current implementation scope:
```mermaid
flowchart TD
    A[PDF bytes] --> B[Bounded container parser]
    B --> C[Font mapping and evidence]
    B --> D[Native content interpreter]
    C --> D
    D --> E[Compact source occurrence inventory]
    E --> F[Logical text reconstruction]
    F --> G[Optional structural reconstruction]
    G --> H[Text / JSON / Markdown / HTML]
    E --> I[Coverage and diagnostics]
    G --> I
```

The engine will reuse the smallest suitable, license-cleared upstream mechanisms rather than fork a general-purpose PDF toolkit.

## Build and run

On Windows x64, with the pinned prerequisites configured:

```powershell
blood test
blood build glyphjet.main -o .\build\glyphjet.exe
.\build\glyphjet.exe .\document.pdf
```

The CLI accepts one PDF path and writes supported text bytes to stdout. JSON, page selection, directory input, and the broader planned interface are not available.

## Benchmarks

The goal is to lead equivalent-output workloads against PyMuPDF, PDF Oxide, PDF-inspector, Docling PDF and native Blood alternatives. Results will be published only after reproducible measurements, with pinned versions, hardware, CPU budgets, correctness gates and failure counts. Cache hits will be reported separately.

See [benchmark protocol](docs/BENCHMARKS.md) and [Unicode correctness suite](docs/UNICODE_BENCH.md). There is no leaderboard yet.

## Documentation

- [Roadmap](ROADMAP.md) — delivery milestones and acceptance gates
- [Building](docs/BUILDING.md) — pinned toolchain and verified commands
- [Architecture](docs/ARCHITECTURE.md) — runtime design and invariants
- [Upstream adoption map](docs/UPSTREAM.md) — source references and porting priorities
- [Third-party provenance](THIRD_PARTY.md) — licensing and clearance rules
- [Contributing](CONTRIBUTING.md) — development and regression requirements
- [Security](SECURITY.md) — hostile inputs and vulnerability reporting

## Project history

GlyphJet is a new engineering project in a repurposed repository. Earlier commits belong to the previous project; historical stars, forks and activity are not evidence of GlyphJet adoption or parser maturity.

## License

Original GlyphJet material is licensed under the [MIT License](LICENSE). Adopted third-party code and data retain their applicable notices and terms.
