import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from unittest.mock import patch
from cv_tailoring import match_profile_to_job

def test_match_profile_to_job():
    # Mock data
    mock_profile = {
        "skills": "Python, Django",
        "summary": "Experienced dev",
        "projects": "",
        "certifications": "",
        "achievements": "Built AWS infrastructure"
    }
    
    mock_job_reqs = {
        "required_skills": ["Python"],
        "ats_keywords": ["AWS"]
    }
    
    with patch('cv_tailoring.fetch_one', return_value=mock_profile), \
         patch('cv_tailoring.analyze_job_requirements', return_value=mock_job_reqs):
        
        matches = match_profile_to_job(1, 1)
        
        assert len(matches) == 2
        # Python powinien być SILNY (w profilu)
        assert matches[0]["requirement"] == "Python"
        assert matches[0]["confidence"] == "SILNY"
        # AWS powinien być CZĘŚCIOWY (w achievementach/doświadczeniu)
        assert matches[1]["requirement"] == "AWS"
        assert matches[1]["confidence"] == "CZĘŚCIOWY"

def test_match_profile_to_job_brak():
    mock_profile = {"skills": "Java"}
    mock_job_reqs = {"required_skills": ["Python"], "ats_keywords": []}
    
    with patch('cv_tailoring.fetch_one', return_value=mock_profile), \
         patch('cv_tailoring.analyze_job_requirements', return_value=mock_job_reqs):
        
        matches = match_profile_to_job(1, 1)
        assert matches[0]["confidence"] == "BRAK"
