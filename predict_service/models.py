from sqlalchemy import Column, Integer, String, Float, DateTime, JSON
from datetime import datetime
from database import Base

class Prediction(Base):
    __tablename__ = "predictions"
    id = Column(Integer, primary_key=True, index=True)
    filename=Column(String)
    all_predictions=Column(JSON, nullable=True)
    timestamp=Column(DateTime, default=datetime.utcnow)
    user_id=Column(Integer, index=True)



