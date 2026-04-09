from app.normalization import TerminologyNormalizer
from app.config import settings


def test_exact_match_condition():
    normalizer = TerminologyNormalizer(settings.normalization_path, threshold=88)
    result = normalizer.match("conditions", "HTN")
    assert result.normalized == "hypertension"


def test_exact_match_medication_brand_generic():
    normalizer = TerminologyNormalizer(settings.normalization_path, threshold=88)
    result = normalizer.match("medications", "Lipitor")
    assert result.normalized == "atorvastatin"
