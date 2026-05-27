from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

import models, schemas, utils, database

router = APIRouter(prefix="/auth", tags=["Authentification"])

def get_db():
    db=database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/register", response_model=schemas.UserOut)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(
        (models.User.username == user.username) |(models.User.email == user.email)
    ).first()
    if db_user:
        raise HTTPException(status_code=400, detail="User already registered")

    new_user = models.User(
        username=user.username,
        email=user.email,
        hashed_password=utils.hash_password(user.password),
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

@router.post("/login", response_model=schemas.Token)
def login(user_credentials: schemas.UserLogin, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == user_credentials.username).first()

    if not user or not utils.verify_password(user_credentials.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect credentials")

    access_token=utils.create_access_token(data={
        "user_id":user.id,
        "username":user.username
    })
    return {"access_token":access_token,"token_type":"bearer"}

