from fastapi import HTTPException, Depends
from fastapi import Body,status, APIRouter
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func

from app import oauth2
from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/posts" , tags=["Posts"])

@router.get("/", response_model=List[schemas.PostOut])
def get_posts(db: Session = Depends(get_db), current_user : int = Depends(oauth2.get_current_user), limit: int = 10, skip: int = 0, search: Optional[str] =""):
     # posts = db.query(models.Post, ).filter(models.Post.title.contains(search)).limit(limit).offset(skip).all()

     result = db.query(models.Post, func.count(models.Vote.post_id).label("votes")).join(models.Vote, models.Vote.post_id== models.Post.id, isouter=True).group_by(
           models.Post.id
     ).filter(models.Post.title.contains(search)).limit(limit).offset(skip).all()

     return result

@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.Post)
def create_post(post: schemas.PostCreate, db: Session = Depends(get_db),  current_user : int = Depends(oauth2.get_current_user)):
     newPost  = models.Post(owner_id=current_user.id,**post.dict())
     db.add(newPost)
     db.commit()
     db.refresh(newPost)
     return newPost

@router.put("/{id}", response_model=schemas.Post)
def update_post(id: int, post: schemas.PostCreate, db: Session = Depends(get_db), current_user : int = Depends(oauth2.get_current_user)):
     query = db.query(models.Post).filter(models.Post.id == id)
     posts = query.first()
     if not posts:
          raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f" post with id {id} not found")
     if posts.owner_id != current_user.id:
          raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=f" Operation not allowed")

     query.update(post.dict(),synchronize_session=False)
     db.commit()
     return query.first()


@router.get("/{id}", response_model=schemas.PostOut)
def get_post(id: int, db: Session = Depends(get_db)):
    
     post = db.query(models.Post, func.count(models.Vote.post_id).label("votes")).join(models.Vote, models.Vote.post_id== models.Post.id, isouter=True).group_by(
           models.Post.id
     ).filter(models.Post.id == id).first()
     if not post:
          raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f" post with id {id} not found")
     return  post


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def get_post(id: int, db: Session = Depends(get_db),  current_user : int = Depends(oauth2.get_current_user)):
     post_query = db.query(models.Post).filter(models.Post.id == id)
     post = post.first()
     if not post:
          raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f" post with id {id} not found")
     if post.owner_id != current_user.id:
               raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=f" Operation not allowed")
     
     post_query.delete(synchronize_session=False)
     db.commit()