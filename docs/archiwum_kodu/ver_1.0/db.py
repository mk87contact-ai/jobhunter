import sqlite3
import json
import hashlib
from contextlib import contextmanager
from datetime import datetime

DB_PATH = "jobs.db"


@contextmanager
def get_conn():
    """Wspólny context manager na połączenie — gwarantuje zamknięcie
    połączenia nawet przy wyjątku (poprzednia wersja mogła zostawić
    otwarte połączenia przy błędach)."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # dostęp po nazwie kolumny zamiast indeksów
    try:
        yield conn
    finally:
        conn.close()


def _normalize(text):
    """Normalizacja przed hashowaniem: wielkość liter + wielokrotne białe
    znaki. Świadomie NIE usuwamy polskich znaków diakrytycznych — bez
    realnych danych testowych nie da się ocenić, czy to zmniejszyłoby, czy
    zwiększyło liczbę fałszywych duplikatów."""
    return " ".join(text.lower().split())


def content_hash(title, company, location, description):
    """Hash treści oferty (pierwsze 500 znaków opisu — kompromis
    dokładność/wydajność) — używany do wykrywania duplikatów, gdy ta sama
    oferta pojawia się pod innym URL-em (typowe dla agregatorów pracy)."""
    raw = "|".join(_normalize(x) for x in (title, company, location, description[:500]))
    return hashlib.md5(raw.encode("utf-8")).hexdigest()


def init_db():
    with get_conn() as conn:
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT,
            title TEXT,
            company TEXT,
            location TEXT,
            description TEXT,
            url TEXT UNIQUE,
            content_hash TEXT,
            date_added TEXT,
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
        c.execute('CREATE INDEX IF NOT EXISTS idx_content_hash ON jobs(content_hash)')
        conn.commit()


def check_status(url, title, company, location, description):
    """Zwraca (status, hash), gdzie status to:
    - "new"       — nie widzieliśmy ani tego URL-a, ani tej treści
    - "duplicate" — identyczny URL i identyczna treść (nic się nie zmieniło)
    - "updated"   — ten sam URL, ale treść się zmieniła (np. zmiana widełek
                    płacowych) — poprzednia wersja traktowała to jako
                    duplikat i po cichu gubiła aktualizację; teraz wywołujący
                    (main.py) może zrobić upsert zamiast pominięcia.
    - "duplicate" też gdy inny URL, ale identyczna treść (przedruk oferty).
    """
    h = content_hash(title, company, location, description)
    with get_conn() as conn:
        c = conn.cursor()
        c.execute("SELECT content_hash FROM jobs WHERE url = ?", (url,))
        row = c.fetchone()
        if row is not None:
            return ("duplicate" if row["content_hash"] == h else "updated"), h

        c.execute("SELECT 1 FROM jobs WHERE content_hash = ? LIMIT 1", (h,))
        if c.fetchone() is not None:
            return "duplicate", h

        return "new", h


def is_duplicate(url, title, company, location, description):
    """Zachowane dla zgodności — traktuje "updated" jako NIE-duplikat,
    czyli ofertę wartą ponownej analizy. Nowy kod powinien wołać
    check_status() bezpośrednio, żeby rozróżnić insert od upsert."""
    status, _ = check_status(url, title, company, location, description)
    return status == "duplicate"


def _common_fields(job, h):
    """Pola współdzielone przez INSERT i UPDATE, bez url (przy UPDATE url
    jest kluczem WHERE, nie polem do nadpisania)."""
    return (
        job["source"], job["title"], job["company"], job["location"],
        job["description"], h, job["date_added"],
        job.get("score", 0), job.get("classification", "Poor Fit"),
        job.get("confidence", 0), job.get("score_reason", ""),
        json.dumps(job.get("ats_keywords", []), ensure_ascii=False),
        job.get("company_report", ""),
        job.get("company_confidence", "UNKNOWN"),
        json.dumps(job.get("key_factors", {}), ensure_ascii=False),
        job.get("analysis_version", "1.1"),
        datetime.now().isoformat()
    )


def insert_job(job):
    """Wstawia nowy rekord. Jeśli URL już istnieje (wyścig / duplikat
    niewykryty przez check_status), rekord jest po cichu pomijany —
    użyj upsert_job() dla ofert oznaczonych jako "updated"."""
    required = ["source", "title", "company", "location", "description", "url", "date_added"]
    missing = [k for k in required if k not in job]
    if missing:
        print(f"[DB] Odrzucono rekord — brakuje pól: {missing}")
        return False

    h = content_hash(job["title"], job["company"], job["location"], job["description"])
    with get_conn() as conn:
        c = conn.cursor()
        try:
            fields = _common_fields(job, h)
            # url wstawiany osobno na właściwej pozycji (kolumna #6 w schemacie)
            c.execute('''INSERT OR IGNORE INTO jobs
            (source, title, company, location, description, url, content_hash, date_added,
             score, classification, confidence, score_reason,
             ats_keywords, company_report, company_confidence, key_factors,
             analysis_version, created_at)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
            fields[:5] + (job["url"],) + fields[5:])
            conn.commit()
            return c.rowcount > 0
        except sqlite3.Error as e:
            print(f"[DB] Błąd zapisu: {e}")
            return False


def upsert_job(job):
    """Aktualizuje istniejący rekord po URL-u (ta sama oferta, zmieniona
    treść — np. nowe widełki płacowe). Naprawia bug: poprzednia wersja
    traktowała każdą ofertę pod znanym URL-em jako duplikat i cicho
    gubiła aktualizacje."""
    required = ["source", "title", "company", "location", "description", "url", "date_added"]
    missing = [k for k in required if k not in job]
    if missing:
        print(f"[DB] Odrzucono upsert — brakuje pól: {missing}")
        return False

    h = content_hash(job["title"], job["company"], job["location"], job["description"])
    with get_conn() as conn:
        c = conn.cursor()
        try:
            c.execute('''UPDATE jobs SET
                source=?, title=?, company=?, location=?, description=?,
                content_hash=?, date_added=?, score=?, classification=?,
                confidence=?, score_reason=?, ats_keywords=?, company_report=?,
                company_confidence=?, key_factors=?, analysis_version=?, created_at=?
                WHERE url=?''',
                _common_fields(job, h) + (job["url"],))
            conn.commit()
            return c.rowcount > 0
        except sqlite3.Error as e:
            print(f"[DB] Błąd upsertu: {e}")
            return False


def get_new_jobs(limit=5):
    """Zwraca sqlite3.Row — dostęp po nazwie kolumny (row['title']) zamiast
    kruchych indeksów pozycyjnych, które w poprzedniej wersji wymagały
    ręcznego liczenia kolumn w main.py."""
    with get_conn() as conn:
        c = conn.cursor()
        c.execute("SELECT * FROM jobs ORDER BY created_at DESC LIMIT ?", (limit,))
        return c.fetchall()
