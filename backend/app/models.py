from sqlalchemy import Column, Integer, String, DateTime, func
from sqlalchemy.dialects.postgresql import JSONB
from .database import Base

class QASet(Base):
    """
    One row per generated set.
    JSON shape stored in `data`:
    {
      "job_title": str,
      "questions": [ { "type": "technical"|"behavioral", "question": str }, ... ]
    }
    """
    __tablename__ = "qa_sets"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=True)         # optional user label
    job_title = Column(String(255), nullable=False)
    data = Column(JSONB, nullable=False)              # full set as JSON
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
