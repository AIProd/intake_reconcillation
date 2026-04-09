from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()


BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_DIR = BASE_DIR / "config"


@dataclass(frozen=True)
class Settings:
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-5.2")
    ocr_lang: str = os.getenv("OCR_LANG", "eng")
    fuzzy_match_threshold: int = int(os.getenv("FUZZY_MATCH_THRESHOLD", "88"))
    normalization_path: Path = CONFIG_DIR / "normalization.yaml"
    parser_backend: str = os.getenv("PARSER_BACKEND", "docling")


settings = Settings()
