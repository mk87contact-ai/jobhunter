from db import fetch_one
from datetime import datetime
from config import ALERT_THRESHOLD_GROQ_DAILY, ALERT_THRESHOLD_ADZUNA_DAILY, ALERT_THRESHOLD_SERPAPI_MONTHLY

def count_groq_analyses_today() -> int:
    today = datetime.now().strftime("%Y-%m-%d")
    query = "SELECT COUNT(*) as count FROM usage_log WHERE service='groq' AND action='analyze' AND created_at LIKE ?"
    result = fetch_one(query, (f"{today}%",))
    return result['count'] if result else 0

def count_adzuna_requests_today() -> int:
    today = datetime.now().strftime("%Y-%m-%d")
    query = "SELECT COUNT(*) as count FROM usage_log WHERE service='adzuna' AND action='request' AND created_at LIKE ?"
    result = fetch_one(query, (f"{today}%",))
    return result['count'] if result else 0

def count_serpapi_searches_this_month() -> int:
    this_month = datetime.now().strftime("%Y-%m")
    query = "SELECT COUNT(*) as count FROM usage_log WHERE service='serpapi' AND action='search' AND created_at LIKE ?"
    result = fetch_one(query, (f"{this_month}%",))
    return result['count'] if result else 0

def check_limits():
    groq = count_groq_analyses_today()
    adzuna = count_adzuna_requests_today()
    serpapi = count_serpapi_searches_this_month()
    
    status = "OK"
    if groq >= ALERT_THRESHOLD_GROQ_DAILY or adzuna >= ALERT_THRESHOLD_ADZUNA_DAILY or serpapi >= ALERT_THRESHOLD_SERPAPI_MONTHLY:
        status = "CRITICAL"
    elif groq >= ALERT_THRESHOLD_GROQ_DAILY * 0.8 or adzuna >= ALERT_THRESHOLD_ADZUNA_DAILY * 0.8 or serpapi >= ALERT_THRESHOLD_SERPAPI_MONTHLY * 0.8:
        status = "WARNING"
        
    return {"status": status, "groq": groq, "adzuna": adzuna, "serpapi": serpapi}

if __name__ == "__main__":
    limits = check_limits()
    if limits["status"] != "OK":
        print(f"[{limits['status']}] API Usage: {limits}")
