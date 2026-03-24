# 🎙️ The Empathy Engine
**Giving AI a Human Voice**

A production-grade, AI-driven Text-to-Speech (TTS) architecture built with FastAPI. It converts text into emotionally expressive speech by dynamically modulating vocal parameters using advanced sentence-level sentiment analysis and a robust multi-tier fallback architecture. 

---

## 🌟 Core Features & Implementations

### 1. Advanced Sentence-Level Emotion Intelligence
- Uses the HuggingFace `j-hartmann/emotion-english-distilroberta-base` Transformer model to classify text into 6 emotions: **Happy, Excited, Sad, Angry, Concerned, Neutral**.
- **Sentence-Level Processing:** Automatically splits large paragraphs into individual sentences via RegEx boundaries, evaluates the emotion and *intensity* (confidence score 0.0 - 1.0) of each sentence independently, and calculates the dominant conversational tone.

### 2. Precise Emotion-to-Voice SSML Mapping 
The system algorithmically guarantees clear, audible differences between emotions by generating raw SSML (Speech Synthesis Markup Language) utilizing exact specifications:

| Emotion | Rate | Pitch | Volume | Pause/Break |
| :--- | :--- | :--- | :--- | :--- |
| 😊 **Happy** | +25% | +6st | +3dB | 100ms |
| 🤩 **Excited** | +40% | +10st | +5dB | 50ms |
| 😢 **Sad** | -30% | -6st | -4dB | 400ms |
| 😠 **Angry** | +35% | +8st | +6dB | 80ms |
| 😟 **Concerned** | -15% | -3st | -2dB | 250ms |
| 😐 **Neutral** | 0% | 0st | 0dB | 150ms |

### 3. Subtext Emphasis Engine
- Scans transcripts for strong conversational adjectives (*"completely", "absolutely", "very", "unacceptable", "wonderful"*).
- Wraps them dynamically in `<emphasis level="strong">` tags to create hyper-realistic, human-like cadence shifts.

### 4. 3-Tier Multi-Fallback TTS Architecture
Ensures zero-downtime stability through cascaded fallbacks:
1. **Primary: ElevenLabs API** - Utilizes `eleven_multilingual_v2` with dynamic adjustments to `stability` (lowered for expressive emotions, heightened for calm) and `style` parameters.
2. **Secondary: Microsoft Edge TTS (Azure Neural)** - Handles cloud generation natively via dynamic Rate, Pitch, and Volume modulation strings parsed directly from our `EMOTION_CONFIG`.
3. **Ultimate Fallback: pyttsx3 (SAPI5)** - Completely offline processing configured safely with `pythoncom.CoInitialize()` for FastAPI multithreading. It manually boosts Windows voice rates and volumes to ensure the server never crashes under any circumstance.

### 5. High-Performance Caching
- Generates an `MD5 Hash` of the user's transcript, voice persona, and manual selections. 
- Repeated server requests are instantly served from local memory bypassing API calls completely (Sub-5ms Latency).

### 6. Modern Web UI Dashboard
A dark-theme, grid-based glassmorphic dashboard optimized for monitoring generation:
- **Left Panel (Configuration):** Text area, predefined UI 'Quick Try' Chips to auto-fill specific emotional phrases, Voice Persona selection (Friendly, Professional, Empathetic), and a Manual AI-Override Toggle.
- **Center Panel (Intelligence):** Visually outputs the current conversational dominant Emotion (emoji-mapped), the intensity confidence progress bar, and a real-time Sentence UI breakdown.
- **Right Panel (Output Stream):** Audio playback, MP3 downloads, and engine diagnostics showing response latency, cache hits, and the exact fallback layer used.

---

## 🛠️ Project Structure

```text
app/
├── main.py                  # Uvicorn entrypoint
├── api/
│   └── routes.py            # POST /speak (Caching, routing)
├── services/
│   ├── emotion_service.py   # HuggingFace & VADER pipeline
│   ├── ssml_service.py      # Emphasis generation & SSML string mapping
│   ├── tts_service.py       # ElevenLabs -> Edge TTS -> Pyttsx3 handling
│   └── mapping_service.py   # Intensity/Voice ID mapping
├── models/
│   └── schemas.py           # Pydantic Req/Res structures
└── utils/
    └── logger.py            # Console output formatting
└── static/
    └── index.html           # 3-Panel Vanilla HTML/CSS/JS Dashboard
```

---

## 🚀 Setup & Deployment

### 1. Requirements
- Python 3.10+
- (Optional but Reccomended): ElevenLabs API Key.

### 2. Environment
```powershell
# Create Virtual Environment
python -m venv venv
.\venv\Scripts\activate

# Install Dependencies
pip install -r requirements.txt
```

### 3. Configuration
Create a `.env` file in the root of the project to enable Primary TTS:
```env
ELEVENLABS_API_KEY=your_api_key_here
```

### 4. Run Server
Execute via Uvicorn (Hot-Reload Enabled):
```powershell
uvicorn app.main:app --reload
```
Navigate to **`http://localhost:8000`** in your browser to interact with the Empathy Engine.
