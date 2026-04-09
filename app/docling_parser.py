from __future__ import annotations

from pathlib import Path

from app.document_parsers_base import DocumentParser, ParsedDocument


class DoclingParser(DocumentParser):
    backend_name = "docling"

    def parse(self, source_path: str) -> ParsedDocument:
        try:
            from docling.document_converter import DocumentConverter
        except Exception as exc:
            raise ImportError(
                "Docling is not installed. Install it with `pip install docling` or switch PARSER_BACKEND=local_ocr."
            ) from exc

        source_path = str(Path(source_path))
        converter = DocumentConverter()
        result = converter.convert(source_path)

        markdown_text = result.document.export_to_markdown().strip()
        if not markdown_text:
            raise ValueError("Docling conversion succeeded but returned empty markdown output.")

        notes = [
            "Used Docling as the document parsing layer.",
            "Docling gives a stronger reusable base for PDF understanding than a handwritten OCR stack.",
            "If you expect heavily handwritten intake forms, a stronger OCR/form parser may still be needed.",
        ]
        return ParsedDocument(
            text=markdown_text,
            parser_backend=self.backend_name,
            ocr_applied=None,
            parser_notes=notes,
            page_texts=[markdown_text],
        )
