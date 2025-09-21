import re
import spacy
from pydantic import BaseModel
from utils.gemini_helper import ask_gemini_json

# Load spaCy model once
nlp = spacy.load("en_core_web_sm")

class ResumeProfile(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    skills: list[str] = []
    education: list[str] = []
    experience: list[str] = []
    projects: list[str] = []

def extract_basic_info(text: str) -> dict:
    """
    Extracts some basic fields using spaCy + regex.
    Works as a fallback if Gemini is not available.
    """
    doc = nlp(text)
    profile = {
        "name": None,
        "email": None,
        "phone": None,
        "skills": [],
        "education": [],
        "experience": [],
        "projects": []
    }

    # very basic entity extraction
    for ent in doc.ents:
        if ent.label_ == "PERSON" and profile["name"] is None:
            profile["name"] = ent.text
        elif ent.label_ == "ORG":
            profile["education"].append(ent.text)

    # crude email/phone detection
    email_match = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    phone_match = re.search(r"\+?\d[\d\s-]{8,}\d", text)

    profile["email"] = email_match.group(0) if email_match else None
    profile["phone"] = phone_match.group(0) if phone_match else None

    return profile

def refine_with_gemini(text: str) -> dict:
    prompt = f"""
    Extract structured information from this resume text and return valid JSON with fields:
    name, email, phone, skills (list), education (list), experience (list), projects (list).
    Resume text:
    {text}
    """
    try:
        return ask_gemini_json(prompt)
    except Exception as e:
        print("❌ Gemini refinement failed:", e)
        raise
