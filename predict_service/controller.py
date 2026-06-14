from fastapi import APIRouter, File, UploadFile, Depends, HTTPException,status
from sqlalchemy.orm import Session
from ultralytics import YOLO
import io
import re
from PIL import Image
import cv2
import subprocess
from fastapi.responses import FileResponse
import os
import hashlib
import database, models, schemas
from auth_middleware import get_current_user_id

router = APIRouter(prefix="/predict", tags=["Prediction"])

BASE_URL="http://127.0.0.1:8002"
SAVED_FOLDER="salvate_istoric"
VIDEO_DIR="salvate_video"
os.makedirs(SAVED_FOLDER, exist_ok=True)
os.makedirs(VIDEO_DIR, exist_ok=True)

model_detectie=YOLO("yolov8m.pt")
model_clasificare=YOLO("weights/clasificare_best.pt")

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


def determina_subnorma_euro6(car_model_str: str) -> str | None:
    model_upper = car_model_str.upper()
    import re

    ani_gasiti = [int(an) for an in re.findall(r'\b(199[0-9]|20[0-2][0-9])\b', model_upper)]
    an_start = None
    an_final = None

    if "PRESENT" in model_upper:
        match_present = re.search(r'\b(199[0-9]|20[0-2][0-9])\b', model_upper)
        if match_present:
            an_start = int(match_present.group(1))
            an_final = 2026
    elif len(ani_gasiti) >= 2:
        an_start = min(ani_gasiti)
        an_final = max(ani_gasiti)
    elif len(ani_gasiti) == 1:
        an_start = ani_gasiti[0]
        an_final = ani_gasiti[0]

    if not an_start:
        return "Euro 6a/6b"

    grila_norme = [
        {"name": "Euro 6e-bis/6e-bis-FCM", "start": 2025, "final": 2026},
        {"name": "Euro 6e", "start": 2023, "final": 2024},
        {"name": "Euro 6d", "start": 2021, "final": 2022},
        {"name": "Euro 6d-TEMP", "start": 2019, "final": 2020},
        {"name": "Euro 6c", "start": 2017, "final": 2018},
        {"name": "Euro 6a/6b", "start": 2014, "final": 2016},
        {"name": "Euro 5", "start": 2011, "final": 2013},
        {"name": "Euro 4", "start": 2006, "final": 2010},
        {"name": "Euro 3", "start": 2001, "final": 2005},
        {"name": "Euro 2", "start": 1996, "final": 2000}
    ]

    norme_compatibile = []
    for norma in grila_norme:
        if max(an_start, norma["start"]) <= min(an_final, norma["final"]):
            norme_compatibile.append(norma["name"])

    if not norme_compatibile:
        return "Euro 1 sau mai vechi"

    norme_compatibile.reverse()
    return ", ".join(norme_compatibile)



@router.post("/", response_model=schemas.PredictionOut)
async def predict_car(
        file: UploadFile = File(...),
        db: Session = Depends(get_db),
        current_user_id: int = Depends(get_current_user_id),
):
    original_filename=file.filename
    contents = await file.read()
    image = Image.open(io.BytesIO(contents))

    results_detectie=model_detectie.predict(image, conf=0.45)
    boxes=results_detectie[0].boxes

    car_found=False
    if len(boxes)>0:
        for box in boxes:
            cls_id=int(box.cls[0].item())
            if cls_id==2:
                car_found=True
                break

    if not car_found:
        raise HTTPException(
            status_code=400,
            detail="No car found! Try again!"
        )


    results_clasificare = model_clasificare.predict(image)
    probs= results_clasificare[0].probs

    top5_indices = probs.top5
    top5_confidence = probs.top5conf.tolist()
    names=results_clasificare[0].names

    top_predictions=[]
    for idx, conf in zip(top5_indices, top5_confidence):
        model_name=names[idx]
        similar_images = get_similar_images_from_val(model_name)
        euro_class=determina_subnorma_euro6(model_name)
        top_predictions.append({
            "car_model":names[idx],
            "confidence":float(conf),
            "similar_images":similar_images,
            "euro_class":euro_class
        })

    top1_confidence = top5_confidence[0] if top5_confidence else 0.0
    warning_msg = None
    if top1_confidence < 0.25:
        warning_msg = "Warning! Low confidence detected!"

    hash_md5 = hashlib.md5(contents).hexdigest()
    extension=os.path.splitext(original_filename)[1] or ".jpg"
    unique_photo_name=f"{hash_md5}{extension}"
    save_path=os.path.join(SAVED_FOLDER, unique_photo_name)


    if not os.path.exists(save_path):
        image.save(save_path)
        print(f"[Storage] Saved {unique_photo_name}")
    else:
        print(f"[Storage] Already saved {unique_photo_name}")

    url_img_istoric=f"{BASE_URL}/salvate_istoric/{unique_photo_name}"

    new_entry=models.Prediction(
        filename=unique_photo_name,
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
        "top_predictions": new_entry.all_predictions,
        "image_url": url_img_istoric,
        "warning": warning_msg
    }

@router.get("/history")
async def get_history(
        db: Session = Depends(get_db),
        current_user_id: int = Depends(get_current_user_id),
):
    history_entries= db.query(models.Prediction).filter(models.Prediction.user_id == current_user_id).all()

    results_history=[]
    for entry in history_entries:
        top_predictions=entry.all_predictions or []

        top1_confidence=top_predictions[0]["confidence"] if top_predictions else 0.0

        warning_msg=None
        if top1_confidence < 0.25:
            warning_msg = "Warning! Low confidence detected!"

        results_history.append(
        {
            "id": entry.id,
            "filename": entry.filename,
            "timestamp": entry.timestamp,
            "top_predictions":entry.all_predictions,
            "image_url": f"{BASE_URL}/salvate_istoric/{entry.filename}" if entry.filename else None,
            "warning": warning_msg
        })
    return results_history


