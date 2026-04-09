from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, Optional, Tuple

import yaml
from rapidfuzz import fuzz, process

from app.config import settings


@dataclass
class MatchResult:
    raw: str
    normalized: Optional[str]
    score: float
    matched_variant: Optional[str]


class TerminologyNormalizer:
    def __init__(self, yaml_path: Path, threshold: int = 88) -> None:
        with open(yaml_path, "r", encoding="utf-8") as file:
            self.catalog = yaml.safe_load(file) or {}
        self.threshold = threshold

    def _flatten_catalog(self, category: str) -> Dict[str, str]:
        items = self.catalog.get(category, {}) or {}
        flat = {}
        for canonical, variants in items.items():
            flat[canonical.lower()] = canonical
            for variant in variants:
                flat[str(variant).lower()] = canonical
        return flat

    def match(self, category: str, raw_value: Optional[str]) -> MatchResult:
        raw_value = (raw_value or "").strip()
        if not raw_value:
            return MatchResult(raw="", normalized=None, score=0.0, matched_variant=None)

        flat = self._flatten_catalog(category)
        if not flat:
            return MatchResult(raw=raw_value, normalized=None, score=0.0, matched_variant=None)

        lowered = raw_value.lower()
        if lowered in flat:
            return MatchResult(
                raw=raw_value,
                normalized=flat[lowered],
                score=100.0,
                matched_variant=lowered,
            )

        best = process.extractOne(
            lowered,
            list(flat.keys()),
            scorer=fuzz.WRatio,
        )
        if best is None:
            return MatchResult(raw=raw_value, normalized=None, score=0.0, matched_variant=None)

        matched_variant, score, _ = best
        if score >= self.threshold:
            return MatchResult(
                raw=raw_value,
                normalized=flat[matched_variant],
                score=float(score),
                matched_variant=matched_variant,
            )

        return MatchResult(
            raw=raw_value,
            normalized=None,
            score=float(score),
            matched_variant=matched_variant,
        )


def normalize_extraction(extraction: dict) -> dict:
    normalizer = TerminologyNormalizer(
        yaml_path=settings.normalization_path,
        threshold=settings.fuzzy_match_threshold,
    )

    for med in extraction.get("medications", []):
        result = normalizer.match("medications", med.get("raw_name"))
        med["normalized_name"] = result.normalized or med.get("raw_name")
        med["confidence"] = round(_boost_confidence(med.get("confidence", 0.0), result.score), 2)

    for allergy in extraction.get("allergies", []):
        result = normalizer.match("allergies", allergy.get("raw_name"))
        allergy["normalized_name"] = result.normalized or allergy.get("raw_name")
        allergy["confidence"] = round(
            _boost_confidence(allergy.get("confidence", 0.0), result.score),
            2,
        )

    for pmh in extraction.get("pmh", []):
        result = normalizer.match("conditions", pmh.get("raw_name"))
        pmh["normalized_name"] = result.normalized or pmh.get("raw_name")
        pmh["confidence"] = round(_boost_confidence(pmh.get("confidence", 0.0), result.score), 2)

    for symptom in extraction.get("symptom_history", []):
        result = normalizer.match("symptoms", symptom.get("raw_name"))
        symptom["normalized_name"] = result.normalized or symptom.get("raw_name")
        symptom["confidence"] = round(
            _boost_confidence(symptom.get("confidence", 0.0), result.score),
            2,
        )

    return extraction


def _boost_confidence(current: float, match_score: float) -> float:
    current = float(current or 0.0)
    if current > 1:
        current = current / 100.0

    if match_score >= 95:
        current = max(current, 0.92)
    elif match_score >= 88:
        current = max(current, 0.82)
    elif match_score >= 75:
        current = max(current, 0.68)

    return min(max(current, 0.0), 1.0)
