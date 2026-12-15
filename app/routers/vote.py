from fastapi import HTTPException, Depends
from fastapi import Body,status, APIRouter
from typing import List, Optional
from sqlalchemy.orm import Session

from app import oauth2
from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/vote" , tags=["Vote"])


@router.post("/", status_code=status.HTTP_201_CREATED)
def vote(vote: schemas.Vote, db: Session = Depends(get_db),  current_user : int = Depends(oauth2.get_current_user)):

    query = db.query(models.Post).filter(models.Post.id == vote.post_id)
    posts = query.first()
    if not posts:
              raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f" post with id {vote.post_id} not found")
    vote_query =  db.query(models.Vote).filter(
          models.Vote.post_id==vote.post_id,models.Vote.user_id==current_user.id
     )
     
    foundVote  = vote_query.first()
    if (vote.dir == 1):
        if foundVote:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"user already voted")
        newVote = models.Vote(post_id=vote.post_id, user_id=current_user.id)
        db.add(newVote)
        db.commit()
        return {"message": "successfully voted"}
    else:
        if not foundVote:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"vote not found")
        vote_query.delete(synchronize_session=False)
        db.commit()
        return {"message": "successfully deleted vote"}


