# tests/test_items.py
import pytest
from fastapi.testclient import TestClient
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import main

client = TestClient(main.app)


@pytest.fixture(autouse=True)
def reset_items():
    # сбрасываем глобальные переменные перед каждым тестом, чтобы тесты были детерминированными
    main.items = [{"id": 1, "name": "pencil", "count": 10},
                  {"id": 2, "name": "pen", "count": 20}]
    main.next_id = 3
    yield


def test_get_items():
    r = client.get("/items")
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
    assert len(data) == 2


def test_get_item_by_id_success():
    r = client.get("/items/1")
    assert r.status_code == 200
    obj = r.json()
    assert obj["id"] == 1
    assert obj["name"] == "pencil"


def test_get_item_by_id_not_found():
    r = client.get("/items/999")
    assert r.status_code == 404
    # опционально можно проверить тело с detail
    assert "detail" in r.json()


def test_post_add_item():
    payload = {"name": "eraser", "count": 5}
    r = client.post("/items", json=payload)
    # в твоём текущем API POST возвращает 200 с {"message", "item"} — тест под это
    assert r.status_code == 200
    data = r.json()
    assert "message" in data and "item" in data
    item = data["item"]
    assert item["id"] == 3
    assert item["name"] == "eraser"

    # убедимся, что можно получить созданный элемент
    r2 = client.get("/items/3")
    assert r2.status_code == 200
    assert r2.json()["name"] == "eraser"


def test_put_update_item_success():
    payload = {"name": "super pencil", "count": 15}
    r = client.put("/items/1", json=payload)
    assert r.status_code == 200
    assert r.json()["message"] == "Item updated!"

    r2 = client.get("/items/1")
    assert r2.status_code == 200
    assert r2.json()["name"] == "super pencil"
    assert r2.json()["count"] == 15


def test_put_update_item_not_found():
    payload = {"name": "ghost", "count": 0}
    r = client.put("/items/999", json=payload)
    assert r.status_code == 404


def test_delete_item_success():
    r = client.delete("/items/1")
    assert r.status_code == 200
    # после удаления запрос по id должен вернуть 404
    r2 = client.get("/items/1")
    assert r2.status_code == 404


def test_delete_item_not_found():
    r = client.delete("/items/999")
    assert r.status_code == 404
