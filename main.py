import pytest
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.testclient import TestClient

app = FastAPI()

items = [{"id": 1, "name": "pencil", "count": 10}, {"id": 2, "name": "pen", "count": 20}]
next_id = 3

class Item(BaseModel):
    id: int
    name: str
    count: int

class ItemCreate(BaseModel):
    name: str
    count: int

@app.get("/items")
def get_items():
    return items

@app.get("/items/{item_id}", response_model=Item)
def get_item_by_id(item_id:int):
    item = next((i for i in items if i["id"] == item_id), None)
    if not item:
        raise HTTPException(status_code=404, detail="Item doesn't exist!")
    return item

@app.post("/items")
def add_item(item: ItemCreate):
    global next_id
    new_item = Item(id=next_id, name=item.name, count=item.count)
    items.append(new_item.dict())
    next_id += 1
    return {"message": "Item added!", "item": new_item}

@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    global items
    item = next((i for i in items if i["id"] == item_id), None)
    if not item:
        raise HTTPException(status_code=404, detail="Item doesn't exist!")
    items = [i for i in items if i["id"] != item_id]
    return {"message": "Item deleted!"}

@app.put("/items/{item_id}")
def update_item(item: ItemCreate, item_id: int):
    for i in items:
        if i["id"] == item_id:
            i["name"] = item.name
            i["count"] = item.count
            return {"message": "Item updated!", "items": items}
    raise HTTPException(status_code=404, detail="Item doesn't exist!")
