from pydantic import BaseModel, field_validator
from typing import List, Optional
from datetime import datetime

VALID_RATINGS = {"easy", "medium", "hard"}

class Question(BaseModel):
    type: str
    question: str
    rating: Optional[str] = None      # "easy" | "medium" | "hard" | None
    flagged: bool = False

    @field_validator("rating")
    def _validate_rating(cls, v):
        if v is None:
            return v
        lv = v.lower().strip()
        if lv not in VALID_RATINGS:
            raise ValueError("rating must be one of: easy, medium, hard")
        return lv

class QASetSaveIn(BaseModel):
    job_title: str
    name: Optional[str] = None
    questions: List[Question]

class QASetOut(BaseModel):
    id: int
    name: Optional[str]
    job_title: str
    created_at: datetime
    questions: List[Question]
    model_config = {"from_attributes": True}
