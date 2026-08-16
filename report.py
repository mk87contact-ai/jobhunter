import bootstrap_paths  # noqa: F401 (dodaje ścieżki do przeniesionych modułów)
import sqlite3
import json
import argparse
from db import DB_PATH

def generate_report(days=1, min_score=70):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute(
        """SELECT * FROM jobs
           WHERE score >= ? AND created_at >= datetime('now', '-' || ? || ' days')
           ORDER BY score DESC""",
        (min_score, days)
    )
    rows = [dict(r) for r in c.fetchall()]
    conn.close()

    if not rows:
        print("Brak ofert spełniających kryteria.")
        return

    for r in rows:
        print("=" * 60)
        print(f"{r['classification']} – {r['score']}/100 "
              f"(pewność {r['confidence']}%)")
        print(f"{r['title']} @ {r['company']} – {r['location']}")
        print(f"URL: {r['url']}   "
              f"STATUS: {'✅ Aplikowano' if r['applied'] else '⬜ Nie aplikowano'}")
        print(f"Powód: {r['score_reason']}")
        kw = json.loads(r['ats_keywords'] or '[]')
        print(f"ATS keywords: {', '.join(kw)}")
        print(f"Firma: {r['company_report']} "
              f"(pewność: {r['company_confidence']})")
        kf = json.loads(r['key_factors'] or '{}')
        print("Czynniki:", kf)
        print("=" * 60)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--days", type=int, default=1)
    parser.add_argument("--min-score", type=int, default=70)
    args = parser.parse_args()
    generate_report(args.days, args.min_score)
