<h1 align="center">GlyphJet</h1>

<p align="center"><strong>Native speed. Native precision.</strong></p>

<p align="center">
  A high-performance PDF text extraction engine, written in Blood.<br>
  Built to push the limits of native extraction speed.
</p>

<p align="center">
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-2563eb"></a>
  <a href="https://github.com/anomalyco/blood"><img alt="Blood 0.0.28" src="https://img.shields.io/badge/Blood-0.0.28-b91c1c"></a>
  <a href="ROADMAP.md"><img alt="Pre-alpha" src="https://img.shields.io/badge/status-pre--alpha-orange"></a>
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#performance">Performance</a> ·
  <a href="#under-the-hood">Architecture</a> ·
  <a href="ROADMAP.md">Roadmap</a> ·
  <a href="CONTRIBUTING.md">Contribute</a>
</p>

---

GlyphJet is a native PDF text extractor with a singular engineering ambition: **become the fastest PDF text extraction engine across comparable workloads, without compromising correctness.**

It reads the text already encoded in a PDF, resolves supported font mappings, and emits UTF-8 directly. No OCR, AI models, remote services, or foreign PDF extraction engine in the runtime.

**Project HyperSpeed** is the first milestone: an aggressively optimized extraction core that will serve as the foundation for broader multilingual and document-understanding capabilities.

> **Early development.** GlyphJet is pre-alpha and currently supports a deliberately narrow native text extraction contract. The performance results below are measured on generated workloads; they do not establish world-leading performance or general PDF compatibility.

## Why GlyphJet?

- **Native by design.** Written in [Blood](https://github.com/anomalyco/blood), using its native PDF package and GlyphJet's own content interpreter.
- **Less work, fewer allocations.** Borrow eligible input spans, reuse scratch buffers, and compile shared font decoders once where possible.
- **Unicode-aware decoding.** Preserve mapped Unicode sequences and source-code widths instead of guessing characters from raw glyph codes.
- **Bounded execution.** Explicit errors for unsupported mappings, malformed content, cyclic Forms and exceeded resource limits.
- **Measurable performance.** Every optimization is evaluated against independently generated expected output, with reproducible benchmark commands and documented trade-offs.

## Quick start

GlyphJet is currently available as source. The verified build environment is Windows x64 with Blood **0.0.28**, LLVM, MSVC and the Windows SDK. Follow the [build guide](docs/BUILDING.md) to configure the pinned toolchain.

```powershell
git clone https://github.com/mshojaei77/GlyphJet.git
cd GlyphJet

blood pkg fetch
New-Item -ItemType Directory -Force build | Out-Null
blood build glyphjet.main -o .\build\glyphjet.exe --release

.\build\glyphjet.exe .\document.pdf
```

The executable accepts one PDF path and writes UTF-8 text to standard output in content-stream traversal order. Unsupported or invalid input produces a nonzero exit status and a diagnostic on standard error.

The native library entry point is `glyphjet.extract_text`, which accepts PDF bytes and returns a byte buffer or a typed extraction error. See [extract.blood](extract.blood) for the implementation.

## Performance

HyperSpeed targets low latency for small PDFs, high throughput for large documents and batches, and minimal memory overhead. The objective is competitive leadership across these categories, not merely a faster synthetic microbenchmark.

### Measured optimization results

| Generated workload | Median paired speedup | Allocations, before → after |
| :--- | ---: | ---: |
| 128 pages sharing one resource dictionary and font | **1.516×** | 1,961 → 183 |
| 128 pages with distinct resource dictionaries sharing one font | **1.433×** | 1,834 → 183 |
| 1,000 individual Type0 text-show operations | **1.230×** | 1,035 → 36 |
| 1,024-byte plain literal | **1.200×** | 27 → 22 |

Each row compares the implementation before and after a particular optimization, not one common baseline. Results are historical, workload-specific measurements on Windows x64, Intel Core i7-13650HX, Blood 0.0.28 and LLVM 23.1.7. All compared successful processes were checked against independent generated gold. Timings include fresh in-memory PDF parsing, extraction and output construction, but exclude file I/O and process startup.

On the distinct-resource workload, font decoder loads fell from **128 to 1** and allocations fell by approximately **90%**. The same cache extension still has an open non-regression gate: a focused 50-pair comparison recorded ratios of 0.964× on fragmented literals and 0.985× on long literals. These losses are tracked rather than hidden.

An initial comparison with pypdf 7.3.1 is available for 11 output-matching synthetic workloads. Stronger native-engine comparisons and representative public-corpus validation remain outstanding.

**[Full benchmark results, methodology and reproduction commands →](docs/BENCHMARKS.md)**

### Run the benchmark

Generate an independent synthetic PDF and its expected UTF-8 output, then benchmark fresh extraction:

```powershell
python .\benchmarks\generate_type0.py .\build\type0-1000.pdf --glyphs 1000
blood build glyphjet.bench.main -o .\build\glyphjet-bench.exe --release
.\build\glyphjet-bench.exe .\build\type0-1000.pdf .\build\type0-1000.pdf.gold
```

Generate the broader supported-workload suite:

```powershell
python .\benchmarks\generate_workloads.py .\build\hyperspeed-workloads
```

Python is used for development fixtures and benchmarking only; it is not an extraction runtime dependency.

## Under the hood

```mermaid
flowchart LR
    A[PDF bytes] --> B[Blood PDF container]
    B --> C[Pages and resources]
    C --> D[Content interpreter]
    C --> E[Compiled font decoders]
    E --> D
    D --> F[UTF-8 output]
```

The current performance architecture combines:

| Mechanism | Implementation |
| :--- | :--- |
| Stream access | Borrow validated unfiltered spans from stable original input; use native decoding for filtered streams. |
| Text operands | Borrow eligible plain literals; reuse a decode buffer for escaped and hexadecimal strings. |
| Font compilation | Reuse bounded document-local decoders with resource-scoped name bindings and stable Form-safe handles. |
| Unicode mapping | Use length-aware source codes and pooled UTF-8 destinations; keep CID and Unicode mappings distinct. |
| Resource traversal | Skip image XObjects without decoding their image data; traverse nested Forms with scoped resources. |

See [architecture and invariants](docs/ARCHITECTURE.md) for the broader design and [the HyperSpeed research dossier](docs/GlyphJet_HyperSpeed_Research_Dossier.md) for the optimization research.

## Current capabilities

| Capability | Status |
| :--- | :--- |
| Native CLI and in-memory extraction | Available |
| Simple-font 7-bit text | Available within the supported font contract |
| Type0/CID text with direct ToUnicode maps | Limited support |
| Identity-H/V and embedded Encoding CMaps | Supported subset, including codespaces, cidchar and cidrange |
| Multi-scalar Unicode destinations | Supported within the current mapping contract |
| Nested and repeated Form XObjects | Bounded traversal with scoped or inherited resources |
| Image XObjects | Skipped; no image text recognition |
| Font recovery, logical RTL and reading order | Planned |
| Layout, tables and structured output | Planned |
| Parallel extraction and language bindings | Planned |

GlyphJet currently emits content-order text, not reconstructed visual or logical reading order. Complex font encodings, missing maps and unsupported PDF features may fail explicitly. It is not yet a general-purpose PDF processing library. The [support boundary](docs/BUILDING.md#current-support-boundary) describes the current limitations in detail.

## Roadmap

The first release is performance-first. Current work focuses on faster CMap compilation and lookup, fused scanning and decoding, reduced memory traffic, adaptive multicore execution, and rigorous comparisons with native extraction engines.

The subsequent roadmap expands multilingual font intelligence, bidirectional text reconstruction, source-faithful layout, tables and structured output, followed by broader distribution and language bindings.

See the [complete roadmap](ROADMAP.md) for implementation status and acceptance gates.

## Development

Run the native checks and deterministic benchmark tests:

```powershell
$env:BLOOD_NO_VERDICT_CACHE = '1'
blood test --release
blood check
blood lint
python -m unittest discover -s benchmarks -p "test_*.py"
```

Contributions that remove unnecessary work, improve correctness, or provide reproducible benchmark evidence are welcome. Performance changes must preserve the extraction contract and existing resource limits. Use synthetic or redistributable fixtures for public contributions.

| Reference | Description |
| :--- | :--- |
| [Documentation index](docs/README.md) | Engineering documentation and offline reference material |
| [Build guide](docs/BUILDING.md) | Toolchain and supported platform |
| [Benchmark protocol](docs/BENCHMARKS.md) | Measurements and quality gates |
| [Unicode test plan](docs/UNICODE_BENCH.md) | Multilingual correctness requirements |
| [Contributing](CONTRIBUTING.md) | Development guidelines |
| [Security](SECURITY.md) | Vulnerability reporting and input safety |
| [Third-party notices](THIRD_PARTY.md) | Upstream provenance and licensing |

## License

GlyphJet is licensed under the [MIT License](LICENSE). Incorporated third-party material retains its applicable notices and terms.

<sub>GlyphJet is a new project hosted in a repurposed repository; historical stars, forks and commits may predate the extraction engine.</sub>
