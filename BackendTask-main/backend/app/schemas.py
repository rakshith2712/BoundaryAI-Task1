from typing import Literal, List
from pydantic import BaseModel, Field

QuestionType = Literal["multiple_choice", "rating", "open_text"]

class SurveyQuestion(BaseModel):
    type: QuestionType
    text: str = Field(min_length=3)
    options: list[str] | None = None  # for multiple_choice

class SurveyOut(BaseModel):
    id: int
    title: str
    questions: List[SurveyQuestion]
    description: str
    cached: bool = False

class GenerateRequest(BaseModel):
    description: str = Field(min_length=3, max_length=500)
