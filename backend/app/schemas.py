from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class QuestionCreate(BaseModel):
    q_type: str
    question: str
    difficulty: Optional[int] = None
    flagged: Optional[bool] = False

class QuestionOut(BaseModel):
    id: int
    q_type: str
    question: str
    difficulty: Optional[int]
    flagged: bool
    model_config = {"from_attributes": True}

class QASetCreate(BaseModel):
    name: Optional[str]
    job_title: str
    questions: List[QuestionCreate] = []

class QASetOut(BaseModel):
    id: int
    name: Optional[str]
    job_title: str
    created_at: datetime
    items: List[QuestionOut]
    model_config = {"from_attributes": True}
