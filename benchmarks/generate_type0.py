"""Generate a deterministic synthetic Type0 PDF and its independent UTF-8 gold.

This fixture exercises a two-byte Identity-H code and a direct ToUnicode map.
It does not embed a font and is not evidence of general CID/GID or font support.
"""

from __future__ import annotations

import argparse
from pathlib import Path


def make_pdf(glyph_count: int, text_ops: int = 1) -> tuple[bytes, bytes]:
    if glyph_count < 1:
        raise ValueError("glyph_count must be positive")
    if not 1 <= text_ops <= glyph_count:
        raise ValueError("text_ops must be between 1 and glyph_count")

    base_count, extra = divmod(glyph_count, text_ops)
    shows = []
    for index in range(text_ops):
        count = base_count + (1 if index < extra else 0)
        shows.append(b"<" + b"0001" * count + b"> Tj")
    content = b"BT /F1 12 Tf " + b" ".join(shows) + b" ET"
    cmap = (
        b"1 begincodespacerange <0000> <FFFF> endcodespacerange "
        b"1 beginbfchar <0001> <0645> endbfchar"
    )
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Count 1 /Kids [3 0 R] >>",
        (
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            b"/Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>"
        ),
        b"<< /Length " + str(len(content)).encode("ascii") + b" >>\nstream\n"
        + content
        + b"\nendstream",
        (
            b"<< /Type /Font /Subtype /Type0 /BaseFont /Demo /Encoding /Identity-H "
            b"/DescendantFonts [6 0 R] /ToUnicode 7 0 R >>"
        ),
        (
            b"<< /Type /Font /Subtype /CIDFontType2 /BaseFont /Demo "
            b"/CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> "
            b"/DW 1000 >>"
        ),
        b"<< /Length " + str(len(cmap)).encode("ascii") + b" >>\nstream\n"
        + cmap
        + b"\nendstream",
    ]

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for number, body in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf.extend(f"{number} 0 obj\n".encode("ascii"))
        pdf.extend(body)
        pdf.extend(b"\nendobj\n")

    xref_offset = len(pdf)
    pdf.extend(f"xref\n0 {len(offsets)}\n".encode("ascii"))
    pdf.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        pdf.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    pdf.extend(
        f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\n"
        f"startxref\n{xref_offset}\n%%EOF\n".encode("ascii")
    )

    gold = ("\u0645" * glyph_count).encode("utf-8") + b"\n\x0c"
    return bytes(pdf), gold


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path, help="output PDF path")
    parser.add_argument("--glyphs", type=int, default=1000, help="mapped codes to emit")
    parser.add_argument(
        "--text-ops",
        type=int,
        default=1,
        help="split the codes across this many text-show operators",
    )
    args = parser.parse_args()
    if args.glyphs < 1:
        parser.error("--glyphs must be positive")
    if not 1 <= args.text_ops <= args.glyphs:
        parser.error("--text-ops must be between 1 and --glyphs")

    pdf, gold = make_pdf(args.glyphs, args.text_ops)
    args.pdf.parent.mkdir(parents=True, exist_ok=True)
    gold_path = args.pdf.with_suffix(args.pdf.suffix + ".gold")
    args.pdf.write_bytes(pdf)
    gold_path.write_bytes(gold)
    print(f"wrote {args.pdf} ({len(pdf)} bytes)")
    print(f"wrote {gold_path} ({len(gold)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
