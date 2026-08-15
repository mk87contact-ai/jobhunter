# SETUP.md
1. Install Python 3.11+.
2. Create virtual environment: `python3 -m venv venv`.
3. Install dependencies: `pip install -r requirements.txt`.
4. Create `.env` from `.env.example` and set API keys.
5. Initialize database: `python3 -c "from db import init_db; init_db()"`
