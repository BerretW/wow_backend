# crud.py
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
import models, schemas, auth

def get_bnet_account_by_email(db: Session, email: str):
    return db.query(models.BattleNetAccount).filter(models.BattleNetAccount.email == email.upper()).first()

def get_account_by_bnet_id(db: Session, bnet_id: int):
    return db.query(models.Account).filter(models.Account.battlenet_account == bnet_id).first()

def get_user_by_username(db: Session, username: str):
    return db.query(models.Account).filter(models.Account.username == username.upper()).first()

def get_user_by_id(db: Session, user_id: int):
    return db.query(models.Account).filter(models.Account.id == user_id).first()

def get_users(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Account).offset(skip).limit(limit).all()

def get_user_gm_level(db: Session, user_id: int) -> int:
    access = db.query(models.AccountAccess).filter(models.AccountAccess.id == user_id).first()
    return access.gmlevel if access else 0

def create_bnet_user(db: Session, user: schemas.UserCreate):
    if get_bnet_account_by_email(db, email=user.email):
        raise HTTPException(status_code=400, detail="Email already registered.")
    
    bnet_pass_hash = auth.get_bnet_password_hash(email=user.email, password=user.password)
    db_bnet_account = models.BattleNetAccount(email=user.email.upper(), sha_pass_hash=bnet_pass_hash)
    db.add(db_bnet_account)
    db.commit()
    db.refresh(db_bnet_account)
    
    generated_username = user.email.upper()
    db_game_account = models.Account(username=generated_username.upper(), sha_pass_hash=bnet_pass_hash, email=user.email.upper(), battlenet_account=db_bnet_account.id)
    db.add(db_game_account)
    db.commit()
    db.refresh(db_game_account)
    return db_game_account

def delete_user(db: Session, user_id: int):
    db_user = get_user_by_id(db, user_id)
    if db_user:
        if db_user.battlenet_account:
            db.query(models.BattleNetAccount).filter(models.BattleNetAccount.id == db_user.battlenet_account).delete()
        db.query(models.AccountAccess).filter(models.AccountAccess.id == user_id).delete()
        db.delete(db_user)
        db.commit()
        return True
    return False

def get_characters_by_account_id(db: Session, account_id: int):
    return db.query(models.Character).filter(models.Character.account == account_id).all()