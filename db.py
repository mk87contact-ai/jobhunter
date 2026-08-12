import sqlite3
import json
import hashlib
import unicodedata
import logging
from datetime import datetime
from config import URL_STRIP_PARAMS
from urllib.parse import urlparse, urlunparse, parse_qs, urlencode

logger = logging.getLogger("jobhunter.db")
DB_PATH = "jobs.db"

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

def init_db():
    conn = sqlite3.connect(DB_PATH, timeout=30)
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
        created_at TEXT
    )''')
    c.execute("CREATE INDEX IF NOT EXISTS idx_content_hash ON jobs(content_hash)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_normalized_url ON jobs(normalized_url)")
    conn.commit()
    conn.close()

def check_status(url, title, company, location, description):
    norm_url = _normalize_url(url)
    new_hash = _compute_hash(title, company, location, description)
    conn = sqlite3.connect(DB_PATH, timeout=30)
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
    conn = sqlite3.connect(DB_PATH, timeout=30)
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
         key_factors, analysis_version, created_at)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''', (
            job.get("source"), job.get("title"), job.get("company"),
            job.get("location"), job.get("description"), job.get("url"),
            normalized, job.get("date_added"), content_hash,
            job.get("score"), job.get("classification"),
            job.get("confidence"), job.get("score_reason"),
            json.dumps(job.get("ats_keywords",[]), ensure_ascii=False),
            job.get("company_report",""), job.get("company_confidence",""),
            json.dumps(job.get("key_factors",{}), ensure_ascii=False),
            job.get("analysis_version","1.6"), datetime.now().isoformat()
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
    conn = sqlite3.connect(DB_PATH, timeout=30)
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
            key_factors=?, analysis_version=?, created_at=?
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
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM jobs ORDER BY created_at DESC LIMIT ?", (limit,))
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows
