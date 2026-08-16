import requests
from requests.adapters import HTTPAdapter, Retry
from datetime import date, datetime, timezone
import config
from config import (
    ADZUNA_APP_ID, ADZUNA_APP_KEY, ADZUNA_CATEGORY, ADZUNA_COUNTRY, MAX_ADZUNA_QUERY_WORDS, MY_LOCATION, ALL_KEYWORDS, BROAD_KEYWORDS, EXCLUDED_LOCATIONS, PRIMARY_CITY, MOBILE_VOIVODESHIPS_SCOPE, ROCK_AND_WORK_KEYWORDS
)
import logging
import time

logger = logging.getLogger("jobhunter.fetchers")

# ... (other code)

def fetch_rock_and_work_local():
    """
    Moduł wyszukujący lokalne zlecenia i usługi w określonym zasięgu geograficznym.
    Obecnie implementacja typu 'stub' (szkielet) dla weryfikacji.
    """
    logger.info(f"[RockAndWorkLocal] Rozpoczynam wyszukiwanie: {PRIMARY_CITY}, zasięg: {MOBILE_VOIVODESHIPS_SCOPE}")

    # Symulacja pobrania danych lokalnych
    results = []

    # W przyszłości: integracja z lokalnymi tablicami ogłoszeń, OLX (API/scraping),
    # portalami zleceniowymi typu Useme, itp.

    logger.info(f"[RockAndWorkLocal] Znaleziono 0 ofert (moduł w fazie wdrożenia struktury)")
    return results

REQUEST_TIMEOUT = 15
TODAY = date.today().isoformat()


# Sesja z retry/backoff
session = requests.Session()
retries = Retry(
    total=3,
    backoff_factor=1,
    status_forcelist=(429, 500, 502, 503, 504),
    allowed_methods=frozenset(["GET", "POST"])
)
adapter = HTTPAdapter(max_retries=retries)
session.mount("https://", adapter)
session.mount("http://", adapter)
session.headers.update({
    "User-Agent": "job-hunter-v1.6 (+https://github.com/michal-kosinski/job-hunter)"
})

def _parse_retry_after(header_value):
    if not header_value:
        return 60
    try:
        return int(header_value)
    except ValueError:
        try:
            from email.utils import parsedate_to_datetime
            dt = parsedate_to_datetime(header_value)
            return max(1, int((dt - datetime.now(timezone.utc)).total_seconds()))
        except:
            return 60

def _location_excluded(loc):
    return any(bad in (loc or "").lower() for bad in EXCLUDED_LOCATIONS if bad)

def _location_acceptable(loc):
    if not loc:
        return True
    return any(t in loc.lower() for t in ("poland","polska","worldwide","remote","anywhere","global"))

def _matches_keywords(title, desc):
    if not ALL_KEYWORDS:
        return True
    text = f"{title} {desc}".lower()
    return any(kw.lower() in text for kw in ALL_KEYWORDS if kw)

def fetch_adzuna(pages=1):
    if not ADZUNA_APP_ID or not ADZUNA_APP_KEY:
        logger.warning("Adzuna pominięta – brak kluczy.")
        return []

    query_parts = []
    for kw in BROAD_KEYWORDS:
        if ' ' in kw:
            query_parts.append(f'"{kw}"')
        else:
            query_parts.append(kw)
    what_or = " ".join(query_parts)

    results = []
    for page in range(1, pages+1):
        params = {
            "app_id": ADZUNA_APP_ID,
            "app_key": ADZUNA_APP_KEY,
            "results_per_page": 50,
            "what_or": what_or,
            "content-type": "application/json"
        }
        if MY_LOCATION and MY_LOCATION.lower() != "polska":
            params["where"] = MY_LOCATION
        if ADZUNA_CATEGORY and ADZUNA_CATEGORY.lower() != "none":
            params["category"] = ADZUNA_CATEGORY
        try:
            resp = session.get(
                f"https://api.adzuna.com/v1/api/jobs/{ADZUNA_COUNTRY}/search/{page}",
                params=params, timeout=REQUEST_TIMEOUT
            )
            if resp.status_code == 429:
                wait_time = _parse_retry_after(resp.headers.get("Retry-After"))
                logger.warning(f"Adzuna 429 – czekam {wait_time}s")
                time.sleep(wait_time)
                continue
            if resp.status_code != 200:
                logger.error(f"Adzuna status {resp.status_code}")
                break
            resp.encoding = "utf-8"
            data = resp.json()
        except Exception as e:
            logger.error(f"Adzuna request error: {e}")
            break

        results_data = data.get("results")
        if not isinstance(results_data, list):
            logger.warning("Adzuna response missing 'results' list.")
            continue

        raw_count = len(results_data)
        page_results = []
        for item in results_data:
            if not isinstance(item, dict):
                continue
            title = item.get("title")
            url_ = item.get("redirect_url") or item.get("url")
            desc = item.get("description", "")
            if not title or not url_:
                continue
            if not _matches_keywords(title, desc):
                continue

            loc_data = item.get("location")
            if isinstance(loc_data, dict):
                loc = loc_data.get("display_name", MY_LOCATION)
            else:
                loc = str(loc_data) if loc_data else MY_LOCATION

            if _location_excluded(loc):
                continue
            page_results.append({
                "source": "adzuna",
                "title": title,
                "company": (item.get("company") or {}).get("display_name", "Nieznana"),
                "location": loc,
                "description": desc,
                "url": url_,
                "date_added": item.get("created", TODAY)
            })
        results.extend(page_results)
        logger.info(f"[Adzuna] surowo {raw_count} ofert (API) → {len(page_results)} po filtrze")
    return results

def fetch_remoteok():
    try:
        resp = session.get("https://remoteok.com/api", timeout=REQUEST_TIMEOUT)
        if resp.status_code == 429:
            wait_time = _parse_retry_after(resp.headers.get("Retry-After"))
            logger.warning(f"RemoteOK 429 – czekam {wait_time}s")
            time.sleep(wait_time)
            return []
        if resp.status_code != 200:
            logger.error(f"RemoteOK status {resp.status_code}")
            return []
        resp.encoding = "utf-8"
        data = resp.json()
    except Exception as e:
        logger.error(f"RemoteOK error: {e}")
        return []
    results = []
    if isinstance(data, list):
        raw_count = len(data)
        for idx, item in enumerate(data):
            if not isinstance(item, dict):
                continue
            if idx == 0 and "position" not in item and "id" in item and len(data) > 1:
                continue
            title = item.get("position") or item.get("title")
            url_ = item.get("url") or item.get("apply_url")
            desc = item.get("description", "")
            if not title or not url_:
                continue
            loc = item.get("location") or "Remote"
            if not _location_acceptable(loc):
                continue
            if not _matches_keywords(title, desc):
                continue
            results.append({
                "source": "remoteok",
                "title": title,
                "company": item.get("company", "Nieznana"),
                "location": loc,
                "description": desc,
                "url": url_,
                "date_added": TODAY
            })
        logger.info(f"[RemoteOK] surowo {raw_count} ofert (API) → {len(results)} po filtrze")
    return results

def fetch_remotive():
    try:
        resp = session.get("https://remotive.com/api/remote-jobs", timeout=REQUEST_TIMEOUT)
        if resp.status_code == 429:
            wait_time = _parse_retry_after(resp.headers.get("Retry-After"))
            logger.warning(f"Remotive 429 – czekam {wait_time}s")
            time.sleep(wait_time)
            return []
        if resp.status_code != 200:
            logger.error(f"Remotive status {resp.status_code}")
            return []
        resp.encoding = "utf-8"
        data = resp.json()
    except Exception as e:
        logger.error(f"Remotive error: {e}")
        return []
    results = []
    raw_jobs = data.get("jobs", [])
    raw_count = len(raw_jobs)
    for item in raw_jobs:
        title = item.get("title")
        url_ = item.get("url")
        desc = item.get("description", "")
        if not title or not url_:
            continue
        loc = item.get("candidate_required_location") or "Remote"
        if not _location_acceptable(loc) or _location_excluded(loc):
            continue
        if not _matches_keywords(title, desc):
            continue
        results.append({
            "source": "remotive",
            "title": title,
            "company": item.get("company_name", "Nieznana"),
            "location": loc,
            "description": desc,
            "url": url_,
            "date_added": TODAY
        })
    logger.info(f"[Remotive] surowo {raw_count} ofert (API) → {len(results)} po filtrze")
    return results

def fetch_serpapi():
    if not config.SERPAPI_ENABLED or not config.SERPAPI_API_KEY:
        logger.info("SerpApi pominięta (wyłączona lub brak klucza).")
        return []

    try:
        from serpapi import Client
        client = Client(api_key=config.SERPAPI_API_KEY)
        params = {
            "engine": "google_jobs",
            "q": config.SERPAPI_SEARCH_QUERY,
            "location": config.SERPAPI_LOCATION,
            "hl": config.SERPAPI_LANGUAGE,
            "gl": config.SERPAPI_COUNTRY,
            "no_cache": False
        }
        results = client.search(params)
        data = results.as_dict()

        if "error" in data:
            logger.error(f"SerpApi error: {data['error']}")
            return []

        jobs = data.get("jobs_results", [])
        formatted_jobs = []
        for job in jobs:
            title = job.get("title")
            desc = job.get("description", "")
            if not title: continue

            # Basic validation
            if not _matches_keywords(title, desc):
                continue

            formatted_jobs.append({
                "source": "serpapi",
                "title": title,
                "company": job.get("company_name", "Nieznana"),
                "location": job.get("location", config.SERPAPI_LOCATION),
                "description": desc,
                "url": job.get("job_id", ""), # As per instructions: if no secure URL, keep job_id
                "date_added": job.get("detected_extensions", {}).get("posted_at", TODAY)
            })

        logger.info(f"[SerpApi] znaleziono {len(jobs)} ofert, {len(formatted_jobs)} po filtrze")
        return formatted_jobs
    except Exception as e:
        logger.error(f"SerpApi unexpected error: {e}")
        return []

def fetch_all():
    all_jobs = []
    for name, fn in (
        ("Adzuna", fetch_adzuna),
        ("RemoteOK", fetch_remoteok),
        ("Remotive", fetch_remotive),
        ("RockAndWorkLocal", fetch_rock_and_work_local),
        ("SerpApi", fetch_serpapi)
    ):
        try:
            jobs = fn()
            logger.info(f"{name}: {len(jobs)} ofert.")
            all_jobs.extend(jobs)
        except Exception as e:
            logger.error(f"{name}: nieoczekiwany błąd: {e}")
    return all_jobs
