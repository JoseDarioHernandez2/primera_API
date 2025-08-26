from fastapi import FastAPI 
import uvicorn

API_2025=FastAPI()

@API_2025.get("/")
def read_root():
    return {"Hello": "World"}

@API_2025.get("/items/{item_id}")
def read_item(item_id: int, q: str = None):
    return {"item_id": item_id, "q": q}

if __name__ == "__main__":
    uvicorn.run(API_2025, host="0.0.0.0", port=8000)
    