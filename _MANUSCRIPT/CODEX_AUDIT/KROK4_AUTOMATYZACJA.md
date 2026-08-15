Weryfikacja run_daily.sh:
log "Uruchamianie main.py..."
"$VENV_PYTHON" "$PROJECT_DIR/main.py" > "$MAIN_LOG" 2>&1
    log "ERROR: main.py zakończył się błędem (kod: $MAIN_STATUS)."
log "Uruchamianie export_to_excel.py..."
"$VENV_PYTHON" "$PROJECT_DIR/export_to_excel.py" >> "$LOG_FILE" 2>&1
    log "ERROR: export_to_excel.py zakończył się błędem (kod: $EXPORT_STATUS)."
log "Uruchamianie generate_report_html.py..."
"$VENV_PYTHON" "$PROJECT_DIR/generate_report_html.py" >> "$LOG_FILE" 2>&1
    log "ERROR: generate_report_html.py zakończył się błędem (kod: $REPORT_STATUS)."
log "Uruchamianie generate_dashboard_data.py..."
"$VENV_PYTHON" "$PROJECT_DIR/generate_dashboard_data.py" >> "$LOG_FILE" 2>&1
    log "ERROR: generate_dashboard_data.py zakończył się błędem (kod: $DASHBOARD_STATUS)."
log "Uruchamianie monitor.check_limits..."
    log "ERROR: monitor.check_limits zakończył się błędem (kod: $MONITOR_STATUS)."

Wynik składni:
