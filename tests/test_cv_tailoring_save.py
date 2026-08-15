import pytest
from unittest.mock import patch, MagicMock
from cv_tailoring import save_tailored_documents, generate_gap_report

@pytest.fixture
def mock_dependencies():
    with patch("cv_tailoring.generate_tailored_cv") as mock_gen_cv, \
         patch("cv_tailoring.generate_cover_letter") as mock_gen_cl, \
         patch("cv_tailoring.save_document") as mock_save, \
         patch("cv_tailoring.match_profile_to_job") as mock_match:
        
        mock_gen_cv.return_value = "# CV Content"
        mock_gen_cl.return_value = "Cover Letter Content"
        # application_folders.save_document zwraca ścieżkę (str)
        mock_save.side_effect = ["/app/applications/1_100/CV/tailored_cv.md", 
                                 "/app/applications/1_100/CoverLetters/cover_letter.md"]
        
        mock_match.return_value = [
            {"requirement": "Skills A", "confidence": "SILNY"},
            {"requirement": "Skills B", "confidence": "BRAK"}
        ]
        
        yield mock_gen_cv, mock_gen_cl, mock_save, mock_match

def test_save_tailored_documents(mock_dependencies):
    mock_gen_cv, mock_gen_cl, mock_save, _ = mock_dependencies
    
    paths = save_tailored_documents(1, 100, 1)
    
    assert paths["cv"] == "/app/applications/1_100/CV/tailored_cv.md"
    assert paths["cover_letter"] == "/app/applications/1_100/CoverLetters/cover_letter.md"
    assert mock_save.call_count == 2
    mock_save.assert_any_call(100, "CV", "tailored_cv.md", b"# CV Content")
    mock_save.assert_any_call(100, "CoverLetter", "cover_letter.md", b"Cover Letter Content")

def test_generate_gap_report(mock_dependencies):
    _, _, _, _ = mock_dependencies
    
    gaps = generate_gap_report(1, 1)
    assert len(gaps) == 1
    assert "Skills B" in gaps[0]
