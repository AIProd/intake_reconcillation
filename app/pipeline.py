from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

from app.document_parser_factory import get_document_parser
from app.llm_client import IntakeExtractorClient
from app.normalization import normalize_extraction
from app.schemas import IntakeExtraction, ReviewOutput


class IntakeReconciliationPipeline:
    def __init__(self, parser_backend: str | None = None) -> None:
        self.extractor = IntakeExtractorClient()
        self.document_parser = get_document_parser(parser_backend)

    def run(self, pdf_path: str | Path) -> ReviewOutput:
        pdf_path = Path(pdf_path)
        parsed_document = self.document_parser.parse(str(pdf_path))
        extracted = self.extractor.extract(parsed_document.text)
        normalized = normalize_extraction(extracted)
        quality_flags = build_quality_flags(
            raw_text=parsed_document.text,
            extraction=normalized,
            ocr_applied=parsed_document.ocr_applied,
            parser_backend=parsed_document.parser_backend,
        )
        validated = IntakeExtraction.model_validate(normalized)
        note_draft = build_note_draft(validated)

        return ReviewOutput(
            file_name=pdf_path.name,
            parser_backend=parsed_document.parser_backend,
            ocr_applied=parsed_document.ocr_applied,
            parser_notes=parsed_document.parser_notes,
            raw_text_preview=parsed_document.text[:4000],
            extraction=validated,
            note_draft=note_draft,
            quality_flags=quality_flags,
        )


def build_quality_flags(
    raw_text: str,
    extraction: Dict[str, Any],
    ocr_applied: bool | None,
    parser_backend: str,
) -> List[str]:
    flags = []

    if parser_backend == "local_ocr":
        flags.append(
            "Local OCR/parser backend is useful for a simple demo, but Docling or a stronger form parser is a better reusable base."
        )

    if ocr_applied is True:
        flags.append("OCR was applied because the PDF appeared scanned or had weak embedded text.")
    elif ocr_applied is None:
        flags.append("OCR behavior is managed by the selected parser backend and may not be reported explicitly.")

    if len(raw_text.strip()) < 300:
        flags.append("Very little text was extracted; review parser quality before trusting the output.")

    if not extraction.get("medications"):
        flags.append("No medications extracted.")
    if not extraction.get("allergies"):
        flags.append("No allergies extracted.")
    if not extraction.get("pmh"):
        flags.append("No PMH items extracted.")
    if not extraction.get("symptom_history"):
        flags.append("No symptom history extracted.")

    low_conf_count = 0
    for section in ["medications", "allergies", "pmh", "symptom_history"]:
        for item in extraction.get(section, []):
            confidence = float(item.get("confidence", 0.0) or 0.0)
            if confidence < 0.65:
                low_conf_count += 1

    if low_conf_count:
        flags.append(f"{low_conf_count} extracted item(s) have confidence below 0.65.")

    return flags


def build_note_draft(extraction: IntakeExtraction) -> str:
    meds = _format_list(
        [
            _join_parts(
                item.normalized_name or item.raw_name,
                item.dose,
                item.frequency,
                item.route,
            )
            for item in extraction.medications
        ]
    )
    allergies = _format_list(
        [
            _join_parts(item.normalized_name or item.raw_name, item.reaction)
            for item in extraction.allergies
        ]
    )
    pmh = _format_list([item.normalized_name or item.raw_name for item in extraction.pmh])
    symptoms = _format_list(
        [
            _join_parts(
                item.normalized_name or item.raw_name,
                item.duration,
                item.frequency,
                item.severity,
            )
            for item in extraction.symptom_history
        ]
    )

    lines = [
        "INTAKE RECONCILIATION DRAFT",
        f"Patient: {extraction.patient_name or 'Unknown'}",
        f"DOB: {extraction.date_of_birth or 'Unknown'}",
        f"Chief complaint: {extraction.chief_complaint or 'Not clearly stated'}",
        "",
        f"Medications: {meds}",
        f"Allergies: {allergies}",
        f"Past medical history: {pmh}",
        f"Symptom history: {symptoms}",
        "",
        "This draft is AI-assisted and requires staff review before chart reconciliation or EMR entry.",
    ]
    return "\n".join(lines)


def _format_list(values: List[str]) -> str:
    clean = [x for x in values if x and x.strip()]
    return "; ".join(clean) if clean else "None clearly extracted"


def _join_parts(*parts: str | None) -> str:
    return " | ".join([str(x).strip() for x in parts if x and str(x).strip()])
