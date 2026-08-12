import openpyxl

def create_excel_workbook(filepath):
    wb = openpyxl.Workbook()
    
    # 1. Baza_Ofert
    ws1 = wb.active
    ws1.title = "Baza_Ofert"
    headers = ["ID", "Data dodania", "Tytuł oferty", "Firma", "Lokalizacja", "Link", "Status", "Dopasowane CV", "Kluczowe słowa ATS", "Notatki"]
    ws1.append(headers)
    # Add validation for Status
    dv_status = openpyxl.worksheet.datavalidation.DataValidation(type="list", formula1='"Nowa,W trakcie,Aplikowano,Odrzucona"', allow_blank=True)
    ws1.add_data_validation(dv_status)
    dv_status.add('G2:G100')
    
    # 2. Słowa_Kluczowe_ATS
    ws2 = wb.create_sheet("Słowa_Kluczowe_ATS")
    headers2 = ["Kategoria", "Słowo kluczowe", "Synonimy", "Sekcja CV", "Przykład użycia"]
    ws2.append(headers2)
    keywords = [
        ["Medical Devices", "Urządzenia medyczne", "Sprzęt medyczny", "Doświadczenie", "Obsługa urządzeń medycznych w szpitalach."],
        ["Product Management", "Product Manager", "PM, Zarządzanie produktem", "Doświadczenie", "Zarządzanie cyklem życia produktu X."],
        ["B2B", "Sprzedaż B2B", "Business-to-business", "Doświadczenie", "Budowanie relacji z klientami biznesowymi."],
        ["Logistics", "Logistyka", "Łańcuch dostaw, Dystrybucja", "Umiejętności", "Optymalizacja procesów logistycznych."],
    ]
    for row in keywords:
        ws2.append(row)
        
    # 3. Mapa_CV
    ws3 = wb.create_sheet("Mapa_CV")
    headers3 = ["CV", "Numer sekcji", "Nazwa sekcji", "Opis zawartości", "Przykładowe frazy"]
    ws3.append(headers3)
    
    # 4. Personalizacja
    ws4 = wb.create_sheet("Personalizacja")
    headers4 = ["Sekcja CV", "Sugerowana treść", "Wymagane słowa ATS", "Czy użyć?", "Finalna treść do wklejenia"]
    ws4.append(headers4)
    # Add validation for Czy użyć?
    dv_use = openpyxl.worksheet.datavalidation.DataValidation(type="list", formula1='"TAK,NIE"', allow_blank=True)
    ws4.add_data_validation(dv_use)
    dv_use.add('D2:D50')

    # 5. KPI
    ws5 = wb.create_sheet("KPI")
    ws5["A1"] = "Wskaźnik"
    ws5["B1"] = "Wartość"
    ws5["A2"] = "Łącznie ofert"
    ws5["B2"] = "=COUNTA(Baza_Ofert!A2:A100)"
    
    wb.save(filepath)
    print(f"Workbook created at {filepath}")

create_excel_workbook("/home/debian/01_PRACA/CV_EDIT/Personalizacja_CV.xlsx")
