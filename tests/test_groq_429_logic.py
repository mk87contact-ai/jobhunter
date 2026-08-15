import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import sqlite3
from datetime import datetime
from db import init_db, DB_PATH
from scorer import fallback_analysis

# 1. Setup DB
init_db()

# 4. Simulate fallback
analysis = fallback_analysis("Limit reached", is_429=True)
assert analysis.get("is_429") is True, "Analysis should indicate 429"

print("Test passed!")
