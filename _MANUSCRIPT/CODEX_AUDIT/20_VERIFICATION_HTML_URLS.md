# Target 10 — HTML URL Handling

**Verdict: CONFIRMED** — High confidence.

External fetcher URLs are stored without scheme validation. DB normalization only removes configured query parameters. The HTML report directly interpolates stored `j["url"]` into `href`; it escapes selected text fields but not URL attribute content.

No active exploit was attempted.

**Affected files:** `fetchers.py`, `db.py`, `generate_report_html.py`.

**Root cause / impact:** untrusted URL is treated as safe HTML attribute content; malformed/malicious values can break markup or form unsafe links.

**Recommended fix:** parse/allow-list absolute http(s) URLs and attribute-escape rendered values.

**Regression test:** report fixture with quotes, markup, and non-http schemes yields rejected or inert output.

