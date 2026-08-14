import pytest
from task_engine import generate_next_actions

def test_generate_next_actions():
    job_id = 1
    app_id = 1
    
    # Test DISCOVERED
    actions = generate_next_actions(job_id, app_id, 'DISCOVERED')
    assert len(actions) == 2
    assert actions[0]['description'] == "Przygotuj CV dopasowane do oferty"
    
    # Test SHORTLISTED
    actions = generate_next_actions(job_id, app_id, 'SHORTLISTED')
    assert len(actions) == 2
    assert actions[1]['description'] == "Zanotuj follow-up za 7 dni"
    
    # Test READY
    actions = generate_next_actions(job_id, app_id, 'READY')
    assert len(actions) == 1
    assert actions[0]['description'] == "Przygotuj list motywacyjny"
    
    # Test REJECTED
    actions = generate_next_actions(job_id, app_id, 'REJECTED')
    assert len(actions) == 0
