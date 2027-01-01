# Third-party provenance

**No third-party source files or mapping data tables are vendored.** The Blood PDF runtime package is fetched by Blood rather than copied into this repository. The local CMap module is a bounded, independently written implementation informed by the reviewed pdfblood parser; it does not include upstream code or predefined-map data. Research references are listed in [docs/UPSTREAM.md](docs/UPSTREAM.md).

## Direct runtime dependency

| Package | Pinned source | License observed at pinned revision | Use |
|---|---|---|---|
| Blood `pdf` 0.1.0 | `anomalyco/blood`, `pkg/pdf`, commit `c3b7430d145ebedb7248e0b92a86780d14c8c211`; lock digest is recorded in `package.lock` | MIT, Copyright (c) 2026 Anomaly; root `LICENSE` | PDF container parsing, page traversal, object/resource resolution and bounded stream decoding |

This dependency is not GlyphJet's final text path. Its public text extractor rejects Type0 and `/ToUnicode` fonts; GlyphJet uses the container, page, object and stream primitives and runs its own content reader and CMap mapping.

## CMap adaptation clearance

| Component | Upstream / revision | Reviewed symbols | License / notice | Destination / changes | Status |
|---|---|---|---|---|---|
| CMap tokenization and Unicode/Encoding parsing | `ohernandezdev/pdfblood`, commit `1edd85b166f72c02431a42bf2d171f9187264849` | `src/cmap.blood`: `Scanner`, `UnicodeMap.parse`, `utf16be_text` | MIT, Copyright (c) 2026 Omar Hernandez; retained in [`notices/PDFBLOOD-LICENSE.txt`](notices/PDFBLOOD-LICENSE.txt) | `cmap.blood`; local bounded `bfchar`/`bfrange`, codespace, UTF-16BE and parent-map implementation; separately authored `cidchar`/`cidrange` and Identity-H/V CID mapping; no upstream code or predefined-map data copied | Source reviewed; local CMap tests and synthetic Type0 integration cover direct ToUnicode plus embedded Encoding CMaps; predefined/inherited maps and GID/metrics integration remain pending |

Original GlyphJet material is MIT-licensed. Imported code, translations, generated assets, test fixtures, fonts and Unicode data must retain applicable notices and licenses. Root licenses do not establish clearance for every file.

Before importing, record repository, immutable commit, exact path/symbol, source license text and copyright, dependency/asset review, destination, adaptation description, validation and status. Retain notices in the destination or a dedicated notices directory as required. Apache-2.0 ports must retain applicable license/NOTICE and modification disclosures.

Candidate permissive mechanisms include Blood, Hayro, pdfblood, PDF-inspector, PDF Oxide, lopdf, FontTools, unicode-bidi and others described in the upstream map. Verify terms at the actual revision before copying. GPL/AGPL and unresolved-license code or tests are prohibited by project policy; behavioral requirements and independent specifications are permitted. In particular Qalam and the GlyphMend web application are reference-only; pdf-cmap-fix remains on hold pending clearance.

No proprietary source, private client documents, confidential implementation details or unauthorized fonts may be imported. Verify rights for derived registry data and publicly downloadable PDFs independently.

## Ledger entry template

| Field | Value |
| --- | --- |
| Component | |
| Upstream repository / commit | |
| Source path / symbols | |
| License / copyright / NOTICE | |
| Asset and transitive review | |
| Destination / modifications | |
| Tests and independent validation | |
| Status | candidate / cleared / imported / rejected |

Add a completed entry for each actual adoption. Do not mark a candidate cleared merely because the root license is permissive.
