from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base

class QASet(Base):
    __tablename__ = "qa_sets"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=True)
    job_title = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    items = relationship("Question", cascade="all, delete-orphan", back_populates="qa_set")

class Question(Base):
    __tablename__ = "questions"
    id = Column(Integer, primary_key=True, index=True)
    qa_set_id = Column(Integer, ForeignKey("qa_sets.id", ondelete="CASCADE"))
    q_type = Column(String(50))
    question = Column(Text)
    difficulty = Column(Integer, nullable=True)
    flagged = Column(Boolean, default=False)
    qa_set = relationship("QASet", back_populates="items")
