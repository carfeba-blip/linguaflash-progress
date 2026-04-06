from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Review
from schemas import ReviewCreate, ReviewResponse, StatsResponse
from jose import jwt
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from datetime import datetime, timedelta
from typing import List
import os

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")

security = HTTPBearer()
router = APIRouter(prefix="/progress", tags=["progress"])

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        print("Token recibido:", credentials.credentials[:20], "...")
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        print("Payload:", payload)
        return payload.get("sub")
    except Exception as e:
        print("Error token:", str(e))
        raise HTTPException(status_code=401, detail="Token inválido")

def calculate_next_review(correct: bool, ease_factor: float, interval_days: int):
    if not correct:
        return 1, max(1.3, ease_factor - 0.2)
    if interval_days == 1:
        new_interval = 3
    elif interval_days == 3:
        new_interval = 7
    else:
        new_interval = round(interval_days * ease_factor)
    new_ease = min(2.5, ease_factor + 0.1)
    return new_interval, new_ease

@router.post("/review", response_model=ReviewResponse, status_code=201)
def submit_review(review: ReviewCreate, db: Session = Depends(get_db), email: str = Depends(get_current_user)):
    last = db.query(Review).filter(
        Review.card_id == review.card_id
    ).order_by(Review.reviewed_at.desc()).first()

    ease_factor = last.ease_factor if last else 2.5
    interval_days = last.interval_days if last else 1

    new_interval, new_ease = calculate_next_review(review.correct, ease_factor, interval_days)
    next_review = datetime.utcnow() + timedelta(days=new_interval)

    new_review = Review(
        user_id=1,
        card_id=review.card_id,
        correct=review.correct,
        ease_factor=new_ease,
        interval_days=new_interval,
        next_review=next_review
    )
    db.add(new_review)
    db.commit()
    db.refresh(new_review)
    return new_review

@router.get("/stats", response_model=StatsResponse)
def get_stats(db: Session = Depends(get_db), email: str = Depends(get_current_user)):
    reviews = db.query(Review).all()
    total = len(reviews)
    correct = sum(1 for r in reviews if r.correct)
    incorrect = total - correct
    accuracy = round((correct / total * 100), 1) if total > 0 else 0.0
    from datetime import timezone
    now = datetime.now(timezone.utc)
    due = sum(1 for r in reviews if r.next_review and r.next_review <= now)
    return {
        "total_reviews": total,
        "correct_reviews": correct,
        "incorrect_reviews": incorrect,
        "accuracy": accuracy,
        "cards_due_today": due
    }

@router.get("/reviews", response_model=List[ReviewResponse])
def get_reviews(db: Session = Depends(get_db), email: str = Depends(get_current_user)):
    return db.query(Review).all()

@router.delete("/reset")
def reset_progress(db: Session = Depends(get_db), email: str = Depends(get_current_user)):
    db.query(Review).delete()
    db.commit()
    return {"message": "Progreso reiniciado"}