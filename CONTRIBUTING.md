# Contributing

GlyphJet is in initial development. Contributions to the native runtime, independent fixtures, benchmark methodology and documentation are welcome.

Read the [roadmap](ROADMAP.md), [architecture](docs/ARCHITECTURE.md), [build instructions](docs/BUILDING.md) and [provenance policy](THIRD_PARTY.md) before starting. Keep changes focused and avoid broad refactors. Blood v0.0.28 and the `pdf` dependency are pinned. The current CLI supports only a narrow ASCII text path; do not imply multilingual, composite-font or bidirectional support.

## Pull requests

- State the problem, scope and acceptance test.
- Add regression fixtures or tests for changed behavior, including clean cases when modifying recovery.
- Record upstream source and licensing before porting any code, assets or tests.
- Preserve native source accounting, explicit ambiguity and resource bounds.
- For performance changes, provide before/after timings with equivalent outputs and hardware details. Do not sacrifice coverage for speed.
- Keep the extraction runtime Blood-native. Other languages are allowed in offline tooling and tests.
- Avoid proprietary PDFs and confidential information. Use minimized synthetic fixtures or publicly redistributable samples with provenance.

For extraction bugs, include engine revision, operating system, CPU, input characteristics, expected versus actual text, diagnostics and a reproducible fixture when legally shareable. For security issues see [SECURITY.md](SECURITY.md).

Be respectful, precise and constructive. Disagreement about algorithms is welcome; harassment and disclosure of private data are not.
