# GlyphJet

**Native speed. Native precision.**

A performance-first, multilingual PDF extraction engine being built entirely in [Blood](https://github.com/anomalyco/blood).

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Language: Blood](https://img.shields.io/badge/language-Blood-b91c1c)](https://github.com/anomalyco/blood)
[![Status: Pre-alpha](https://img.shields.io/badge/status-pre--alpha-orange)](ROADMAP.md)

> **Status:** Initial native development. The CLI handles simple 7-bit text from single-byte fonts and a narrow Type0/CID path covered by synthetic fixtures. That path supports direct `/ToUnicode` plus source-code segmentation and CID validation through `Identity-H`/`Identity-V` or bounded embedded Encoding CMaps. No binaries or Python package are released. Synthetic smoke timings exist; real-corpus and competitive results are not yet representative support evidence.

The current CLI path uses the pinned Blood package for PDF container, page and stream primitives, then runs GlyphJet's native content reader. It emits content-stream-order UTF-8 for supported simple-font ASCII and Type0/CID text with a valid direct `/ToUnicode` CMap. Type0 source codes are segmented from the Encoding CMap and mapped to CIDs. Image XObjects are skipped, and nested Form XObjects are traversed with their own or inherited resources under depth and work limits. Text inside images is not recognized. GID resolution, predefined and inherited Encoding CMaps, font arbitration, embedded-font recovery, positioned output and reading-order reconstruction remain unsupported. Missing or malformed mappings are reported rather than returned as raw bytes. See [build instructions and the support boundary](docs/BUILDING.md).

GlyphJet aims to make native PDF extraction exceptionally fast without sacrificing the fidelity of text, numbers, reading order or tables. It is designed for documents across languages, scripts, writing directions and font encodings.

## Why GlyphJet?

A PDF can display perfectly while its text layer contains misleading Unicode mappings, reordered glyphs or fragmented words. Returning plausible text is not enough for document search, financial processing or retrieval-augmented generation.

GlyphJet is designed around three principles:

- **Native performance:** a small Blood runtime, compact data structures, lazy object resolution, shared font maps, adaptive parallelism and profile-driven optimization.
- **Faithful reconstruction:** PDF CMaps, CID fonts, embedded-font evidence, mixed-direction text, positioning and source-established Unicode controls.
- **Verifiable output:** preserve source occurrence identity, expose unresolved content and measure extraction quality alongside speed.

## Planned capabilities

| Capability | Scope |
| --- | --- |
| Native Multilingual Core | Initial release |
| Unicode Correctness Suite | Initial release acceptance |
| Native text and positioned JSON | Initial release |
| ToUnicode, subset Encoding CMaps, Type0/CID fonts | In progress |
| Bidirectional Text Reconstruction | Initial release |
| Intelligent Font Recovery | Subsequent recovery milestone |
| Multilingual Font Recovery Registry | Subsequent recovery milestone |
| Font arbitration, reverse cmap, GSUB-derived recovery and fingerprints | Subsequent recovery milestone |
| Layout, vector tables and character-to-cell lineage | Subsequent structural milestone |
| Markdown and HTML | After structural acceptance |
| Native CLI and library | Initial release |
| Python bindings | After native API stabilization |

The runtime will not depend on MuPDF, PDFium, OCR, LLMs or a foreign-language PDF engine. Other tools may be used for fixture generation, validation and competitive benchmarking. Image XObjects are not OCR'd; image-only pages do not yield recognized text.

## Architecture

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

## Current developer experience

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
