import openpyxl
import json

def update_workbook(filepath, analysis_file):
    with open(analysis_file, 'r') as f:
        data = json.load(f)
    
    wb = openpyxl.load_workbook(filepath)
    
    # 2. Słowa_Kluczowe_ATS
    ws2 = wb["Słowa_Kluczowe_ATS"]
    for cat, words in data["keywords"].items():
        for word in words:
            ws2.append([cat, word, "", "", ""])
            
    # 3. Mapa_CV
    ws3 = wb["Mapa_CV"]
    for item in data["cv1_map"]:
        content_str = json.dumps(item["content"], ensure_ascii=False) if isinstance(item["content"], (list, dict)) else str(item["content"])
        ws3.append(["CV1", "", item["section"], content_str, ""])
    for item in data["cv2_map"]:
        content_str = json.dumps(item["content"], ensure_ascii=False) if isinstance(item["content"], (list, dict)) else str(item["content"])
        ws3.append(["CV2", "", item["section"], content_str, ""])
        
    wb.save(filepath)
    print("Workbook updated.")

update_workbook("/home/debian/01_PRACA/CV_EDIT/Personalizacja_CV.xlsx", "analysis_results.json")
