from fastapi import APIRouter, File, UploadFile, Depends
from sqlalchemy.orm import Session

from ultralytics import YOLO
import io
from PIL import Image
import cv2
import shutil
import os
import tempfile
import database, models, schemas
from auth_middleware import get_current_user_id

router = APIRouter(prefix="/predict", tags=["Prediction"])

BASE_URL="http://127.0.0.1:8002"

model=YOLO("weights/best.pt")

def get_db():
    db=database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_similar_images_from_val(car_model:str):
    class_folder_path=os.path.join("datasets_yolo", "val", car_model)

    if not os.path.exists(class_folder_path):
        return []
    try:
        images=[img for img in os.listdir(class_folder_path)
                if img.lower().endswith((".jpg", ".jpeg", ".png"))]

        selected_images=images[:5]
        urls=[f"{BASE_URL}/datasets_yolo/val/{car_model}/{img}" for img in selected_images]
        return urls
    except Exception as e:
        print(f"Error reading folder {car_model}: {e}")
        return []

@router.post("/", response_model=schemas.PredictionOut)
async def predict_car(
        file: UploadFile = File(...),
        db: Session = Depends(get_db),
        current_user_id: int = Depends(get_current_user_id),
):
    original_filename=file.filename
    contents = await file.read()
    image = Image.open(io.BytesIO(contents))

    results = model.predict(image)
    probs= results[0].probs

    top5_indices = probs.top5
    top5_confidence = probs.top5conf.tolist()
    names=results[0].names

    top_predictions=[]
    for idx, conf in zip(top5_indices, top5_confidence):
        model_name=names[idx]
        similar_images = get_similar_images_from_val(model_name)
        top_predictions.append({
            "car_model":names[idx],
            "confidence":float(conf),
            "similar_images":similar_images
        })


    new_entry=models.Prediction(
        filename=original_filename,
        all_predictions=top_predictions,
        user_id=current_user_id
    )
    db.add(new_entry)
    db.commit()
    db.refresh(new_entry)

    return {
        "id": new_entry.id,
        "filename": new_entry.filename,
        "timestamp": new_entry.timestamp,
        "top_predictions": new_entry.all_predictions
    }

@router.get("/history")
async def get_history(
        db: Session = Depends(get_db),
        current_user_id: int = Depends(get_current_user_id),
):
    history_entries= db.query(models.Prediction).filter(models.Prediction.user_id == current_user_id).all()

    return[
        {
            "id": entry.id,
            "filename": entry.filename,
            "timestamp": entry.timestamp,
            "top_predictions":entry.all_predictions
        }
        for entry in history_entries
    ]


'''@router.post("/video", response_model=schemas.PredictionOut)
async def predict_car_video(file: UploadFile = File(...), db: Session = Depends(get_db)):
    original_filename=file.filename

    with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as temp:'''