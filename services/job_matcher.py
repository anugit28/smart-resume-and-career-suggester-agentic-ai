import json
import re
from typing import List, Optional
from pydantic import BaseModel
from utils.gemini_helper import get_gemini_response

# Resume model (matches your resume parser)
class ResumeProfile(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    skills: List[str] = []
    education: List[str] = []
    experience: List[str] = []
    projects: List[str] = []

# Result returned to frontend
class MatchResult(BaseModel):
    match_score: int
    missing_skills: List[str]
    feedback: Optional[str] = None

# Main service function
class ExperienceItem(BaseModel):
    company: str
    role: str
    years: int

class ResumeProfile(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    skills: List[str] = []
    education: List[str] = []
    experience: List[ExperienceItem] = []  # Accept structured experience
    projects: List[str] = []

class MatchResult(BaseModel):
    match_score: int
    missing_skills: List[str]
    feedback: Optional[str] = None

# -----------------------------
# Main service function
# -----------------------------
async def match_resume_with_job(user_profile: ResumeProfile, job_description: str) -> MatchResult:
    """
    Uses Gemini to compare resume with a job description.
    Returns a match score, missing skills, and optional feedback.
    """
    prompt = f"""
You are an expert career advisor. Compare the user's resume with the job description.

1. **Match Score:** Integer 0–100 showing how well the user's skills and experience match the job.
2. **Missing Skills:** Up to 5 key skills from the job description not in the resume.
3. **Feedback:** Optional short advice for improvement.

Return only JSON with keys: "match_score", "missing_skills", "feedback".

--- User Resume (JSON):
{json.dumps(user_profile.model_dump())}

--- Job Description:
{job_description}
    """

    # Call Gemini
    raw_response = await get_gemini_response(prompt)

    # Remove markdown code block wrapper if present
    clean_response = re.sub(r"^```json|```$", "", raw_response, flags=re.MULTILINE).strip()

    try:
        data = json.loads(clean_response)

        # Ensure required keys exist
        match_score = data.get("match_score", 0)
        missing_skills = data.get("missing_skills", [])
        feedback = data.get("feedback")

        return MatchResult(
            match_score=match_score,
            missing_skills=missing_skills,
            feedback=feedback
        )
    except json.JSONDecodeError:
        # Fallback if Gemini returns invalid JSON
        return MatchResult(
            match_score=0,
            missing_skills=[],
            feedback=f"Could not parse Gemini response: {raw_response}"
        )