#!/bin/bash

PROJECT_DIR="/home/debian/NEW_OpenToWork/NEW_OPENToWork"
VENV_PYTHON="$PROJECT_DIR/venv/bin/python3"
LOG_FILE="$PROJECT_DIR/cron_daily.log"
LOCK_FILE="/tmp/jobhunter_cron.lock"

cd "$PROJECT_DIR" || exit 1

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" >> "$LOG_FILE"
}

# Blokada przed równoległym uruchomieniem
exec 200>"$LOCK_FILE"
if ! flock -n 200; then
    log "ERROR: Poprzednia instancja skryptu nadal działa. Przerwanie wykonania."
    exit 1
fi

START_TIME=$(date +%s)
log "=== START RUN DAILY ==="

log "Uruchamianie main.py..."
MAIN_LOG=$(mktemp)
"$VENV_PYTHON" "$PROJECT_DIR/main.py" > "$MAIN_LOG" 2>&1
MAIN_STATUS=$?

cat "$MAIN_LOG" >> "$LOG_FILE"

if [ $MAIN_STATUS -ne 0 ]; then
    log "ERROR: main.py zakończył się błędem (kod: $MAIN_STATUS)."
    rm -f "$MAIN_LOG"
    exit 1
fi

if grep -q "Adzuna: 0 ofert" "$MAIN_LOG"; then
    log "WARNING: Adzuna zwróciła 0 ofert."
fi
rm -f "$MAIN_LOG"

log "Uruchamianie export_to_excel.py..."
"$VENV_PYTHON" "$PROJECT_DIR/export_to_excel.py" >> "$LOG_FILE" 2>&1
EXPORT_STATUS=$?

if [ $EXPORT_STATUS -ne 0 ]; then
    log "ERROR: export_to_excel.py zakończył się błędem (kod: $EXPORT_STATUS)."
    exit 1
fi

log "Uruchamianie generate_report_html.py..."
"$VENV_PYTHON" "$PROJECT_DIR/generate_report_html.py" >> "$LOG_FILE" 2>&1
REPORT_STATUS=$?

if [ $REPORT_STATUS -ne 0 ]; then
    log "ERROR: generate_report_html.py zakończył się błędem (kod: $REPORT_STATUS)."
    exit 1
fi

log "Uruchamianie generate_dashboard_data.py..."
"$VENV_PYTHON" "$PROJECT_DIR/generate_dashboard_data.py" >> "$LOG_FILE" 2>&1
DASHBOARD_STATUS=$?

if [ $DASHBOARD_STATUS -ne 0 ]; then
    log "ERROR: generate_dashboard_data.py zakończył się błędem (kod: $DASHBOARD_STATUS)."
    exit 1
fi

log "Uruchamianie monitor.check_limits..."
"$VENV_PYTHON" -c "from monitor import check_limits; check_limits()" >> "$LOG_FILE" 2>&1
MONITOR_STATUS=$?

if [ $MONITOR_STATUS -ne 0 ]; then
    log "ERROR: monitor.check_limits zakończył się błędem (kod: $MONITOR_STATUS)."
    # Nie przerywamy krytycznie, tylko logujemy
fi

# Tworzenie manifestu wykonania (run_status)
RUN_STATUS_FILE="$PROJECT_DIR/.run_status"
cat <<EOF > "$RUN_STATUS_FILE"
{
    "status": "SUCCESS",
    "timestamp": "$(date '+%Y-%m-%d %H:%M:%S')",
    "artifacts": ["JobHunter_Dashboard.xlsx", "raport.html", "dashboard_data.json"]
}
EOF
log "Zaktualizowano manifest wykonania: $RUN_STATUS_FILE"

if [ -d ".git" ]; then
    if [ -n "$(git status --porcelain)" ]; then
        # Staging only specific generated artifacts
        git add cron_daily.log JobHunter_Dashboard.xlsx raport.html dashboard_data.json
        git commit -m "daily run $(date +%F_%H-%M)" >> "$LOG_FILE" 2>&1
        log "Zatwierdzono zmiany w Git (określone pliki)."
    else
        log "Brak zmian do zatwierdzenia w Git."
    fi
fi

END_TIME=$(date +%s)
DURATION=$((END_TIME - START_TIME))
log "=== KONIEC RUN DAILY (Czas trwania: ${DURATION}s) ==="
