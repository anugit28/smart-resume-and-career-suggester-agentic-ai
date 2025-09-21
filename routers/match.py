from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List
from services.job_matcher import ResumeProfile, MatchResult, match_resume_with_job

router = APIRouter()

# Input request model
class MatchRequest(BaseModel):
    user_profile: ResumeProfile
    job_description: str

@router.post("/match/", response_model=MatchResult)
async def match_job_profile(request: MatchRequest):
    try:
        result = await match_resume_with_job(request.user_profile, request.job_description)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
