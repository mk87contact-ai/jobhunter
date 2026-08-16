import sqlite3
import json
import hashlib
import unicodedata
import logging
from datetime import datetime
from config import URL_STRIP_PARAMS
from urllib.parse import urlparse, urlunparse, parse_qs, urlencode

from pathlib import Path

logger = logging.getLogger("jobhunter.db")
DB_PATH = Path(__file__).resolve().parent / "jobs.db"

def _get_db_connection(row_factory=False):
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.execute("PRAGMA foreign_keys = ON;")
    if row_factory:
        conn.row_factory = sqlite3.Row
    return conn

def _normalize_url(url):
    if not url:
        return ""
    parsed = urlparse(url)
    qs = parse_qs(parsed.query, keep_blank_values=True)
    for param in URL_STRIP_PARAMS:
        qs.pop(param, None)
    new_query = urlencode(qs, doseq=True)
    return urlunparse(parsed._replace(query=new_query))

def _compute_hash(title, company, location, description):
    text = f"{title}|{company}|{location}|{description[:500]}"
    text = unicodedata.normalize("NFKC", text).lower().strip()
    return hashlib.md5(text.encode()).hexdigest()

def _compute_cache_key(title, company, location, description):
    # Wymagane: normalized_title, normalized_company, normalized_location, hash z 1500 znaków
    # Użyję _normalize_url dla url, ale dla pozostałych pól - prosta normalizacja
    def norm(text):
        return unicodedata.normalize("NFKC", text).lower().strip()
    
    text = f"{norm(title)}|{norm(company)}|{norm(location)}|{hashlib.md5(norm(description[:1500]).encode()).hexdigest()}"
    return hashlib.md5(text.encode()).hexdigest()

def init_db():
    conn = _get_db_connection()
    c = conn.cursor()
    c.execute("PRAGMA journal_mode=WAL;")
    c.execute("PRAGMA synchronous=NORMAL;")
    c.execute('''CREATE TABLE IF NOT EXISTS jobs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        source TEXT,
        title TEXT,
        company TEXT,
        location TEXT,
        description TEXT,
        url TEXT UNIQUE,
        normalized_url TEXT,
        date_added TEXT,
        content_hash TEXT,
        score INTEGER,
        classification TEXT,
        confidence INTEGER,
        score_reason TEXT,
        ats_keywords TEXT,
        company_report TEXT,
        company_confidence TEXT,
        key_factors TEXT,
        applied INTEGER DEFAULT 0,
        analysis_version TEXT,
        created_at TEXT,
        salary_min REAL,
        salary_max REAL,
        priority TEXT DEFAULT 'MEDIUM',
        next_action TEXT,
        next_action_date TEXT
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS ai_cache (
        cache_key TEXT PRIMARY KEY,
        score INTEGER,
        classification TEXT,
        confidence INTEGER,
        score_reason TEXT,
        ats_keywords TEXT,
        company_report TEXT,
        company_confidence TEXT,
        key_factors TEXT,
        analysis_version TEXT,
        created_at TEXT
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS risk_factors (
        job_id INTEGER PRIMARY KEY,
        signal_1 INTEGER DEFAULT 0,
        signal_2 INTEGER DEFAULT 0,
        signal_3 INTEGER DEFAULT 0,
        signal_4 INTEGER DEFAULT 0,
        signal_5 INTEGER DEFAULT 0,
        signal_6 INTEGER DEFAULT 0,
        signal_7 INTEGER DEFAULT 0,
        signal_8 INTEGER DEFAULT 0,
        signal_9 INTEGER DEFAULT 0,
        total_score INTEGER DEFAULT 0,
        risk_level TEXT,
        FOREIGN KEY(job_id) REFERENCES jobs(id)
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS content_library (id INTEGER PRIMARY KEY AUTOINCREMENT, content_id TEXT UNIQUE, content_type TEXT, title TEXT, description TEXT, bullets TEXT, keywords TEXT, evidence_id TEXT, evidence_file_path TEXT, quality_score REAL, usage_count INTEGER DEFAULT 0, status TEXT DEFAULT 'APPROVED', created_at TEXT, updated_at TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS master_career_profile (id INTEGER PRIMARY KEY AUTOINCREMENT, profile_name TEXT, headline TEXT, summary TEXT, target_roles TEXT, skills TEXT, achievements TEXT, projects TEXT, education TEXT, certifications TEXT, languages TEXT, preferences TEXT, created_at TEXT, updated_at TEXT, linkedin_url TEXT, external_hr_id TEXT, external_profile_data TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS cv_versions (id INTEGER PRIMARY KEY AUTOINCREMENT, cv_id TEXT UNIQUE, job_id INTEGER, profile_id INTEGER, persona TEXT, version_number INTEGER, content_json TEXT, ats_score REAL, readability_score REAL, status TEXT DEFAULT 'DRAFT', created_at TEXT, FOREIGN KEY (job_id) REFERENCES jobs(id), FOREIGN KEY (profile_id) REFERENCES master_career_profile(id))''')
    c.execute('''CREATE TABLE IF NOT EXISTS personal_brand_posts (id INTEGER PRIMARY KEY AUTOINCREMENT, post_id TEXT UNIQUE, content_id TEXT, post_type TEXT, draft TEXT, tone TEXT, target_audience TEXT, hashtags TEXT, status TEXT DEFAULT 'DRAFT', quality_score REAL, created_at TEXT, updated_at TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS publication_calendar (id INTEGER PRIMARY KEY AUTOINCREMENT, post_id TEXT, scheduled_date TEXT, channel TEXT, status TEXT DEFAULT 'PLANNED', FOREIGN KEY (post_id) REFERENCES personal_brand_posts(post_id))''')
    c.execute('''CREATE TABLE IF NOT EXISTS network_contacts (id INTEGER PRIMARY KEY AUTOINCREMENT, contact_id TEXT UNIQUE, name TEXT, company TEXT, role TEXT, email TEXT, linkedin_url TEXT, source TEXT, notes TEXT, priority TEXT DEFAULT 'MEDIUM', created_at TEXT, updated_at TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS applications (
        app_id INTEGER PRIMARY KEY AUTOINCREMENT,
        job_id INTEGER NOT NULL,
        profile_id INTEGER NOT NULL,
        status TEXT DEFAULT 'DISCOVERED',
        applied_at TEXT,
        cv_version_id INTEGER,
        notes TEXT,
        created_at TEXT,
        updated_at TEXT,
        FOREIGN KEY (job_id) REFERENCES jobs(id),
        FOREIGN KEY (profile_id) REFERENCES master_career_profile(id)
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS tasks (
        task_id INTEGER PRIMARY KEY AUTOINCREMENT,
        job_id INTEGER NOT NULL,
        application_id INTEGER NOT NULL,
        description TEXT,
        due_date TEXT,
        status TEXT DEFAULT 'OPEN',
        priority TEXT DEFAULT 'MEDIUM',
        created_at TEXT,
        FOREIGN KEY (job_id) REFERENCES jobs(id),
        FOREIGN KEY (application_id) REFERENCES applications(app_id)
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS usage_log (id INTEGER PRIMARY KEY AUTOINCREMENT, service TEXT, action TEXT, created_at TEXT)''')
    
    c.execute("CREATE INDEX IF NOT EXISTS idx_content_hash ON jobs(content_hash)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_normalized_url ON jobs(normalized_url)")
    conn.commit()
    conn.close()

def log_usage(service: str, action: str):
    conn = _get_db_connection()
    c = conn.cursor()
    c.execute("INSERT INTO usage_log (service, action, created_at) VALUES (?, ?, ?)",
              (service, action, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def get_ai_cache(cache_key: str) -> dict | None:
    conn = _get_db_connection(row_factory=True)
    c = conn.cursor()
    c.execute("SELECT * FROM ai_cache WHERE cache_key=?", (cache_key,))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None

def set_ai_cache(cache_key: str, analysis: dict) -> bool:
    conn = _get_db_connection()
    c = conn.cursor()
    try:
        c.execute('''INSERT OR REPLACE INTO ai_cache
            (cache_key, score, classification, confidence, score_reason, ats_keywords, 
             company_report, company_confidence, key_factors, analysis_version, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
            (cache_key, analysis.get("score"), analysis.get("classification"), 
             analysis.get("confidence"), analysis.get("score_reason"), 
             json.dumps(analysis.get("ats_keywords", []), ensure_ascii=False),
             analysis.get("company_analysis", {}).get("report", ""),
             analysis.get("company_analysis", {}).get("confidence", "UNKNOWN"),
             json.dumps(analysis.get("key_factors", {}), ensure_ascii=False),
             analysis.get("analysis_version", "1.7"), datetime.now().isoformat()))
        conn.commit()
        return True
    except Exception as e:
        logger.error(f"Set ai cache error: {e}")
        return False
    finally:
        conn.close()

def refresh_job_raw(job_id: int, raw_data: dict) -> bool:
    """Aktualizuje ofertę zachowując dane AI."""
    conn = _get_db_connection()
    c = conn.cursor()
    try:
        c.execute('''UPDATE jobs SET
            title=?, company=?, url=?, description=?
            WHERE id=?''',
            (raw_data.get("title"), raw_data.get("company"), raw_data.get("url"), raw_data.get("description"), job_id))
        conn.commit()
        return c.rowcount > 0
    except Exception as e:
        logger.error(f"Refresh job raw error: {e}")
        return False
    finally:
        conn.close()

def upsert_risk_factors(job_id: int, risk_dict: dict) -> bool:
    """Zapisuje lub aktualizuje ocenę ryzyka dla oferty."""
    conn = _get_db_connection()
    c = conn.cursor()
    signals = risk_dict.get("signals", [0]*9)
    if len(signals) != 9 or not all(s in [0, 1] for s in signals):
        conn.close()
        return False
        
    try:
        c.execute('''INSERT INTO risk_factors 
            (job_id, signal_1, signal_2, signal_3, signal_4, signal_5, signal_6, signal_7, signal_8, signal_9, total_score, risk_level, risk_engine_version, risk_scored_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(job_id) DO UPDATE SET
            signal_1=excluded.signal_1, signal_2=excluded.signal_2, signal_3=excluded.signal_3,
            signal_4=excluded.signal_4, signal_5=excluded.signal_5, signal_6=excluded.signal_6,
            signal_7=excluded.signal_7, signal_8=excluded.signal_8, signal_9=excluded.signal_9,
            total_score=excluded.total_score, risk_level=excluded.risk_level,
            risk_engine_version=excluded.risk_engine_version, risk_scored_at=excluded.risk_scored_at''',
            (job_id, *signals, risk_dict.get("total_score"), risk_dict.get("risk_level"),
             risk_dict.get("risk_engine_version"), risk_dict.get("risk_scored_at")))
        conn.commit()
        return True
    except Exception as e:
        logger.error(f"Upsert risk factors error: {e}")
        return False
    finally:
        conn.close()

def get_job(job_id: int) -> dict:
    """Pobiera jeden rekord z jobs po kluczu głównym."""
    conn = _get_db_connection(row_factory=True)
    c = conn.cursor()
    c.execute("SELECT * FROM jobs WHERE id=?", (job_id,))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None

def get_all_jobs() -> list[dict]:
    """Pobiera wszystkie rekordy z jobs."""
    conn = _get_db_connection(row_factory=True)
    c = conn.cursor()
    c.execute("SELECT * FROM jobs")
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows

def check_status(url, title, company, location, description):
    norm_url = _normalize_url(url)
    new_hash = _compute_hash(title, company, location, description)
    conn = _get_db_connection()
    c = conn.cursor()
    c.execute(
        "SELECT id, content_hash FROM jobs WHERE normalized_url=? OR content_hash=?",
        (norm_url, new_hash)
    )
    rows = c.fetchall()
    conn.close()
    if not rows:
        return "new", None
    for job_id, old_hash in rows:
        if old_hash != new_hash:
            return "updated", job_id
    return "duplicate", None

def insert_job(job):
    conn = _get_db_connection()
    c = conn.cursor()
    try:
        normalized = _normalize_url(job.get("url"))
        content_hash = _compute_hash(
            job.get("title",""), job.get("company",""),
            job.get("location",""), job.get("description","")
        )
        c.execute('''INSERT INTO jobs
        (source, title, company, location, description, url, normalized_url,
         date_added, content_hash, score, classification, confidence,
         score_reason, ats_keywords, company_report, company_confidence,
         key_factors, analysis_version, created_at, salary_min, salary_max, priority, next_action, next_action_date)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', (
            job.get("source"), job.get("title"), job.get("company"),
            job.get("location"), job.get("description"), job.get("url"),
            normalized, job.get("date_added"), content_hash,
            job.get("score"), job.get("classification"),
            job.get("confidence"), job.get("score_reason"),
            json.dumps(job.get("ats_keywords",[]), ensure_ascii=False),
            job.get("company_report",""), job.get("company_confidence",""),
            json.dumps(job.get("key_factors",{}), ensure_ascii=False),
            job.get("analysis_version","1.6"), datetime.now().isoformat(),
            job.get("salary_min"), job.get("salary_max"), job.get("priority", "MEDIUM"),
            job.get("next_action"), job.get("next_action_date")
        ))
        conn.commit()
        return True, c.lastrowid
    except sqlite3.IntegrityError:
        # URL already exists – try upsert
        try:
            c.execute(
                "SELECT id FROM jobs WHERE normalized_url=? OR url=?",
                (normalized, job.get("url"))
            )
            row = c.fetchone()
            if row:
                return upsert_job(row[0], job), row[0]
            return False, None
        except Exception as e:
            logger.error(f"IntegrityError recovery failed: {e}")
            return False, None
    except Exception as e:
        logger.error(f"Insert error: {e}")
        return False, None
    finally:
        conn.close()

def upsert_job(job_id, job):
    conn = _get_db_connection()
    c = conn.cursor()
    try:
        normalized = _normalize_url(job.get("url"))
        content_hash = _compute_hash(
            job.get("title",""), job.get("company",""),
            job.get("location",""), job.get("description","")
        )
        c.execute('''UPDATE jobs SET
            title=?, company=?, location=?, description=?, url=?,
            normalized_url=?, date_added=?, content_hash=?, score=?,
            classification=?, confidence=?, score_reason=?,
            ats_keywords=?, company_report=?, company_confidence=?,
            key_factors=?, analysis_version=?, created_at=?,
            salary_min=?, salary_max=?, priority=?, next_action=?, next_action_date=?
            WHERE id=?''', (
            job.get("title"), job.get("company"), job.get("location"),
            job.get("description"), job.get("url"), normalized,
            job.get("date_added"), content_hash, job.get("score"),
            job.get("classification"), job.get("confidence"),
            job.get("score_reason"),
            json.dumps(job.get("ats_keywords",[]), ensure_ascii=False),
            job.get("company_report",""), job.get("company_confidence",""),
            json.dumps(job.get("key_factors",{}), ensure_ascii=False),
            job.get("analysis_version","1.6"), datetime.now().isoformat(),
            job.get("salary_min"), job.get("salary_max"), job.get("priority", "MEDIUM"),
            job.get("next_action"), job.get("next_action_date"),
            job_id
        ))
        conn.commit()
        return c.rowcount > 0
    except Exception as e:
        logger.error(f"Upsert error: {e}")
        return False
    finally:
        conn.close()

def get_new_jobs(limit=5):
    conn = _get_db_connection(row_factory=True)
    c = conn.cursor()
    c.execute("SELECT * FROM jobs ORDER BY created_at DESC LIMIT ?", (limit,))
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows

def execute_query(query: str, params: tuple = ()) -> bool:
    """Wykonuje dowolne zapytanie SQL."""
    conn = _get_db_connection()
    try:
        c = conn.cursor()
        c.execute(query, params)
        conn.commit()
        return True
    except Exception as e:
        logger.error(f"Execute query error: {e}")
        return False
    finally:
        conn.close()

def fetch_all(query: str, params: tuple = ()) -> list[dict]:
    """Pobiera wszystkie rekordy dla zapytania."""
    conn = _get_db_connection(row_factory=True)
    try:
        c = conn.cursor()
        c.execute(query, params)
        rows = [dict(r) for r in c.fetchall()]
        return rows
    except Exception as e:
        logger.error(f"Fetch all error: {e}")
        return []
    finally:
        conn.close()

def fetch_one(query: str, params: tuple = ()) -> dict | None:
    """Pobiera jeden rekord dla zapytania."""
    conn = _get_db_connection(row_factory=True)
    try:
        c = conn.cursor()
        c.execute(query, params)
        row = c.fetchone()
        return dict(row) if row else None
    except Exception as e:
        logger.error(f"Fetch one error: {e}")
        return None
    finally:
        conn.close()

def insert_application(job_id: int, profile_id: int = 1, status: str = 'DISCOVERED') -> int:
    conn = _get_db_connection()
    c = conn.cursor()
    created_at = datetime.now().isoformat()
    try:
        c.execute('''INSERT INTO applications
            (job_id, profile_id, status, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?)''',
            (job_id, profile_id, status, created_at, created_at))
        conn.commit()
        return c.lastrowid
    except Exception as e:
        logger.error(f"Insert application error: {e}")
        return -1
    finally:
        conn.close()

def list_applications(status: str = None) -> list[dict]:
    conn = _get_db_connection(row_factory=True)
    try:
        c = conn.cursor()
        if status:
            c.execute("SELECT * FROM applications WHERE status=?", (status,))
        else:
            c.execute("SELECT * FROM applications")
        rows = [dict(r) for r in c.fetchall()]
        return rows
    except Exception as e:
        logger.error(f"List applications error: {e}")
        return []
    finally:
        conn.close()

def insert_task(job_id: int, application_id: int, description: str, due_date: str, priority: str = 'MEDIUM') -> int:
    conn = _get_db_connection()
    c = conn.cursor()
    created_at = datetime.now().isoformat()
    try:
        c.execute('''INSERT INTO tasks
            (job_id, application_id, description, due_date, priority, created_at)
            VALUES (?, ?, ?, ?, ?, ?)''',
            (job_id, application_id, description, due_date, priority, created_at))
        conn.commit()
        return c.lastrowid
    except Exception as e:
        logger.error(f"Insert task error: {e}")
        return -1
    finally:
        conn.close()

def list_open_tasks() -> list[dict]:
    conn = _get_db_connection(row_factory=True)
    try:
        c = conn.cursor()
        c.execute("SELECT * FROM tasks WHERE status = 'OPEN'")
        rows = [dict(r) for r in c.fetchall()]
        return rows
    except Exception as e:
        logger.error(f"List open tasks error: {e}")
        return []
    finally:
        conn.close()

def complete_task(task_id: int) -> bool:
    conn = _get_db_connection()
    c = conn.cursor()
    try:
        c.execute("UPDATE tasks SET status = 'DONE' WHERE task_id = ?", (task_id,))
        conn.commit()
        return c.rowcount > 0
    except Exception as e:
        logger.error(f"Complete task error: {e}")
        return False
    finally:
        conn.close()

def update_external_profile_data(profile_id, linkedin_url=None, external_hr_id=None, extra_data=None) -> bool:
    conn = _get_db_connection()
    c = conn.cursor()
    try:
        c.execute('''UPDATE master_career_profile 
            SET linkedin_url = COALESCE(?, linkedin_url),
                external_hr_id = COALESCE(?, external_hr_id),
                external_profile_data = COALESCE(?, external_profile_data),
                updated_at = ?
            WHERE id = ?''',
            (linkedin_url, external_hr_id, json.dumps(extra_data) if extra_data else None, datetime.now().isoformat(), profile_id))
        conn.commit()
        return c.rowcount > 0
    except Exception as e:
        logger.error(f"Update external profile data error: {e}")
        return False
    finally:
        conn.close()

def compute_funnel_metrics() -> dict:
    conn = _get_db_connection(row_factory=True)
    try:
        c = conn.cursor()
        # total_jobs
        c.execute("SELECT COUNT(*) FROM jobs")
        total_jobs = c.fetchone()[0]
        # total_applications
        c.execute("SELECT COUNT(*) FROM applications")
        total_apps = c.fetchone()[0]
        
        # In a real system, these would track status changes (interviewed, offered, accepted)
        # For this MVP, we define rates based on current application statuses or placeholder values
        # assuming the pipeline: DISCOVERED -> SHORTLISTED -> READY
        c.execute("SELECT COUNT(*) FROM applications WHERE status IN ('SHORTLISTED', 'READY')")
        interviews = c.fetchone()[0] # placeholder
        
        # Calculate rates with safety
        def safe_rate(num, den):
            return (num / den) * 100 if den > 0 else 0
            
        return {
            "total_jobs": total_jobs,
            "total_applications": total_apps,
            "response_rate": safe_rate(total_apps, total_jobs),
            "interview_rate": safe_rate(interviews, total_apps),
            "offer_rate": 0, # placeholder
            "acceptance_rate": 0 # placeholder
        }
    except Exception as e:
        logger.error(f"Funnel metrics error: {e}")
        return {"total_jobs": 0, "total_applications": 0, "response_rate": 0, "interview_rate": 0, "offer_rate": 0, "acceptance_rate": 0}
    finally:
        conn.close()
