from pydantic import BaseModel,EmailStr,Field
from datetime import datetime
from typing import Optional,Annotated

class PostBase(BaseModel):
    title:str
    content:str
    published:bool=True


class UserCreate(BaseModel):
    email:EmailStr
    password:str

class UserOut(BaseModel):
    id:int
    email:EmailStr
    created_at:datetime 
    class Config:
            orm_mode=True

class UserLogin(BaseModel):
     email:EmailStr
     password:str
     
class PostCreate(PostBase):
    pass

class PostResponse(PostBase):
    id:int
    created_at:datetime 
    owner_id:int
    owner:UserOut
    class Config:
        orm_mode=True


class Token(BaseModel):
     access_token:str
     token_type:str

class TokenData(BaseModel):
     id:Optional[int]=None

class Vote(BaseModel):
     post_id:int
     dir:Annotated[int,Field(ge=0,le=1)]

class PostOut(BaseModel):
     Post:PostResponse
     votes:int
     class Config:
          from_attributes=True