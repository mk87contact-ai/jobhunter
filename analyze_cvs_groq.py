import json
import os
import requests
from pypdf import PdfReader
from docx import Document
from config import GROQ_API_KEY, GROQ_MODEL

def extract_text(filepath):
    if filepath.endswith(".pdf"):
        reader = PdfReader(filepath)
        return "\n".join([page.extract_text() for page in reader.pages])
    elif filepath.endswith(".docx"):
        doc = Document(filepath)
        return "\n".join([para.text for para in doc.paragraphs])
    return ""

def call_groq(prompt):
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": GROQ_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.1,
        "response_format": {"type": "json_object"}
    }
    resp = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=payload)
    return json.loads(resp.json()["choices"][0]["message"]["content"])

cv_dir = "/home/debian/01_PRACA/CV_EDIT"
cv1 = os.path.join(cv_dir, "CV1_Global_Michal_Kosinski.pdf")
cv2 = os.path.join(cv_dir, "CV2_Przedstawiciel_Medyczny_KAM_PM_Michal_Kosinski.pdf")

text1 = extract_text(cv1)
text2 = extract_text(cv2)

prompt = f"""
Przeanalizuj te dwa CV i zwróć wynik w formacie JSON z kluczami:
"keywords": {{"Medical Devices": [], "Product Management": [], "B2B/B2G": [], "Crisis Management": [], "Logistics": [], "Soft Skills": []}},
"cv1_map": [{{"section": "...", "content": "..."}}],
"cv2_map": [{{"section": "...", "content": "..."}}]

Treść CV1: {text1[:2000]}
Treść CV2: {text2[:2000]}
"""

data = call_groq(prompt)
with open("analysis_results.json", "w") as f:
    json.dump(data, f)
print("Analysis complete.")
