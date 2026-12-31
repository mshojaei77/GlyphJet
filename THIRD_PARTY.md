# Third-party provenance

**No upstream code or data is vendored or ported.** The direct runtime package below is fetched by Blood rather than copied into this repository. Research references are listed in [docs/UPSTREAM.md](docs/UPSTREAM.md). Linking a repository is not importing or clearing its implementation.

## Direct runtime dependency

| Package | Pinned source | License observed at pinned revision | Use |
|---|---|---|---|
| Blood `pdf` 0.1.0 | `anomalyco/blood`, `pkg/pdf`, commit `c3b7430d145ebedb7248e0b92a86780d14c8c211`; lock digest is recorded in `package.lock` | MIT, Copyright (c) 2026 Anomaly; root `LICENSE` | PDF container parsing, page traversal, bounded ASCII single-byte text extraction |

This dependency is not GlyphJet's final text path: the current slice rejects non-ASCII output, and Blood's package documents missing ToUnicode/CMap, Type0/CID, and embedded-font decoding. Recheck notices and licensing before vendoring or redistributing third-party source.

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
