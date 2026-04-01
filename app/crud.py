from sqlalchemy.orm import Session
from app import models

def create_email(db: Session, email_data: dict):
    db_email = models.Email(**email_data)
    db.add(db_email)
    db.commit()
    db.refresh(db_email)
    return db_email

def get_emails(db: Session):
    return db.query(models.Email).order_by(models.Email.id.desc()).all()

def get_email(db: Session, email_id: int):
    return db.query(models.Email).filter(models.Email.id == email_id).first()