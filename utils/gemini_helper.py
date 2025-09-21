import google.generativeai as genai
from utils.config import GEMINI_API_KEY
import json

# Configure Gemini once globally
genai.configure(api_key=GEMINI_API_KEY)

def ask_gemini(prompt: str, model="models/gemini-2.5-pro") -> str:
    """
    Sends a prompt to Gemini and returns the plain text response.
    """
    model_instance = genai.GenerativeModel(model)  
    response = model_instance.generate_content(prompt)
    return response.text.strip()

def ask_gemini_json(prompt: str, model="models/gemini-2.5-pro") -> dict:
    """
    Sends a prompt to Gemini and tries to return JSON.
    """
    model_instance = genai.GenerativeModel(model)  
    response = model_instance.generate_content(prompt)
    text_output = response.text.strip()

    try:
        return json.loads(text_output)
    except json.JSONDecodeError:
        return {"error": "Failed to parse JSON", "raw": text_output}

async def get_gemini_response(prompt: str, model="models/gemini-2.5-pro") -> str:
    """
    Async wrapper for Gemini responses to be used in FastAPI async endpoints.
    """
    return ask_gemini(prompt, model=model)


def analyze_job_resume(resume: dict, job_description: str, model="models/gemini-2.5-pro") -> dict:
    """
    Main function to analyze job and resume.
    Returns a dict with match_score, missing_skills, and optional feedback.
    """
    prompt = f"""
    You are an expert career advisor. Compare the user's resume with the job description.

    1. **Match Score:** Integer 0–100 showing how well the user's skills and experience match the job.
    2. **Missing Skills:** Up to 5 key skills from the job description not in the resume.
    3. **Feedback:** Optional short advice for improvement.

    Return only JSON with keys: "match_score", "missing_skills", "feedback".

    --- User Resume (JSON):
    {json.dumps(resume)}

    --- Job Description:
    {job_description}
    """

    try:
        return ask_gemini_json(prompt, model=model)
    except Exception as e:
        print("❌ Gemini Job–Resume analysis failed:", e)
        return {"error": "Gemini analysis failed", "raw": str(e)}
