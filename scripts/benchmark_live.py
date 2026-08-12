#!/usr/bin/env python3
"""Test integracyjny – wymaga GEMINI_API_KEY w .env."""
import sys
import os
import json
import time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scorer import analyze_job
from validator import validate_analysis

TEST_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "tests", "test_offers.json"
)

def main():
    if not os.path.exists(TEST_FILE):
        print(f"Plik {TEST_FILE} nie istnieje.")
        sys.exit(1)

    with open(TEST_FILE, encoding="utf-8") as f:
        offers = json.load(f)

    total = len(offers)
    valid = 0
    for i, off in enumerate(offers, 1):
        print(f"\nTest {i}/{total}: {off['title'][:60]}...")
        res = analyze_job(
            off.get("title", ""),
            off.get("company", ""),
            off.get("description", "")
        )
        if res is None:
            print("  ❌ Błąd API – brak odpowiedzi")
            continue
        ok, data = validate_analysis(res)
        if ok:
            valid += 1
            print(f"  ✅ {data['classification']} ({data['score']}/100, "
                  f"pewność {data['confidence']}%)")
        else:
            print(f"  ⚠️ Fallback: {data['score_reason']}")
        time.sleep(2)  # unikanie przekroczenia limitu

    print(f"\nJSON validity rate: {valid}/{total} = "
          f"{100*valid/total:.1f}%")

if __name__ == "__main__":
    main()
