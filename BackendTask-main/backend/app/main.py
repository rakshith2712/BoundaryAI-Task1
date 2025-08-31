from fastapi import FastAPI, Depends, HTTPException, status, Header
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from .config import settings
from .database import SessionLocal, init_db
from .schemas import GenerateRequest, SurveyOut
from .services.auth import token_guard
from .services.rate_limit import rate_limit
from .services.survey_service import SurveyService

app = FastAPI(title="Survey Generator API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.on_event("startup")
def _startup():
    init_db()

@app.get("/api/health")
def health():
    return {"status": "ok", "app": settings.APP_NAME}

@app.post("/api/surveys/generate", response_model=SurveyOut)
def generate_survey(
    payload: GenerateRequest,
    db: Session = Depends(get_db),
    _auth=Depends(token_guard),
    x_api_token: str | None = Header(default=None, alias="X-API-TOKEN"),
):
    rate_limit(x_api_token or "anonymous")

    if not settings.OPENAI_API_KEY:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="LLM not configured")

    service = SurveyService(db)
    survey, cached = service.get_or_create(payload.description)

    return SurveyOut(
        id=survey.id,
        title=survey.title,
        questions=survey.questions,
        description=survey.description,
        cached=cached,
    )

@app.get("/api/surveys", response_model=SurveyOut)
def get_by_description(description: str, db: Session = Depends(get_db)):
    service = SurveyService(db)
    s = service.get_by_description(description)
    if not s:
        raise HTTPException(status_code=404, detail="Not found")
    return SurveyOut(id=s.id, title=s.title, questions=s.questions, description=s.description, cached=True)
