from pydantic import BaseModel
from datetime import datetime
from typing import List

class ReviewCreate(BaseModel):
    card_id: int
    correct: bool

class ReviewResponse(BaseModel):
    id: int
    card_id: int
    correct: bool
    ease_factor: float
    interval_days: int
    next_review: datetime
    reviewed_at: datetime

    class Config:
        from_attributes = True

class StatsResponse(BaseModel):
    total_reviews: int
    correct_reviews: int
    incorrect_reviews: int
    accuracy: float
    cards_due_today: int 
