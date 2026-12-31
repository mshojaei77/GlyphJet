# GlyphJet engineering instructions

- Read ROADMAP.md and the relevant docs before editing. Work on the smallest executable milestone, not all features at once.
- Extraction runtime must be Blood-native; no FFI PDF engine, OCR, LLM or hidden external parser fallback.
- Verify actual Blood version, package APIs and build commands; never invent syntax, tests or benchmark results.
- Prefer existing license-cleared mechanisms. Recheck exact upstream source and notices, record adoption in THIRD_PARTY.md before porting. No GPL/AGPL or unresolved-license code/test copying. No proprietary data or code.
- Preserve character code width, mapping domains, native text-state events, source occurrences, Unicode controls and explicit uncertainty. No silent omission or blanket normalization/reversal.
- Add independent gold fixtures and protected clean regression tests; optimize only with equivalent output, coverage and measured bottlenecks. Report failures and unresolved work.
- Keep dependencies and abstractions minimal. Do not add enterprise services or duplicate pipelines.
- Keep README capability status, roadmap and measurements truthful; mark proposed features as planned.

## Internal engineering priority: Persian/RTL stress tests

Public positioning is international and language-neutral: GlyphJet is a multilingual extraction engine, not a Persian-specific product. Keep README, public roadmap headings, repository metadata and release messaging internationally oriented. Do not market the project around any individual language.

Persian and Arabic remain mandatory early engineering stress workloads, not deferred enhancements. Preserve the existing Codex/OpenCode mandate: Type0/CID, length-aware CMaps, embedded-font arbitration, source-aware logical/visual RTL, exact financial digits and separators, ligatures, marks, ZWNJ/ZWJ, and false split/merge prevention. Independently validate logical and visual storage, fragmented Tj/TJ, mixed Latin and numeric runs, Persian/Arabic Yeh and Kaf distinctions, and original U+00A6 alongside ZWNJ. Retain the original Unicode; normalized search projections are separate.

Required independent fixture examples include مبلغ ۱۲۰٬۰۰۰ تومان با نرخ ۱۸٪, تسهیلات بانکی, می‌شود, نسخهٔ Python 3.12 (جدید), ۱۴۰۵/۰۹/۲۶, −۱۲۵٬۰۰۰ and ۱۰ ≤ x ≤ ۲۰. Include licensed versions of Vazirmatn, Amiri and Noto Arabic where feasible, and validate font recovery with a multilingual registry that includes Persian fonts. Do not copy proprietary documents or unlicensed font assets. Expand coverage to other scripts without weakening these acceptance gates. Keep these language-specific implementation details in engineering instructions and regression fixtures rather than promotional documentation.

The minimum real-PDF stress fixture must independently encode `مبلغ تسهیلات ۱۲۰٬۰۰۰ تومان است.` and `می‌شود` with a licensed font and explicit expected logical Unicode. Preserve source byte width and keep character code, CID, GID and Unicode separate; test Type0/CIDFontType2, Identity-H, CIDToGIDMap, widths and valid ToUnicode mappings. Retain malformed and unresolved codes without shifting subsequent decoding. Keep TJ numeric adjustments as evidence, preserve source occurrence accounting, and test fragmented text operators, mixed Latin/numeric order, combining marks, ZWNJ and U+00A6 without unconditional reversal or normalization. Recovery tests must protect clean maps, expose ambiguity and reject false repairs. Numeric values, digit scripts, grouping separators, signs, percentages, dates and identifiers must match exactly.
