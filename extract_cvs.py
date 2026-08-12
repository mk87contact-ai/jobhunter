import os
import json
from pypdf import PdfReader
from docx import Document

def extract_text_from_pdf(pdf_path):
    text = ""
    try:
        reader = PdfReader(pdf_path)
        for page in reader.pages:
            text += page.extract_text() + "\n"
    except Exception as e:
        print(f"Error reading PDF {pdf_path}: {e}")
    return text

def extract_text_from_docx(docx_path):
    text = ""
    try:
        doc = Document(docx_path)
        for para in doc.paragraphs:
            text += para.text + "\n"
    except Exception as e:
        print(f"Error reading DOCX {docx_path}: {e}")
    return text

def analyze_cvs(directory):
    cv_data = {}
    for filename in os.listdir(directory):
        filepath = os.path.join(directory, filename)
        text = ""
        if filename.endswith(".pdf"):
            text = extract_text_from_pdf(filepath)
        elif filename.endswith(".docx"):
            text = extract_text_from_docx(filepath)
        
        if text:
            cv_data[filename] = text
            print(f"Processed: {filename} ({len(text)} chars)")
    return cv_data

# Process and analyze
cv_dir = "/home/debian/01_PRACA/CV_EDIT"
cv_texts = analyze_cvs(cv_dir)
# Print a sample of the first one to confirm extraction worked
if cv_texts:
    first_file = list(cv_texts.keys())[0]
    print(f"\nSample from {first_file}:\n{cv_texts[first_file][:500]}")
