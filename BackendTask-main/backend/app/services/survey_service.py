from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from ..models import Survey
from ..utils.normalize import normalize_description
from .llm import LLMClient

class SurveyService:
    def __init__(self, session: Session, llm: LLMClient | None = None):
        self.session = session
        self.llm = llm or LLMClient()

    def get_by_description(self, description: str) -> Survey | None:
        nd = normalize_description(description)
        stmt = select(Survey).where(Survey.normalized_description == nd)
        return self.session.execute(stmt).scalar_one_or_none()

    def create(self, description: str) -> Survey:
        nd = normalize_description(description)
        payload = self.llm.generate_survey(description)
        survey = Survey(
            description=description,
            normalized_description=nd,
            title=payload["title"],
            questions=payload["questions"],
        )
        self.session.add(survey)
        try:
            self.session.commit()
        except IntegrityError:
            self.session.rollback()
            existing = self.get_by_description(description)
            if existing:
                return existing
            raise
        self.session.refresh(survey)
        return survey

    def get_or_create(self, description: str):
        existing = self.get_by_description(description)
        if existing:
            return existing, True
        return self.create(description), False
