"""Generate deterministic PDFs and independent gold for supported-path workloads."""

from __future__ import annotations

import argparse
import zlib
from pathlib import Path

Workload = tuple[bytes, bytes | None]

PAGE_COUNT = 128
FORM_REPETITIONS = 128
TYPE0_GLYPHS = 128
FONT_COUNT = 4
LITERAL_GLYPHS = 1024


def _stream(data: bytes, extra: bytes = b"") -> bytes:
    suffix = b" " + extra if extra else b""
    return (
        b"<< /Length "
        + str(len(data)).encode("ascii")
        + suffix
        + b" >>\nstream\n"
        + data
        + b"\nendstream"
    )


def _assemble_pdf(objects: list[bytes]) -> bytes:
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
    return bytes(pdf)


def _document_objects() -> list[bytes]:
    return [b"<< /Type /Catalog /Pages 2 0 R >>", b""]


def _finish_pages(objects: list[bytes], page_ids: list[int]) -> bytes:
    kids = b" ".join(f"{page_id} 0 R".encode("ascii") for page_id in page_ids)
    objects[1] = (
        b"<< /Type /Pages /Count "
        + str(len(page_ids)).encode("ascii")
        + b" /Kids ["
        + kids
        + b"] >>"
    )
    return _assemble_pdf(objects)


def _cmap(mapping_count: int, code_start: int = 1) -> bytes:
    if not 1 <= mapping_count <= 0xFFFF:
        raise ValueError("mapping_count must be between 1 and 65535")
    if code_start < 0 or code_start + mapping_count > 0x10000:
        raise ValueError("CMap source-code range must fit in two bytes")

    sections = [
        b"1 begincodespacerange <0000> <FFFF> endcodespacerange",
    ]
    for start in range(code_start, code_start + mapping_count, 100):
        stop = min(start + 100, code_start + mapping_count)
        entries = b" ".join(
            f"<{code:04X}> <0645>".encode("ascii") for code in range(start, stop)
        )
        sections.append(
            str(stop - start).encode("ascii")
            + b" beginbfchar "
            + entries
            + b" endbfchar"
        )
    return b" ".join(sections)


def _add_type0_fonts(
    objects: list[bytes],
    mapping_count: int,
    font_count: int,
    shared: bool,
    code_start: int = 1,
) -> list[int]:
    cmap_id = len(objects) + 1
    objects.append(_stream(_cmap(mapping_count, code_start)))
    cid_id = len(objects) + 1
    objects.append(
        b"<< /Type /Font /Subtype /CIDFontType2 /BaseFont /Demo "
        b"/CIDSystemInfo << /Registry (Adobe) /Ordering (Identity) /Supplement 0 >> "
        b"/DW 1000 >>"
    )

    def add_font() -> int:
        font_id = len(objects) + 1
        objects.append(
            b"<< /Type /Font /Subtype /Type0 /BaseFont /Demo /Encoding /Identity-H "
            b"/DescendantFonts ["
            + str(cid_id).encode("ascii")
            + b" 0 R] /ToUnicode "
            + str(cmap_id).encode("ascii")
            + b" 0 R >>"
        )
        return font_id

    first_font = add_font()
    if shared:
        return [first_font] * font_count
    return [first_font] + [add_font() for _ in range(font_count - 1)]


def _font_resources(font_ids: list[int]) -> bytes:
    entries = b" ".join(
        b"/F"
        + str(index + 1).encode("ascii")
        + b" "
        + str(font_id).encode("ascii")
        + b" 0 R"
        for index, font_id in enumerate(font_ids)
    )
    return b"<< /Font << " + entries + b" >> >>"


def _page(objects: list[bytes], resources: bytes, contents_id: int) -> int:
    page_id = len(objects) + 1
    objects.append(
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources "
        + resources
        + b" /Contents "
        + str(contents_id).encode("ascii")
        + b" 0 R >>"
    )
    return page_id


def _gold(glyphs: int) -> bytes:
    return ("\u0645" * glyphs).encode("utf-8") + b"\n\x0c"


def _page_gold(page_count: int) -> bytes:
    return ("\u0645\n\x0c" * page_count).encode("utf-8")


def _type0_workload(
    code_groups: list[list[int]],
    mapping_count: int,
    *,
    font_count: int = 1,
    shared: bool = True,
    compressed: bool = False,
    literal_codes: bool = False,
    code_start: int = 1,
) -> bytes:
    objects = _document_objects()
    font_ids = _add_type0_fonts(
        objects,
        mapping_count,
        font_count,
        shared,
        code_start,
    )
    content = bytearray(b"BT ")
    for index, codes in enumerate(code_groups):
        font_index = 1 if shared else index + 1
        content.extend(b"/F" + str(font_index).encode("ascii") + b" 12 Tf ")
        if literal_codes:
            content.extend(b"(")
            raw_codes = [code.to_bytes(2, "big") for code in codes]
            if any(any(byte in b"()\\" for byte in code) for code in raw_codes):
                raise ValueError("literal Type0 codes must not contain PDF literal delimiters")
            content.extend(b"".join(raw_codes))
            content.extend(b") Tj ")
        else:
            content.extend(b"<")
            content.extend(b"".join(f"{code:04X}".encode("ascii") for code in codes))
            content.extend(b"> Tj ")
    content.extend(b"ET")

    stream_data = bytes(content)
    stream_filter = b""
    if compressed:
        stream_data = zlib.compress(stream_data)
        stream_filter = b"/Filter /FlateDecode"
    content_id = len(objects) + 1
    objects.append(_stream(stream_data, stream_filter))
    page_id = _page(objects, _font_resources(font_ids), content_id)
    return _finish_pages(objects, [page_id])


def _simple_text_workload() -> bytes:
    objects = _document_objects()
    font_id = len(objects) + 1
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    content = b"BT /F1 12 Tf (GlyphJet) Tj ET"
    content_id = len(objects) + 1
    objects.append(_stream(content))
    page_id = _page(
        objects,
        b"<< /Font << /F1 " + str(font_id).encode("ascii") + b" 0 R >> >>",
        content_id,
    )
    return _finish_pages(objects, [page_id])


def _literal_workload(glyph_count: int, text_ops: int) -> bytes:
    if glyph_count < 1:
        raise ValueError("glyph_count must be positive")
    if not 1 <= text_ops <= glyph_count:
        raise ValueError("text_ops must be between 1 and glyph_count")

    objects = _document_objects()
    font_id = len(objects) + 1
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    base_count, extra = divmod(glyph_count, text_ops)
    shows = []
    for index in range(text_ops):
        size = base_count + (1 if index < extra else 0)
        shows.append(b"(" + b"A" * size + b") Tj")
    content = b"BT /F1 12 Tf " + b" ".join(shows) + b" ET"
    content_id = len(objects) + 1
    objects.append(_stream(content))
    page_id = _page(
        objects,
        b"<< /Font << /F1 " + str(font_id).encode("ascii") + b" 0 R >> >>",
        content_id,
    )
    return _finish_pages(objects, [page_id])


def _repeated_forms_workload(invocations: int, *, rejection: bool = False) -> bytes:
    objects = _document_objects()
    font_ids = _add_type0_fonts(objects, 1, 1, True)
    form_content = b"" if rejection else b"BT /F1 12 Tf <0001> Tj ET"
    form_id = len(objects) + 1
    form_resources = _font_resources(font_ids)
    objects.append(
        b"<< /Type /XObject /Subtype /Form /BBox [0 0 612 792] /Resources "
        + form_resources
        + b" /Length "
        + str(len(form_content)).encode("ascii")
        + b" >>\nstream\n"
        + form_content
        + b"\nendstream"
    )
    content = b"/X1 Do " * invocations
    content_id = len(objects) + 1
    objects.append(_stream(content))
    resources = (
        b"<< /XObject << /X1 "
        + str(form_id).encode("ascii")
        + b" 0 R >> >>"
    )
    page_id = _page(objects, resources, content_id)
    return _finish_pages(objects, [page_id])


def _large_pages_workload(page_count: int) -> bytes:
    objects = _document_objects()
    font_ids = _add_type0_fonts(objects, 1, 1, True)
    resources_id = len(objects) + 1
    objects.append(_font_resources(font_ids))
    content_id = len(objects) + 1
    objects.append(_stream(b"BT /F1 12 Tf <0001> Tj ET"))
    page_ids = []
    for _ in range(page_count):
        page_id = len(objects) + 1
        objects.append(
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources "
            + str(resources_id).encode("ascii")
            + b" 0 R /Contents "
            + str(content_id).encode("ascii")
            + b" 0 R >>"
        )
        page_ids.append(page_id)
    return _finish_pages(objects, page_ids)


def _shared_font_distinct_resources_workload(page_count: int) -> bytes:
    objects = _document_objects()
    font_ids = _add_type0_fonts(objects, 1, 1, True)
    content_id = len(objects) + 1
    objects.append(_stream(b"BT /F1 12 Tf <0001> Tj ET"))

    resource_ids = []
    for _ in range(page_count):
        resource_ids.append(len(objects) + 1)
        objects.append(_font_resources(font_ids))

    page_ids = []
    for resources_id in resource_ids:
        page_ids.append(len(objects) + 1)
        objects.append(
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources "
            + str(resources_id).encode("ascii")
            + b" 0 R /Contents "
            + str(content_id).encode("ascii")
            + b" 0 R >>"
        )
    return _finish_pages(objects, page_ids)


def make_workloads() -> dict[str, Workload]:
    sparse_codes = [1] * TYPE0_GLYPHS
    dense_codes = list(range(1, TYPE0_GLYPHS + 1))
    font_codes = [[1] * (TYPE0_GLYPHS // FONT_COUNT) for _ in range(FONT_COUNT)]

    return {
        "tiny-simple": (_simple_text_workload(), b"GlyphJet\n\x0c"),
        "literal-large": (
            _literal_workload(LITERAL_GLYPHS, 1),
            b"A" * LITERAL_GLYPHS + b"\n\x0c",
        ),
        "literal-fragmented": (
            _literal_workload(LITERAL_GLYPHS, LITERAL_GLYPHS),
            b"A" * LITERAL_GLYPHS + b"\n\x0c",
        ),
        "type0-literal-composite": (
            _type0_workload(
                [list(range(0x180, 0x180 + TYPE0_GLYPHS))],
                TYPE0_GLYPHS,
                literal_codes=True,
                code_start=0x180,
            ),
            _gold(TYPE0_GLYPHS),
        ),
        "type0-sparse-cmap": (
            _type0_workload([sparse_codes], 1),
            _gold(TYPE0_GLYPHS),
        ),
        "type0-dense-cmap": (
            _type0_workload([dense_codes], TYPE0_GLYPHS),
            _gold(TYPE0_GLYPHS),
        ),
        "shared-font": (
            _type0_workload(
                font_codes,
                1,
                font_count=1,
                shared=True,
            ),
            _gold(TYPE0_GLYPHS),
        ),
        "multiple-fonts": (
            _type0_workload(
                font_codes,
                1,
                font_count=FONT_COUNT,
                shared=False,
            ),
            _gold(TYPE0_GLYPHS),
        ),
        "uncompressed-content": (
            _type0_workload([sparse_codes], 1),
            _gold(TYPE0_GLYPHS),
        ),
        "compressed-content": (
            _type0_workload([sparse_codes], 1, compressed=True),
            _gold(TYPE0_GLYPHS),
        ),
        "repeated-forms": (
            _repeated_forms_workload(FORM_REPETITIONS),
            _gold(FORM_REPETITIONS),
        ),
        "large-pages": (
            _large_pages_workload(PAGE_COUNT),
            _page_gold(PAGE_COUNT),
        ),
        "shared-font-distinct-resources": (
            _shared_font_distinct_resources_workload(PAGE_COUNT),
            _page_gold(PAGE_COUNT),
        ),
        "bounded-rejection": (
            _repeated_forms_workload(65_537, rejection=True),
            None,
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_dir", type=Path, help="directory for generated PDFs and gold")
    args = parser.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    for name, (pdf, gold) in make_workloads().items():
        pdf_path = args.output_dir / f"{name}.pdf"
        pdf_path.write_bytes(pdf)
        print(f"wrote {pdf_path} ({len(pdf)} bytes)")
        if gold is not None:
            gold_path = pdf_path.with_suffix(".pdf.gold")
            gold_path.write_bytes(gold)
            print(f"wrote {gold_path} ({len(gold)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
