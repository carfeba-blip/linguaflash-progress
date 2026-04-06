from sqlalchemy import Column, Integer, String, DateTime, Boolean, Float
from sqlalchemy.sql import func
from database import Base

class Review(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False, index=True)
    card_id = Column(Integer, nullable=False, index=True)
    correct = Column(Boolean, nullable=False)
    ease_factor = Column(Float, default=2.5)
    interval_days = Column(Integer, default=1)
    next_review = Column(DateTime(timezone=True))
    reviewed_at = Column(DateTime(timezone=True), server_default=func.now())
