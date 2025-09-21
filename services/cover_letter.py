import json
import re
from typing import Optional
from pydantic import BaseModel
from utils.gemini_helper import get_gemini_response


class TailorRequest(BaseModel):
    resume: dict
    job_description: str
    role: str
    notes: Optional[str] = None


class TailorResponse(BaseModel):
    tailored_cover_letter: str
    tailored_resume_summary: str


async def tailor_resume_and_cover_letter(req: TailorRequest) -> TailorResponse:
    """
    Generates a tailored cover letter and resume summary using Gemini.
    """
    prompt = f"""
    You are an expert career assistant.
    Tailor the resume and cover letter for this job application.

    --- Resume (JSON):
    {json.dumps(req.resume)}

    --- Job Description:
    {req.job_description}

    --- Target Role:
    {req.role}

    --- Notes from user:
    {req.notes or "None"}

    Return ONLY valid JSON (no markdown, no triple backticks) with keys:
    - "tailored_cover_letter"
    - "tailored_resume_summary"
    """

    raw_response = await get_gemini_response(prompt)

    # 🔹 Sanitize Gemini response (remove markdown fences if present)
    clean_response = re.sub(r"^```json|```$", "", raw_response.strip(), flags=re.MULTILINE).strip()

    try:
        data = json.loads(clean_response)
        return TailorResponse(
            tailored_cover_letter=data.get("tailored_cover_letter", ""),
            tailored_resume_summary=data.get("tailored_resume_summary", ""),
        )
    except json.JSONDecodeError:
        # fallback if still invalid JSON
        return TailorResponse(
            tailored_cover_letter=f"Could not parse Gemini response. Raw output:\n{raw_response}",
            tailored_resume_summary="",
        )
