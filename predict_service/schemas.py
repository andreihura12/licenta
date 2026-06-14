from pydantic import BaseModel
from datetime import datetime
from typing import List


class PredictionDetail(BaseModel):
    car_model: str
    confidence: float
    similar_images: List[str]=[]
    euro_class: str | None=None

class PredictionOut(BaseModel):
    id: int
    filename: str
    timestamp: datetime
    top_predictions: List[PredictionDetail]
    image_url: str | None=None
    warning: str | None=None


    class Config:
        from_attributes=True

