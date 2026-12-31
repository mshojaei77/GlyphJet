# GlyphJet engineering instructions

- Read ROADMAP.md and the relevant docs before editing. Work on the smallest executable milestone, not all features at once.
- Extraction runtime must be Blood-native; no FFI PDF engine, OCR, LLM or hidden external parser fallback.
- Verify actual Blood version, package APIs and build commands; never invent syntax, tests or benchmark results.
- Prefer existing license-cleared mechanisms. Recheck exact upstream source and notices, record adoption in THIRD_PARTY.md before porting. No GPL/AGPL or unresolved-license code/test copying. No proprietary data or code.
- Preserve character code width, mapping domains, native text-state events, source occurrences, Unicode controls and explicit uncertainty. No silent omission or blanket normalization/reversal.
- Add independent gold fixtures and protected clean regression tests; optimize only with equivalent output, coverage and measured bottlenecks. Report failures and unresolved work.
- Keep dependencies and abstractions minimal. Do not add enterprise services or duplicate pipelines.
- Keep README capability status, roadmap and measurements truthful; mark proposed features as planned.
