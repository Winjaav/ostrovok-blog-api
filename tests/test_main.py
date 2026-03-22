import pytest
from fastapi.testclient import TestClient
from app.main import app, redis_client

client = TestClient(app)

def test_cache_logic():
    # Создание поста
    payload = {"title": "Test Cache", "content": "Check Redis"}
    response = client.post("/posts/", json=payload)
    post_id = response.json()["id"]

    # Создание первого GET запроса
    client.get(f"/posts/{post_id}")
    assert redis_client.get(f"post:{post_id}") is not None

    # Обновление поста 
    client.put(f"/posts/{post_id}", json={"title": "Updated", "content": "New"})
    assert redis_client.get(f"post:{post_id}") is None

    # Проверка удаления поста
    client.delete(f"/posts/{post_id}")
    assert redis_client.get(f"post:{post_id}") is None