from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict
from ..database import SessionLocal
from ..models import QASet
from ..schemas import QASetSaveIn, QASetOut
from ..schemas import VALID_RATINGS

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/api/questions", response_model=List[QASetOut])
def list_sets(db: Session = Depends(get_db)):
    rows = db.query(QASet).order_by(QASet.created_at.desc()).all()
    out: List[QASetOut] = []
    for r in rows:
        out.append(QASetOut(
            id=r.id,
            name=r.name,
            job_title=r.job_title,
            created_at=r.created_at,
            questions=r.data.get("questions", [])
        ))
    return out

@router.post("/api/questions", response_model=QASetOut, status_code=201)
def save_set(payload: QASetSaveIn, db: Session = Depends(get_db)):
    if not payload.questions:
        raise HTTPException(status_code=400, detail="questions cannot be empty")
    row = QASet(
        name=payload.name,
        job_title=payload.job_title,
        data={"job_title": payload.job_title, "questions": [q.model_dump() for q in payload.questions]},
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return QASetOut(
        id=row.id,
        name=row.name,
        job_title=row.job_title,
        created_at=row.created_at,
        questions=row.data["questions"]
    )

@router.put("/api/questions/{set_id}", response_model=QASetOut)
def overwrite_set(set_id: int, payload: QASetSaveIn, db: Session = Depends(get_db)):
    row = db.query(QASet).get(set_id)
    if not row:
        raise HTTPException(status_code=404, detail="not found")
    if not payload.questions:
        raise HTTPException(status_code=400, detail="questions cannot be empty")
    row.name = payload.name
    row.job_title = payload.job_title
    row.data = {"job_title": payload.job_title, "questions": [q.model_dump() for q in payload.questions]}
    db.commit()
    db.refresh(row)
    return QASetOut(
        id=row.id,
        name=row.name,
        job_title=row.job_title,
        created_at=row.created_at,
        questions=row.data["questions"]
    )

@router.delete("/api/questions/{set_id}", status_code=204)
def delete_set(set_id: int, db: Session = Depends(get_db)):
    row = db.query(QASet).get(set_id)
    if not row:
        raise HTTPException(status_code=404, detail="not found")
    db.delete(row)
    db.commit()
    return

@router.get("/api/stats")
def stats(db: Session = Depends(get_db)) -> Dict[str, int]:
    rows = db.query(QASet).all()
    total_sets = len(rows)
    total_questions = 0
    tech = behav = 0
    flagged = 0
    rating_counts = {k: 0 for k in VALID_RATINGS}
    for r in rows:
        qs = r.data.get("questions", [])
        total_questions += len(qs)
        for q in qs:
            t = (q.get("type") or "").lower()
            if t == "technical":
                tech += 1
            elif t == "behavioral":
                behav += 1
            if q.get("flagged"):
                flagged += 1
            rv = q.get("rating")
            if isinstance(rv, str) and rv.lower() in rating_counts:
                rating_counts[rv.lower()] += 1
    return {
        "total_sets": total_sets,
        "total_questions": total_questions,
        "technical": tech,
        "behavioral": behav,
        "flagged": flagged,
        **{f"rating_{k}": v for k, v in rating_counts.items()},
    }
