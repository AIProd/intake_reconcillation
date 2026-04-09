from __future__ import annotations

import json
import re
from typing import Any, Dict

from openai import OpenAI

from app.config import settings


SYSTEM_PROMPT = """
You are a clinical document extraction assistant.
Your task is to extract structured patient intake information from OCR text.

Rules:
- Return JSON only. No markdown.
- Do not invent values.
- If uncertain, leave the field null or empty.
- Extract only what is supported by the text.
- Every extracted item must include at least one short evidence snippet when possible.
- Confidence must be a number between 0 and 1.
- Keep snippets short and literal.
- Page numbers are 1-based and should match the OCR page separators.

Expected JSON shape:
{
  "patient_name": "string or null",
  "date_of_birth": "string or null",
  "chief_complaint": "string or null",
  "medications": [
    {
      "raw_name": "string",
      "dose": "string or null",
      "frequency": "string or null",
      "route": "string or null",
      "status": "current | prior | unknown | null",
      "confidence": 0.0,
      "evidence": [{"page": 1, "snippet": "string"}]
    }
  ],
  "allergies": [
    {
      "raw_name": "string",
      "reaction": "string or null",
      "severity": "mild | moderate | severe | unknown | null",
      "confidence": 0.0,
      "evidence": [{"page": 1, "snippet": "string"}]
    }
  ],
  "pmh": [
    {
      "raw_name": "string",
      "status": "active | resolved | history | unknown | null",
      "onset": "string or null",
      "confidence": 0.0,
      "evidence": [{"page": 1, "snippet": "string"}]
    }
  ],
  "symptom_history": [
    {
      "raw_name": "string",
      "duration": "string or null",
      "frequency": "string or null",
      "severity": "string or null",
      "modifiers": "string or null",
      "confidence": 0.0,
      "evidence": [{"page": 1, "snippet": "string"}]
    }
  ],
  "extractor_notes": ["string"]
}
""".strip()


class IntakeExtractorClient:
    def __init__(self) -> None:
        if not settings.openai_api_key:
            raise ValueError("OPENAI_API_KEY is missing. Add it to your environment or .env file.")
        self.client = OpenAI(api_key=settings.openai_api_key)

    def extract(self, raw_text: str) -> Dict[str, Any]:
        if not raw_text.strip():
            raise ValueError("No text available for extraction.")

        response = self.client.responses.create(
            model=settings.openai_model,
            temperature=0,
            instructions=SYSTEM_PROMPT,
            input=(
                "Extract structured intake data from the following OCR text. "
                "Return JSON only.\n\n"
                f"OCR TEXT:\n{raw_text[:120000]}"
            ),
        )
        parsed = _safe_json_loads(response.output_text)
        return parsed


def _safe_json_loads(text: str) -> Dict[str, Any]:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?", "", text).strip()
        text = re.sub(r"```$", "", text).strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, flags=re.DOTALL)
        if not match:
            raise
        return json.loads(match.group(0))
