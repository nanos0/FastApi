from fastapi import HTTPException, Depends
from fastapi import Body,status, APIRouter

from sqlalchemy.orm import Session

from app import oauth2
from .. import models, schemas, utils
from ..database import get_db

router = APIRouter(prefix="/users" ,  tags=["Users"])

@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.UserOut)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
     hashedPwd = utils.hash(user.password)
     user.password= hashedPwd
     newUser  = models.User(**user.dict())
     db.add(newUser)
     db.commit()
     db.refresh(newUser)
     return newUser

@router.get("/{id}", response_model=schemas.UserOut)
def get_post(id: int, db: Session = Depends(get_db),  current_user : int = Depends(oauth2.get_current_user)):
    
     user = db.query(models.User).filter(models.User.id == id).first()
     if not user:
          raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f" user with id {id} not found")
     return  user
