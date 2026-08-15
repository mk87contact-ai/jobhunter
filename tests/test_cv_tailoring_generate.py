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
            "description": "Must have B2B experience."
        }
        mock_fetch_one.return_value = {
            "profile_name": "Michał Kosiński",
            "headline": "Senior Product Manager",
            "summary": "Experienced PM.",
            "achievements": "10 years.",
            "skills": "B2B, Management",
            "education": "University",
            "certifications": "None"
        }
        mock_match.return_value = [
            {"requirement": "B2B", "candidate_match": "Znaleziono w profilu", "confidence": "SILNY"}
        ]
        
        yield mock_get_job, mock_fetch_one, mock_match

def test_generate_tailored_cv(mock_db):
    cv = generate_tailored_cv(1, 1)
    assert "# Michał Kosiński" in cv
    assert "## Senior Product Manager" in cv
    assert "B2B" in cv

def test_generate_cover_letter(mock_db):
    cl = generate_cover_letter(1, 1)
    assert "Szanowni Państwo," in cl
    assert "Tech Corp" in cl
    assert "B2B" in cl
