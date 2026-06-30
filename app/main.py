from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
import os

from app.api import routes
from app.services.tts_service import tts_service
from app.core import config

app = FastAPI(title="Chatterbox TTS API", description="Indonesian TTS Backend Microservice")

app.include_router(routes.router, prefix="/tts", tags=["TTS"])

@app.on_event("startup")
def startup_event():
    # Load model synchronously during startup
    tts_service.load_model()

@app.get("/", response_class=HTMLResponse)
def read_root():
    # Instead of full Jinja2 setup, we can just read the HTML file for simplicity
    template_path = os.path.join(config.BASE_DIR, "app", "templates", "index.html")
    with open(template_path, "r", encoding="utf-8") as f:
        html_content = f.read()
    return HTMLResponse(content=html_content)
