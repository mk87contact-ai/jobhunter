#!/usr/bin/env python3
"""
JobHunter System Audit — pełna weryfikacja drzewa katalogowego NEW_OpenToWork.

Tylko odczyt. Nie modyfikuje żadnych plików, baz danych ani konfiguracji.
Uruchom z katalogu głównego projektu:

    python3 jobhunter_system_audit.py [ścieżka_do_projektu]

Domyślnie skanuje bieżący katalog. Wynik: SYSTEM_AUDIT_REPORT.md
w katalogu, z którego uruchomiono skrypt.

Zależności: wyłącznie standardowa biblioteka Pythona + opcjonalnie
openpyxl (jeśli zainstalowany — do odczytu .xlsx; jeśli brak, sekcja
Excel zostanie oznaczona jako pominięta, nie wywali skryptu).
"""

import ast
import json
import os
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

try:
    import openpyxl
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False

# ---------------------------------------------------------------------------
# Konfiguracja: oczekiwana architektura wg ustaleń projektowych (Fazy A-H)
# ---------------------------------------------------------------------------

EXPECTED_CORE_TABLES = {
    "Wizerunki": "Cztery persony zawodowe z wagami — rdzeń systemu scoringowego",
    "Bloki_Sukcesu": "Atomowe bloki sukcesu STAR — bez nich Fabryka Dokumentów nie ma treści",
    "Kompetencje": "Słownik kompetencji do dopasowania ofert",
    "Powiazania_Kompetencji": "Powiązania blok↔kompetencja z dowodem biegłości",
    "Skarbiec_Dowodow": "Pliki/linki dowodowe do bloków sukcesu",
    "Siec_Kontaktow": "Baza kontaktów networkingowych",
    "Aplikacje": "Śledzenie wysłanych aplikacji i statusów",
}

EXPECTED_FAZA_F_TABLES = {
    "content_tags", "network_contacts", "network_interactions",
    "network_opportunities", "achievement_blocks", "achievement_portfolios",
    "achievement_portfolio_versions", "publications", "publication_versions",
    "publication_schedule", "profile_gap_analysis", "profile_recommendations",
    "personal_brand_metrics", "content_library", "master_career_profile",
}

EXPECTED_MODULES = {
    "main.py": "Punkt wejścia / orkiestracja procesu",
    "fetchers.py": "Pobieranie ofert pracy",
    "scorer.py": "Silnik scoringowy (Job Match / Persona Multiplier / Market / Career Value + Veto)",
    "config.py": "Konfiguracja wag i progów, w tym self-tuning wag person",
    "personal_brand.py": "Generator treści + Quality Gate (FAZA F)",
    "generate_report_html.py": "Generator raportu/dashboardu HTML (Command Center)",
}

DB_CANDIDATE_NAMES = ["jobs.db", "jobhunter.db", "career.db"]

# ---------------------------------------------------------------------------


def find_files(root: Path, extensions):
    out = []
    for dirpath, dirnames, filenames in os.walk(root):
        # pomijaj typowe śmieci
        dirnames[:] = [d for d in dirnames if d not in
                       {".git", "__pycache__", "node_modules", ".venv", "venv"}]
        for f in filenames:
            if any(f.lower().endswith(ext) for ext in extensions):
                out.append(Path(dirpath) / f)
    return out


def analyze_python_file(path: Path):
    """Zwraca (funkcje, klasy, importy) z pliku .py przez AST — bez wykonywania kodu."""
    try:
        tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
    except SyntaxError as e:
        return {"error": f"SyntaxError: {e}", "functions": [], "classes": [], "imports": []}

    functions, classes, imports = [], [], []
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            functions.append(node.name)
        elif isinstance(node, ast.ClassDef):
            classes.append(node.name)
        elif isinstance(node, ast.Import):
            imports.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            imports.append(mod)
    return {"functions": functions, "classes": classes, "imports": imports, "error": None}


def build_dependency_graph(py_files, root):
    """Mapuje lokalne importy (moduł→moduł) na podstawie nazw plików w projekcie."""
    local_modules = {p.stem for p in py_files}
    graph = {}
    for p in py_files:
        info = analyze_python_file(p)
        rel = str(p.relative_to(root))
        local_deps = sorted({imp.split(".")[0] for imp in info["imports"]
                              if imp.split(".")[0] in local_modules
                              and imp.split(".")[0] != p.stem})
        graph[rel] = {
            "functions": info["functions"],
            "classes": info["classes"],
            "local_dependencies": local_deps,
            "error": info["error"],
        }
    return graph


def inspect_sqlite(db_path: Path):
    result = {"path": str(db_path), "tables": {}, "error": None}
    try:
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        cur = conn.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
        tables = [r[0] for r in cur.fetchall()]
        for t in tables:
            cur.execute(f'PRAGMA table_info("{t}")')
            cols = [{"name": r[1], "type": r[2], "notnull": bool(r[3]), "pk": bool(r[5])} for r in cur.fetchall()]
            cur.execute(f'PRAGMA foreign_key_list("{t}")')
            fks = [{"table": r[2], "from": r[3], "to": r[4]} for r in cur.fetchall()]
            try:
                cur.execute(f'SELECT COUNT(*) FROM "{t}"')
                row_count = cur.fetchone()[0]
            except sqlite3.Error:
                row_count = None
            result["tables"][t] = {"columns": cols, "foreign_keys": fks, "row_count": row_count}
        conn.close()
    except sqlite3.Error as e:
        result["error"] = str(e)
    return result


def inspect_excel(xlsx_path: Path):
    if not HAS_OPENPYXL:
        return {"path": str(xlsx_path), "skipped": "openpyxl niedostępny w środowisku"}
    result = {"path": str(xlsx_path), "sheets": {}, "error": None}
    try:
        wb = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)
        for name in wb.sheetnames:
            ws = wb[name]
            max_row = ws.max_row or 0
            max_col = ws.max_column or 0
            header = []
            if max_row >= 1:
                header = [c.value for c in next(ws.iter_rows(min_row=1, max_row=1))]
            result["sheets"][name] = {
                "max_row": max_row,
                "max_col": max_col,
                "header": header,
                "data_row_count": max(0, max_row - 1),
            }
        wb.close()
    except Exception as e:
        result["error"] = str(e)
    return result


def readiness_verdict(db_findings, module_findings):
    """Ocena gotowości na podstawie tego, co faktycznie znaleziono — nie na podstawie deklaracji."""
    lines = []
    critical_blockers = []
    warnings = []

    all_tables = {}
    for db in db_findings:
        all_tables.update(db.get("tables", {}))

    for table, purpose in EXPECTED_CORE_TABLES.items():
        if table not in all_tables:
            critical_blockers.append(f"Brak tabeli `{table}` ({purpose}) w żadnej znalezionej bazie SQLite.")
        else:
            rc = all_tables[table]["row_count"]
            if rc == 0:
                critical_blockers.append(
                    f"Tabela `{table}` istnieje, ale jest PUSTA (0 wierszy) — {purpose}."
                )
            elif rc is not None and rc < 3:
                warnings.append(f"Tabela `{table}` ma tylko {rc} wiersz(y) — prawdopodobnie dane testowe, nie realne.")

    found_module_names = {Path(rel).name for rel in module_findings.keys()}
    for mod, purpose in EXPECTED_MODULES.items():
        if mod not in found_module_names:
            critical_blockers.append(f"Brak pliku `{mod}` ({purpose}).")

    return critical_blockers, warnings


def main():
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()
    if not root.exists():
        print(f"BŁĄD: ścieżka {root} nie istnieje.")
        sys.exit(1)

    print(f"Skanowanie: {root}")

    py_files = find_files(root, [".py"])
    xlsx_files = find_files(root, [".xlsx", ".xlsm"])
    db_files = find_files(root, [".db", ".sqlite", ".sqlite3"])
    md_files = find_files(root, [".md"])
    html_files = find_files(root, [".html"])

    print(f"  Pliki .py: {len(py_files)}")
    print(f"  Pliki Excel: {len(xlsx_files)}")
    print(f"  Bazy SQLite: {len(db_files)}")
    print(f"  Pliki .md: {len(md_files)}")
    print(f"  Pliki .html: {len(html_files)}")

    module_graph = build_dependency_graph(py_files, root)
    db_findings = [inspect_sqlite(p) for p in db_files]
    excel_findings = [inspect_excel(p) for p in xlsx_files]

    blockers, warnings = readiness_verdict(db_findings, module_graph)

    all_tables_found = set()
    for db in db_findings:
        all_tables_found.update(db.get("tables", {}).keys())
    missing_faza_f_tables = sorted(EXPECTED_FAZA_F_TABLES - all_tables_found)

    # ------------------------------------------------------------------
    # Raport Markdown
    # ------------------------------------------------------------------
    report = []
    report.append("# SYSTEM_AUDIT_REPORT — JobHunter\n")
    report.append(f"Wygenerowano: {datetime.now().isoformat(timespec='seconds')}\n")
    report.append(f"Skanowany katalog: `{root}`\n")
    report.append("\n> Ten raport jest wygenerowany automatycznie na podstawie stanu plików")
    report.append("> na dysku. Nie interpretuje intencji ani planów — pokazuje wyłącznie fakty:")
    report.append("> co istnieje, co jest puste, czego brakuje.\n")

    report.append("\n## 1. Inwentaryzacja plików\n")
    report.append(f"- Pliki Python: **{len(py_files)}**")
    report.append(f"- Pliki Excel: **{len(xlsx_files)}**")
    report.append(f"- Bazy SQLite: **{len(db_files)}**")
    report.append(f"- Pliki Markdown (dokumentacja/plany): **{len(md_files)}**")
    report.append(f"- Pliki HTML (raporty/dashboardy): **{len(html_files)}**\n")

    report.append("\n## 2. Moduły Python — funkcje, klasy, zależności lokalne\n")
    if not module_graph:
        report.append("_Brak plików .py w projekcie._\n")
    for rel, info in sorted(module_graph.items()):
        report.append(f"### `{rel}`")
        if info["error"]:
            report.append(f"- ⚠️ **Błąd parsowania:** {info['error']}")
        report.append(f"- Funkcje: {', '.join(info['functions']) if info['functions'] else '_brak_'}")
        report.append(f"- Klasy: {', '.join(info['classes']) if info['classes'] else '_brak_'}")
        report.append(f"- Zależy lokalnie od: {', '.join(info['local_dependencies']) if info['local_dependencies'] else '_brak_'}")
        report.append("")

    report.append("\n## 3. Zgodność z oczekiwaną architekturą modułów\n")
    found_module_names = {Path(rel).name for rel in module_graph.keys()}
    for mod, purpose in EXPECTED_MODULES.items():
        status = "✅ ISTNIEJE" if mod in found_module_names else "❌ BRAK"
        report.append(f"- **{mod}** — {purpose} → {status}")
    report.append("")

    report.append("\n## 4. Bazy danych SQLite\n")
    if not db_findings:
        report.append("_Nie znaleziono żadnej bazy SQLite w projekcie._\n")
    for db in db_findings:
        report.append(f"### `{db['path']}`")
        if db["error"]:
            report.append(f"- ⚠️ Błąd odczytu: {db['error']}\n")
            continue
        if not db["tables"]:
            report.append("- Baza istnieje, ale nie zawiera żadnych tabel.\n")
            continue
        for t, meta in sorted(db["tables"].items()):
            fk_count = len(meta["foreign_keys"])
            fk_label = "brak FK" if fk_count == 0 else f"{fk_count} FK"
            row_label = meta["row_count"] if meta["row_count"] is not None else "nieznane"
            report.append(f"- **{t}** — {len(meta['columns'])} kolumn, {fk_label}, wierszy: {row_label}")
        report.append("")

    report.append("\n## 5. Zgodność schematu bazy z architekturą docelową\n")
    report.append("### Tabele rdzenia (`Wizerunki`, `Bloki_Sukcesu` itd.)\n")
    for table, purpose in EXPECTED_CORE_TABLES.items():
        if table in all_tables_found:
            rc = None
            for db in db_findings:
                if table in db.get("tables", {}):
                    rc = db["tables"][table]["row_count"]
            report.append(f"- **{table}** ✅ istnieje — wierszy: {rc} — {purpose}")
        else:
            report.append(f"- **{table}** ❌ BRAK — {purpose}")
    report.append("\n### Tabele FAZY F (Personal Brand Engine)\n")
    for table in sorted(EXPECTED_FAZA_F_TABLES):
        status = "✅" if table in all_tables_found else "❌"
        report.append(f"- {status} `{table}`")
    report.append("")

    report.append("\n## 6. Pliki Excel — struktura arkuszy\n")
    if not xlsx_files:
        report.append("_Nie znaleziono plików Excel._\n")
    for xf in excel_findings:
        report.append(f"### `{xf['path']}`")
        if xf.get("skipped"):
            report.append(f"- ⏭️ Pominięto: {xf['skipped']}\n")
            continue
        if xf.get("error"):
            report.append(f"- ⚠️ Błąd odczytu: {xf['error']}\n")
            continue
        for sheet, meta in xf["sheets"].items():
            report.append(f"- **Arkusz „{sheet}”** — kolumny: {meta['max_col']}, "
                           f"wiersze danych: {meta['data_row_count']}")
            if meta["header"]:
                report.append(f"  - Nagłówki: {', '.join(str(h) for h in meta['header'] if h is not None)}")
        report.append("")

    report.append("\n## 7. Krytyczne braki blokujące realne użycie systemu\n")
    if blockers:
        for b in blockers:
            report.append(f"- 🔴 {b}")
    else:
        report.append("_Brak krytycznych braków wykrytych automatycznie._")
    report.append("")

    report.append("\n## 8. Ostrzeżenia (nie blokują, ale wymagają uwagi)\n")
    if warnings:
        for w in warnings:
            report.append(f"- 🟡 {w}")
    else:
        report.append("_Brak ostrzeżeń._")
    report.append("")

    report.append("\n## 9. Werdykt gotowości\n")
    if blockers:
        report.append(f"**System NIE jest gotowy do samodzielnego, wiarygodnego prowadzenia")
        report.append(f"aktywnego poszukiwania pracy.** Wykryto {len(blockers)} krytyczny(ch) brak(ów)")
        report.append("wymienionych w sekcji 7. Struktura (schemat, moduły) może istnieć,")
        report.append("ale bez danych w tabelach rdzenia (Bloki_Sukcesu, Wizerunki, Kompetencje)")
        report.append("silnik scoringowy i Fabryka Dokumentów nie mają na czym pracować.")
    else:
        report.append("Nie wykryto krytycznych braków automatycznie — **wymaga to jednak ręcznej")
        report.append("weryfikacji jakości danych** (czy Bloki_Sukcesu zawierają realne historie,")
        report.append("a nie dane testowe), audyt sprawdza tylko istnienie i liczność, nie jakość treści.")
    report.append("")

    out_path = root / "SYSTEM_AUDIT_REPORT.md"
    out_path.write_text("\n".join(report), encoding="utf-8")

    json_path = root / "SYSTEM_AUDIT_REPORT.json"
    json_path.write_text(json.dumps({
        "generated_at": datetime.now().isoformat(),
        "root": str(root),
        "module_graph": module_graph,
        "databases": db_findings,
        "excel_files": excel_findings,
        "critical_blockers": blockers,
        "warnings": warnings,
        "missing_faza_f_tables": missing_faza_f_tables,
    }, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"\nRaport zapisany: {out_path}")
    print(f"Dane strukturalne: {json_path}")
    print(f"\nKrytycznych braków: {len(blockers)}")
    print(f"Ostrzeżeń: {len(warnings)}")


if __name__ == "__main__":
    main()
