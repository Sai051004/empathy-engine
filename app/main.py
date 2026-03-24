from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from .api.routes import router
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

app = FastAPI(title="Empathy Engine", description="AI project that converts text into emotionally expressive speech.")

# Ensure static and audio directories exist
base_dir = os.path.dirname(__file__)
static_dir = os.path.join(base_dir, 'static')
audio_dir = os.path.join(static_dir, 'audio')
os.makedirs(static_dir, exist_ok=True)
os.makedirs(audio_dir, exist_ok=True)

# Mount static files (UI and Audio)
app.mount("/static", StaticFiles(directory=static_dir), name="static")

# Include routers
app.include_router(router)

@app.get("/")
def read_index():
    # Serve the simple Web UI
    index_path = os.path.join(static_dir, 'index.html')
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "Index.html not found in static folder."}
