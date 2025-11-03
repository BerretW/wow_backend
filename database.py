# database.py
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv

load_dotenv()

# Používáme pymysql pro spolehlivé připojení
AUTH_DB_URL = (
    f"mysql+pymysql://{os.getenv('AUTH_DB_USER')}:{os.getenv('AUTH_DB_PASS')}@"
    f"{os.getenv('AUTH_DB_HOST')}:{os.getenv('AUTH_DB_PORT')}/{os.getenv('AUTH_DB_NAME')}"
)
auth_engine = create_engine(AUTH_DB_URL)
AuthSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=auth_engine)

CHAR_DB_URL = (
    f"mysql+pymysql://{os.getenv('CHAR_DB_USER')}:{os.getenv('CHAR_DB_PASS')}@"
    f"{os.getenv('CHAR_DB_HOST')}:{os.getenv('CHAR_DB_PORT')}/{os.getenv('CHAR_DB_NAME')}"
)
char_engine = create_engine(CHAR_DB_URL)
CharSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=char_engine)

Base = declarative_base()