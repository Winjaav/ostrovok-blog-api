import os
import time
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.exc import OperationalError

# Настройки из .env
DB_URL = f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@{os.getenv('DB_HOST')}/{os.getenv('DB_NAME')}"

# Создание движка и сессии
engine = create_engine(DB_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Базовый класс для моделей
Base = declarative_base()

# Логика инициализации с ретраями
def init_db():
    retries = 5
    while retries > 0:
        try:
            # Импорт моделей, чтобы они примнились при создании таблиц
            from . import models
            Base.metadata.create_all(bind=engine)
            print("DB initialized successfully")
            return
        except OperationalError:
            retries -= 1
            print(f"Waiting for DB... {retries} retries left")
            time.sleep(3)
    print("Could not connect to DB")

# Dependency для FastAPI
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()