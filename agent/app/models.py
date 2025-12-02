import os
from sqlalchemy import Column, Integer, String, Boolean, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# По умолчанию размещаем базу в корне проекта (гарантированно на диске D в этом воркспейсе)
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
default_db_path = os.path.join(PROJECT_ROOT, 'congrats.db')
# Формат для SQLite требует трёх слешей перед абсолютным путём
DATABASE_URL = os.environ.get('DATABASE_URL', f"sqlite:///{default_db_path.replace('\\', '/')}" )

# engine
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, index=True)
    hobbies = Column(String, default='')  # comma-separated
    timezone = Column(String, default='UTC')
    wants_email = Column(Boolean, default=True)

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
