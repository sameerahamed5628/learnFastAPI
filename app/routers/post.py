from fastapi import FastAPI,Response,status,HTTPException,Depends,APIRouter
from ..import models,schemas
from typing import List,Optional
from sqlalchemy.orm import session
from ..database import engine,get_db
from ..import oauth2
from sqlalchemy import func

router=APIRouter(
    prefix="/posts",
    tags=['Posts']
)

#ALLPOSTS
@router.get("/",response_model=List[schemas.PostOut])
def get_posts(db:session =Depends(get_db),current_user:int=Depends(oauth2.get_current_user),Limit:int=10,skip:int=0,search:Optional[str]=""):
    
    
    #posts=db.query(models.Post).filter(models.Post.title.contains(search)).limit(Limit).offset(skip).all()
   
    post=db.query(models.Post,func.count(models.Vote.post_id).label("votes")).join(models.Vote,models.Vote.post_id==models.Post.id,isouter=True).group_by(models.Post.id).filter(models.Post.title.contains(search)).limit(Limit).offset(skip).all()
    
    return post

#NEWPOST
@router.post("/",status_code=status.HTTP_201_CREATED,response_model=schemas.PostResponse)
def createposts(post:schemas.PostCreate,db:session=Depends(get_db),current_user:int=Depends(oauth2.get_current_user)):
    
    new_post=models.Post(owner_id=current_user.id,**post.dict())
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return new_post


#INDIVIDUAL POST
@router.get("/{id}",response_model=schemas.PostOut)
def get_post(id:int,db:session=Depends(get_db),current_user:int=Depends(oauth2.get_current_user)):
    #post=db.query(models.Post).filter(models.Post.id==id).first()

    post=db.query(models.Post,func.count(models.Vote.post_id).label("votes")).join(models.Vote,models.Vote.post_id==models.Post.id,isouter=True).group_by(models.Post.id).filter(models.Post.id==id).first()

    if not post:
       raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"post with id:{id} was not found")
    
    return post

#DELETE
@router.delete("/{id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id:int,db:session=Depends(get_db),current_user:int=Depends(oauth2.get_current_user)):
    post_query=db.query(models.Post).filter(models.Post.id==id)
    
    post=post_query.first()
    
    if post==None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"id does not exist")

    if post.owner_id!=current_user.id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Not authorized")
    
    post_query.delete(synchronize_session=False)
    db.commit()

#UPDATE
@router.put("/{id}",response_model=schemas.PostResponse)
def update_post(id:int,updated_post:schemas.PostCreate,db:session=Depends(get_db),current_user:int=Depends(oauth2.get_current_user)):
    post_query=db.query(models.Post).filter(models.Post.id==id)
    post=post_query.first()

    if post==None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"id does not exist")

    if post.owner_id!=current_user.id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Not authorized")

    post_query.update(updated_post.dict(),synchronize_session=False)
    db.commit()
    return post_query.first()
