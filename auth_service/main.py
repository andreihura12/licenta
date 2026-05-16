from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import models, database
import controller

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Auth Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(controller.router)

@app.get("/")
def root():
    return {"message": "Auth Service"}