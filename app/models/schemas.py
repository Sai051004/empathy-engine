from pydantic import BaseModel
from typing import Optional, List, Dict, Any

class SpeakRequest(BaseModel):
    text: str
    voice_id: str
    manual_emotion: Optional[str] = None

class SpeakResponse(BaseModel):
    emotion: str
    intensity: float
    engine_used: str
    audio_url: str
    sentence_breakdown: Optional[List[Dict[str, Any]]] = None
    ssml: Optional[str] = None
