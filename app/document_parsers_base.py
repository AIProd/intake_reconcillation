from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class ParsedDocument:
    text: str
    parser_backend: str
    ocr_applied: Optional[bool] = None
    parser_notes: List[str] = field(default_factory=list)
    page_texts: List[str] = field(default_factory=list)


class DocumentParser:
    backend_name = "base"

    def parse(self, source_path: str) -> ParsedDocument:
        raise NotImplementedError
