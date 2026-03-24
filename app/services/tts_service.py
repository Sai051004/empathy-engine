import os
import uuid
import pyttsx3
import pythoncom
import asyncio
import edge_tts
from elevenlabs.client import ElevenLabs
from elevenlabs import VoiceSettings
from .ssml_service import EMOTION_CONFIG
from ..utils.logger import setup_logger

logger = setup_logger("tts_service")

ELEVENLABS_VOICES = {
    "persona_friendly": "EXAVITQu4vr4xnSDxMaL",     # Bella (Friendly)
    "persona_professional": "pNInz6obpgDQGcFmaJgB", # Adam (Professional)
    "persona_empathetic": "ErXwobaYiN019PkySvjV"    # Antoni (Empathetic)
}

EDGE_VOICES = {
    "persona_friendly": "en-US-AriaNeural",
    "persona_professional": "en-US-GuyNeural",
    "persona_empathetic": "en-US-ChristopherNeural"
}

def generate_fallback_pyttsx3(text: str, emotion: str, intensity: float, audio_dir: str, voice_id: str):
    logger.warning("Falling back to local pyttsx3 engine...")
    try:
        pythoncom.CoInitialize()
        engine = pyttsx3.init()
        
        base_rate = engine.getProperty('rate')
        if emotion in ["happy", "angry", "excited"]:
            new_rate = int(base_rate * 1.3)
            volume = 1.0
        elif emotion in ["sad", "concerned"]:
            new_rate = int(base_rate * 0.7)
            volume = 0.7
        else:
            new_rate = base_rate
            volume = 1.0
            
        engine.setProperty('rate', new_rate)
        engine.setProperty('volume', volume)
        
        voices = engine.getProperty('voices')
        if voice_id == "persona_friendly" and len(voices) > 1: 
            engine.setProperty('voice', voices[1].id)
        elif len(voices) > 0:
            engine.setProperty('voice', voices[0].id)
            
        filename = f"pytts_{uuid.uuid4()}.mp3"
        filepath = os.path.join(audio_dir, filename)
        
        engine.save_to_file(text, filepath)
        engine.runAndWait()
        
        return f"/static/audio/{filename}", "pyttsx3"
    except Exception as e:
        logger.error(f"Ultimate Pyttsx3 Fallback Error: {e}")
        return "/static/audio/error.mp3", "failed"

def generate_fallback_edge(text: str, emotion: str, intensity: float, audio_dir: str, voice_id: str):
    logger.warning("Falling back to Edge TTS engine...")
    
    config = EMOTION_CONFIG.get(emotion, EMOTION_CONFIG["neutral"])
    rate_str = config["rate"]
    
    # Edge TTS prefers standard Hz/st conversions. We will pass exact % and Hz equivalents.
    pitch_str = config["pitch"].replace("st", "Hz")
    volume_str = config["volume"].replace("dB", "%")

    filename = f"edge_{uuid.uuid4()}.mp3"
    filepath = os.path.join(audio_dir, filename)
    edge_voice = EDGE_VOICES.get(voice_id, "en-US-AriaNeural")

    async def _generate():
        communicate = edge_tts.Communicate(
            text=text,
            voice=edge_voice,
            rate=rate_str,
            pitch=pitch_str,
            volume=volume_str
        )
        await communicate.save(filepath)

    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(_generate())
        loop.close()
        return f"/static/audio/{filename}", "Edge TTS"
    except Exception as e:
        logger.error(f"Edge TTS Fallback Error: {e}")
        return generate_fallback_pyttsx3(text, emotion, intensity, audio_dir, voice_id)

def generate_audio_elevenlabs(text: str, emotion: str, intensity: float, audio_dir: str, voice_id: str):
    api_key = os.getenv("ELEVENLABS_API_KEY")
    if not api_key:
        raise Exception("No ELEVENLABS_API_KEY")
        
    client = ElevenLabs(api_key=api_key)
    stability = max(0.1, 0.7 - (intensity * 0.5)) if emotion != "neutral" else 0.8
    style = min(1.0, intensity * 0.8) if emotion in ["angry", "excited", "happy", "sad"] else 0.0
    
    el_voice_id = ELEVENLABS_VOICES.get(voice_id, "EXAVITQu4vr4xnSDxMaL")
    
    audio_stream = client.text_to_speech.convert(
        voice_id=el_voice_id,
        output_format="mp3_44100_128",
        text=text,
        model_id="eleven_multilingual_v2",
        voice_settings=VoiceSettings(
            stability=stability,
            similarity_boost=0.75,
            style=style,
            use_speaker_boost=True
        )
    )
    
    filename = f"eleven_{uuid.uuid4()}.mp3"
    filepath = os.path.join(audio_dir, filename)
    
    with open(filepath, "wb") as f:
        for chunk in audio_stream:
            if chunk:
                f.write(chunk)
                
    return f"/static/audio/{filename}", "ElevenLabs API"

def generate_audio(text: str, ssml: str, emotion: str, intensity: float, voice_id: str):
    audio_dir = os.path.join(os.path.dirname(__file__), '..', 'static', 'audio')
    os.makedirs(audio_dir, exist_ok=True)
    
    try:
        # NOTE: We use original text for ElevenLabs since SSML is only fully compatible via edge/specific parsers.
        return generate_audio_elevenlabs(text, emotion, intensity, audio_dir, voice_id)
    except Exception as e:
        logger.warning(f"ElevenLabs failed/blocked: {e}")
        return generate_fallback_edge(text, emotion, intensity, audio_dir, voice_id)
