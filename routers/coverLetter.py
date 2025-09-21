from fastapi import APIRouter
from services.cover_letter import TailorRequest, tailor_resume_and_cover_letter, TailorResponse

router = APIRouter()


@router.post("/tailor/", response_model=TailorResponse)
async def tailor_resume_and_cover_letter_endpoint(req: TailorRequest):
    """
    Tailor a resume and cover letter dynamically for a given job description.
    """
    result = await tailor_resume_and_cover_letter(req)
    return result
