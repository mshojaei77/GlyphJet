# Building and running GlyphJet

## Pinned toolchain

- Blood compiler and standard library: **0.0.28**, pinned in `package.blood`.
- PDF package: Blood `pdf` **0.1.0**, pinned in `package.lock` to commit `c3b7430d145ebedb7248e0b92a86780d14c8c211`.
- Verified target: Windows x64, `x86_64-pc-windows-msvc`.
- Verified native tools: LLVM **23.1.7**, MSVC **14.44.35207**, Windows SDK **10.0.26100.0**.

Blood's Windows backend needs `clang.exe`, `lld-link.exe`, the MSVC C++ tools, and a Windows SDK. The LLVM archive used for this verification is available from the [official LLVM 23.1.7 release](https://github.com/llvm/llvm-project/releases/tag/llvmorg-23.1.7):

```text
clang+llvm-23.1.7-x86_64-pc-windows-msvc.tar.zst
SHA-256: 525654af41500b4ead89a02f1657d23fc1351ffb3950a936155fd19bf77c5322
```

Keep the LLVM path changes local to the current PowerShell process:

```powershell
$llvmBin = 'C:\path\to\clang+llvm-23.1.7-x86_64-pc-windows-msvc\bin'
$env:PATH = "$llvmBin;$env:PATH"
$env:BLOOD_CC = Join-Path $llvmBin 'clang.exe'
```

Install Blood 0.0.28 and ensure `blood` resolves to that compiler. From the repository root, fetch the locked package if it is not already in the local package store, then run:

```powershell
blood pkg fetch
blood test
blood build glyphjet.main -o .\build\glyphjet.exe
.\build\glyphjet.exe .\document.pdf
```

The CLI accepts exactly one PDF path. It writes extracted bytes to stdout and returns a nonzero exit code for a read failure, invalid PDF, or unsupported text encoding.

## Local native benchmark

The benchmark target measures repeated in-memory parsing and extraction. It excludes process startup and PDF file reads. An optional gold file is checked before timed samples.

```powershell
python .\benchmarks\generate_type0.py .\build\type0-1000.pdf --glyphs 1000
blood build glyphjet.bench.main -o .\build\glyphjet-bench.exe --release
.\build\glyphjet-bench.exe .\build\type0-1000.pdf .\build\type0-1000.pdf.gold
```

The generated fixture is synthetic and contains no embedded font. See [the benchmark protocol](BENCHMARKS.md) before interpreting results.

## Current support boundary

The implemented path uses Blood's bounded PDF container parser, page traversal and stream decoding, plus GlyphJet's native content reader. The CLI bounds file reads to the parser's 512 MiB input limit. It supports simple 7-bit text from single-byte fonts and a narrow Type0/CID path with direct `/ToUnicode` plus source-code segmentation and CID validation from `Identity-H`, `Identity-V`, or an embedded Encoding CMap with codespaces, `cidchar`, and `cidrange`. Output remains content-stream order; simple-font bytes above `0x7F` are rejected rather than guessed as Unicode.

The end-to-end Type0 regressions use synthetic PDFs with direct ToUnicode and mixed-width, non-identity Encoding-CMap mappings; they are not independently licensed-font fixtures or evidence of broad compatibility. Image XObjects are resolved and skipped without decoding image data; text inside images is not recognized. Nested Form XObjects are traversed in invocation order with scoped or inherited resources. Traversal is bounded to 32 active Forms, 65,536 Form invocations, four million content tokens and the PDF package's cumulative decoded-content limit; cycles fail explicitly. Predefined/inherited Encoding CMaps, `/CIDToGIDMap`, widths, embedded-font recovery, full text-state geometry, positioned output, source occurrence accounting and logical reading-order reconstruction are not implemented. Unsupported content/font/CMap failures are categorized on stderr; content-stream-relative offsets are included where available, and malformed mapping bytes are not echoed. The smoke benchmark is synthetic and does not establish representative real-corpus throughput or competitive performance.
