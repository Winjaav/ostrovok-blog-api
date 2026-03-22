import redis
import json
import os

redis_conn = redis.Redis(
    host=os.getenv("REDIS_HOST", "localhost"),
    port=6379,
    db=0,
    decode_responses=True
)

def get_cached_post(post_id: int):
    data = redis_conn.get(f"post:{post_id}")
    return json.loads(data) if data else None

def set_cached_post(post_id: int, post_data: dict):
    # Кеширование на 5 минут (300 секунд)
    redis_conn.setex(f"post:{post_id}", 300, json.dumps(post_data))
    # Удаление кэша
def delete_cached_post(post_id: int):
    redis_conn.delete(f"post:{post_id}")