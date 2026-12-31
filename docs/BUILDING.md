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

## Current support boundary

The implemented path uses Blood's bounded PDF container parser, page traversal, and raw text extractor. The CLI bounds file reads to the parser's 512 MiB input limit. Extraction is intentionally limited to simple 7-bit text from single-byte fonts and emits content-stream-order output. Extracted bytes above `0x7F` are rejected rather than being presented as valid Unicode.

ToUnicode and Encoding CMaps, Type0/CID and embedded-font decoding, Form XObjects, positioned output, logical reading-order reconstruction, and Persian/Arabic support are not implemented. The successful fixture is a synthetic one-page Helvetica PDF; it is not evidence of broader compatibility or performance.
