# Unicode Correctness Suite

Unicode correctness is an initial release gate. Test multiple scripts, mixed writing directions, complex shaping, diverse font encodings and independently established source fidelity.

## Ground truth

Generate independent source text and known mappings before PDF creation. Record logical text, source code and mapping domains, glyph positions, occurrence identities, intended boundaries and table assignments. Use licensed reference fonts across Latin, Arabic-script, Hebrew, Indic, CJK and other relevant writing systems. Verify individual font versions and redistribution terms; use local user-provided generation when rights are uncertain. Use public real-world samples only with appropriate rights and independent transcription. Never derive gold from GlyphJet or a competing parser.

## Fixture matrix

| Family | Cases |
| --- | --- |
| CMaps | ToUnicode bfchar/bfrange sequential/array, Encoding cidchar/cidrange, mixed code widths, usecmap, malformed UTF-16, unmapped codes |
| Composite fonts | Type0, Identity-H/V, nonidentity embedded Encoding, CIDToGIDMap, subset remapping, widths |
| Mapping mutations | Missing, incomplete, valid-but-wrong ToUnicode, isolated wrong digit, clean map protection |
| Reading order | Logical/visual order, rotated baselines, per-word/per-glyph fragmentation, mixed RTL/LTR, brackets |
| Unicode | Script-specific letter variants, digit scripts, combining marks, ligatures, ZWNJ/ZWJ, variation selectors, directional controls, supplementary characters |
| Spacing | Explicit spaces, TJ and tracking, compensation, false splits and merges, scripts without ordinary interword spaces |
| Geometry | Tc, Tw, Tz, Ts, Tm, cm, quote operators, negative/vertical displacement |
| Lineage | Repeated/nested Form XObjects, ActualText, ligatures, omitted/unresolved occurrences |
| Numeric | Grouping, decimal, sign, percent, dates, identifiers, comparators, range expressions |
| Tables | Swapped cell values, merged cells, empty/unresolved cells, false grids, RTL column order |
| Malformed | Cyclic resources, xref repair, decompression and expansion budgets |

Generate semantically equivalent native content with different show-operator fragmentation and mapping encodings. Verify visible equivalence independently when applicable. Mutations must not change intended visible glyphs unless the fixture explicitly tests changed geometry.

## Measurements

Strict CER/WER and numeric exact match are primary; script-appropriate normalized metrics may be reported separately. Use character or other suitable segmentation metrics where whitespace-delimited WER is inappropriate. Measure reading order, source-established controls, false splits/merges, mapping repair precision/recall, automatic resolution coverage and false repair. Distinguish irrecoverable ambiguity from recoverable defects. Hold out entire font versions and document families; report results by script and writing direction rather than concealing regressions in aggregate scores.

Gate: exact supported synthetic gold, no false repair on protected clean fixtures, no silent loss. A parser refusing all hard cases does not pass the coverage gate. Do not claim support for scripts or writing modes until independently validated. See [benchmark protocol](BENCHMARKS.md).
