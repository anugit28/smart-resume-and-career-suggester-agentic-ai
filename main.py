from fastapi import FastAPI
from routers import resume
from routers import match
from routers import coverLetter

app = FastAPI(
    title="Resume & Job Matching API",
    version="1.0",
    description="Backend API for Resume Parsing, Job Matching, and Cover Letter Tailoring"
)

@app.get("/")
def root():
    return {"status": "ok"}

# Resume parsing router with prefix `/parse`
app.include_router(resume.router, prefix="/parse", tags=["Resume"])

# Job matching router with prefix `/match`
app.include_router(match.router, prefix="/match", tags=["Job Matching"])

# Cover letter/resume tailoring router with prefix `/tailor`
app.include_router(coverLetter.router, prefix="/tailor", tags=["Cover Letter"])
