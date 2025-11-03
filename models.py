# models.py
from sqlalchemy import (Column, Integer, String, BigInteger, TIMESTAMP, 
                        PrimaryKeyConstraint, ForeignKey)
from sqlalchemy.sql import func
from sqlalchemy.dialects.mysql import TINYINT
from database import Base

class BattleNetAccount(Base):
    __tablename__ = "battlenet_accounts"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False)
    sha_pass_hash = Column(String(512), nullable=False, default='')

class Account(Base):
    __tablename__ = "account"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(32), unique=True, index=True, nullable=False)
    sha_pass_hash = Column(String(512), nullable=False, default='')
    email = Column(String(254), nullable=False, default='')
    locked = Column(TINYINT, nullable=False, default=0)
    online = Column(TINYINT, nullable=False, default=0)
    expansion = Column(TINYINT, nullable=False, default=6)
    battlenet_account = Column(Integer, ForeignKey('battlenet_accounts.id'), nullable=True)

class AccountAccess(Base):
    __tablename__ = "account_access"
    id = Column(Integer, nullable=False)
    gmlevel = Column(TINYINT, nullable=False)
    RealmID = Column(Integer, nullable=False, default=-1)
    __table_args__ = (PrimaryKeyConstraint('id', 'RealmID'),)

class Character(Base):
    __tablename__ = "characters"
    guid = Column(BigInteger, primary_key=True, index=True)
    account = Column(Integer, index=True)
    name = Column(String(12), unique=True)
    race = Column(TINYINT)
    class_ = Column('class', TINYINT)
    level = Column(TINYINT)
    gender = Column(TINYINT)
    online = Column(TINYINT)