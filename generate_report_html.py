import sqlite3
import json
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("generate_report_html")

DB_PATH = "jobs.db"
OUTPUT_FILE = "raport.html"

def generate_report():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    # KPI data
    c.execute("SELECT count(*) as total FROM jobs")
    total = c.fetchone()["total"]
    
    c.execute("SELECT count(*) as poor FROM jobs WHERE classification = 'Poor Fit'")
    poor = c.fetchone()["poor"]
    
    c.execute("SELECT count(*) as good FROM jobs WHERE classification IN ('Strong Fit', 'Good Fit')")
    good = c.fetchone()["good"]
    
    c.execute("SELECT count(*) as confident FROM jobs WHERE confidence > 50")
    confident = c.fetchone()["confident"]
    
    # Risk factors
    c.execute("SELECT risk_level, count(*) as count FROM risk_factors GROUP BY risk_level")
    risk_data = {r["risk_level"]: r["count"] for r in c.fetchall()}
    
    conn.close()
    
    html = f"""<!DOCTYPE html>
<html lang="pl">
<head>
    <meta charset="UTF-8">
    <title>JobHunter — Raport analityczny</title>
    <style>
        :root {{ --primary: #1F4E78; --bg: #F8FAFC; --card: #FFFFFF; --border: #E2E8F0; --text: #1E293B; --warning: #D97706; --danger: #DC2626; --success: #16A34A; }}
        body {{ font-family: Inter, sans-serif; background-color: var(--bg); color: var(--text); padding: 20px; }}
        .dashboard {{ max-width: 1000px; margin: auto; }}
        .header {{ margin-bottom: 20px; }}
        .kpi-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 15px; margin-bottom: 20px; }}
        .card {{ background: var(--card); border: 1px solid var(--border); padding: 15px; border-radius: 6px; }}
        .card h3 {{ margin: 0; font-size: 14px; color: #64748B; }}
        .card p {{ margin: 5px 0 0; font-size: 20px; font-weight: bold; }}
    </style>
</head>
<body>
    <div class="dashboard">
        <div class="header">
            <h1>JobHunter — Raport analityczny</h1>
            <p>Stan na: {datetime.now().strftime('%Y-%m-%d %H:%M')}</p>
        </div>
        <div class="kpi-grid">
            <div class="card"><h3>Wszystkie aplikacje</h3><p>{total}</p></div>
            <div class="card"><h3>Odrzucone (Poor Fit)</h3><p>{poor}</p></div>
            <div class="card"><h3>Wysoki Fit</h3><p>{good}</p></div>
            <div class="card"><h3>Wysoka pewność</h3><p>{confident}</p></div>
            <div class="card"><h3>Ryzyko Wysokie</h3><p>{risk_data.get('Wysokie', 0)}</p></div>
            <div class="card"><h3>Ryzyko Niskie</h3><p>{risk_data.get('Niskie', 0)}</p></div>
        </div>
    </div>
</body>
</html>"""
    
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(html)
    logger.info(f"Raport {OUTPUT_FILE} wygenerowany.")

if __name__ == "__main__":
    generate_report()
