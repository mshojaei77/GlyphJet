# GlyphJet HyperSpeed — Source-level research and engineering design dossier

**Research snapshot:** 2027-01-01  
**Purpose:** Offline technical reference for a later coding-agent execution session. This is research and design, not an execution prompt.  
**Active product scope:** performance-only native text-extraction MVP.  
**Target:** `mshojaei77/GlyphJet`, Blood 0.0.28, Windows x64 development environment.

**Program objective:** Pursue absolute performance leadership across correctness-qualified PDF text-extraction workloads, with balanced reporting by document size, execution mode, latency, throughput, memory, and coverage. H00–H14 are an initial research docket, not a ceiling or stopping rule. Continue profiling and testing new algorithms and architecture after H14; do not equate a milestone or one competitor win with completion. This objective does not authorize changing the current extraction contract or weakening its safety and correctness gates.

## Reading guide and evidence conventions

This document contains the substantive findings, source identifiers, algorithm descriptions, code sketches, invariants, regression designs, and experiment order. External links are provenance references, **not required reading for implementing the proposed experiments**. The coding environment may be offline. Source locations are anchored to inspected commits; line numbers will drift on newer versions. Local pinned sources and the actual working tree take precedence over this snapshot.

- **Verified source** means the cited implementation or specific excerpt was inspected. A source-confirmed allocation or repeated operation is not proof that it dominates runtime.
- **Reported** means a benchmark or capability stated by its author, not reproduced here.
- **Proposed** means an independently specified GlyphJet design or experiment, not existing functionality. All pseudocode is original, deliberately language-neutral; adapt it to real Blood syntax and ownership rules. Small verbatim excerpts from the target project's source are identified as such. External implementations are summarized, not reproduced wholesale.
- **Research lead** means a repository or module identified but not fully audited; do not claim adoption or working behavior from a filename alone.
- No builds, benchmarks, or private corpus inspection were performed by the author of this dossier. The five local PDFs are not accessible in this research environment. No speedup estimates are asserted as measurements.

## Contents

1. Executive conclusions and hard scope boundary
2. Actual GlyphJet implementation audit and baseline
3. Blood-native ecosystem: detailed mechanism extraction
4. High-speed non-Blood engines: what transfers and what does not
5. Proposed extraction architecture, state and memory contracts
6. Detailed kernel designs and optimization experiments
7. Parallelism, DEFLATE research and compiler engineering
8. Reliability and multilingual regression protection during feature freeze
9. Benchmark lab, competitors, fixture matrix and acceptance methodology
10. Dependency-ordered implementation plan, test matrix and release decision
11. Offline source index and limitations

---

# 1. Executive conclusions

The highest-leverage path is not a new parser, wider SIMD, or a full port of another engine. It is to reuse the pinned Blood container and remove demonstrably redundant work in GlyphJet's existing extraction path. Several competitor architectures independently converge on the same useful principles: document-local compiled font reuse, a small streaming operator reader, borrowed source spans, separate slow paths for exceptional syntax, bounded reuse of decoded streams, and explicit work limits.

| Rank | Intervention | Source-confirmed motivation | Main workload | Main risk |
|---|---|---|---|---|
| 1 | Cross-page compiled-font reuse | Current GlyphJet clears font cache every page | Long documents with shared fonts | Scope/identity errors, cache memory |
| 2 | Borrow plain literal operands; reuse scratch for escaped and hex strings | Current `append_text_token` constructs new Bytes each time | Text-heavy streams | Lifetime, malformed string equivalence |
| 3 | Borrow unfiltered stream bytes where stable; adapt official fast decode | Current public decode API copies unfiltered bytes | Small PDFs, uncompressed streams | Arena/pool reallocation during recursive processing |
| 4 | Compile mapping precedence, remove per-entry temporary allocations | Current CMap compilation allocates decoded/source vectors and hot lookup scans duplicates | Many fonts, large maps | Change in duplicate/malformed behavior |
| 5 | Fixed-width specialized lookup, fused membership checks | Identity fast path exists but each glyph still crosses multiple mapping operations | Composite fonts | Removing CID validation, code-width conflation |
| 6 | Compact operator dispatch and bounded TJ fast paths | Current scanner repeatedly compares operator bytes and stores TJ token list | Dense content | Wrong operator boundaries or error order |
| 7 | Reuse DEFLATE scratch, cache repeated Forms | Existing official fast filter path already does much of this | Compressed and Form-heavy documents | Budget bypass, ownership across recursion |
| 8 | Adapt page/document worker scheduling | Native examples exist, but some silently swallow errors | Big documents/batches | Duplicated parse, memory blowup |
| 9 | SIMD and codegen specialization | Blood already contains optimized primitives | Profile-confirmed kernels | Premature complexity |
| 10 | Speculative parallel DEFLATE | Sangria has a native implementation | Very large single streams | Large speculative memory and validation cost |

The rank is a proposed engineering priority, not a measured attribution. If profiling contradicts it, re-order experiments. A 5x faster lookup accounts for little if decompression or PDF object handling is the actual bottleneck.

**MVP contract:** supported native PDF input -> existing content traversal -> supported font decoding -> content-stream-order UTF-8 bytes, including existing page delimiters and errors. Freeze new font types, advanced font recovery, RTL reconstruction, positioned/layout/table output, Markdown/HTML, OCR, SDK expansion and advanced repair. Preserve all current functionality and limits, including Unicode mappings used by Persian and Arabic fixtures. New tests, bug fixes required for correctness equivalence, performance-only batch execution, and bounded reusable contexts are legitimate; they are not permission to resume feature development.

The long-term multilingual architecture remains important. Do not optimize by assuming every font is ASCII, every string is single-byte, every document has valid maps, or every glyph is one Unicode scalar. Those shortcuts would make later features expensive and corrupt present mapped text. Public identity remains international; language-specific stress fixtures are engineering detail.

**Performance leadership requires a defined claim.** The appropriate first target is fastest measured native content-order text extraction on a representative, independent, quality-qualified workload at equal CPU budgets. Fastest opening, fastest cached output, fastest full layout reconstruction, and fastest text extraction are different claims. No universal record can be established by a single synthetic PDF.

# 2. Actual GlyphJet implementation audit

## 2.1 Reproducible starting point

Remote HEAD retrieved at research time: `4cdeba2493d066823e11f73baf1b04e38d4732ed` (`test: verify cumulative content byte limits`). Local work may be newer. Repository [GJ] and individual paths appear in the source index.

`package.blood` defines `glyphjet.main`, toolchain `0.0.28`, and the official `pdf` dependency. `package.lock` pins `pdf` 0.1.0 to `refs/tags/v0.0.28`, commit `c3b7430d145ebedb7248e0b92a86780d14c8c211`, path `pkg/pdf`, hash `blake3:c15d46d32425d4042d469742382b298351559b302ea832a76d508002aedd997d`. Do not change this lock or modify the global installed package silently. A local package override or extension, if necessary, must be explicit, reproducible and included in provenance.

Reported verified commands from repository documentation and earlier agent reports (run from the actual repository with the existing process-local toolchain configuration):

```powershell
$env:BLOOD_NO_VERDICT_CACHE = '1'
blood test --release
blood lint
blood build glyphjet.main -o .\build\glyphjet.exe --release
python .\benchmarks\generate_type0.py .\build\type0-1000.pdf --glyphs 1000
blood build glyphjet.bench.main -o .\build\glyphjet-bench.exe --release
.\build\glyphjet-bench.exe .\build\type0-1000.pdf .\build\type0-1000.pdf.gold
```

These are existing repository commands, not newly tested commands. Toolchain paths and `BLOOD_NO_VERDICT_CACHE` availability should be verified locally. Historical Windows compiler setup: Blood 0.0.28 and LLVM 23.1.7; Intel Core i7-13650HX. The toolchain was reportedly installed under the user's temp directory; no need for another installation if the local probes pass.

### Historical synthetic baseline (documented in `docs/BENCHMARKS.md`)

| Checkpoint | Median of five process medians | Allocations/extraction | Allocated heap bytes |
|---|---:|---:|---:|
| Initial native benchmark | 17.588 µs | 40 | 23,744 |
| Encoding-CMap validation | 17.246 µs | 41 | 24,064 |
| Bounded Form traversal and cumulative budget | 17.304 µs | 41 | 24,064 |

Latest five process medians: 16.747, 18.916, 17.304, 17.435, 16.935 µs. Use the raw local runs or the pinned benchmark document for exact tail values. The median and allocation values above are the relevant baseline.

Input 4,963 bytes; output 2,002 bytes; 1,000 repeated two-byte source codes; one direct ToUnicode entry; synthetic Type0 / Identity-H; not a licensed-font real PDF. Whole fresh parse and output allocation are timed; file reads and process startup are excluded. Earlier shared generic decoder experiment produced 20.038 µs and was rejected, restoring fixed-width Identity handling. This is especially important: **do not regress the existing Identity fast path by moving all code into an elegant but slower generic decoder.**

The historical 17.304 µs corresponds arithmetically to about 57,790 extractions/s or 57.8 million source codes/s on that exact synthetic repeat workload, not general pages/s or measured batch throughput. An illustrative 5 µs target requires 3.46x acceleration; it is a stretch goal, not a prediction. The 41 allocations are a useful observable cost, not a claim that eliminating 36 of them will automatically deliver that target.

The user reports 50/50 tests passing and all five private PDFs completing extraction. Those reports are not independently rerun. Successful completion does not prove accurate transcription or complete coverage. The public README explicitly states that the current engine lacks GID resolution, predefined/inherited CMaps, font arbitration, embedded-font recovery, positioned text and reading-order reconstruction. That narrower contract is the baseline for the frozen MVP.

## 2.2 Existing pipeline and source contracts

`extract.blood` contains `TextToken {kind,start,end,closed}`, `TextScanner {pos,tokens}`, `FontDecoder { map, cid_map, requires_map }`, scoped `FontCacheEntry`, and `ExtractionState` tracking font cache bytes, active decoder, Form recursion, work and cumulative decoded content. `extract_text` calls `pdf.parse_doc`, `pdf.collect_pages`, then uses the local content interpreter. It does **not** use the official ASCII-only `pdf.extract_all_text` as its primary path.

Existing output appends `b"\n\x0c"` after each page. It must not be lost when parallelizing, pre-sizing, streaming or merging output. The existing public function is `extract_text(data: [u8]) -> std.bytes.Bytes fails { pdf.Error, cmap.Error, Error }`. Preserve this API and behavior unless a separately justified API extension is introduced.

The following table maps the observed source to candidate work. All locations are relative to [GJ].

| Source location | Actual behavior | Implication |
|---|---|---|
| extract.blood 88–176 | Offset tokens; scalar whitespace/comment scanning; string nesting/escape tracking; `closed` flag | Good baseline; add specializations without building owned token trees |
| extract.blood 231–342 | Resolve resources, Font dict and selected font; decode Encoding/ToUnicode; compile | Separate binding resolution from font compilation; reuse per document |
| extract.blood 344–406 | Hex decoding into Bytes, literal escape decoding | Borrow raw spans when equivalent; reuse scratch otherwise |
| extract.blood 499–507 | ASCII validation and output push per byte | Bulk length + high-byte check and append; preserve first error offset |
| extract.blood 509–553 | Code segmentation, CID membership test, Unicode lookup on each code | Specialize decoder once; fuse common lookups safely |
| extract.blood 555–577 | Allocates temporary Bytes then decodes every show operand | First allocation-elimination target |
| extract.blood 579–787 | Stateful token scanner, TJ token list, font lookup, bounded Form recursion | Improve local state and dispatch; preserve invalid TJ and inline-image behavior |
| extract.blood 679–730 | Linear scoped font lookup; bounded cache; clears at pressure if outside Forms | Replace with lifetime-safe two-level cache; retain current limits |
| extract.blood 789–841 | Resolve Stream, verify raw bounds, decode with general API, charge decoded content | Unfiltered borrow / reusable strict decode experiments |
| extract.blood 848–899 | Parse document and collect pages; clear font cache each page | Cross-page reuse opportunity |
| cmap.blood 53–93 | Iterate codespaces per prefix byte; earliest exact match in current implementation | Preserve existing behavior; specialize fixed-width cases only when proven |
| cmap.blood 133–167 | CID lookup binary search + duplicate scan; Identity width special case | Compile duplicates; preserve identity specialization |
| cmap.blood 395–445 | `add_bfchar` creates temporary decoded Vec, then copies into pool | Decode directly into pool with rollback; keep malformed evidence |
| cmap.blood 557–634 | `bfrange` allocates encoded source per entry; increments destination | Packed source key; reuse scratch; optional interval representation |
| cmap.blood 674–684 / 774–784 | Sort entries by code and original order | Optional collapse of precedence at compile time |
| cmap.blood 923–978 | Binary search then scan duplicates; pool append; malformed lookup | Last-wins compact index; direct/paged lookup experiment |

### Small actual target-source excerpts (not proposed syntax)

From `extract.blood` around lines 855–862:

```blood
let state = ExtractionState.new(max_content_bytes)
for page in pages {
    let page_id = pdf.get_obj(data, mut doc, page.obj_num)?
    let os = doc.objstm_pool.view_of()
    let resources_id = page.inh_resources
    state.font_cache.clear()
    state.font_cache_bytes = 0u64
    state.active_font = .None
```

From `append_text_token`, lines 561–562:

```blood
let decoded = std.bytes.Bytes.new()
decode_text_string(data, token, mut decoded)?
```

From `cmap.blood` lines 949–956 (existing hot-path pool append):

```blood
let .Some(entry) = exact_entry(map, code) else { return .Missing }
if entry.kind is EntryKind.Malformed { return .Malformed }
if out.len() > max_out || entry.len.to_u64() > max_out - out.len() {
    fail .LimitExceeded { what: "decoded Unicode output" }
}
let start = entry.at.to_u64()
out.push_bytes(map.utf8.view_of()[start..start + entry.len.to_u64()])
.Mapped
```

This is already pooled UTF-8. Do not propose switching from per-glyph UTF-16 conversion to UTF-8 pooling as if it were entirely new. The improvement is to reduce pool-construction allocations and make lookup cheaper.

## 2.3 Current benchmark harness limitations

`benchmarks/native.blood` uses `std.perf.Bencher`, calls the real `extract_text` per timed iteration, returns JSON with input/output bytes, a custom checksum and `BenchReport`. It checks an optional gold file outside timing. Timed iterations verify length plus first/last bytes and black-box a signature. This is useful against dead-code elimination but **cannot detect an altered interior byte**. The checksum reported is computed from the initial extraction, not every timed iteration. The test suite and a separate full-byte differential harness must protect output. A validation mode that hashes every result can be useful, but must be reported separately because hashing can dominate tiny parse times. Keep the timed output materialization boundary unchanged when comparing old and new builds. Do not compare a reusable document handle with a fresh parse as if the two were identical.

# 3. Blood-native ecosystem: deep mechanism audit

## 3.1 Official Blood PDF and standard library [B]

This is the most important dependency, not just another competitor. The installed package provides an existing object arena, xref and object-stream resolution, `pdf.parse_doc`, `pdf.collect_pages`, `pdf.get_obj`, `pdf.resolve_obj`, `pdf.dict_get`, `pdf.arena_get`, and `pdf.decode_stream_with_dict`.

**Verified** in `pkg/pdf/parse.blood` 495–525: `get_obj_depth` checks an object cache, returns the cached arena handle, or parses an in-use object or resolves a compressed-object slot; records dirty cache entries. `resolve_obj` / `resolve_existing_counted` around 611–647 validate generation and bound reference traversal. Implication: replacing all object resolution with an independent generic cache is likely redundant. First measure dictionary traversal, cache hits, object-stream lookup and arena allocations. The library's internal object identity must remain document-local. Generation handling is not optional.

**Verified** in `pkg/pdf/parse/filters.blood` 74–105: private `decode_stream_fast` accepts an `InflateScratch` and reusable output vector. It recognizes absent or empty filter arrays, validates raw length, returns a sentinel meaning unfiltered bytes can be used directly. For single FlateDecode/Fl it clears the output buffer, calls `inflate_zlib_consumed_with_scratch_into`, validates compressed tail, applies DecodeParms if present, and returns a mode. For other filters it falls back to the public general decode. The exact mode conventions are private and should not leak into a public API. The public `decode_stream_with_dict` (107 onward) copies unfiltered raw streams and handles bounded filter arrays. It is not enough to replace the call with an imagined public function: the useful function is private at the pin.

Proposed adapter choices in increasing invasiveness:

1. GlyphJet-local unfiltered path using public dictionary/arena inspection, retaining a stable borrow only when safe.
2. Explicit vendored MIT extension exposing a documented `borrow-or-owned` / scratch-into contract with unchanged filter and integrity semantics.
3. Upstream patch proposed separately, then pin a known compatible revision after testing.

Avoid a private installed-toolchain edit that cannot be reproduced by Codex or CI.

**Verified** in `pkg/pdf/text.blood` 358–420, 711–737: official parser has scalar non-text skipping, small staged TJ fast path, direct raw literal append and bounded escaped/hex emission. The TJ fast path uses a fixed 256-byte buffer and commits only after recognizing a complete `] TJ` construct. It also infers spaces using numeric adjustment heuristics, which are outside GlyphJet's current content-order output contract. The architectural idea of transactional fast paths transfers; the heuristic does not.

**Other inspected facilities:** `std/compress/deflate/lib.blood`, `std/compress/deflate/inflate/fast.blood`, `std/arena.blood`, `std/perf/bench.blood`, `std/simd.blood`, `docs/blood-defaults.md`. The existing fast inflate and reusable scratch interfaces are preferable to implementing a new general DEFLATE engine. Verify exact signatures/visibility locally; Blood's compiler is evolving. Arena and reset reuse only help if all returned views have valid lifetimes. Native benchmark statistics are not identical to process peak memory.

**Performance lesson:** reuse proven primitives while minimizing semantic overhead at the call boundary. Borrowing, decoding and processing must respect pool/arena mutation across recursive resolution.

## 3.2 pdfblood 0.7.1 — ohernandezdev/pdfblood [PB]

Pinned `823370646f4fd09b88bac24612638668a84b86ab`, build version stated by commit message. Earlier audited revision `1edd85b166f72c02431a42bf2d171f9187264849`. This is a broad PDF implementation, including drawing and editing; GlyphJet does not need those subsystems in this MVP.

### Document font store, binding cache and active font

`src/content.blood` 385–395 defines `FontStore` with a vector of fonts and an object-key map. `Interpreter.select_font` (725–735) builds a scoped key from resource identity and font name. `Interpreter.take_font` (737–784) checks a local `fonts_seen` map, resolves the font resource, consults `store.by_object`, and loads a new font only if needed. It then sets the current font index. Actual code contains fallback-font handling and damaged flags, which are not compatible with all of GlyphJet's current explicit error semantics.

Important nuance: the inspected implementation constructs a temporary key vector during selection and clones it when caching. GlyphJet can avoid most such allocations with a scope-local short-name comparison and a compact binding index. Do not copy raw object-number identity assumptions without checking generations and direct dictionaries. The best transferable design is **two levels of identity**, not a specific hash function.

### Selective stream cache

`Interpreter.decode`, 2247–2298, first checks `doc.kept`, appends cached bytes to the destination, and retains status about checked content. On a fresh successful decode it increments `doc.asked`; on reuse (`times > 1`) and sufficient room it retains decoded bytes. It still copies cached bytes into `into`; GlyphJet should investigate consuming an immutable cached slice directly. Cache admission is based on reuse, not indiscriminate retention. Beware that retaining every unique request count is itself bounded metadata work; do not introduce an attacker-controlled unbounded counter map.

`Interpreter.enter`, 2453–2525, caches Form streams per interpreter (`stream_of` -> `streams`), tracks active Forms and uses frames for invocation-specific state. It charges `FORM_WORK + stream length` even when using cached bytes. This is a particularly valuable security/performance design. Do not inherit its cycle skip policy if GlyphJet currently errors.

### CMap storage and lookup

`src/cmap.blood`: `upper_bound` 122, `Layer.last_from` 139, `Layer.last_record` 175, `CMap.lookup` 292, `CMap.is_prefix` 304, `CMap.next` 363, `UnicodeMap.finish` 514, `find` 535, `set` 553, `by_glyph` 568, `parse` 614, `set_range` 757. The CMap layer uses ranges and length-aware lookup; the Unicode map in the inspected version has a numeric lookup key rather than full width. Older audit identified heuristic glyph mapping and malformed destination loss; don't assume the latest code fixes those issues. Use the compact record/pool idea; maintain GlyphJet's stricter width-aware keys and exact malformed status. `src/document.blood` also defines explicit work and memory limits, `Limits.share(workers)`, object states and decoded storage. These are useful designs for preserving a global budget across workers.

**Net adoption:** document-wide font store, scoped binding, stream admission, iterative frame ideas; selective copy only after source/asset clearance. No broad renderer, geometry, CSS or editing work.

## 3.3 RockITFuel/pdf-blood [RK]

Pinned `869515524e3cc4130d455baa05b8f88387d08cfa`, upgrade to Blood 0.0.28. Source `pdf_read/content.blood` 5–77 verified. It represents operands with kind, numeric value and source offsets (`from`,`to`). It maintains a reusable operand vector, bounded to a small maximum (`MAX_OPERANDS = 33` in this code), reads operators incrementally, looks up metadata and checks argument counts. Most composite/string operands remain source spans until an operator consumes them. This avoids copying every operand into an owning object. `read_operand` 148–165 implements this boundary; `skip_string`, `skip_hex`, `skip_composite` scan composite syntax.

`read_number`, 123–146, accumulates a short decimal into an integer, counts fractional digits, uses a small precomputed powers-of-ten table, and falls back to a general scanner for problematic shapes. This is an example of common-case specialization, but it uses wrapping accumulation and its acceptance semantics need independent audit. GlyphJet content-order MVP often does not need a numeric value at all. Validate the existing grammar and skip the numerical conversion when it cannot change output or errors. If a new number parser is required, use checked accumulation and differential tests for signs, decimal points, long numbers, boundaries and invalid syntax.

The implementation includes operand balancing for malformed PDF compatibility. Do not adopt it for the MVP: it could change errors and extraction semantics. It has inline-image handling, but GlyphJet currently rejects BI; implementing new inline-image support is frozen. A fast skip must not transform BI rejection into success.

**Net adoption:** bounded offset-based operator/operand model, a classification table, reusable storage, compile-time operator metadata; avoid generic parser rewrites and compatibility behavior.

## 3.4 prasdud/blood-pdf [PR]

Pinned `ab72cea947e931129fae6b60a52c3c49869f4cf9`. `blood/src/extract.blood` 591–655 inspected in full for the parallel entry points. Sequential extraction parses once, collects pages, shares a font vector and map across pages. Parallel extraction computes contiguous page ranges, uses `std.tasks.for_n_bounded`, and each worker opens its own document view from immutable input bytes. Output parts are concatenated in page order. The source uses a serial threshold at fewer than eight pages.

Two critical problems: each worker repeats document parse/page collection; worker-side errors are converted into empty strings. GlyphJet cannot use the error-swallowing behavior. Preserve exact page failure and aggregate deterministic error semantics. The eight-page threshold is a local heuristic, not a benchmark-established crossover for GlyphJet. Sequential `extract_text` is also called after an initial parse on the small-document branch, resulting in potentially redundant parse in that entry path.

Other inspected source: `blood/src/streams.blood` has capacity hints for hex, LZW and filter handling; `blood/src/obj.blood` thin wrappers around official `pdf` arena. `blood/src/extract.blood` builds generic owned tokens and concatenates decoded content into a vector; do not adopt those if a span-based approach is already cheaper. Font code in earlier audit retains code lengths but uses lookup success for segmentation in some cases; not a safe substitute for current codespace semantics.

**Net adoption:** a cheap executable concurrency experiment using worker-private document state where Blood ownership prevents sharing; separate final prepared-page architecture only if profiling warrants it. Error propagation and global resource budgets are prerequisites.

## 3.5 aligunesv/bpdf [BP]

Pinned `1c0a93a3fcde2ca0390cefcc88264ee4c7c3151a`; the BloodBuilds bpdf listing was previously traced to this repository. Distinguish it from `sn41lz/bpdf`, a different implementation. Root MIT was inspected previously.

`src/parser.blood` 126–143 (`dict_find_view`, `dict_get_cloned`) explicitly separates borrowed access from cloning. Object-stream cache (`load_objstm`, 900–962) avoids repeated decompression, but eagerly parses members into owned values and copies cached values when returned. Official Blood's indexed compressed-object lookup is a better existing foundation. `src/text_extractor.blood` 30–60 uses range records for sequential mappings; 620–712 has range lookup/decoding with several pitfalls: numeric keys without code width, linear interval scan, per-lookup decoding and unsupported fallback to code values/UTF-16BE. Use range compression selectively; do not borrow those fallback semantics.

`src/deflate.blood` 46–95 uses an initial decoded-size hint roughly 4x compressed bytes capped by limit. It also has retry behavior including relaxed checksum handling. A size hint is an experimental capacity policy, not permission to disable checks or trust PDF `/Length` as decoded length. Existing GlyphJet strict decode must remain strict. `src/text_extractor.blood` 895–981 materializes generic tokens; `src/parser.blood` 1026–1097 copies decoded stream data; predictor code allocates intermediate storage. These are opportunities to beat bpdf, not mechanisms to copy wholesale.

**Reported benchmark:** upstream README described a compressed 50-page PDF, bpdf cold CLI median 6.63 ms, PDFium warm API 14.24 ms and cold Python CLI 83.03 ms, pdfminer.six warm 433.77 ms, pdfplumber warm 1233.98 ms; Apple Silicon/Blood 0.0.24. Reported only and non-equivalent runtime and output formats. Do not compare these to the 17.304 µs synthetic GlyphJet workload.

## 3.6 ngmisl/blood-pdf [NG]

Pinned `bbefcc2f95b53b32d939711b3e5b9c3a3b1f5318`. Reader stores document state and supports selected pages (`reader.blood` 33–68); `tokens.blood` 9–89 stores offsets or pooled decoded bytes rather than heap strings for every token; `page.blood` 116–141 tracks machine-level budgets; 493–502 uses a document-associated font shelf. Those designs are useful irrespective of license. Some fallback behavior uses a blank font when load fails; preserve GlyphJet explicit errors. The repo also includes OCR, which is excluded from this MVP.

Reported by upstream: 308 manuals in 16 s, R manual in 1.8 s vs Poppler 5.9 s, word agreement 99.9%, neighboring-word agreement 98.6%. These are reported comparisons, not independently measured gold or transferable speed promises.

The inspected custom license includes downstream restrictions; it is not standard MIT. This does not block research, benchmarking or learning. Independently specify mechanisms where code incorporation is incompatible with the distribution. Do not import code merely because GitHub is public. This is a distribution constraint, not a research filter.

## 3.7 Sangria — Nsttt/sangria [SG]

Pinned `c4540f2f70dba856cee36df2a34fb1b738177ea1`. It is a PDF renderer, not a matched text-extraction competitor, but its compression/container kernels are among the most interesting Blood-native optimization references.

`pkg/codec/flate_par.blood` verified comments and bodies: chunk size bounds 128 KiB–1536 KiB, max piece 12 MiB (cells use two bytes per symbol). `decode_chunk` (94–125) seeks a candidate DEFLATE block, initializes an unknown history window using marker values, decodes into cells, transitions to ordinary byte decoding after a marker-free window. `accept` (245–275) advances an ordered frontier and enforces output bound; `run_stage` (435 onward) maintains slots, job/hub channels and worker tasks. Observed `cut.workers > 0` uses an unusual width calculation; do not treat this code as an off-the-shelf tuned scheduler. `pkg/codec/flate_find.blood` computes a compact Kraft-weight table to filter candidate dynamic-Huffman headers and searches possible block boundaries; a header-shaped bit pattern alone is not proof of a true boundary.

`pkg/cos/spine.blood` source comments and function inventory verified: special deep page-tree traversal indexes compressed nodes by decreasing page counts; validates candidate node location against xref and last-kid relationships; falls back on ordinary traversal. Constants such as `SPINE_PAGES = 4096` are upstream heuristics, not GlyphJet requirements. This should be a late experiment only if a deep-page-tree corpus exposes a dominant serial reference-chain bottleneck.

`pkg/codec/flate_core.blood`, `flate_table.blood`, `flate_packed.blood`, `flate_stream.blood` and `pkg/cos/xref.blood` are identified supporting modules, not fully body-audited in this turn. Do not present their internal algorithms as verified beyond inspected sources. Section 7 contains an independent speculative decoder design and test plan.

## 3.8 sn41lz/bpdf [SB]

Pinned `129f267e6bd25d7dc4ad57ed47319ba352b1f557`. `src/content.blood` inventory confirms `State`, `Item`, `run`, `run_form`, `show_items`, `show`, `page_text`, `MAX_FORM_DEPTH`, `MAX_OPS`. The source header describes text and matrix interpretation and positioned spans. Those are useful future reference points, but the body-level performance audit is limited; do not infer zero-copy or allocation behavior from the inventory. The frozen MVP need not reconstruct spans or matrices. Use as a native comparison when an equivalent content-order text mode can be verified.

## 3.9 bloody-pdf-inspector [BI]

`bangedorrunt/bloody-pdf-inspector` pinned `90e76b642b2693df65ff9153d198a60be5e2b81a`. A substantial native Blood port with `src/content_stream.blood`, `src/extractor_pipeline.blood`, `src/fonts.blood`, `src/tounicode.blood`, `src/bidi.blood`, `src/bidi_tables.blood`, etc. Not all these files were body-audited; preserve them as future research leads rather than copying the structured pipeline.

Verified `src/content_stream.blood` 200–225: compares keyword bytes without allocating common keywords, dispatches length-based one-byte cases. 400–431: tokenizer builds `Vec<Op>` and operand vector, consumes recognized inline image and moves operand vector at each operator. It materializes the entire operation sequence, which is exactly what the GlyphJet streaming path should avoid. The useful idea is keyword interning/compact operator classification, not the owned operation graph. Several parse error paths break out rather than returning a GlyphJet-style error; do not inherit these semantics.

## 3.10 farookmohammed/blood-pdf [FM]

Pinned `196692ebabef060b422d423f1b291973e5a8c0b0` (commit says version 0.2.0). Large general PDF toolkit. `bloodpdf/src/content.blood` exposes `parse_content`, `next_op`, `inline_image`, `write_content`; public `Op` has owned `name` and `args`. Pull API is a useful interface concept; full generic parse/write representation is not appropriate for a minimal text hot loop. Tree confirms lexer, cmap, font, object, interpreter and layout modules, but no body-level throughput claim is made for these.

## 3.11 blooddoc and bloody-anydoc [BD, BA]

`IAmUnbounded/blooddoc` pinned `bac3dbaa1ae4303a57c39cf2e1b3d84fa14a3005`: earlier audit of `src/pdf_cmap.blood` identified `parse_tounicode_cmap`, `decode_utf16be_hex`, `glyph_name_to_str`, `lookup_code`, `decode_glyph_bytes`. Simple one/two-byte path; useful reference for mapping fixtures, not proof of faster extraction. Broad Office/MCP/LLM-oriented functionality is not MVP scope.

`bangedorrunt/bloody-anydoc` pinned `b3be62cda6c4d505a66d95c15f376407e2025d93`: inspected `src/formats/pdf.blood` 1–65 delegates to `pdf_inspector.process_pdf_mem`, maps errors and finalizes Markdown. It is an integration reference, not an independent PDF kernel or direct speed competitor. Do not double-count it as an independent extraction architecture.

The ecosystem directory `awesome-blood/awesome-blood` was inspected for PDF entries. Other rendering/editor/writer projects (weaver-pdf, tsurupdf-blood, ikurotime/blood-pdf, ilyasakin/bloodpdf, teseo-blood) were identified as leads, not deeply audited for hot paths. PDF generation projects are useful for fixtures rather than automatically speed donors. This dossier is a broad, focused sample, not a claim that every Blood PDF project has been exhaustively examined.

# 4. Non-Blood engines: deeper mechanisms and performance evidence

## 4.1 pdfboss (Rust) — important new baseline [BOSS]

Pinned `45db2b53c6f3b0a8bb438af28d397c16fef3afc1`. This is a from-scratch Rust engine. It publishes very strong results but its aggregate numbers combine page parallelism and best-of-three selection, so the first fair comparison must use equivalent output and matched workers.

**Verified source: `crates/pdfboss-text/src/extract.rs` 150–186**: `FontCache` is a mutex-protected map from indirect `ObjRef` to shared immutable font. Direct dictionaries lack indirect identity and are not cached in this layer. Concurrent workers may load the same font twice; first insertion wins. This avoids a lock in every glyph but can duplicate work on initial cache misses.

**1024–1119:** frame-local name cache, walk-local font map, optional shared font cache. Resource lookup respects a chain; shared lookup occurs for indirect font references before resolving the dictionary. A fallback font can be returned when resolution fails. GlyphJet should retain its own scope and strict error semantics. Proposed design: scoped binding -> document-local immutable decoder; for parallel use, prepare shared decoders or use single-flight construction only if thread-safe and measured; no per-glyph mutex. A simple local map is cheaper than a shared concurrent map in a one-worker run.

**370–434:** trait-based compile-time specialization for whether the extraction walk reads marked-content IDs. Content-order ignores MCID collection; structured mode records them. General lesson: move output-mode decisions outside hot loops when equivalence is established. Do not skip currently supported semantic behavior. Future mode specialization should share the same decoder and traversal.

**`crates/pdfboss-core/src/content.rs` 237–335:** `ContentOps::next_op` yields one operator with source range and keeps a resumable position, so no full operator vector is required. `ContentOps::at` resumes at an operator boundary; the stack is empty there. Still allocates owned operand objects and hex strings on some paths. This is not the theoretical minimum. GlyphJet can use a specialized scanner emitting simple spans and a resumable frame. Validate suspension/resumption at exact operator boundaries, not arbitrary bytes.

**Published numbers:** author's [benchmark page](https://pdfboss.dev/benchmarks) and README report 10,312 pages/s vs PyMuPDF 435 and PDF Oxide 284 on a 40-file mixed corpus, and 397,000 pages/s opening vs PDF Oxide 171,000. The cited README describes best-of-three results on M3 Pro and later comparisons on other hardware. Other README versions note parallel extraction widened the advantage. These are not independent results or proof of same coverage/format/worker count. Add pdfboss to the first competitive baseline set; record its exact text mode, worker configuration and failure policy. Do not reuse marketing ratios.

## 4.2 flashpdf (Rust) [FLASH]

Pinned `306efc3941dcfe0ee1c35e9f3d74af9f90fd916d`. `crates/flashpdf-core/src/parser/content_stream.rs` 320–392: streaming interpreter reuses `SmallVec<[Operand;8]>`, keeps a byte cursor, passes borrowed operator slices, clears operands after execution, treats BI as special binary syntax. Some string operands still allocate and its inline-image boundary heuristic is not sufficient for every PDF. GlyphJet can preserve its existing narrower BI rejection rather than add new feature behavior. It can use a small bounded operand storage strategy without requiring a SmallVec library.

`crates/flashpdf-core/src/extract.rs` 158–251: page refs, memory-mapped data, page batches with `par_iter`; recovery path may return an empty document; individual page errors may be represented as empty/default PageResult. It uses unsafe lifetime conversion for mmap; do not reproduce this in Blood. 261–296: file-level parallelism for batches of at least eight paths, sequential processing plus prefetch thread for smaller sets. The threshold and thread-per-prefetch model need measurement. GlyphJet should have a single scheduler and bounded prefetch; avoid nested page/file pools and empty-page error masking.

Published full benchmark of 165 PyMuPDF regression PDFs includes scans/encryption/layout cases; results use independent subprocesses and best-of-two. Some timing advantage is useful to investigate, but compare fresh native parse separately from Python startup. See [full benchmark](https://github.com/justcodew/flashpdf/blob/main/docs/BENCHMARK_FULL.md). Research shows flashpdf is a relevant benchmark candidate, not that its Rust code is inherently faster than GlyphJet.

## 4.3 PDF Oxide (Rust) [OX]

Current inspected commit `830f0e36f0e69e3cd7c7c844b2e0e2c4ba8aedde`; prior deeper font/RTL audit `7c562c35e108efa33f80b91904c47da83fb12dd0`. `src/extractors/text.rs` inventory and field declarations verified at new pin: cached current font (2347, 3773), lazy pending font references (3492), TJ prepass memo keyed by font (3507), processed XObject map (3548), cached XObject references (3563), thread-local scratch region (3366), `replay_cached_form_spans` (4165), `select_font` (5409). These are concrete indications of a mature caching design; bodies of every new symbol were not fully inspected. Earlier audit established `src/fonts/cmap.rs` range compression and lazy map/cache candidates, `src/model/text.rs` intrinsic vs rendered advance, geometric RTL in `src/text/bidi.rs`. Those correctness enhancements remain frozen, but the implementation must not preclude them.

Important optimization idea: **current font pointer/index updated on Tf, not a map lookup on every Tj**. GlyphJet already has `active_font`; the opportunity is to compile the selected decoder's dispatch and make hot lookup cheaper. Don't create another font-name map in the glyph loop. Form-span replay in Oxide is a future design reference; GlyphJet should first cache decoded bytes, not output spans that may depend on invocation state.

Current docs.rs package report (0.3.82): on 115 matched veraPDF documents where four libraries return text, median 0.94 ms for PDF Oxide and 1.08 ms for PyMuPDF, approximately parity by paired median ratio; author notes long plain-text workloads may favor MuPDF (reported 700-page example 1.0 s vs 2.4 s) because Oxide does more layout work. Old docs cite 0.8 ms mean on a larger synthetic-heavy corpus. Do not conflate old and new figures; use matched current modes and full failure accounting. See [current package docs](https://docs.rs/crate/pdf_oxide/latest) and [benchmark equivalence discussion #153](https://github.com/yfedoseev/pdf_oxide/issues/153).

## 4.4 Firecrawl PDF-inspector (Rust) [FI]

Pinned `d64f731f0ef9dde41efae013a6968fc05e0b72cd`. `src/extractor/content_decode.rs` 10–88 verified. It caps content bytes (64 MiB per page/Form in that implementation) and operations (1 million), first scans without allocating operation objects, then calls lopdf content decoding only if within cap. Why: a dense stream of short `q Q` pairs can cause an enormous materialized operation vector. The two-pass approach is a safeguard for a materializing parser. GlyphJet already streams tokens and has cumulative limits; a safe fused single traversal is preferable to adding an unconditional duplicate scan. Retain cap semantics and test a million short operations in an isolated fixture at appropriate configurable limits.

Prior source audit: `src/extractor/content_stream.rs` native text, `src/extractor/word_gaps.rs` pending word gaps and spacing evidence, `src/tounicode.rs` mapping recovery, `src/bidi.rs` inverse order. These are valuable future correctness references, not reasons to expand HyperSpeed's timed output. README publishes a paired, five-run native no-OCR structured benchmark and evaluator artifacts. Its Markdown/layout output is not directly comparable to raw content order.

## 4.5 MuPDF (C) [MU]

Pinned `1b9ef91b24967728757241d0b4ff613c13baafc2`. Verified `source/fitz/util.c` 299–333: `fz_new_stext_page_from_page_with_cookie` creates a structured text page and text device, runs page contents through that device, closes/drops it and returns structured text. It does not need to rasterize the page merely to extract text. This is a useful architectural distinction: one interpreter with an extraction sink, rather than render to image or build an expensive graphics representation. The structured text page is more work than the existing GlyphJet raw output. Do not compare image extraction, RAWDICT or render modes to bare content order. Source is AGPL/commercial; conceptual learning is useful independently of copy policy.

Use PyMuPDF `get_text("text", sort=False)` as an initial practical baseline, verify flags and actual extraction order/line separators; a native MuPDF adapter may better isolate binding overhead. Benchmark text page creation + text output for fresh page extraction. If reusing a TextPage, label it as prepared-text or cached extraction. Do not claim an identical content-order contract simply because sort is false.

## 4.6 Hayro (Rust) [HY]

Current tree pinned `8a3c81917a93f66e9e7ba53ccee24dc533d70a04`, earlier body-level semantic audit `2365abf9c37044df9a178d855a19e58e6f91ba30`. Project README describes a read-only syntax layer that avoids allocations needed by editable object models. This is a key design distinction for GlyphJet, not evidence of exact performance on our workload. Current tree identifies `hayro-syntax/src/object/{dict,stream,string}.rs`, `xref.rs`, `hayro-interpret/src/interpret/{text,stack,state}.rs`. Earlier detailed CMap/CID audit verified range lookup, width and text operations. A public issue (#1345) notes whole input memory is still required in the discussed revision; do not claim selective network I/O support. Use borrowed local bytes and lazy object resolution; no need for remote fetching. Compare Hayro only where an actual equivalent extraction adapter is available.

## 4.7 pdf4rag (Rust/PDFium) [RAG]

Official docs.rs 0.5.2 describe contiguous page ranges processed with one PDFium instance per worker subprocess, persistent batch worker loop and avoiding writing then rereading assembled Markdown. Its published 10,000-page stress case reports 1.255 s native single-core and 0.472 s for a four-worker binding run in author benchmarks; modes and interfaces differ, so these are not paired speedups for GlyphJet. The transferable concepts are persistent workers, bounded batches, process isolation where necessary, and return the output already materialized rather than write/read it. Its PDFium dependency, network model features and structured extraction are outside the runtime contract. Treat as throughput and memory competitor, not a raw text-only baseline unless an equivalent mode is demonstrated. Source-level audit here is documentation-level, not verified Rust bodies.

## 4.8 PDFium, Poppler, qpdf and other references

PDFium and Poppler are essential external baselines. Use pypdfium2 or a native PDFium text adapter; check whether text extraction exposes raw internal order, inserted line breaks, hidden text handling and UTF-16 conversion. Poppler `pdftotext -raw` is a useful content-order-ish CLI reference; `-layout` is a different workload. Use documented modes and verify actual outputs. MuPDF/PDFium/Poppler should remain development-only. qpdf/pikepdf validate container structure and malformed fixtures, not universal text truth. pdfplumber and pypdf make useful correctness and ecosystem comparisons but should not be the only speed targets. No PDFium/Poppler implementation bodies were independently inspected in this turn; no unsupported internal mechanism is attributed to them.

## 4.9 Transfer matrix

| Mechanism | Independent supporting implementations | GlyphJet decision |
|---|---|---|
| Document font cache | pdfblood, ngmisl, prasdud, pdfboss, PDF Oxide | H01 now |
| Scoped active binding | pdfblood, pdfboss, GlyphJet existing | Retain, avoid repeated resolution |
| Pull streaming operator reader | RockITFuel, flashpdf, pdfboss, official Blood | H05 compact dispatch, not generic AST |
| Pooled span operands | RockITFuel, ngmisl, GlyphJet existing | H02 borrow plain literals |
| Strict reusable inflate | official Blood | H03/H07 before new kernels |
| Decoded Form cache | pdfblood, PDF Oxide adjacent reference | H07 cache bytes, not output |
| Compile-time mode specialization | pdfboss | Specialize supported decoder; defer new modes |
| Bounded operation scanning | PDF-inspector, GlyphJet existing | Charge existing budgets inline |
| Adaptive page/file batches | prasdud, flashpdf, pdf4rag | H09 with global limits |
| Parallel single-stream inflate | Sangria, Rapidgzip research | H12 experimental late only |
| Read-only object model | Hayro, official Blood | Keep container, profile before replacing |

# 5. Target architecture and invariants for the performance-only MVP

## 5.1 Layer boundaries

The performance architecture should preserve one canonical path. The following is an independent design, not a Blood API declaration.

```text
extract_text(input)                     fresh parse, existing result contract
    DocumentContext(input)              immutable input, document-local PDF arena
      page plan                         existing page order and resource identities
      font decoder store                stable document-local decoder handles
      scoped binding cache              scope + decoded name -> decoder handle
      optional decoded stream cache     verified decoded bytes, bounded retention
      work ledger                       logical traversal + actual memory/work
    WorkerScratch                       reuse capacity, no references escape reset
      text decode scratch
      inflate state / output slots
      TJ staging and scanner workspace
    for page in page order:
      reset active font and page-local state
      walk page content and Form invocations
      append mapped UTF-8 to output
      append exact existing page delimiter
    return owned output
```

A future `ReusableContext` may retain allocation capacity across fresh documents. It must reset document IDs, caches, errors, counters and document-specific references. A context that caches a parsed document is a separate workload. No persistent result cache is required for HyperSpeed.

### Proposed lifetime tiers

| Tier | Contents | Release/reset |
|---|---|---|
| Input | Raw PDF bytes | Until all parsing and returned borrowed references complete |
| Document | Arena, xref, object cache, compiled fonts, scoped bindings, decoded cache | End of document |
| Page | Current font, scanner state, invocation frames and local counters | End of page, not entire font store |
| Frame | Resume cursor, effective resources, active font backup, stream handle | After child returns |
| Operand | Borrowed slice or decoded scratch bytes | End of show operation |
| Output | Owned UTF-8, no scratch pointers | Caller release |

**Blood-specific trap:** `doc.arena.pool()` and `doc.objstm_pool.view_of()` can expose storage that grows when other objects are resolved. A slice of a mutable arena pool must not survive a potentially reallocating operation just because the PDF is logically immutable. Raw input bytes are stable if the input owner is retained. For pool-backed streams, use stable owned storage or re-acquire views through validated handles; respect actual borrowing constraints. Similarly, a recursive Form cannot overwrite its parent's decoded stream in a single worker buffer.

## 5.2 Distinguish logical work from physical work

An optimization may reduce physical decompression without reducing what the document logically asks the parser to process. Maintain two concepts:

```text
logical_content_bytes  = sum(decoded stream length per required traversal)
physical_decode_bytes  = sum(bytes actually decompressed/copied)
logical_form_calls     = every invocation including cache hits
physical_cache_bytes   = capacity retained by decoded stream entries
logical_tokens         = original semantic token/work units
```

Existing logical limits are acceptance semantics. A cached stream still consumes logical bytes and Form calls. A specialized loop must charge equivalent token/work units. A parallel worker cannot receive a full independent document budget. Count physical memory by actual capacity, not only logical length, so pathological oversized buffers cannot accumulate invisibly.

Example checked budget operation:

```text
charge(counter, amount, maximum):
    if counter > maximum or amount > maximum - counter:
        return original_limit_error
    counter += amount
```

No wraparound, no subtraction before checking the current counter, no `min` that silently turns failure into success. Preserve error types, relevant source offsets, malformed destination evidence and documented ordering of errors. Where error precedence is genuinely unspecified, establish a stable policy via independent fixtures before changing it.

# 6. Detailed optimization designs

Each experiment is self-contained. All snippets in this section are **original pseudocode**, not verified Blood syntax. Keep a reference implementation or baseline binary for differential testing. The real local source is the authority. For each experiment: profile, implement the smallest equivalent specialization, run all gates, collect paired timing, accept/revert, and proceed to the next bottleneck. The H-series is an initial queue; after H14, resume the same evidence loop with newly discovered bottlenecks rather than treating the docket as the finish line.

## H00 — Make performance observable before changing behavior

**Hypothesis:** coarse stage timing plus deterministic counters will show which source-confirmed waste dominates. Avoid per-glyph timers. Add an opt-in instrumentation build or an extraction stats API outside the ordinary hot path. Suggested stage counters:

```text
Stats:
    parse_doc_calls, page_collect_calls
    object_resolutions, font_binding_hits, font_binding_misses
    font_compiles, cmap_entries_compiled, cmap_pool_bytes
    raw_stream_bytes, decoded_bytes, physical_decode_calls
    borrowed_streams, decoded_cache_hits, decoded_cache_bytes
    text_show_calls, raw_literal_hits, escaped_calls, hex_calls
    source_codes, output_bytes, token_count, form_invocations
    scratch_grows, output_grows, maximum_scratch_capacity
    error_kind, error_offset, pages_completed
```

Instrument only meaningful transitions; sample allocation-heavy sites or use native allocation metrics rather than introduce an accounting heap object for each character. Measure overhead of instrumentation itself. Timing inclusive/exclusive attribution must avoid double-counting recursive Forms: stage timers for parse/collect/decode/map/scan can use monotonic scopes; nested timing needs either exclusive accounting or explicitly inclusive totals. Counters should be exact and tests should verify their logical interpretation. `std.perf.Bencher` is already integrated; no new framework is needed.

For a 100-page shared font fixture, assert compile count and actual decode count in an untimed stats run. For a one-page 1,000-code fixture, determine whether scanner, mapping, allocation or container dominates before selecting advanced SIMD. Save baseline binary, source SHA, build command, test counts, raw JSON and output digests locally. `old` and `new` must use equal benchmark settings.

## H01 — Document-wide immutable font store

**Observed:** `extract_text_with_content_limit` clears font cache per page. `FontCacheEntry` currently mixes scoped name binding and owned decoder. Related implementations independently use separate font identities and bindings (PB/NG/PR/BOSS).

Proposed minimal change first: keep current scoped cache across pages if lifetime is valid and preserve active-font reset. Measure this alone; it reuses identical resource scopes but does not deduplicate two different scopes referencing the same font. Then implement two-level cache only if additional benefit is visible. Refactor `load_font_decoder` to separate resolution and compilation:

```text
resolve_font_binding(doc, scope, source_name_span):
    if scope_binding_cache.lookup(scope, decoded_name) exists:
        return decoder_handle
    resource_dict = resolve_checked(scope)
    font_category = resolve_checked(resource_dict.Font)
    font_value = lookup_decoded_name(font_category, source_name_span)
    resolved_font = resolve_checked(font_value)
    if font_value has stable indirect identity and is valid:
        key = (document_identity, resolved_object_identity, generation/revision as required)
    else:
        key = stable_arena_handle_if_proven or uncached_direct_font
    decoder = font_store.get(key)
    if decoder is absent:
        decoder = compile_existing_font_decoder(resolved_font)
        charge actual decoder memory; publish only after successful compilation
    remember(scope, decoded_name, decoder_handle) within budget
    return decoder_handle
```

Use exact equality for names and identities; a hash is an index, not equality. Avoid constructing a fresh heap key on every hit: compare encoded/decoded spans using existing `decoded_name_eq`, with a small inline representation or interned names if measurements justify it. Map the small common font count using a short linear list or small direct table before using a general hash map. Track binding and decoder budgets separately. Existing max cache limits may have been per page due to reset; make a bounded document cache without changing valid per-page behavior into failures. Evict unused entries only at safe boundaries. Use handles with generations or stable slots; never evict an active decoder or one saved by a nested Form. On pressure, drop cold bindings or evict between pages; if necessary fall back to the existing per-page cache behavior, preserving prior supported workloads. Retain existing font-cache error semantics for oversized maps, malformed CMaps and Form-depth restrictions.

**Tests:** one font referenced by 100 pages; same object from two separate resource dictionaries; same `F1` name mapped to different fonts in nested Forms; escaped PDF name `/F#31`; different ToUnicode maps with identical BaseFont; direct font dict; object generation/dangling references; eviction pressure with a saved active decoder; error on unsupported font must not be cached as an apparently valid decoder. Confirm exact output, `font_compiles`, allocations, compile time, peak/retained capacity. If 100 pages share one valid font, a document-level store should compile it once under non-evicting capacity; this is a target invariant, not a universal expectation.

## H02 — Eliminate temporary string allocation per text-show operand

**Observed:** scanner locates literal and hex spans; `append_text_token` always creates a fresh `Bytes`. PB/NG/RK/official Blood demonstrate pooled or borrowed spans. Existing literal decoder copies bytes unchanged except backslash handling. Therefore, a validated closed literal with no backslash is a strong borrow candidate, subject to exact existing semantics.

Option A: scanner records `needs_decode` or `has_escape` while already walking the literal. Avoid a second scan solely to determine whether borrowing is safe. Preserve nested-parenthesis scanning and existing raw newline behavior. A future correctness fix to PDF newline normalization must be separate and explicit; do not bundle behavior changes into this optimization.

```text
read_literal_token(stream, start):
    depth = 1; escaped = false; cursor = start
    while cursor < stream.len:
        b = stream[cursor]
        if b == '\\':
            escaped = true
            advance over escape using existing scanner semantics
        else if b == '(':
            depth += 1; cursor += 1
        else if b == ')':
            depth -= 1
            if depth == 0: return span(start, cursor, closed=true, escaped)
            cursor += 1
        else: cursor += 1
    return span(start, stream.len, closed=false, escaped)
```

```text
append_show(stream, token, decoder, scratch, out):
    if !token.closed: return original_malformed_string_error(token.start)
    if token.kind == LITERAL and !token.has_escape:
        raw = stream[token.start : token.end]   # no allocation
        return append_existing_decoder(decoder, raw, token.start, out)
    scratch.text.clear()                       # reset logical length only
    decode_text_string_using_original_rules(stream, token, scratch.text)
    return append_existing_decoder(decoder, scratch.text.view, token.start, out)
```

Use worker-local operand scratch; the recursive interpreter must not call another show while a live view is needed. Output must be owned, not a view into scratch. Release exceptionally large retained scratch between documents or when budget requires. Do not combine this with a new hex algorithm in the first patch: isolate reuse benefit. Compare scanner flag vs one `find_byte` check; use Blood's existing `std.bytes.find_byte` if actual API supports it. Tiny strings may favor a simpler branch.

**Tests:** empty and nested literal; escaped parenthesis and backslash; octal escapes 1–3 digits; escaped CR/LF/CRLF; unknown escape; unterminated literal; literal with operator-looking bytes; hex with whitespace/odd digit/invalid digit; high-byte rejection; multibyte source codes; multi-scalar mappings. For TJ with many strings, verify scratch grows boundedly and does not accumulate prior text.

## H03 — Borrow unfiltered streams; reuse strict decoder scratch

**Observed:** public Blood `decode_stream_with_dict` copies raw bytes if no Filter or empty filter array. Private `decode_stream_fast` already has borrow-mode semantics and reusable inflate state. First profile how much time/bytes are spent in raw copies. Distinguish content, font/CMap and object streams; the latter may already have optimized internal handling.

```text
open_content_stream(doc, id, remaining_budget):
    stream = resolve_and_validate(id)
    raw = validated_span(stream.source, stream.offset, stream.length)
    limit = min(remaining_budget, existing_per_stream_limit)
    filter = inspect_filter_with_original_semantics(stream.dictionary)
    if no_filter_or_empty_array and raw.length <= limit:
        if raw.source_is_stable_across_nested_resolution:
            return BorrowedStable(raw)
        return OwnedStable(copy(raw))  # conservative fallback
    if simple_flate and compatible_parameters and scratch_available:
        return decode_strict_into_frame_slot(raw, dictionary, limit)
    return original_general_decoder(raw, dictionary, limit)
```

This is a proposed split, not an official function. Never let a limit failure fall through to an unconstrained path. A stream with indirect or malformed Filter/DecodeParms must behave exactly as baseline. Preserve original `FlateDecode`/`Fl`, filter arrays, predictor semantics, tail validation, checksum, unsupported error. Retain one immutable decoded slot for each active parent frame, or retain an owned parent stream and use a separate child slot. Reuse capacity only once the frame is popped. For small maps and content streams, the allocation reduction may matter more than DEFLATE speed. A scoped adapter can use a preallocated `Vec` if actual Blood ownership supports passing it into existing inflate. Avoid mixing vendor source updates into unrelated experiments.

**Tests:** raw main input and pool-backed content; no Filter, empty Filter array, one named filter, supported chain; predictor cases already supported; valid tail and bad checksum/trailing garbage; exact decoded limit, one above; nested Form that forces arena/object pool growth; parent resumes after child; cached versus uncached error and output equality.

## H04 — Compile CMap precedence once, reduce compilation allocations

**Observed:** `exact_entry` and `cid_for` binary search to first duplicate then scan to last; sorting uses `(code, order)`. Existing last-wins behavior includes malformed entries. The mapping pool already exists. `add_bfchar` creates a new temporary `Vec<u8>` then copies it to the UTF-8 pool. `bfrange` allocates a source vector per code. These are source-confirmed repeated operations.

### H04a. Duplicate compaction

```text
sort entries by (code.length, code.value, original_order)  # use actual Code.less
write = 0; read = 0
while read < entries.len:
    end = read + 1
    while end < entries.len and entries[end].code == entries[read].code:
        end += 1
    entries[write] = entries[end-1]   # preserve actual last-entry policy
    write += 1
    read = end
truncate entries to write
```

Use the actual `Code.less` ordering, not blindly change it to tuple order above; keys must compare consistently. Do not discard malformed source statistics, diagnostics or order evidence required by APIs. If `storage_bytes()` or limits depend on original input counts/pool size, retain logical counts independently. Duplicate compaction need not compact the UTF-8 pool initially; dead pool bytes may be cheaper than rebuilding the entire pool. A second experiment can compact referenced payloads if memory measurements warrant it. For CID maps preserve final mapping including any special notdef behavior in actual current version. Then binary search can return one exact record without duplicate loop. A simpler optimization is upper-bound lookup to last duplicate without compaction; benchmark it as well.

### H04b. Decode directly into a pooled destination

```text
append_bfchar(map, packed_code, dest, raw_evidence, valid):
    enforce original entry and destination limits
    mark = map.utf8.length
    if valid and utf16be_append_checked(dest, map.utf8, pool_limit) succeeds:
        publish entry(code, mark, map.utf8.length - mark, Text)
    else:
        map.utf8.truncate(mark)
        preserve malformed_count and raw_evidence exactly as baseline
        publish Malformed entry referencing raw pool
```

A pool overflow is a limit error, not a malformed mapping; distinguish them. Preserve baseline error precedence if malformed UTF-16 is encountered after a valid prefix. Pre-validation plus one append pass may be simpler than rollback; benchmark both. UTF-16 code units must reject lone surrogates and odd bytes in the same way baseline does. Code point >0x10FFFF or invalid pair must not leak a partial UTF-8 prefix. Empty destination semantics preserved. Direct decoder may append valid UTF-8 scalars using existing helpers; no new Unicode normalization.

### H04c. Packed source keys for ranges

Existing `bfrange` loops through a bounded range and `encode_code` allocates bytes per entry. A helper accepting `Code { value, length }` directly avoids that source allocation. Keep a single mutable big-endian destination buffer for sequential increment, and preserve destination overflow/malformed rules. The same packed-code helper can serve bfchar and explicit destination arrays once parsed. Bounds check `high-low+1` in widened arithmetic and keep original expanded logical entry limit.

### H04d. Optional interval compression

Only if compilation/large maps remain dominant. Split explicit and sequential ranges; record width, start/end, destination seed and order. `bfrange` increments a **byte string** in big-endian order, not a Unicode scalar. A general interval might cross surrogate boundaries, create invalid UTF-16, carry across multiple units or overflow. Simple fast intervals may be restricted to proven single-unit valid scalar subranges with no malformed transitions; all other intervals use existing expanded records or validated on-demand computation. Overlaps require last-wins precedence with explicit entries, so interval lookup must compare order or compile disjoint segments. Use a sweep or bounded split algorithm, not unbounded pairwise overlap processing. Preserve expanded logical work budget even if compressed storage is small.

**Tests:** duplicates valid->valid, valid->malformed, malformed->valid; width collision `01` vs `0001`; range overlaps with bfchar; sequential increment near D7FF/E000, surrogate pairs and multi-unit destinations; empty destination; very large range cap; malformed evidence exact bytes; repeat random differential on old/new map status and pool output. Benchmark CMap build separately on 1, 16, 256, 4,096 and larger supported entries; sorted vs random input and duplicate-heavy maps. End-to-end many-font PDFs are the real gate.

## H05 — Specialized fixed-width decoding and adaptive lookup

**Observed:** Identity-H/V path already bypasses generic codespace loop; a previous generic unification was measurably slower on the synthetic fixture. Keep it. Existing hot path decodes code via `cid_map.next_code`, tests CID mapping and then calls Unicode pool append. For ordinary Identity width two, membership validation is simple width equality; for explicit Encoding map, it remains mandatory.

Proposed compile-time representation of decoder plan:

```text
DecoderPlan:
  kind = ASCII_SUPPORTED | FIXED_1 | IDENTITY_2 | FIXED_N | MIXED
  width, allowed_codespace_ranges
  unicode_index, cid_membership_index
  optional combined_index
```

Dispatch once per operand, not every code, where possible. For a fixed-two-byte Identity map, verify even-length input and per-code semantics; preserve error precedence if an earlier unmapped/malformed code should win over an odd final byte. Do not pre-reject an odd trailing byte before evaluating prior code if baseline reports the first earlier failure. Read big-endian 16-bit code via two bounded bytes, using real compiler-supported idioms. Inline only after checking assembly/profile.

```text
for each complete code in input using fixed-width cursor:
    key = (2, big_endian_u16)
    # Identity CID validation implicit only under proven identity_width==2
    e = unicode_lookup(key)
    if missing/malformed: return original_error
    append_checked(pool[e.offset:e.offset+e.length])
if trailing bytes: return original_unmapped_error
```

### Adaptive table experiment

| Representation | Approximate metadata (illustrative, excluding pool/flags) | When to test |
|---|---:|---|
| Linear small records | N × record size | 1–8 mappings; branch/call overhead dominates |
| Sorted sparse | N × record size | Sparse subsets, cheap build |
| Direct one-byte index | 256 × 4 = 1 KiB | Dense simple map, or frequent hot single-byte |
| Dense two-byte index | 65536 × 4 = 256 KiB | High density / high reuse; initialization cost significant |
| Two-level index | 256 × 4 + occupied_pages × 256 × 4 | Sparse but clustered two-byte maps |
| Disjoint intervals | interval_count × interval size | Large sequential maps, complexity justified |

`u32` is an illustrative entry reference; reserve sentinel values safely, bound pool sizes, verify actual struct alignment. Direct index should hold record ID, not duplicate all Unicode bytes. Keep malformed/missing status distinct. A map may have mixed widths with equal numerical values; never dispatch it through a single dense value-only table. Measure build cost and memory, not just lookup nanoseconds. Select representation based on occupancy and actual hit workload; no fixed threshold without crossover evidence. Avoid allocating a 256 KiB dense table for the single-entry benchmark. An exact one-entry specialization can compare packed key directly, while preserving missing/malformed status. It must be general for all one-entry maps, not hardcoded to the benchmark code.

### Combined membership

Explicit CID validity and Unicode lookup can be compiled into one table only when each entry has been checked against the exact current Encoding map. Store status that distinguishes absent CID, missing Unicode and malformed Unicode. Keep code segmentation separate from membership. An unmapped code must never cause decoder to consume a different width. Preserve logical mapping domains for future GID/font recovery; do not infer CID=Unicode.

### Output-copy specialization

If a validated run uses repeated fixed-width codes with same mapped payload, benchmark batching identical payload appends vs normal loop. No assumptions about run repetition in production; guard exact equality, preserve limits and errors at the first offending code. For a run with fixed known output length, reserve once using checked multiplication, without changing first-error semantics. This is an optional late microkernel, not a fixture-specific shortcut.

## H06 — Bulk ASCII validation and compact operator dispatch

Current `append_ascii_bytes` loops with a length cap and high-byte test per byte. Bulk operation may reduce loop overhead; preserve first error semantics. If output remaining capacity is `r`, baseline checks capacity before byte validity. Scan at most `min(raw.len,r)` for first high byte. If high byte exists within that prefix, return original NonAsciiText offset (`out.len()+index`, with checked addition). If none and raw.len > r, return limit error. If all valid, append the whole slice. If output state is observable on failure, retain the accepted prefix exactly; otherwise the public Result may discard it, but verify no side effects depend on it.

```text
remaining = MAX_TEXT - out.length  # check out.length first
n = min(remaining, raw.length)
first_bad = first_byte_with_high_bit(raw[0:n])
if first_bad exists: fail NonAsciiText(base_output_offset + first_bad)
if n != raw.length: fail original_output_limit
out.append(raw)
```

Compare scalar loop, word-at-a-time high-bit mask, and supported SIMD. For SWAR, `word & 0x8080808080808080` tests high-bit presence in eight bytes, then find the first offending byte with a bounded scalar scan to preserve exact offset. Use safe unaligned loads and a scalar tail; no overread beyond actual buffer. Avoid adding this check to mapped UTF-8 output where high bits are legitimate.

### Compact operator classification

Current scanner returns generic Word; interpreter compares repeatedly against `BT`, `ET`, `Tj`, `TJ`, `Tf`, `Do`, `BI`, quote operators. Classify the exact complete token once. Packed two-byte tags are simple and portable if built from individual bytes; no native-endian dependency.

```text
classify(word):
    if length == 1: dispatch exact quote operators or Other
    if length == 2:
        tag = (word[0] << 8) | word[1]
        match tag: BT, ET, Tf, Tj, TJ, Do, BI, Other
    else: Other
```

Do not accept prefixes (`TJunk` is not TJ). Do not identify operators inside names, comments, strings, arrays or inline image payloads. Keep current parser state machine and exact pending-operand behavior unless a separate correctness fix is justified. Avoid refactoring to a full generic object parser merely for dispatch.

### Transactional TJ path

Official Blood stages small plain TJ arrays. GlyphJet can reduce array-token allocation while keeping its stricter nested/unterminated checks. Two candidate designs:

1. Reuse existing `array_strings` vector capacity in a frame-local scratch, no semantic changes; simple and safe.
2. For a bounded plain TJ array, scan and stage source spans (inline fixed-capacity storage with measured spill threshold), validate closing bracket and exact following TJ, then invoke existing decode. If shape outside specialization, restart original parser at unchanged cursor/state. Do not consume budget twice on fallback; speculative physical work may need separate accounting. Do not emit text before grammar validation. This avoids nested array data-loss regression. If staging decoded output, roll back on failure and preserve first error selection. Source bytes and token counters must match original accounting.

Test empty arrays, numbers, mixed literal/hex, comments, escapes, very many strings, nested arrays, unterminated arrays, wrong operator after `]`, `]` outside array, invalid mapping in later element, missing active font, output caps and delimiter-like bytes. Keep existing scope rather than invent new TJ spacing behavior.

## H07 — Bounded Form/stream cache and reusable frame storage

**Observed:** every current `extract_content_object` decodes through generic API; Form recursion already handles cycle and depth checks and saves active font. PB and BOSS show separate decoded storage / iterative frames. Improve only after H01–H06 are measured.

Cache candidate key = stable resolved stream identity in current doc (generation/revision semantics as required); value = validated decoded bytes, actual decoded length, retained capacity, decode-validation status. Do not key only by name. Cache only successful decode with existing filter semantics. Do not cache final text, which may depend on active font, effective resource scope and future state. Preserve every required invocation, cycle check and depth/invocation counter before cache use. A hit still checks remaining logical decoded content limit against entry length.

```text
enter_form(id, parent_scope, state):
    check cycle/depth/invocation using existing semantics
    charge one logical invocation
    resolved = resolve_form_and_effective_resources(id, parent_scope)
    bytes = get_validated_stream_bytes(resolved.id)  # borrowed or cached/owned
    charge logical_content_bytes(bytes.length)
    save active_font, resume_cursor, effective_scope
    push frame referencing stable bytes
    execute required content; no output dedup
    pop frame, restore active_font as baseline
```

Policies to compare: no cache, cache on first successful decode, bounded second-access admission, size/cost-based admission. Count metadata and retained capacity; use deterministic eviction outside active frames, avoid moving live buffers. If refcounts/ownership become complex, start with document-wide cache of only small repeated Flate Forms, never evict active ones, fall back when full. `doc.kept` in pdfblood copies cached data into another destination; a stable direct view would avoid that cost but must pass Blood lifetime tests. CMap/font reuse should often remove need for a separate CMap stream cache. On raw input, borrow rather than retain a duplicate. On compressed object streams, official parser may already cache; instrument before adding duplicate storage.

**Tests:** one shared Form invoked 1/10/100/1000 times; same Form in distinct resource scopes; nested Form; repeated Form with inherited current decoder; cycle and depth limit; cache eviction while parent alive; exact logical decoded cap exceeded on cache hit; huge unique stream should not remain pinned; corrupt stream should fail, not become cached success. Compare decoded calls, retained memory, total time and output multiplicity.

## H08 — Output buffers, arenas and cold/warm API

Do not blindly reserve `input_size` or `decoded_size`: small compressed PDF may expand greatly; image-heavy PDF may output almost no text. Measure a few capped output-capacity hints: fixed small initial capacity, estimate from decoded text bytes when available, existing growth policy. Reserve with checked arithmetic against output cap. `std.bytes.Bytes` is existing output type; verify actual reserve/reset APIs. If returning owned output, move its buffer rather than duplicate it. For repeated parsing, reusable context can retain parser/scratch capacity (not result), but output must be fresh or explicitly caller-owned. Measure both fresh `extract_text` and reusable scratch separately; do not replace historical benchmark with cheaper API.

Allocation budget experiment: identify each of the 41 reported allocations using native counters or profiler; categorize arena/xref/pages, font maps, scratch, strings, output. Eliminate temporaries first. If `pdf.parse_doc` already has reusable allocation context, inspect actual API; if unavailable, consider explicit narrow upstream extension only after current allocations are attributed. Arena grouping can reduce allocation overhead and pointer chasing; it cannot make persistent output reference memory that is reset. Cap retained context size after extreme input; run small-large-small sequence and confirm RSS/capacity does not grow unboundedly. A reusable context should reset all document state on both success and failure.

# 7. Parallelism, SIMD, DEFLATE and compiler engineering

## H09 — Single scheduler with measured crossover

The practical progression is:

1. Serial single-core extraction remains the baseline and tiny-document fast path.
2. Bounded document-level parallelism for batches of independent inputs; each worker owns its parser and scratch. Easiest safe concurrency because no shared mutable PDF arena. One input is parsed once, error is associated with its document, deterministic output order.
3. For a single large document, experiment with worker-private parses of contiguous page ranges (PR example), count repeated parse and memory explicitly. Only if this wins at equal quality and memory is it worth retaining. Do not silently duplicate document-wide resource budgets or ignore worker errors.
4. If duplication dominates, build a minimal immutable prepared-page plan that resolves required shared resources and owns stable stream descriptors. Parallel workers can borrow immutable input/maps safely if real Blood type system supports it; otherwise keep worker-private state. Do not share mutable `pdf.Doc` unsafely.

```text
plan_work(inputs, requested_workers, measured_thresholds, memory_budget):
    W = min(requested_workers, available_worker_limit, memory_admission)
    if one tiny input or W <= 1: serial
    else if multiple independent docs: parallel document tasks
    else if page workloads justify prepared-page execution: parallel page groups
    else: serial
```

Use actual `std.tasks.for_n_bounded` / worker interfaces after verifying the pinned package. PR demonstrates the interface but not its safe error semantics. Results are typed `(ordinal, success bytes OR explicit error, work counters)`. Merge by ordinal, preserving page delimiters and earliest sequential error policy. Bound queues and out-of-order results; if one earlier page is slow, later pages must not all accumulate in RAM. A shared global budget or deterministically precharged per-page plan must enforce existing logical limits. Merely summing after all workers finish is insufficient for memory/resource safety. If exact serial error precedence cannot be preserved safely, limit the first implementation to document batches where each doc retains its own budget, and report page parallelism blocked rather than weaken semantics.

Measure 1, 2, 4, 6, 8, available logical CPUs. Windows i7-13650HX is a hybrid CPU; record real topology/power plan rather than assume equivalent worker speed. Avoid default affinity changes; optionally compare P-core-only versus normal scheduling with clear metadata. Record wall and total CPU, RSS, queue wait, worker imbalance, duplicate font compiles. Never compare unlimited GlyphJet parallelism to single-thread competitor without a separate matched-core table. Estimate crossover empirically over size/pages/decoded bytes and batch counts; upstream eight-page threshold is not portable.

## H10 — SIMD/SWAR scanner design

Use existing Blood scanner primitives and `std/simd.blood` when measurable. simdjson's central lesson is vector structural classification and memory reuse, not importing JSON grammar. PDF syntax is stateful: escaped nested literal strings, comments, hex strings, names, arrays/dictionaries, and binary inline images. The scalar reference must remain authoritative.

```text
while remaining >= vector_width and state permits flat_scan:
    lanes = load_bounded(input[cursor:cursor+width])
    interesting = mask_any(lanes == whitespace/delimiters/escape/etc)
    if interesting == 0:
        cursor += width
    else:
        cursor += index_of_first_set_bit(interesting)
        scalar_step_at_candidate()   # exact grammar and state transition
scalar_tail()
```

Useful separate microkernels: scan plain name/word until PDF delimiter; locate first literal-special `(`, `)`, `\\`; skip long comment to CR/LF; detect high bytes; validate dense hex; copy valid bytes. A dense hex decoder can map each byte to nibble using range checks (`0-9`, `A-F`, `a-f`), reject invalid lanes, combine pairs. PDF allows whitespace and odd final nibble; if block contains whitespace/invalid byte/short tail, use exact existing scalar decoder (or carefully compact valid nibbles if worthwhile). Do not silently drop invalid digits. Handle odd nibble padded by zero per current behavior. Use safe loads without overreading or padding assumptions. Test all vector-boundary lengths, unaligned offsets, single invalid byte at every lane, controls, comments, escape sequences and mixed-width mapped text. Measure both small string latency and large dense content throughput; SIMD overhead may lose on ordinary short text operands.

A two-pass structural index may be profitable for extremely large streams if scanning is a proven hotspot, but it adds memory writes and another pass. Compare against a fused cursor loop. Never classify bytes in inline image as PDF operators. Existing BI unsupported behavior remains a failure, not a new skip feature.

## H11 — DEFLATE microarchitecture

Research sources: Blood native inflate, libdeflate whole-buffer decoder [LD], Sangria [SG]. Most ordinary PDF content streams are independent: exploit independent stream/document work before trying to parallelize one compressed stream. Profile separately: compressed bytes/sec, decoded bytes/sec, setup/table build, match copies, checksum/tail, predictor, output growth, actual extraction share. If decode is 20% of runtime, an infinite decoder speedup caps total improvement at 1.25x (Amdahl), so measure the whole engine.

Potential optimizations in order:

- Reuse `InflateScratch` and output capacity; eliminate duplicate decompression and raw copies.
- Cap output-size hints. Test fixed, 2x, 4x, 8x compressed-length estimates across measured compression ratios. PDF `/Length` is compressed length, not decoded size. Do not allocate enormous speculative buffers.
- Compare existing whole-buffer and reusable-buffer decode. Keep full filter, predictor and checksum/tail behavior.
- If native kernel still dominates, study libdeflate's wide bit reservoir, multi-level Huffman decode tables, fast steady-state loops, combined literal entries, bounded match copy and tail handling. These are research mechanisms, not a requirement to port its entire C implementation.
- For repetitive length-distance matches, overlapping copy is intentional: distance=1 repeats a byte; ordinary non-overlap memcpy is wrong. Optimize only under proven source/destination bounds and distance conditions. Handle invalid distance and output cap before writing.
- Test dynamic, fixed and stored blocks; truncated bitstream; malformed trees; invalid distances; zero/near-cap limits; checksum mismatch; trailing bytes/EOL policy; predictor cases; randomized differential against original Blood decode and independent development oracle.

## H12 — Speculative parallel inflate (late, optional high-risk)

Sangria's marker-based approach is related to the general parallel gzip research in [Rapidgzip, arXiv:2308.08955]. DEFLATE uses up to a 32 KiB history window; arbitrary byte offsets are not necessarily block boundaries and worker output can depend on earlier history. An independent experimental design:

```text
sequential trusted frontier starts at known compressed bit offset
workers scan bounded bit ranges for plausible block starts
worker decodes candidate using symbolic history markers
worker reports start/end bit offsets, output cells, status, history needs
frontier accepts a candidate only if its start equals trusted next bit
uncovered gaps decoded from known frontier using serial decoder
resolve unknown-history markers using actual preceding 32 KiB window
append accepted pieces strictly in order
validate complete stream termination, total output cap, checksum and tail
on ambiguity/failure: bounded serial fallback or original error
```

A plausible dynamic-Huffman header is a filter, not proof. A wrong guessed chunk can consume CPU/memory; cap speculation separately from output. Intermediate markers may double memory per byte or worse when multiple speculative slots are live. Never let speculative output enter the content scanner before trusted validation. A serial fallback must share the same resource budget and cannot run indefinitely after failed speculation. Do not use nested decompression workers inside a saturated page pool. Test fixed/dynamic/stored blocks crossing every candidate boundary, streams with long dependence on prior window, false header candidates, malformed input and exact equality with strict sequential decoder. The original Blood sequential decoder remains the baseline and production default until independently verified. Rapidgzip authors report very high throughput at 128 cores on specific gzip workloads; that does not establish benefit on PDF streams or a laptop. No implementation of H12 is justified unless real profiles show one huge stream is limiting page/document parallelism.

## H13 — LLVM code generation and CPU specialization

The pinned Blood docs identify CPU targeting (`BLOOD_CPU`); verify actual target names and flags with local compiler help. The previous toolchain installation was process-local; retain it. Use optimized builds and record compiler/LLVM version, target, release flags and binary hash. Investigate emitted LLVM IR/disassembly only via supported compiler output or existing LLVM tools. Look for allocations, repeated bounds checks, indirect dispatch, failure-path code inside hot loop, integer widening, register spills, repeated length loads, unnecessary UTF-8 copying. Hoist loop invariants with proven bounds, not unsafe removal. `@inline(always)` exists in official Blood source, but always-inlining can bloat instruction cache; use only where measured. Compare generic and supported CPU-specific builds, and distinguish default supported CPU feature set from native-only results. LTO/PGO are candidates **only if the actual pinned compiler exposes a validated workflow**. Do not invent flags. Train PGO on representative corpus, evaluate held-out, include build time and binary size if relevant. Avoid changing Blood compiler source without a minimized reproducible bottleneck.

# 8. Reliability and multilingual regression during feature freeze

The purpose of this section is preservation, not new features. Existing limitations are not permission to make them worse. No new font recovery, new RTL reconstruction or advanced repair are scheduled in HyperSpeed. A bug discovered by differential tests should be minimized and fixed only when needed to preserve the current contract or enable valid comparisons; broader semantic expansion stays deferred.

## 8.1 Mapping and text correctness gates

- Length-aware codes: identical numerical values of different widths are different keys; segmentation follows existing codespace semantics, not lookup success.
- CID validation remains independent of ToUnicode. Identity-H/V is not proof of GID or Unicode identity. No numeric-to-Unicode guess, no raw-byte passthrough for unmapped composite codes.
- Preserve malformed UTF-16 status and raw destination evidence; exact multi-scalar strings and supplementary Unicode; no blanket normalization.
- Preserve source-established Persian and Arabic letters, digit scripts, ZWNJ/ZWJ, combining marks, punctuation and bidi controls in valid mapped content. Test current content-order output; do not claim it reconstructs logical RTL. Examples: `می‌شود`, `مبلغ ۱۲۰٬۰۰۰ تومان`, `−۱۲۵٬۰۰۰`, `۱۸٪`, `۱۴۰۵/۰۹/۲۶`, mixed `API v2.1`, U+00A6 alongside U+200C. Fixtures independently establish order and mapping; no proprietary text. Avoid ASCII-only SIMD checks on mapped UTF-8.
- Preserve existing exact page delimiters and Form multiplicity; current output contract is not a positioned glyph inventory. Do not claim full occurrence conservation is already implemented; use counts and independent expected mappings where available.
- New performance-only APIs must not hide unsupported fonts, malformed input or image-only pages behind a successful empty string. Private corpus equality is regression evidence, not an accuracy oracle.

## 8.2 Safety equivalence matrix

| Category | Required regression |
|---|---|
| Input and indexes | oversized file before allocation, sparse high object IDs, wrong generation, checked offsets |
| Filters | invalid Adler-32, truncated DEFLATE, unsupported filters, predictor bounds, exact output cap |
| CMaps | malformed destination, mixed width, overlapping/duplicate keys, range count cap |
| Lexer | nested/unterminated literal/TJ, malformed hex, comments with operator-like content, BI rejection |
| Forms | cycle, depth, call count, repeated invocation, same name different scope, cumulative bytes |
| Cache | stale identity, budget pressure, active entry eviction, failure not cached as success |
| Parallel | global limit, deterministic order and error, worker cancellation, no omitted output |
| SIMD | tail, unaligned, vector boundaries, invalid lane, scalar equivalence |
| Reuse | valid -> invalid -> valid, large -> small, no stale document IDs, retained memory cap |

Do not remove current resource checks merely because benchmark fixtures never trigger them. Malformed/rejected workloads need process isolation and timeouts. Fuzz the optimized scanner, CMap compiler, fixed-width decoder, caches and filter adapter using deterministic mutation seeds and minimized regressions. Count crashes, timeouts and unsupported inputs distinctly. An error result returned quickly is a useful reliability metric, not successful extraction throughput.

# 9. Performance laboratory and reproducible competitive benchmark

## 9.1 Workload taxonomy

All benchmark rows must state precisely what is included. A useful contract ID distinguishes fresh parse, output mode, thread budget and I/O. Example:

```text
fresh-memory/native-content-order/utf8/1-worker/no-result-cache
fresh-file/native-content-order/utf8/1-worker/no-result-cache
prepared-document/native-content-order/utf8/1-worker
fresh-memory/reused-scratch/native-content-order/utf8/1-worker
batch/fresh-memory/native-content-order/utf8/N-workers
cold-cli/file-to-stdout/native-content-order/utf8
bounded-reject/malformed-input/1-worker
```

Prepared document, warm filesystem, warm process and cached text are distinct. Compare equal timing boundaries. `open + page count` is not extraction. A renderer or structured parser may expose a text-only mode but may still do more work; label mismatch rather than fabricate parity. Use fully materialized returned bytes or captured stdout; do not benchmark constructing a lazy iterator alone. Exclude independent gold verification from primary timed region, but run it separately for every input and output mode.

## 9.2 Public synthetic matrix

Use current deterministic generator for the baseline. Extend it in independent development tooling; no runtime dependency. Write a manifest containing generator version, seed, PDF digest, gold digest, pages, source codes, unique mappings, compression, fonts, Forms, exact output byte count, expected status. Vary one parameter at a time and also hold out combined cases.

| Family | Parameter values (proposed) | What it isolates |
|---|---|---|
| Tiny | 1 page, 1–64 text codes | startup, object parse and allocation floor |
| Repeated Type0 | existing 1,000, plus 100/10k/100k codes within limits | fixed-width lookup and output |
| Distinct mappings | 1/8/64/256/4096+ entries | compile vs hot lookup trade-off |
| CMap density | random sparse, clustered pages, dense, sequential ranges | sorted/paged/dense/interval crossover |
| Font reuse | 1/10/100/1000 pages, shared vs unique fonts | H01 compile count |
| Show fragmentation | one long Tj, 1000 short Tj, TJ arrays | H02/H06 allocation and scanner |
| Literal syntax | plain/escaped/octal/hex, whitespace, odd nibble | borrow vs scratch, SIMD |
| Compression | unfiltered, Flate, compressible/incompressible content | raw borrow, inflate, capacity |
| Form reuse | nested, same Form many times, same Form different scope | cache and recursion |
| Page shape | shallow many pages, deep tree, object streams | container and scheduling |
| Image-heavy native | large irrelevant images with small native text | selective decode |
| Unicode | valid Type0 mixed widths, multi-scalar, supplementary, Arabic-script mappings | strict equivalence |
| Malformed | existing supported-rejection cases, cumulative limits | bounded tail latency |

The existing generator PDF is deliberately narrow. A generator can emit deterministic minimal PDFs with accurate xref offsets and independent expected UTF-8. For realistic public text fixtures, use licensed fonts and record independent logical/content-order ground truth according to the contract. Hold out font versions and generator combinations. Do not use five private documents as the public benchmark set or train solely on them.

### Local private corpus

Path `C:\my_projects\open-source\GlyphJet\benchmarks\data` contains five user-supplied PDFs. Keep them and derived output, filenames/hashes/manifest and private measurements in ignored local storage; verify `.gitignore` and `git ls-files` before committing. No external uploads. Local baseline record should include per-document fresh parse status, output bytes/digest (local only), page count, latency distribution, peak memory, stage counters, repeated font/stream evidence. After each accepted optimization, run all five and compare protected output bytes. If old output is wrong, a separately justified correctness fix needs independent evidence and a minimized non-confidential regression. Do not publicly release private hashes or snippets. Local aggregate speedups only if explicitly authorized and non-identifying. Public benchmark corpus can use selected legally redistributable native fixtures from veraPDF, PDF.js regression, PyMuPDF bug fixtures, SafeDocs and Stressful PDF Corpus; verify rights and ground truth separately.

## 9.3 Competitor adapters (development only)

First priority: official Blood extraction where its strict support matches; bpdf (both names distinguished), pdfblood, prasdud/blood-pdf, ngmisl/blood-pdf if locally available, MuPDF/PyMuPDF, PDFium/pypdfium2, Poppler, PDF Oxide, pdfboss, flashpdf. Add PDF-inspector only when closest native text mode is verified; its full layout is a separate comparison. Hayro/Sangria are low-level references, not automatically matched extraction adapters. Document unavailable tools and continue other comparisons. Do not force Codex to retrieve internet links; use locally installed adapters or sources if already present. No foreign parser in runtime.

Example development adapter skeleton (Python, not runtime, illustrative options to verify against installed versions):

```python
import pathlib

def pymupdf_fresh(data: bytes) -> bytes:
    import pymupdf
    with pymupdf.open(stream=data, filetype="pdf") as doc:
        parts = [page.get_text("text", sort=False) for page in doc]
    return "\n".join(parts).encode("utf-8")

# For a CLI adapter use subprocess.run with argument array, capture stdout/stderr,
# a timeout and explicit return code. Do not ignore a nonzero code or empty pages.
# Example documented Poppler mode to validate locally: pdftotext -raw input.pdf -
```

This adapter is **not proof of equal output**, since engines insert different whitespace and page delimiters. Store per-page output before flattening when possible. First score strict byte gold in GlyphJet's current contract; compare competitors on independently known token order/content with documented, narrow normalization (e.g. page delimiter convention) rather than silently collapse all whitespace, normalize scripts or reverse RTL. Publish strict and normalized comparisons separately. If a native adapter provides less or more information, report it as a distinct workload. Never score absence of text as success. Exclude OCR and layout where possible; disclose residual differences.

## 9.4 Paired measurement method

Reproduce old and new builds on same machine/toolchain/flags. Interleave process runs, e.g. ABBA or seeded random order, instead of all baseline followed by all optimized. Warm each process according to defined contract. Use calibrated iteration counts for very small PDFs, but each iteration must actually parse/materialize output. Record enough independent process repeats to characterize variability; 15 internal samples in one process are not 15 independent processes. For tiny changes, report paired ratios and robust dispersion/CI if enough repeats. Avoid best-of-two as primary metric; median, p95 and tail sample counts must be explicit. For corpus throughput use total pages / total wall time across a clearly defined run, not average of per-file pages/s. Also report per-doc ratios and category totals to avoid one huge file dominating all conclusions.

```python
# Illustrative paired aggregation for prevalidated matching runs.
from statistics import median

def paired_summary(pairs):
    # pairs = [(old_ns, new_ns), ...] under matched conditions
    ratios = [a / b for a, b in pairs if a > 0 and b > 0]
    return {
        "paired_median_speedup": median(ratios),
        "n_pairs": len(ratios),
        "old_median_ns": median(a for a, _ in pairs),
        "new_median_ns": median(b for _, b in pairs),
    }
```

Do not filter out failures inside this function; pass only validated matched successful runs and report full failures/coverage separately. Confidence intervals should resample independent paired runs, not pretend each inner loop iteration independent. Determine a practical minimum meaningful improvement based on observed noise and complexity; a proposed starting policy is require improvement outside the baseline variability envelope and no material held-out regressions, with exact thresholds set after baseline. A tiny regression may be acceptable for large memory improvement if explicitly documented, but not hidden. Report CPU time and wall time separately for parallel work. Peak working set/RSS is a process high-water mark, unlike total allocated bytes; measure per-process cold and long-run retained memory.

### Suggested machine-readable row schema

```json
{
  "schema": 1,
  "engine": "GlyphJet",
  "revision": "<actual-sha>",
  "contract": "fresh-memory/native-content-order/utf8/1-worker",
  "compiler": "<verified>",
  "cpu_target": "<verified>",
  "hardware_id": "<machine description>",
  "corpus_id": "public-fixtures-v1",
  "document_id": "generated-fixture-id",
  "pages_requested": 1,
  "pages_completed": 1,
  "input_bytes": 4963,
  "output_bytes": 2002,
  "status": "ok",
  "gold_status": "exact",
  "workers": 1,
  "startup_included": false,
  "file_io_included": false,
  "result_cache": false,
  "samples_ns": [],
  "allocations_per_extraction": null,
  "allocated_bytes_per_extraction": null,
  "peak_rss_bytes": null,
  "cpu_ns": null,
  "diagnostics": []
}
```

Place private corpus rows in ignored directories only. `null` means not measured, not zero. Include process repeat ID, order, warm-up, memory measurement method, timeout, relevant options, error type and actual validated output checksum in complete schema. No fabricated sample values.

## 9.5 Quality-gated decision table

Every engine/workload comparison publishes total inputs, correct supported outputs, incomplete/incorrect outputs, unsupported inputs, crashes, timeouts, and total/median timing. A paired-success subset can be reported but must be accompanied by full corpus coverage. Strict exact gold is best for synthetic fixtures; real PDF quality requires independent evidence. A parser with 10x speed but omitting half the text is not equivalent. Keep failed/rejected latency separate. Report matched worker count and whether output is raw content order or layout. Use pages/sec, source codes/sec, input and decoded bytes/sec, allocations, memory and latency; there is no single universal ranking.

# 10. Dependency-ordered research-to-implementation plan

This is a proposed plan, not a prompt or an instruction to start work in this conversation. Each work package has evidence, a minimal implementation, and a go/no-go gate. The order may change after H00 profiling. Feature freeze remains active throughout.

| Package | Dependencies | Concrete deliverable | Gate |
|---|---|---|---|
| H00 baseline | Local current HEAD and toolchain | Reproduced synthetic + five private baselines, public fixture families, stage counters | Full output gold/protected baselines, raw runs and source SHA |
| H01 font cache | H00 | Preserve scoped binding, document-wide decoder reuse; bounded memory | Shared-font compile count falls; scope/error tests; no small-PDF regression. The implementation and target gain are verified, but the non-regression gate remains open (see `docs/BENCHMARKS.md`). |
| H02 borrow/scratch | H00 | Unescaped literal borrow and reusable decoded scratch | Exact string/hex/error regressions; allocations measured |
| H03 raw/filter path | H00, lifetimes | Stable raw borrowing, optional explicit Blood scratch adapter | Strict filter equivalence, recursive lifetime tests, physical decode/copy improvement |
| H04 CMap compiler | H00 | Precedence compaction or upper bound, pooled decode, packed range key | Width/duplicate/malformed gold; compile and memory measurements |
| H05 mapping hot loop | H04 | Preserve Identity path, specialize measured representations | Fixed/mixed width equivalence; cold build and end-to-end gains |
| H06 scanner/output | H02, H05 | Bulk ASCII, compact dispatch, bounded TJ staging | Exact error offsets, nested TJ regressions, actual throughput gain |
| H07 Form/cache | H01/H03 | Stable decoded cache with logical budget preserved | Repeated output and limits, decoded calls, retained memory |
| H08 arenas/reuse | H00/H02/H03 | Attributed allocation reduction, optional reusable fresh context | Output ownership, reset/failure tests; separate workload reporting |
| H09 scheduler | H01/H03/H07 | Document batching; measured page parallel only if safe | Determinism, global budgets, scaling, CPU/RSS |
| H10 SIMD | Hotspot proof | Small tested scalar-equivalent kernels | Boundary tests and real workload improvement |
| H11 inflate | Profile proof | Native scratch and measured low-level improvement | Strict differential filter tests |
| H12 speculative inflate | Huge-stream profile, H09/H11 | Experimental separate path, default serial until proven | Bounded speculation, checksum and exact bytes, throughput benefit |
| H13 codegen | Stable kernels | CPU/build matrix and targeted machine-code changes | Verified portability and paired results |
| H14 release/competition checkpoint | All material accepted work | Reproducible public benchmark, clean native artifacts, honest scope | Coverage-qualified wins/losses and known limitations; opens continued post-H14 optimization |

### Practical optimization ledger

```text
ID: H02a
baseline SHA / candidate SHA:
profile evidence (actual hotspot, counter, sample):
hypothesis:
changed files and symbols:
new allocations / memory:
full tests and failure-equivalence result:
private corpus regression result (local only):
paired public performance by category:
compiler/hardware:
accepted / rejected / deferred:
reason:
next measured experiment:
```

Update the ledger after each accepted/rejected experiment and before context compaction. Keep private details in ignored storage. Public docs contain only verified results and safe public methodology. Preserve previously authorized clean commit/push workflow; no force push or private corpus files. Hard environment limits may interrupt a session; a precise checkpoint is more useful than a false completion report. The later prompt can instruct execution, but this dossier itself intentionally contains no agent role or autonomous command.

### What should be considered an MVP win?

- Correctness and safety gates retained for current supported input/output, no silent omissions introduced.
- Reproducible meaningful improvements over the actual starting GlyphJet baseline across representative families, not solely the one repeated code fixture.
- Fresh in-memory latency, end-to-end file/CLI latency, single-core and matched multicore throughput, allocation and peak-memory results separately published.
- Strongest accessible competitors measured with equal timing boundaries, output qualification and worker budgets; full failure accounting. If no comparable adapter is available, explicitly limit the claim.
- Native release build and documented CPU compatibility, reproducible source and benchmark commands, no unverified global “fastest ever” assertion.
- Deferred multilingual recovery/RTL/structure roadmap preserved for post-MVP. No premature new dependencies or architecture that blocks those future capabilities.

The project can win a well-defined benchmark before it supports every PDF feature. It cannot earn a general-purpose fastest-parser title from an intentionally narrower workload without disclosing that scope. Performance-only MVP is a legitimate product milestone, not the end of the HyperSpeed program; correctness and coverage remain the qualification for every speed claim.

# 11. Source index (offline provenance)

All links are optional provenance, not a requirement for the coding agent to open them. The file paths, pinned commits and material findings are already included above. Source snippets in sections 5–10 are independent design sketches. Before directly importing code, verify actual license and notices at the pin; study of any repository is permitted regardless of license. Restricted or uncertain implementations remain conceptual research references, not distribution dependencies. A root license does not automatically clear vendored data/fonts/fixtures. No third-party code has been newly incorporated into GlyphJet by this dossier.

| ID | Repository / revision | Principal files and evidence |
|---|---|---|
| GJ | [GlyphJet 4cdeba2](https://github.com/mshojaei77/GlyphJet/tree/4cdeba2493d066823e11f73baf1b04e38d4732ed) | `extract.blood`, `cmap.blood`, `benchmarks/native.blood`, `docs/BENCHMARKS.md`, `package.blood`, `package.lock`, README — source/body audit |
| B | [Blood c3b7430](https://github.com/anomalyco/blood/tree/c3b7430d145ebedb7248e0b92a86780d14c8c211) | `pkg/pdf/parse/filters.blood` 74–146; `pkg/pdf/parse.blood` 495–525, 611–647; `pkg/pdf/text.blood` 358–420, 711–737; std facilities from prior audit |
| PB | [pdfblood 8233706](https://github.com/ohernandezdev/pdfblood/tree/823370646f4fd09b88bac24612638668a84b86ab) | `src/content.blood` 385–395, 725–784, 2247–2298, 2453–2525; `src/cmap.blood`, `src/document.blood` |
| RK | [RockITFuel 8695155](https://github.com/RockITFuel/pdf-blood/tree/869515524e3cc4130d455baa05b8f88387d08cfa) | `pdf_read/content.blood` 5–77, 123–165; earlier CMap audit |
| PR | [prasdud ab72cea](https://github.com/prasdud/blood-pdf/tree/ab72cea947e931129fae6b60a52c3c49869f4cf9) | `blood/src/extract.blood` 591–655; `streams.blood`, `obj.blood`; earlier font audit |
| BP | [aligunesv bpdf 1c0a93a](https://github.com/aligunesv/bpdf/tree/1c0a93a3fcde2ca0390cefcc88264ee4c7c3151a) | `src/parser.blood` 126–143, 900–962, 1026–1097; `text_extractor.blood` 30–60, 620–712, 895–981; `deflate.blood` 46–95, 142–224; README |
| NG | [ngmisl bbefcc2](https://github.com/ngmisl/blood-pdf/tree/bbefcc2f95b53b32d939711b3e5b9c3a3b1f5318) | `reader.blood` 33–68; `tokens.blood` 9–89; `page.blood` 116–141, 493–502; README and custom license |
| SG | [Sangria c4540f2](https://github.com/Nsttt/sangria/tree/c4540f2f70dba856cee36df2a34fb1b738177ea1) | `pkg/codec/flate_par.blood` 94–125, 245–275, 435 onward; `flate_find.blood`; `pkg/cos/spine.blood` comments/symbol inventory |
| SB | [sn41lz bpdf 129f267](https://github.com/sn41lz/bpdf/tree/129f267e6bd25d7dc4ad57ed47319ba352b1f557) | `src/content.blood` symbol inventory, limited body audit |
| BI | [bloody-pdf-inspector 90e76b6](https://github.com/bangedorrunt/bloody-pdf-inspector/tree/90e76b642b2693df65ff9153d198a60be5e2b81a) | `src/content_stream.blood` 200–225, 400–431; other module inventory |
| FM | [farookmohammed 196692e](https://github.com/farookmohammed/blood-pdf/tree/196692ebabef060b422d423f1b291973e5a8c0b0) | `bloodpdf/src/content.blood` header/symbols; other module inventory |
| BD | [blooddoc bac3dba](https://github.com/IAmUnbounded/blooddoc/tree/bac3dbaa1ae4303a57c39cf2e1b3d84fa14a3005) | earlier `src/pdf_cmap.blood` audit |
| BA | [bloody-anydoc b3be62c](https://github.com/bangedorrunt/bloody-anydoc/tree/b3be62cda6c4d505a66d95c15f376407e2025d93) | `src/formats/pdf.blood` 1–65 |
| BOSS | [pdfboss 45db2b5](https://github.com/4thel00z/pdfboss/tree/45db2b53c6f3b0a8bb438af28d397c16fef3afc1) | `crates/pdfboss-text/src/extract.rs` 150–186, 370–434, 1024–1119; `crates/pdfboss-core/src/content.rs` 237–335; [published benchmarks](https://pdfboss.dev/benchmarks) |
| FLASH | [flashpdf 306efc3](https://github.com/justcodew/flashpdf/tree/306efc3941dcfe0ee1c35e9f3d74af9f90fd916d) | `crates/flashpdf-core/src/extract.rs` 158–251, 261–296; `src/parser/content_stream.rs` 320–392; [benchmarks](https://github.com/justcodew/flashpdf/blob/main/docs/BENCHMARK_FULL.md) |
| OX | [PDF Oxide 830f0e3](https://github.com/yfedoseev/pdf_oxide/tree/830f0e36f0e69e3cd7c7c844b2e0e2c4ba8aedde) | `src/extractors/text.rs` fields/symbols; prior [7c562c3](https://github.com/yfedoseev/pdf_oxide/tree/7c562c35e108efa33f80b91904c47da83fb12dd0) font/bidi audit; [crate docs](https://docs.rs/crate/pdf_oxide/latest) |
| FI | [PDF-inspector d64f731](https://github.com/firecrawl/pdf-inspector/tree/d64f731f0ef9dde41efae013a6968fc05e0b72cd) | `src/extractor/content_decode.rs` 10–88, earlier CMap/RTL/spacing audit; README benchmark methodology |
| MU | [MuPDF 1b9ef91](https://github.com/ArtifexSoftware/mupdf/tree/1b9ef91b24967728757241d0b4ff613c13baafc2) | `source/fitz/util.c` 299–333; text-device entry point |
| HY | [Hayro 8a3c819](https://github.com/LaurenzV/hayro/tree/8a3c81917a93f66e9e7ba53ccee24dc533d70a04) | current tree/README; prior [2365abf](https://github.com/LaurenzV/hayro/tree/2365abf9c37044df9a178d855a19e58e6f91ba30) CMap/font/text body audit |
| RAG | [pdf4rag 0.5.2 docs](https://docs.rs/crate/pdf4rag/latest) | [parser](https://docs.rs/pdf4rag/latest/pdf4rag/parser/index.html), throughput and process architecture (documentation evidence) |
| LD | [libdeflate](https://github.com/ebiggers/libdeflate), [decoder](https://github.com/ebiggers/libdeflate/blob/master/lib/deflate_decompress.c) | whole-buffer design and optimized Huffman/bit-buffer reference (source excerpts/docs, unpinned) |
| SIMD | [simdjson](https://github.com/simdjson/simdjson), [parse-many design](https://github.com/simdjson/simdjson/blob/master/doc/parse_many.md) | structural classification, parser reuse (docs, not a PDF port) |
| RGZ | [Rapidgzip paper, 2308.08955](https://arxiv.org/abs/2308.08955) | speculative parallel gzip decompression and validation concept |

Additional corpus/methodology references: [py-pdf benchmarks](https://github.com/py-pdf/benchmarks), [PDF Oxide comparison discussion](https://github.com/yfedoseev/pdf_oxide/issues/153), [Awesome Blood](https://github.com/awesome-blood/awesome-blood), [BloodBuilds bpdf listing](https://bloodbuilds.com/tools/bpdf), [ISO 32000-2](https://pdfa.org/resource/iso-32000-2/), [Unicode UAX #9](https://www.unicode.org/reports/tr9/). All specifications remain normative over competitor compatibility heuristics. No external PDF was analyzed in this turn; these are source and documentation references.

## Research limitations and decisions

- Current remote SHA was verified, but local unpushed changes could supersede it. Code snippets are snapshots, not guaranteed current line numbers.
- Inspected source establishes opportunities and pitfalls, not speed attribution. The private Windows environment, five PDFs and native compiler were not available to run here. No benchmark was executed.
- Some broad repositories received focused source-body analysis; others received source inventory or documentation-level analysis explicitly labeled. No claim of exhaustive audit of every function, every Blood PDF repository or every competitor.
- Public benchmark claims use different hardware, versions, timing boundaries, output modes and error policies. None is a fair head-to-head comparison with GlyphJet yet.
- Proposed priority order, cache policy, test sizes and target metrics are engineering choices for review, not user-approved numeric requirements. Actual profiling may reorder them. Unverified compiler options, runtime APIs and dependency versions must be checked locally.
- The five-document corpus is treated conservatively as private; no private material is included here. All code sketches are independent design descriptions, not compile-tested Blood code.
- No repository changes, toolchain changes, new third-party imports or prompts were created in this research step. The active scope is deliberately performance-only, with existing Unicode and safety behavior protected. Advanced font recovery, Persian enhancements, RTL, layout and repair remain deferred, not discarded.

**Bottom line:** begin with actual measured waste in the existing implementation, especially shared font recompilation, operand temporary allocation, unfiltered stream copying and CMap compilation. Only then move to more elaborate SIMD, concurrency and speculative decompression. The best parser architecture is the one that removes work without removing correctness.
