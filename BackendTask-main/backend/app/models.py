from sqlalchemy import Column, Integer, String, DateTime, func, Index
from sqlalchemy.types import JSON
from .database import Base

class Survey(Base):
    __tablename__ = "surveys"

    id = Column(Integer, primary_key=True, index=True)
    description = Column(String, nullable=False)
    normalized_description = Column(String, unique=True, index=True, nullable=False)
    title = Column(String, nullable=False)
    questions = Column(JSON, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    __table_args__ = (
        Index("uq_surveys_normalized_description", "normalized_description", unique=True),
    )
