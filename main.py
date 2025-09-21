from fastapi import FastAPI
from routers import resume
from routers import match
from routers import coverLetter


app = FastAPI()

@app.get("/")   # 👈 add this for testing
def root():
    return {"status": "ok"}

app.include_router(resume.router)


app.include_router(match.router)


app.include_router(coverLetter.router, tags=["Cover Letter"])
