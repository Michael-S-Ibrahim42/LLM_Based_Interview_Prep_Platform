from sqlalchemy.orm import Session
from . import models, schemas

def create_qaset(db: Session, qaset_in: schemas.QASetCreate):
    qaset = models.QASet(name=qaset_in.name, job_title=qaset_in.job_title)
    db.add(qaset)
    db.flush()
    for q in qaset_in.questions:
        qobj = models.Question(
            q_type=q.q_type, question=q.question, difficulty=q.difficulty,
            flagged=q.flagged, qa_set_id=qaset.id
        )
            # note: relationship via qa_set_id only, keep it simple
        db.add(qobj)
    db.commit()
    db.refresh(qaset)
    return qaset

def list_qasets(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.QASet).offset(skip).limit(limit).all()

def get_qaset(db: Session, qaset_id: int):
    return db.query(models.QASet).filter(models.QASet.id == qaset_id).first()

def delete_qaset(db: Session, qaset_id: int):
    obj = get_qaset(db, qaset_id)
    if obj:
        db.delete(obj)
        db.commit()
        return True
    return False
