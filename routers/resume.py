from fastapi import APIRouter, UploadFile, File, HTTPException
import tempfile
import os
from utils.pdf_helper import extract_text_from_pdf
from services.resume_parser import extract_basic_info, refine_with_gemini
import docx2txt  # for Word files

router = APIRouter(prefix="/resume", tags=["Resume"])

@router.post("/upload_resume")
async def upload_resume(file: UploadFile = File(...)):
    filename = file.filename.lower()

    # save temp file
    with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(filename)[-1]) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name

    # detect file type and extract text
    if filename.endswith(".pdf"):
        text = extract_text_from_pdf(tmp_path)
    elif filename.endswith(".docx"):
        text = docx2txt.process(tmp_path)
    elif filename.endswith(".txt"):
        with open(tmp_path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
    else:
        raise HTTPException(status_code=400, detail="Unsupported file format. Please upload PDF, DOCX, or TXT.")

    if not text.strip():
        raise HTTPException(status_code=400, detail="Could not extract text from file.")

    # basic info
    profile_basic = extract_basic_info(text)

    # refine with Gemini
    try:
        profile_ai = refine_with_gemini(text)
    except Exception as e:
        print("Gemini failed:", e)
        profile_ai = profile_basic  # fallback

    return {"resume_profile": profile_ai}
