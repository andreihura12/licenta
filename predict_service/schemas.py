from pydantic import BaseModel
from datetime import datetime
from typing import List


class PredictionDetail(BaseModel):
    car_model: str
    confidence: float
    similar_images: List[str]=[]

class PredictionOut(BaseModel):
    id: int
    filename: str
    timestamp: datetime
    top_predictions: List[PredictionDetail]

    class Config:
        from_attributes=True

