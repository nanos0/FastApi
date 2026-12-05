import os
from typing import Optional
from pathlib import Path
from pydantic import BaseModel
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi import Body,status
import psycopg2
from psycopg2.extras import RealDictCursor
import time
app = FastAPI()


class Post(BaseModel):
     title: str
     content: str
     # rating: Optional[int] = None
     published: Optional[bool] = True


load_dotenv(Path(__file__).resolve().parent.parent / ".env")
DB_HOST=os.getenv("DB_HOST","localhost")
DB_NAME = os.getenv("DB_NAME", "fastapi")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD")


while True:
     try:
          conn= psycopg2.connect(host=DB_HOST, database=DB_NAME, user=DB_USER, password=DB_PASSWORD, cursor_factory=RealDictCursor)
          cursor = conn.cursor()
          print("connection successfull")
          break
     except Exception as error:
          print("connection failed")
          print("error: ",error)
          time.sleep(2)

@app.get("/")
async def root():
    return {"message" : "Hello World"}

@app.get("/posts")
def get_posts():
     cursor.execute("""SELECT * FROM posts """);
     posts = cursor.fetchall();
     return {"data" : posts}

@app.post("/posts", status_code=status.HTTP_201_CREATED)
def create_post(post: Post):
     cursor.execute("""INSERT INTO posts (title, content, published) VALUES (%s, %s, %s) RETURNING * """, (post.title, post.content, post.published));
     newPost  = cursor.fetchone();
     print(newPost)
     conn.commit()
     return {"data": newPost}

@app.put("/posts/{id}")
def update_post(id: int, post: Post):
     cursor.execute("""UPDATE posts set title = %s, content= %s, published =%s where id = %s RETURNING * """, (post.title, post.content, post.published,str(id,)));
     updatedPost  = cursor.fetchone();
     print(updatedPost)
     conn.commit()
     if not updatedPost:
          raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f" post with id {id} not found")
     return {"data": updatedPost}


@app.get("/posts/{id}")
def get_post(id: int):
     cursor.execute("""SELECT * FROM posts WHERE id= %s """, (str(id),));
     post = cursor.fetchone();
     if not post:
          raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f" post with id {id} not found")
     return {"data" : post}


@app.delete("/posts/{id}", status_code=status.HTTP_204_NO_CONTENT)
def get_post(id: int):
     cursor.execute("""Delete FROM posts WHERE id= %s returning * """, (str(id),));
     post = cursor.fetchone();
     conn.commit()
     if not post:
          raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f" post with id {id} not found")
     

# @app.post("/post")
# def create_post(payload: dict= Body(...)):
#      print(payload)
#      return {"data": payload}