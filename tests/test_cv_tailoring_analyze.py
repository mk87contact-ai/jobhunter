import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from unittest.mock import patch, MagicMock
from cv_tailoring import analyze_job_requirements

def test_analyze_job_requirements():
    # Mock db.get_job
    mock_job = {
        "title": "Senior Python Developer",
        "company": "Tech Corp",
        "location": "Remote",
        "description": "Wymagane: Python, Django. Mile widziane: AWS.",
        "ats_keywords": '["Python", "AWS"]',
        "key_factors": '{"employment_type": "B2B", "work_model": "Remote"}'
    }
    
    with patch('cv_tailoring.get_job', return_value=mock_job):
        result = analyze_job_requirements(1)
        
        assert result["title"] == "Senior Python Developer"
        assert result["seniority"] == "Senior"
        assert "Python" in result["required_skills"][0]
        assert "AWS" in result["nice_to_have"][0]
        assert result["ats_keywords"] == ["Python", "AWS"]
        assert result["employment_type"] == "B2B"
        assert result["remote_policy"] == "Remote"

def test_analyze_job_requirements_empty():
    with patch('cv_tailoring.get_job', return_value=None):
        result = analyze_job_requirements(999)
        assert result == {}
