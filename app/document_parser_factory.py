from __future__ import annotations

from app.config import settings
from app.document_parsers_base import DocumentParser
from app.docling_parser import DoclingParser
from app.local_ocr_parser import LocalOCRParser


SUPPORTED_PARSERS = {
    "docling": DoclingParser,
    "local_ocr": LocalOCRParser,
}


def get_document_parser(parser_backend: str | None = None) -> DocumentParser:
    backend = (parser_backend or settings.parser_backend).strip().lower()
    if backend not in SUPPORTED_PARSERS:
        raise ValueError(
            f"Unsupported parser backend '{backend}'. Supported backends: {sorted(SUPPORTED_PARSERS)}"
        )
    return SUPPORTED_PARSERS[backend]()
