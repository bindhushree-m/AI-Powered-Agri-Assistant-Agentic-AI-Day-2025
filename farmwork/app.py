"""Web app: `uvicorn farmwork.app:app`, then open http://127.0.0.1:8000"""
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from .answer import Assistant

app = FastAPI(title="Farmwork")
assistant = Assistant()


class Question(BaseModel):
    question: str = Field(min_length=2, max_length=500)


@app.post("/ask")
def ask(q: Question):
    return assistant.ask(q.question)


@app.get("/")
def home():
    return FileResponse(Path(__file__).parent / "web" / "index.html")
