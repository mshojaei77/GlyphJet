# GlyphJet engineering documentation

This index is the entry point for a coding agent working with local files and no external browsing access.

## HyperSpeed research

- [GlyphJet HyperSpeed research dossier](GlyphJet_HyperSpeed_Research_Dossier.md) — detailed source-level audit, algorithm sketches, experiment ordering, regression plans, benchmark controls, and upstream references. The research is a historical snapshot, not a claim that proposed optimizations are implemented.
- [Benchmark protocol](BENCHMARKS.md) — existing measurement procedure and recorded baseline.
- [Build instructions](BUILDING.md) — project-specific verified build and toolchain setup.
- [Architecture](ARCHITECTURE.md), [upstream map](UPSTREAM.md), [Unicode correctness suite](UNICODE_BENCH.md) — project design and longer-term requirements.

The current requested MVP is **HyperSpeed-first native text extraction**. Preserve existing Unicode and malformed-input guarantees; advanced font recovery, RTL expansion and structural extraction remain deferred until the user reactivates them. Read the actual working tree and current instructions before using historical code references or measured baselines. Do not treat the dossier's benchmark targets as results.

## Blood v0.0.28 — local official references

All files below are pinned to `c3b7430d145ebedb7248e0b92a86780d14c8c211`. They are copied reference material, not replacement instructions for the GlyphJet project.

| Need | Local reference |
|---|---|
| Start here | [Blood guide index](reference/blood-v0.0.28/docs/guide/README.md), [official Blood skill](reference/blood-v0.0.28/skills/blood/SKILL.md) |
| Language and syntax | [Language guide](reference/blood-v0.0.28/docs/guide/language.md), [detailed language reference](reference/blood-v0.0.28/skills/blood/references/language.md) |
| Ownership and zero-copy | [Ownership guide](reference/blood-v0.0.28/docs/guide/ownership.md), [bytes and buffers](reference/blood-v0.0.28/docs/guide/bytes.md), [ownership spec](reference/blood-v0.0.28/docs/features/ownership-spec.md) |
| Performance | [Profiling, benchmarks, allocation budgets and SIMD](reference/blood-v0.0.28/docs/guide/perf.md), [runtime defaults](reference/blood-v0.0.28/docs/blood-defaults.md), [compiler workflow](reference/blood-v0.0.28/docs/compiler-workflow.md) |
| Concurrency | [Tasks, pools and synchronization](reference/blood-v0.0.28/docs/guide/concurrency.md) |
| PDF implementation | [Official PDF package](reference/blood-v0.0.28/pkg/pdf/README.md), [font package](reference/blood-v0.0.28/pkg/text/font/README.md) |
| Packages and APIs | [Package guide](reference/blood-v0.0.28/docs/guide/packages.md), [package catalog](reference/blood-v0.0.28/pkg/README.md), [detailed package reference](reference/blood-v0.0.28/skills/blood/references/packages.md) |
| Errors and testing | [Effects](reference/blood-v0.0.28/docs/guide/effects.md), [diagnostics](reference/blood-v0.0.28/skills/blood/references/errors.md), [traps](reference/blood-v0.0.28/skills/blood/references/traps.md), [testing](reference/blood-v0.0.28/docs/guide/testing.md), [verification package](reference/blood-v0.0.28/pkg/verify/README.md) |
| Windows and native targets | [Windows bootstrap](reference/blood-v0.0.28/docs/windows-bootstrap.md), [targets](reference/blood-v0.0.28/docs/targets.md), [FFI and native ABI](reference/blood-v0.0.28/docs/guide/ffi.md) |
| Provenance | [Snapshot inventory, exact file hashes, limitations and license](reference/blood-v0.0.28/SNAPSHOT.md) |

For implementation, select the relevant guide and reference sections rather than loading all documents into context. Prefer the local pinned compiler's help, package source and executable tests over assumptions about APIs. The entire extraction runtime remains Blood-native; references to FFI or other packages are not authorization to introduce foreign extraction dependencies. No external URLs are required to read the copied text. Some unmodified upstream links refer to files intentionally not included in the documentation snapshot.
