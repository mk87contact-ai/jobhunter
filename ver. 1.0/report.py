import json
from db import get_conn


def _safe_json(raw, default):
    if not raw:
        return default
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return default


def generate_report(days=1, min_score=70, version=None):
    query = """
        SELECT score, classification, confidence, title, company, location, url,
               score_reason, ats_keywords, company_report, company_confidence,
               key_factors, analysis_version
        FROM jobs
        WHERE score >= ?
          AND created_at >= datetime('now', '-' || ? || ' days')
    """
    params = [min_score, days]
    if version:
        query += " AND analysis_version = ?"
        params.append(version)
    query += " ORDER BY score DESC"

    with get_conn() as conn:
        c = conn.cursor()
        c.execute(query, params)
        rows = c.fetchall()

    if not rows:
        print("Brak ofert spełniających kryteria.")
        return

    for r in rows:
        kw = _safe_json(r["ats_keywords"], [])
        facts = _safe_json(r["key_factors"], {})
        print("=" * 60)
        print(f"{r['classification']} — {r['score']}/100  [analiza v{r['analysis_version']}]")
        print(f"Confidence: {r['confidence']}/100")
        print(f"{r['title']}")
        print(f"{r['company']} — {r['location']}")
        print(f"Link: {r['url']}")
        decision = "APPLY" if r["score"] >= 70 else "WATCH" if r["score"] >= 55 else "SKIP"
        print(f"\nDECISION: {decision}")
        print(f"WHY: {r['score_reason']}")
        print(f"\nATS KEYWORDS: {', '.join(kw)}")
        print(f"\nCOMPANY: {r['company_report']} (confidence: {r['company_confidence']})")
        print("\nKEY FACTORS:")
        for k, v in facts.items():
            print(f"  • {k}: {v}")
        print("=" * 60 + "\n")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--days", type=int, default=1)
    parser.add_argument("--min-score", type=int, default=70)
    parser.add_argument("--version", type=str, default=None,
                         help="Pokaż tylko oferty ocenione konkretną wersją analizy (np. 1.2)")
    args = parser.parse_args()
    generate_report(args.days, args.min_score, args.version)
