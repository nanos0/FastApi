from fastapi import HTTPException, Depends
from fastapi import Body,status, APIRouter
from fastapi.security.oauth2 import OAuth2PasswordRequestForm
from typing import List
from sqlalchemy.orm import Session
from .. import models, schemas, utils, oauth2
from ..database import get_db

router = APIRouter( tags=["Authentication"])

@router.post('/login', response_model=schemas.Token)
def login(userCredential : OAuth2PasswordRequestForm = Depends() ,db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == userCredential.username).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,  detail=f"Invalid credential")
    if not utils.verify(userCredential.password, user.password):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,  detail=f"Invalid credential")

    access_token = oauth2.create_access_token(data={"user_id": user.id})
    return {"access_token" : access_token, "token_type": "bearer"}
