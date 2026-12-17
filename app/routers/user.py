from fastapi import FastAPI,Response,status,HTTPException,Depends,APIRouter
from ..import models,schemas,utils
from sqlalchemy.orm import session
from ..database import engine,get_db

router=APIRouter(
    prefix="/users",
    tags=['Users']
)
#USER
@router.post("/",status_code=status.HTTP_201_CREATED,response_model=schemas.UserOut)
def create_user(user:schemas.UserCreate,db:session=Depends(get_db)):

    hashed_password=utils.hash(user.password)
    user.password=hashed_password
    new_user=models.User(**user.dict())
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.get('/{id}',response_model=schemas.UserOut)
def get_user(id:int,db:session=Depends(get_db)):
    userget=db.query(models.User).filter(models.User.id==id)
    user=userget.first()
    
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"user with id:{id} does not exist")
    return user
