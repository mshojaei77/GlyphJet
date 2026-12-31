# Upstream mechanism adoption map

Research candidates, not dependencies or clearance decisions. Reconfirm revisions, actual code, test behavior and per-file licensing before adoption. No upstream implementation has been imported yet. The initial Blood release candidate is v0.0.28; verify toolchain and commit before building.

## Priority mechanisms

| Reference (pinned where previously inspected) | Source / mechanism to audit | Adoption intent |
| --- | --- | --- |
| [Blood](https://github.com/anomalyco/blood/tree/v0.0.28) | pkg/pdf, pkg/text/font | reuse bounded container/font primitives; replace limited text extractor |
| [pdfblood](https://github.com/ohernandezdev/pdfblood/tree/1edd85b166f72c02431a42bf2d171f9187264849) | src/cmap.blood: UnicodeMap, CMap | compact native mapping storage; preserve malformed and unresolved input |
| [Hayro](https://github.com/LaurenzV/hayro/tree/2365abf9c37044df9a178d855a19e58e6f91ba30) | hayro-cmap/src/lib.rs, parse.rs; hayro-font/src/cid.rs; hayro-interpret/src/interpret/text.rs | range semantics, CID resolution, widths, text-state operations |
| [PDF-inspector](https://github.com/firecrawl/pdf-inspector/tree/d64f731f0ef9dde41efae013a6968fc05e0b72cd) | src/tounicode.rs, src/bidi.rs, src/extractor/content_stream.rs, word_gaps.rs, stale_cmap_tests.rs | font recovery, inverse BiDi, geometry and spacing |
| [PDF Oxide](https://github.com/yfedoseev/pdf_oxide/tree/7c562c35e108efa33f80b91904c47da83fb12dd0) | src/fonts/cmap.rs, src/model/text.rs, src/text/bidi.rs, word_boundary.rs | lazy mapping, rendered advance, geometric RTL |
| [FontTools](https://github.com/fonttools/fonttools/tree/9d16e6f8b80128236203ac41b7e528cd135b2580) | Lib/fontTools/ttLib/tables/_c_m_a_p.py: buildReversed | offline candidate sets; preserve ambiguity |
| [unicode-bidi](https://github.com/servo/unicode-bidi/tree/9a8c7b03be01def5cf7014b89d5af90f7382fdad) | src/lib.rs | forward UAX #9 and tests |
| [lopdf](https://github.com/J-F-Liu/lopdf/tree/12db64a1fd281354cc7265e8a6c4de6fc11fcc4b) | src/object_stream.rs | checked offsets and budgets |
| [DocVortex](https://github.com/myhloli/DocVortex/tree/966b21f6c065cb64c3c1ad054406024ed6d5ffdc) | crates/docvortex-flash/src/table/output/verify.rs and mod.rs | source-character conservation and assignment validation |
| [nativePDF-structurer](https://github.com/crunz-ailab/nativePDF-structurer/tree/0d0203e0ebac7cbede461520e9ba93a5879ccb87) | nativePDF_structurer/table_skeleton.py, text_ownership.py, triage.py | vector union-find, exclusive ownership and reason codes |
| [ParisaOCR](https://github.com/givia/ParisaOCR/tree/d7830207336b499d8ea208552c80cc050086a5ac) | parisaocr/bidi.py, fa_text.py, tests/test_text.py | regression categories; optional normalization only |
| [ketab-ocr](https://github.com/iw4p/ketab-ocr/tree/dcd782eb873f4da5d0ffaf6700aff4fd0a51631b) | src/ketab_ocr/bidi.py, tests/test_bidi.py | secondary inverse reconstruction reference |
| [LightRAG](https://github.com/HKUDS/LightRAG/tree/df498b73c5f8717f5ec8dcc4adbc1c680a918d17) | lightrag/parser/external/_manifest.py, external/docling/cache.py | optional validated cache manifest |

## Restricted or unresolved references

- [Qalam](https://github.com/misraj-ai/qalam/tree/7de4c0f340645a6dbf7e98d3e90aca33a4c54d48), crates/qalam-core/src/font.rs: font arbitration; GPL reference only, no copied or translated implementation/tests.
- [GlyphMend](https://github.com/tahamoeini/glyph-mend/tree/908cb1f4e992e71d1a61d395347845b4d6fd8db3), web-app/src/shared/table-ir.js: AGPL reference only; independently specify conservative output.
- [pdf-cmap-fix](https://github.com/WeBuddhist/pdf-cmap-fix/tree/2936ae0207780e750056e9f3a055f2c007608f69), pdf_cmap_fix/glyph_fingerprint.py, glyph_shape_id.py and scripts/font_lookup_common/gid_map.py: hold pending code and data clearance; independent offline registry design.
- [pikepdf](https://github.com/pikepdf/pikepdf/tree/5ec4873b6addacff269f9bfd061977a0184ed00d) and [qpdf](https://github.com/qpdf/qpdf): development-only structural repair oracles; warnings do not prove bounded repair.
- Other research candidates: Blood community blooddoc, pdf-blood, blood-pdf, bloodpdf; pdf-rs/font, HarfBuzz/HarfRust/Rustybuzz, Fontations, ttf-parser, ICU, Adobe CMap resources and AGL, PDF.js, PDFBox, docling-parse/docling-pdf, pdfplumber, Camelot. Audit the exact revision and mechanism when needed; do not bulk-import.

## Regression watchlist

Historical reports to reverify and turn into independent or license-cleared tests:

- [Blood #767](https://github.com/anomalyco/blood/pull/767): reject unsupported font decoding rather than return raw codes.
- [PDF Oxide #594](https://github.com/yfedoseev/pdf_oxide/issues/594): distinguish rendered and intrinsic advance.
- [PDF Oxide #1109](https://github.com/yfedoseev/pdf_oxide/issues/1109): preserve legitimate word boundaries in cursive scripts.
- [PDF Oxide #758](https://github.com/yfedoseev/pdf_oxide/issues/758): avoid missing native text.
- [PDF-inspector #334](https://github.com/firecrawl/pdf-inspector/pull/334) and [#552](https://github.com/firecrawl/pdf-inspector/pull/552): avoid unconditional per-show reversal; validate line-level reconstruction.
- [lopdf #766](https://github.com/J-F-Liu/lopdf/pull/766): bounded object-stream offset handling.

These are historical references, not statements that current upstream releases remain affected.

## Normative resources

[ISO 32000-2](https://pdfa.org/resource/iso-32000-2/), [Unicode UAX #9](https://www.unicode.org/reports/tr9/), [UAX #15](https://www.unicode.org/reports/tr15/), [UAX #29](https://www.unicode.org/reports/tr29/), [OpenType specification](https://learn.microsoft.com/en-us/typography/opentype/spec/), [Adobe CMap resources](https://github.com/adobe-type-tools/cmap-resources), [Adobe Glyph List](https://github.com/adobe-type-tools/agl-aglfn). Data redistribution requires separate license review.
