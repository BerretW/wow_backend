# auth.py
import os
import hashlib
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
import crud, models, schemas
from database import AuthSessionLocal

SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = os.getenv("JWT_ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def get_bnet_password_hash(email: str, password: str) -> str:
    email_hash = hashlib.sha256(email.upper().encode('utf-8')).hexdigest().upper()
    combined_hash = hashlib.sha256(f"{email_hash}:{password.upper()}".encode('utf-8')).hexdigest().upper()
    binary_hash = bytes.fromhex(combined_hash)
    reversed_binary = binary_hash[::-1]
    final_hash = reversed_binary.hex().upper()
    return final_hash

def verify_bnet_password(email: str, plain_password: str, hashed_password: str) -> bool:
    return get_bnet_password_hash(email, plain_password) == hashed_password

def get_game_password_hash(password: str, username: str) -> str:
    auth_string = f"{username.upper()}:{password.upper()}"
    return hashlib.sha1(auth_string.encode('utf-8')).hexdigest().upper()

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def get_auth_db():
    db = AuthSessionLocal()
    try: yield db
    finally: db.close()

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_auth_db)):
    credentials_exception = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials", headers={"WWW-Authenticate": "Bearer"})
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None: raise credentials_exception
    except JWTError: raise credentials_exception
    user = crud.get_user_by_username(db, username=username)
    if user is None: raise credentials_exception
    return user

def get_current_admin_user(current_user: models.Account = Depends(get_current_user), db: Session = Depends(get_auth_db)):
    if crud.get_user_gm_level(db, user_id=current_user.id) < 3:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    return current_user