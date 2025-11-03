# main.py
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
from datetime import timedelta
import crud, models, schemas, auth
from database import AuthSessionLocal, CharSessionLocal

app = FastAPI(title="WoW Server Backend API")

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

def get_auth_db():
    db = AuthSessionLocal()
    try: yield db
    finally: db.close()

def get_char_db():
    db = CharSessionLocal()
    try: yield db
    finally: db.close()

@app.post("/token", response_model=schemas.Token, tags=["Authentication"])
def login_for_access_token(db: Session = Depends(get_auth_db), form_data: OAuth2PasswordRequestForm = Depends()):
    user_email = form_data.username
    bnet_account = crud.get_bnet_account_by_email(db, email=user_email)
    
    if not bnet_account or not auth.verify_bnet_password(user_email, form_data.password, bnet_account.sha_pass_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password", headers={"WWW-Authenticate": "Bearer"})
    
    game_account = crud.get_account_by_bnet_id(db, bnet_id=bnet_account.id)
    if not game_account:
        raise HTTPException(status_code=500, detail="BNet account exists, but linked game account not found.")

    token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(data={"sub": game_account.username}, expires_delta=token_expires)
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/users/register", response_model=schemas.User, status_code=status.HTTP_201_CREATED, tags=["Users"])
def register_user(user: schemas.UserCreate, db: Session = Depends(get_auth_db)):
    return crud.create_bnet_user(db=db, user=user)

@app.get("/users/me", response_model=schemas.User, tags=["Users"])
def read_users_me(current_user: models.Account = Depends(auth.get_current_user)):
    return current_user

@app.get("/characters/my", response_model=List[schemas.Character], tags=["Characters"])
def read_my_characters(current_user: models.Account = Depends(auth.get_current_user), db: Session = Depends(get_char_db)):
    return crud.get_characters_by_account_id(db, account_id=current_user.id)

@app.get("/admin/users", response_model=List[schemas.User], tags=["Admin"])
def read_all_users(skip: int = 0, limit: int = 100, admin_user: models.Account = Depends(auth.get_current_admin_user), db: Session = Depends(get_auth_db)):
    return crud.get_users(db, skip=skip, limit=limit)

@app.get("/admin/users/{user_id}", response_model=schemas.AdminUserView, tags=["Admin"])
def read_user_with_characters(user_id: int, admin_user: models.Account = Depends(auth.get_current_admin_user), auth_db: Session = Depends(get_auth_db), char_db: Session = Depends(get_char_db)):
    user = crud.get_user_by_id(auth_db, user_id=user_id)
    if not user: raise HTTPException(status_code=404, detail="User not found")
    
    user_view = schemas.AdminUserView.from_orm(user)
    user_view.gmlevel = crud.get_user_gm_level(auth_db, user_id=user_id)
    user_view.characters = crud.get_characters_by_account_id(char_db, account_id=user_id)
    return user_view

@app.delete("/admin/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Admin"])
def delete_user(user_id: int, admin_user: models.Account = Depends(auth.get_current_admin_user), db: Session = Depends(get_auth_db)):
    if user_id == admin_user.id:
        raise HTTPException(status_code=400, detail="Cannot delete your own account")
    if not crud.delete_user(db, user_id=user_id):
        raise HTTPException(status_code=404, detail="User not found")
    return