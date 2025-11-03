# schemas.py
from pydantic import BaseModel, EmailStr, Field, validator
from typing import List, Optional

class Character(BaseModel):
    guid: int
    name: str
    level: int
    race: int
    class_: int
    online: int
    class Config: from_attributes = True

class UserCreate(BaseModel):
    password: str = Field(..., min_length=4, max_length=16)
    email: EmailStr

class User(BaseModel):
    id: int
    username: str
    email: EmailStr
    class Config: from_attributes = True

class AdminUserView(User):
    gmlevel: int = 0
    characters: List[Character] = []

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None