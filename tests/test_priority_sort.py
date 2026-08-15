import pytest
from datetime import datetime

def test_priority_sorting():
    jobs = [
        {'id': 1, 'priority': 'LOW', 'score': 50, 'created_at': '2023-01-01'},
        {'id': 2, 'priority': 'CRITICAL', 'score': 10, 'created_at': '2023-01-01'},
        {'id': 3, 'priority': 'HIGH', 'score': 90, 'created_at': '2023-01-01'},
        {'id': 4, 'priority': 'MEDIUM', 'score': 80, 'created_at': '2023-01-01'},
    ]
    prio_map = {'CRITICAL': 4, 'HIGH': 3, 'MEDIUM': 2, 'LOW': 1}
    
    # Sortowanie: Priority desc, Score desc, Created_at desc
    jobs.sort(
        key=lambda j: (prio_map.get(j.get('priority', 'MEDIUM'), 2), 
                       j.get('score', 0) or 0, 
                       j.get('created_at', '')),
        reverse=True
    )
    
    # Oczekiwana kolejność: 2 (CRITICAL), 3 (HIGH), 4 (MEDIUM), 1 (LOW)
    assert jobs[0]['id'] == 2
    assert jobs[1]['id'] == 3
    assert jobs[2]['id'] == 4
    assert jobs[3]['id'] == 1
