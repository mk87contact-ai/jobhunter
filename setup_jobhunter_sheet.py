import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

def setup_dashboard():
    wb = openpyxl.Workbook()
    
    # 1. Baza Aplikacji
    ws1 = wb.active
    ws1.title = "Aplikacje i Oferty"
    headers1 = [
        "ID", "Data Aplikacji", "Tytuł Stanowiska", "Nazwa Firmy", 
        "Lokalizacja", "Dział/Technologia", "Stawka (PLN)", 
        "Dopasowanie CV (%)", "Status Aplikacji", "Link", "Uwagi"
    ]
    ws1.append(headers1)
    
    # 2. Dashboard i Analityka KPI
    ws2 = wb.create_sheet("Dashboard i Analityka KPI")
    ws2.append(["Metryka", "Wartość"])
    ws2.append(["Liczba ofert", "=COUNTA('Aplikacje i Oferty'!A2:A1000)"])
    ws2.append(["Liczba wysłanych", "=COUNTIF('Aplikacje i Oferty'!I2:I1000, \"Wysłane CV\")"])
    
    # 3. Statystyki Systemu
    ws3 = wb.create_sheet("Statystyki Systemu")
    ws3.append(["Metryka", "Wartość"])
    
    # 4. Konfiguracja
    ws4 = wb.create_sheet("Konfiguracja")
    ws4.append(["Typ", "Wartość"])
    
    # Style
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    
    for ws in [ws1, ws2, ws3, ws4]:
        for cell in ws[1]:
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center")
            
    wb.save("JobHunter_Dashboard.xlsx")
    print("Dashboard created: JobHunter_Dashboard.xlsx")

if __name__ == "__main__":
    setup_dashboard()
