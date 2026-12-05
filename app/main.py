from typing import List
from fastapi import FastAPI, HTTPException, Depends
from fastapi import Body,status
from sqlalchemy.orm import Session
from . import models, schemas
from .database import engine, get_db
app = FastAPI()

models.Base.metadata.create_all(bind=engine)


@app.get("/")
async def root():
    return {"message" : "Hello World"}

@app.get("/posts", response_model=List[schemas.Post])
def get_posts(db: Session = Depends(get_db)):
     posts = db.query(models.Post).all()
     return posts

@app.post("/posts", status_code=status.HTTP_201_CREATED, response_model=schemas.Post)
def create_post(post: schemas.PostCreate, db: Session = Depends(get_db)):
     newPost  = models.Post(**post.dict())
     db.add(newPost)
     db.commit()
     db.refresh(newPost)
     return newPost

@app.put("/posts/{id}", response_model=schemas.Post)
def update_post(id: int, post: schemas.PostCreate, db: Session = Depends(get_db)):
     query = db.query(models.Post).filter(models.Post.id == id)
     posts = query.first()
     if not posts:
          raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f" post with id {id} not found")
     query.update(post.dict(),synchronize_session=False)
     db.commit()
     return query.first()


@app.get("/posts/{id}", response_model=schemas.Post)
def get_post(id: int, db: Session = Depends(get_db)):
    
     post = db.query(models.Post).filter(models.Post.id == id).first()
     if not post:
          raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f" post with id {id} not found")
     return  post


@app.delete("/posts/{id}", status_code=status.HTTP_204_NO_CONTENT)
def get_post(id: int, db: Session = Depends(get_db)):
     post = db.query(models.Post).filter(models.Post.id == id)
     if not post.first():
          raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f" post with id {id} not found")
     post.delete(synchronize_session=False)
     db.commit()
