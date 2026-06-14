from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.cors import CORSMiddleware
import database, models, controller

app=FastAPI(title="Car Recognition")

app.mount("/datasets_yolo", StaticFiles(directory="datasets_yolo"), name="datasets_yolo")
app.mount("/salvate_istoric", StaticFiles(directory="salvate_istoric"), name="salvate_istoric")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

models.Base.metadata.create_all(bind=database.engine)
app.include_router(controller.router)

@app.get("/")
def root():
    return {"message": "Welcome to Car Recognition"}

