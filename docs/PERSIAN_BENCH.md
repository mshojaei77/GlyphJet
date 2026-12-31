# Persian native PDF correctness suite

Proposed in-repository PersianPDFBench. Persian and mixed-direction text are initial release gates, not an optional feature.

## Ground truth

Generate independent source text and known mappings before PDF creation. Record logical text, exact source code and mapping domains, glyph positions, occurrence identities, intended boundaries and table assignments where applicable. Use licensed fonts (candidate families: Vazirmatn, Amiri, Noto Arabic; verify individual versions and terms). Legacy fonts require separate clearance or local user-provided generation. Use public real-world samples only with appropriate rights and independent transcription. Never use confidential documents or derive gold from GlyphJet or a competing parser.

## Fixture matrix

| Family | Cases |
| --- | --- |
| CMaps | bfchar, bfrange sequential/array, usecmap, mixed code widths, malformed UTF-16, unmapped codes |
| Composite fonts | Type0, nonidentity Encoding, CIDToGIDMap, subset remapping, widths |
| Mapping mutations | missing, incomplete, valid-but-wrong ToUnicode, isolated wrong digit, clean map protection |
| RTL | logical/visual order, rotated baselines, per-word/per-glyph fragmentation, mixed Latin/digits, brackets |
| Unicode | Persian/Arabic Yeh and Kaf, digit scripts, marks, Lam-Alef, ZWNJ/ZWJ, actual U+00A6 |
| Spacing | explicit spaces, TJ and tracking, compensation, false splits and merges |
| Geometry | Tc, Tw, Tz, Ts, Tm, cm, quote operators, negative/vertical displacement |
| Lineage | repeated/nested Form XObjects, ActualText, ligatures, omitted/unresolved occurrences |
| Financial | grouping, decimal, sign, percent, dates, identifiers, comparators, range expressions |
| Tables | swapped cell values, merged cells, empty/unresolved cells, false grids, RTL column order |
| Malformed | cyclic resources, xref repair, decompression and expansion budgets |

Illustrative exact text cases:

- مبلغ ۱۲۰٬۰۰۰ تومان با نرخ ۱۸٪
- تسهیلات بانکی
- می‌شود
- نسخهٔ Python 3.12 (جدید)
- ۱۴۰۵/۰۹/۲۶
- −۱۲۵٬۰۰۰
- ۱۰ ≤ x ≤ ۲۰

Generate semantically equivalent native content with differing show-operator fragmentation and mapping encodings. Verify visible equivalence independently when applicable. Mutations must not change intended visible glyphs unless the fixture explicitly tests changed geometry.

## Measurements

Strict CER/WER and numeric exact match are primary; report relaxed Persian normalization as a secondary metric only. Measure reading order, source-established controls, false splits/merges, mapping repair precision/recall, automatic resolution coverage and false repair. Distinguish irrecoverable ambiguity from recoverable defects. Hold out entire font versions and document families to test generalization.

Gate: exact supported synthetic gold, no false repair on protected clean fixtures, no silent loss. A parser refusing all hard cases does not pass the coverage gate. See [benchmark protocol](BENCHMARKS.md).
