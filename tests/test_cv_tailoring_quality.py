import pytest
from unittest.mock import patch, MagicMock
from cv_tailoring import generate_tailored_cv, generate_cover_letter

@pytest.fixture
def mock_db():
    with patch("cv_tailoring.get_job") as mock_get_job, \
         patch("cv_tailoring.fetch_one") as mock_fetch_one, \
         patch("cv_tailoring.match_profile_to_job") as mock_match:
        
        mock_get_job.return_value = {
            "title": "Senior Product Manager",
            "company": "Tech Corp",
            "description": "Must have B2B experience and Sales."
        }
        mock_fetch_one.return_value = {
            "profile_name": "Michał Kosiński",
            "headline": "Product Manager",
            "summary": "Experienced PM.",
            "achievements": "10 years.",
            "skills": "B2B, Sales, Management",
            "education": "University",
            "certifications": "None"
        }
        mock_match.return_value = [
            {"requirement": "B2B", "candidate_match": "Znaleziono w profilu", "confidence": "SILNY"},
            {"requirement": "Sales", "candidate_match": "Znaleziono w profilu", "confidence": "SILNY"}
        ]
        
        yield mock_get_job, mock_fetch_one, mock_match

def test_generate_tailored_cv_quality(mock_db):
    cv = generate_tailored_cv(1, 1)
    assert "# Michał Kosiński" in cv
    assert "## Product Manager" in cv
    assert "B2B" in cv
    assert "Sales" in cv
    assert "[BRAK DANYCH]" not in cv

def test_generate_cover_letter_quality(mock_db):
    cl = generate_cover_letter(1, 1)
    assert "Michał Kosiński" in cl
    assert "Tech Corp" in cl
    assert "B2B" in cl
    assert "Sales" in cl
    # Sprawdzenie czy nie ma zakazanych ogólników
    assert "doskonale wpisuje się" not in cl
    assert "przyniosą wymierne korzyści" not in cl
