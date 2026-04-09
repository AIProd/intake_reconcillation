from __future__ import annotations

from pathlib import Path

from app.document_parsers_base import DocumentParser, ParsedDocument
from app.ocr_utils import extract_text_from_pdf


class LocalOCRParser(DocumentParser):
    backend_name = "local_ocr"

    def parse(self, source_path: str) -> ParsedDocument:
        ocr_result = extract_text_from_pdf(Path(source_path))
        notes = [
            "Used local PyMuPDF + OCRmyPDF/Tesseract pipeline.",
            "This backend is simple and portable but weaker on messy handwriting and complex checkbox-heavy forms.",
        ]
        return ParsedDocument(
            text=ocr_result.text,
            parser_backend=self.backend_name,
            ocr_applied=ocr_result.ocr_applied,
            parser_notes=notes,
            page_texts=ocr_result.page_texts,
        )
