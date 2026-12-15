from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from .config import settings

DB_HOST= settings.database_hostname
DB_NAME = settings.database_name
DB_USER = settings.database_username
DB_PASSWORD = settings.database_password

SQLALCHEMY_DATABSE_URL = 'postgresql://'+DB_USER+':'+DB_PASSWORD+'@'+DB_HOST+'/'+DB_NAME

engine = create_engine(SQLALCHEMY_DATABSE_URL)

SessionLocal  = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
     db= SessionLocal()
     try:
          yield db
     finally:
          db.close()     
