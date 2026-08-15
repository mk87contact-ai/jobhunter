# SERPAPI PRECHECK PLAN

## FETCHER CONTRACT
- Function signature: `fetch_serpapi() -> list[dict]`
- Error handling: Use session with retries/backoff (consistent with `fetchers.py`).
- Logs: Mandatory structured logging (starting, findings, count after filter).

## DATA MODEL
Must map SerpApi response to standard JobHunter schema:
- `source`: "serpapi"
- `title`: `title`
- `company`: `company_name` (or similar)
- `location`: `location`
- `description`: Concatenation of snippets
- `url`: `link` (or `job_url`)
- `date_added`: `published_at` (or `TODAY`)

## CONFIGURATION POINT
Add to `config.py`:
- `SERPAPI_API_KEY` (string)
- `SERPAPI_SEARCH_QUERY` (string)
- `SERPAPI_LOCATION` (string)

## ORCHESTRATION POINT
In `fetchers.py`, update `fetch_all()` function to include `fetch_serpapi`.

## DEPENDENCY LOCATION
`requirements.txt`: Add `google-search-results`.

## DEDUPE LOCATION
Existing `main.py` deduplication logic (using `check_status` / `content_hash`).

## VALIDATION LOCATION
Existing `fetchers.py` keyword/location filtering (`_matches_keywords`, `_location_excluded`).

## ERROR-HANDLING PATTERN
Consistent with existing fetchers: `requests` session adapter with `Retry` (status codes 429, 5xx) + custom `_parse_retry_after` if necessary.

## PROPOSED FILE CHANGES
1. `config.py`: Add new constants.
2. `fetchers.py`: Implement `fetch_serpapi()`, add to `fetch_all()`.
3. `requirements.txt`: Add dependency.

## TEST PLAN
1. Unit test: `fetch_serpapi()` returns correct list format (mocking API response).
2. Integration: Verify `fetch_all()` invokes new fetcher.

## BLOCKERS
None (API key provided, architecture compatible).
EOF
,file_path: