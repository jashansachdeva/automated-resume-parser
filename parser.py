import re
import os
import pdfplumber
import spacy
from docx import Document

SKILL_KEYWORDS = {
    "python", "java", "c++", "c#", "javascript", "typescript", "html", "css",
    "react", "angular", "node.js", "flask", "django", "sql", "postgresql",
    "mysql", "mongodb", "git", "github", "docker", "kubernetes", "aws",
    "azure", "machine learning", "deep learning", "pandas", "numpy",
    "data analysis", "power bi", "tableau", "excel", "linux", "rest api",
    "communication", "teamwork", "leadership"
}

def extract_text(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".pdf":
        chunks = []
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                chunks.append(page.extract_text() or "")
        return "\n".join(chunks)
    if ext == ".docx":
        doc = Document(path)
        return "\n".join(p.text for p in doc.paragraphs)
    raise ValueError("Unsupported file type")

def load_nlp():
    try:
        return spacy.load("en_core_web_sm")
    except OSError:
        return None

def parse_resume(path, original_filename=""):
    text = extract_text(path)
    if not text.strip():
        raise ValueError("No readable text found. Scanned PDFs need OCR, which is not included.")
    email_match = re.search(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", text, re.I)
    phone_match = re.search(r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)", text)
    lower_text = text.lower()
    skills = sorted({skill for skill in SKILL_KEYWORDS if re.search(
        r"(?<![a-z0-9+#])" + re.escape(skill.lower()) + r"(?![a-z0-9+#])", lower_text
    )})

    nlp = load_nlp()
    name = None
    if nlp:
        doc = nlp(text[:10000])
        for ent in doc.ents:
            if ent.label_ == "PERSON" and len(ent.text.split()) <= 4:
                name = ent.text.strip()
                break
    if not name:
        # Conservative fallback: first plausible non-heading line.
        for line in text.splitlines()[:12]:
            line = line.strip()
            if 2 <= len(line.split()) <= 4 and len(line) < 60 and not re.search(r"[@\d|]", line):
                if line.lower() not in {"resume", "curriculum vitae", "profile"}:
                    name = line
                    break

    lines = [line.strip() for line in text.splitlines() if line.strip()]
    education_lines, experience_lines = [], []
    edu_terms = ("education", "university", "college", "bachelor", "master", "b.tech", "btech", "degree", "school")
    exp_terms = ("experience", "employment", "intern", "developer", "engineer", "manager", "worked")
    section = ""
    for line in lines:
        low = line.lower()
        if any(term in low for term in edu_terms):
            section = "education"
        elif any(term in low for term in exp_terms):
            section = "experience"
        if section == "education":
            education_lines.append(line)
        elif section == "experience":
            experience_lines.append(line)

    return {
        "full_name": name,
        "email": email_match.group(0) if email_match else None,
        "phone": phone_match.group(0).strip() if phone_match else None,
        "skills": skills,
        "education": "\n".join(education_lines[:12]) or None,
        "experience": "\n".join(experience_lines[:15]) or None,
    }
