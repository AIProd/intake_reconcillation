from __future__ import annotations

import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import List

import fitz

from app.config import settings


@dataclass
class OCRResult:
    text: str
    ocr_applied: bool
    page_texts: List[str]


def extract_text_from_pdf(pdf_path: str | Path) -> OCRResult:
    pdf_path = Path(pdf_path)
    doc = fitz.open(pdf_path)

    page_texts = []
    weak_pages = 0
    for page in doc:
        text = page.get_text("text", sort=True).strip()
        page_texts.append(text)
        if len(text) < 30:
            weak_pages += 1
    doc.close()

    needs_ocr = weak_pages > 0 or sum(len(x) for x in page_texts) < 120
    if not needs_ocr:
        return OCRResult(
            text=_join_pages(page_texts),
            ocr_applied=False,
            page_texts=page_texts,
        )

    if shutil.which("ocrmypdf"):
        ocr_texts = _ocr_with_ocrmypdf(pdf_path)
        return OCRResult(
            text=_join_pages(ocr_texts),
            ocr_applied=True,
            page_texts=ocr_texts,
        )

    ocr_texts = _ocr_with_pymupdf(pdf_path)
    return OCRResult(
        text=_join_pages(ocr_texts),
        ocr_applied=True,
        page_texts=ocr_texts,
    )


def _ocr_with_ocrmypdf(pdf_path: Path) -> List[str]:
    with tempfile.TemporaryDirectory() as tmp_dir:
        output_pdf = Path(tmp_dir) / f"ocr_{pdf_path.name}"
        cmd = [
            "ocrmypdf",
            "--skip-text",
            "--rotate-pages",
            "--deskew",
            "-l",
            settings.ocr_lang,
            str(pdf_path),
            str(output_pdf),
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        doc = fitz.open(output_pdf)
        page_texts = [page.get_text("text", sort=True).strip() for page in doc]
        doc.close()
        return page_texts


def _ocr_with_pymupdf(pdf_path: Path) -> List[str]:
    doc = fitz.open(pdf_path)
    page_texts = []
    for page in doc:
        text = page.get_text("text", sort=True).strip()
        if len(text) >= 30:
            page_texts.append(text)
            continue
        text_page = page.get_textpage_ocr(language=settings.ocr_lang, dpi=150, full=True)
        ocr_text = page.get_text("text", textpage=text_page, sort=True).strip()
        page_texts.append(ocr_text)
    doc.close()
    return page_texts


def _join_pages(page_texts: List[str]) -> str:
    chunks = []
    for idx, text in enumerate(page_texts, start=1):
        chunks.append(f"\n\n===== PAGE {idx} =====\n{text}")
    return "".join(chunks).strip()
