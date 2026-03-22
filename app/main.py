import json
import os
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from redis import Redis

# Импорт модулей
from . import models, schemas
from .database import get_db, init_db

# Настройка Redis
# Хост 'redis' берется из названия сервиса в docker-compose.yml
REDIS_HOST = os.getenv("REDIS_HOST", "redis")
redis_client = Redis(host=REDIS_HOST, port=6379, db=0, decode_responses=True)

app = FastAPI(
    title="Ostrovok Blog API",
    description="API для блога с реализацией PostgreSQL + Redis"
)

# Инициализация базы данных при старте приложения
# Создает таблицы, если их еще нет, с механизмом повторных попыток
init_db()

# Эндпоинты API

@app.post("/posts/", response_model=schemas.Post, status_code=201)
def create_post(post: schemas.PostCreate, db: Session = Depends(get_db)):
    """Создание нового поста в базе данных"""
    db_post = models.Post(title=post.title, content=post.content)
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    return db_post

@app.get("/posts/{post_id}", response_model=schemas.Post)
def read_post(post_id: int, db: Session = Depends(get_db)):
    """
    Получение поста. 
    Сначала проверяет Redis, если данных нет - запрашивает DB и кэширует результат.
    """
    cache_key = f"post:{post_id}"
    
    # Проверка кэша
    cached_data = redis_client.get(cache_key)
    if cached_data:
        print(f"DEBUG: Post {post_id} loaded from CACHE")
        return json.loads(cached_data)

    # Поиск в базе данных
    post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    # Сохранение в кэш на 5 минут (300 секунд)
    post_data = {"id": post.id, "title": post.title, "content": post.content}
    redis_client.setex(cache_key, 300, json.dumps(post_data))
    
    print(f"DEBUG: Post {post_id} loaded from DATABASE")
    return post_data

@app.put("/posts/{post_id}", response_model=schemas.Post)
def update_post(post_id: int, post: schemas.PostCreate, db: Session = Depends(get_db)):
    """Обновление поста и обязательная инвалидация (удаление) старого кэша"""
    db_query = db.query(models.Post).filter(models.Post.id == post_id)
    db_post = db_query.first()
    
    if not db_post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    # Обновление БД
    db_query.update(post.model_dump())
    db.commit()

    # Удаление старого кэша, чтобы при следующем GET запросе данные были свежими
    redis_client.delete(f"post:{post_id}")
    
    return db_query.first()

@app.delete("/posts/{post_id}")
def delete_post(post_id: int, db: Session = Depends(get_db)):
    """Удаление поста из БД и кэша"""
    post = db.query(models.Post).filter(models.Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    db.delete(post)
    db.commit()

    # Очистка кэша
    redis_client.delete(f"post:{post_id}")
    
    return {"status": "deleted", "id": post_id}