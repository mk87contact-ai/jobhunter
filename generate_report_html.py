import bootstrap_paths  # noqa: F401 (dodaje ścieżki do przeniesionych modułów)
import sqlite3
import json
from datetime import datetime, timedelta
import logging
import os
import html
import sys
import monitor

from pathlib import Path
from urllib.parse import urlparse

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("generate_report_html")

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "jobs.db"
OUTPUT_FILE = BASE_DIR / "raport.html"

def sanitize_url(url):
    """Walidacja schematu i escaping URL."""
    if not url:
        return "#"
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        return "#"
    return html.escape(url)

# Mapping for industries based on keywords (simplified version)
INDUSTRY_MAP = {
    "Medyczne": ["medyczny", "szpital", "healthcare", "usg", "ultrasound"],
    "Sprzedaż": ["sprzedaż", "sales", "account manager", "handlowiec"],
    "Logistyka": ["logistyka", "transport", "flota", "fleet"],
    "Zarządzanie": ["manager", "kierownik", "pmo", "dyrektor"],
    "B2B": ["b2b", "kontrakt", "przetarg"],
    "Ratownictwo": ["ratownik", "ratownictwo", "emergency"]
}

def generate_report():
    if not os.path.exists(DB_PATH):
        logger.error(f"Baza {DB_PATH} nie istnieje!")
        return

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    # 1. KPI Data
    c.execute("SELECT count(*) as total FROM jobs")
    total = c.fetchone()["total"]
    if total == 0:
        logger.warning("Brak danych w bazie - raport będzie pusty.")
    
    c.execute("SELECT count(*) as poor FROM jobs WHERE classification = 'Poor Fit'")
    poor_count = c.fetchone()["poor"]
    
    c.execute("SELECT count(*) as good_strong FROM jobs WHERE classification IN ('Strong Fit', 'Good Fit')")
    good_strong_count = c.fetchone()["good_strong"]
    
    c.execute("SELECT count(*) as high_confidence FROM jobs WHERE confidence > 50")
    high_confidence = c.fetchone()["high_confidence"]
    
    # 2. Funnel Data
    funnel = {}
    for cls in ["Strong Fit", "Good Fit", "Weak Fit", "Poor Fit"]:
        c.execute("SELECT count(*) as c FROM jobs WHERE classification = ?", (cls,))
        funnel[cls] = c.fetchone()["c"]

    # 3. Time Series (last 30 days)
    today = datetime.now()
    dates = [(today - timedelta(days=i)).strftime('%Y-%m-%d') for i in range(29, -1, -1)]
    time_series = {}
    for d in dates:
        c.execute("SELECT count(*) as c FROM jobs WHERE date(created_at) = ?", (d,))
        time_series[d] = c.fetchone()["c"]

    # 4. Industry Breakdown
    c.execute("SELECT ats_keywords FROM jobs")
    rows = c.fetchall()
    industry_counts = {k: 0 for k in INDUSTRY_MAP.keys()}
    industry_counts["Inne"] = 0
    for row in rows:
        keywords = json.loads(row["ats_keywords"] or "[]")
        found = False
        for ind, terms in INDUSTRY_MAP.items():
            if any(term.lower() in " ".join(keywords).lower() for term in terms):
                industry_counts[ind] += 1
                found = True
        if not found:
            industry_counts["Inne"] += 1

    # 5. Risk Factors
    c.execute("SELECT risk_level, count(*) as count FROM risk_factors GROUP BY risk_level")
    risk_data = {r["risk_level"]: r["count"] for r in c.fetchall()}

    # NEW: Funnel Metrics
    sys.path.append(str(BASE_DIR))
    from db import compute_funnel_metrics
    funnel_metrics = compute_funnel_metrics()
    
    # NEW: API Limits
    from config import ALERT_THRESHOLD_GROQ_DAILY, ALERT_THRESHOLD_ADZUNA_DAILY, ALERT_THRESHOLD_SERPAPI_MONTHLY
    limits = monitor.check_limits()
    
    def get_color(status):
        if status == 'OK': return 'green'
        if status == 'WARNING': return 'orange'
        return 'red'
    
    api_section = f"""
    <section>
        <h2>Limity API</h2>
        <p>Status: <span style="color: {get_color(limits['status'])}"><strong>{limits['status']}</strong></span></p>
        <ul>
            <li>Groq (Dzisiaj): {limits['groq']} / {ALERT_THRESHOLD_GROQ_DAILY}</li>
            <li>Adzuna (Dzisiaj): {limits['adzuna']} / {ALERT_THRESHOLD_ADZUNA_DAILY}</li>
            <li>SerpApi (Miesiąc): {limits['serpapi']} / {ALERT_THRESHOLD_SERPAPI_MONTHLY}</li>
        </ul>
    </section>
    """

    # 6. Recent 20 Offers
    c.execute("SELECT title, company, location, score, classification, url, priority, next_action FROM jobs ORDER BY created_at DESC LIMIT 20")
    recent_jobs = c.fetchall()

    conn.close()

    # HTML Generation
    html_content = f"""<!DOCTYPE html>
    <html lang="pl">
    <head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>JobHunter — Raport Analityczny</title>
    <style>
        :root {{ 
            --primary: #1F4E78; --bg: #F8FAFC; --card: #FFFFFF; 
            --border: #E2E8F0; --text: #1E293B; --muted: #64748B;
            --warning: #D97706; --danger: #DC2626; --success: #16A34A;
            --weak: #94A3B8;
        }}
        body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: var(--bg); color: var(--text); margin: 0; padding: 20px; }}
        .container {{ max-width: 1100px; margin: auto; }}
        header {{ margin-bottom: 30px; border-bottom: 2px solid var(--primary); padding-bottom: 10px; }}
        h1 {{ margin: 0; color: var(--primary); font-size: 28px; }}
        .meta {{ color: var(--muted); font-size: 14px; margin-top: 5px; }}

        .section-title {{ font-size: 18px; font-weight: bold; margin: 25px 0 15px; color: var(--primary); text-transform: uppercase; letter-spacing: 1px; }}

        /* KPI Grid */
        .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 15px; }}
        .card {{ background: var(--card); border: 1px solid var(--border); padding: 20px; border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,0.05); }}
        .card h3 {{ margin: 0; font-size: 13px; color: var(--muted); text-transform: uppercase; }}
        .card p {{ margin: 10px 0 0; font-size: 24px; font-weight: bold; color: var(--primary); }}

        /* Funnel */
        .funnel {{ display: flex; align-items: stretch; height: 60px; border-radius: 8px; overflow: hidden; margin-bottom: 10px; border: 1px solid var(--border); }}
        .funnel-segment {{ display: flex; align-items: center; justify-content: center; color: white; font-weight: bold; font-size: 12px; transition: width 0.3s; }}
        .funnel-legend {{ display: flex; gap: 20px; font-size: 13px; margin-top: 10px; }}
        .legend-item {{ display: flex; align-items: center; gap: 5px; }}
        .dot {{ width: 12px; height: 12px; border-radius: 50%; }}

        /* Charts */
        .charts-row {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }}
        .chart-box {{ background: var(--card); border: 1px solid var(--border); padding: 15px; border-radius: 8px; }}
        .bar-container {{ display: flex; align-items: flex-end; height: 150px; gap: 4px; padding-top: 20px; }}
        .bar {{ background: var(--primary); flex: 1; min-width: 5px; border-radius: 2px 2px 0 0; position: relative; }}
        .bar:hover {{ background: var(--warning); }}
        .bar-label {{ font-size: 8px; color: var(--muted); transform: rotate(-45deg); margin-top: 15px; white-space: nowrap; }}

        .row-bar-container {{ display: flex; flex-direction: column; gap: 8px; }}
        .row-bar-item {{ display: flex; align-items: center; gap: 10px; }}
        .row-bar-label {{ width: 100px; font-size: 12px; color: var(--text); text-align: right; }}
        .row-bar-track {{ flex: 1; background: var(--bg); height: 12px; border-radius: 6px; overflow: hidden; border: 1px solid var(--border); }}
        .row-bar-fill {{ background: var(--primary); height: 100%; }}
        .row-bar-value {{ width: 30px; font-size: 12px; font-weight: bold; }}

        /* Table */
        table {{ width: 100%; border-collapse: collapse; background: var(--card); border-radius: 8px; overflow: hidden; margin-top: 10px; border: 1px solid var(--border); }}
        th {{ background: #F1F5F9; text-align: left; padding: 12px 15px; font-size: 13px; color: var(--muted); border-bottom: 2px solid var(--border); }}
        td {{ padding: 10px 15px; font-size: 14px; border-bottom: 1px solid var(--border); }}
        tr:hover {{ background: #F8FAFC; }}
        .tag {{ padding: 3px 8px; border-radius: 4px; font-size: 11px; font-weight: bold; text-transform: uppercase; }}
        .tag-strong {{ background: var(--success); color: white; }}
        .tag-good {{ background: #BFDBFE; color: var(--primary); }}
        .tag-weak {{ background: var(--weak); color: white; }}
        .tag-poor {{ background: #FEE2E2; color: var(--danger); }}
        a {{ color: var(--primary); text-decoration: none; font-weight: bold; }}
        a:hover {{ text-decoration: underline; }}
    </style>
    </head>
    <body>
    <div class="container">
        <header>
            <h1>JobHunter — Raport analityczny</h1>
            <div class="meta">Wygenerowano: {datetime.now().strftime('%Y-%m-%d %H:%M')} | Źródła: Adzuna, RemoteOK, Remotive</div>
        </header>

        <div class="section-title">Kluczowe wskaźniki (KPI)</div>
        <div class="kpi-grid">
            <div class="card"><h3>Wszystkie oferty</h3><p>{total}</p></div>
            <div class="card"><h3>Wysoki Fit (S+G)</h3><p>{good_strong_count}</p></div>
            <div class="card"><h3>Odrzucone (Poor)</h3><p>{poor_count}</p></div>
            <div class="card"><h3>Response Rate</h3><p>{(good_strong_count/total*100 if total > 0 else 0):.1f}%</p></div>
            <div class="card"><h3>Wysoka pewność</h3><p>{high_confidence}</p></div>
            <div class="card"><h3>Ryzyko Wysokie</h3><p>{risk_data.get('Wysokie', 0)}</p></div>
        </div>

        <div class="section-title">Lejek procesu (Funnel Metrics)</div>
        <div class="kpi-grid">
            <div class="card"><h3>Response Rate</h3><p>{funnel_metrics['response_rate']:.1f}%</p></div>
            <div class="card"><h3>Interview Rate</h3><p>{funnel_metrics['interview_rate']:.1f}%</p></div>
            <div class="card"><h3>Offer Rate</h3><p>{funnel_metrics['offer_rate']:.1f}%</p></div>
            <div class="card"><h3>Acceptance Rate</h3><p>{funnel_metrics['acceptance_rate']:.1f}%</p></div>
        </div>

        <div class="section-title">Lejek dopasowania (AI Match)</div>

        <div class="funnel">
            <div class="funnel-segment" style="width: {(funnel['Strong Fit']/total*100 if total > 0 else 0):.1f}%; background: var(--success);" title="Strong Fit">{funnel['Strong Fit'] if funnel['Strong Fit'] > 0 else ''}</div>
            <div class="funnel-segment" style="width: {(funnel['Good Fit']/total*100 if total > 0 else 0):.1f}%; background: #3B82F6;" title="Good Fit">{funnel['Good Fit'] if funnel['Good Fit'] > 0 else ''}</div>
            <div class="funnel-segment" style="width: {(funnel['Weak Fit']/total*100 if total > 0 else 0):.1f}%; background: var(--weak);" title="Weak Fit">{funnel['Weak Fit'] if funnel['Weak Fit'] > 0 else ''}</div>
            <div class="funnel-segment" style="width: {(funnel['Poor Fit']/total*100 if total > 0 else 0):.1f}%; background: var(--danger);" title="Poor Fit">{funnel['Poor Fit'] if funnel['Poor Fit'] > 0 else ''}</div>
        </div>
        <div class="funnel-legend">
            <div class="legend-item"><div class="dot" style="background: var(--success);"></div> Strong Fit</div>
            <div class="legend-item"><div class="dot" style="background: #3B82F6;"></div> Good Fit</div>
            <div class="legend-item"><div class="dot" style="background: var(--weak);"></div> Weak Fit</div>
            <div class="legend-item"><div class="dot" style="background: var(--danger);"></div> Poor Fit</div>
        </div>

        <div class="charts-row">
            <div>
                <div class="section-title">Aplikacje w czasie (30 dni)</div>
                <div class="chart-box">
                    <div class="bar-container">
                        {"".join([f'<div class="bar" style="height: {(c/max(time_series.values(), default=1)*100 if max(time_series.values(), default=1) > 0 else 0):.1f}%;" title="{d}: {c}"><span class="bar-label">{d[-5:]}</span></div>' for d, c in time_series.items()])}
                    </div>
                </div>
            </div>
            <div>
                <div class="section-title">Podział wg branży</div>
                <div class="chart-box">
                    <div class="row-bar-container">
                        {"".join([f'<div class="row-bar-item"><div class="row-bar-label">{ind}</div><div class="row-bar-track"><div class="row-bar-fill" style="width: {(count/total*100 if total > 0 else 0):.1f}%;"></div></div><div class="row-bar-value">{count}</div></div>' for ind, count in sorted(industry_counts.items(), key=lambda x: x[1], reverse=True)])}
                    </div>
                </div>
            </div>
        </div>
        {api_section}
        <div class="section-title">Ostatnie 20 ofert</div>
        <table>
            <thead>
                <tr>
                    <th>Tytuł</th>
                    <th>Firma</th>
                    <th>Lokalizacja</th>
                    <th>Score</th>
                    <th>Klasyfikacja</th>
                    <th>Priorytet</th>
                    <th>Następne działanie</th>
                    <th>Akcja</th>
                </tr>
            </thead>
            <tbody>
                {"".join([f'<tr><td>{html.escape(j["title"][:60])}{"..." if len(j["title"]) > 60 else ""}</td><td>{html.escape(j["company"])}</td><td>{html.escape(j["location"])}</td><td>{j["score"]}</td><td><span class="tag tag-{j["classification"].split()[0].lower()}">{j["classification"]}</span></td><td>{j["priority"]}</td><td>{html.escape(j["next_action"] or "")}</td><td><a href="{sanitize_url(j["url"])}" target="_blank">Otwórz &rarr;</a></td></tr>' for j in recent_jobs])}
            </tbody>
        </table>
    </div>
</body>
</html>"""
    
    # Atomic write implementation
    temp_file = OUTPUT_FILE.with_suffix(".html.tmp")
    try:
        with open(temp_file, "w", encoding="utf-8") as f:
            f.write(html_content)
        os.replace(temp_file, OUTPUT_FILE)
        logger.info(f"Raport {OUTPUT_FILE} wygenerowany.")
    except Exception as e:
        if os.path.exists(temp_file):
            os.remove(temp_file)
        logger.error(f"Błąd podczas zapisu raportu: {e}")
        raise

if __name__ == "__main__":
    generate_report()
