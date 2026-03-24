EMOTION_CONFIG = {
    "happy": {
        "rate": "+25%",
        "pitch": "+6st",
        "volume": "+3dB",
        "pause": "100ms"
    },
    "excited": {
        "rate": "+40%",
        "pitch": "+10st",
        "volume": "+5dB",
        "pause": "50ms"
    },
    "sad": {
        "rate": "-30%",
        "pitch": "-6st",
        "volume": "-4dB",
        "pause": "400ms"
    },
    "angry": {
        "rate": "+35%",
        "pitch": "+8st",
        "volume": "+6dB",
        "pause": "80ms"
    },
    "concerned": {
        "rate": "-15%",
        "pitch": "-3st",
        "volume": "-2dB",
        "pause": "250ms"
    },
    "neutral": {
        "rate": "+0%",
        "pitch": "+0st",
        "volume": "+0dB",
        "pause": "150ms"
    }
}

def apply_emphasis(text: str) -> str:
    """Wrap strong adjectives in <emphasis level="strong">"""
    import re
    emphasis_words = ["completely", "absolutely", "very", "extremely", "unacceptable", "terrible", "wonderful", "incredible"]
    words = text.split(" ")
    for i, w in enumerate(words):
        clean_w = re.sub(r'[^\w\s]', '', w.lower())
        if clean_w in emphasis_words:
            words[i] = f'<emphasis level="strong">{w}</emphasis>'
    return " ".join(words)

def generate_ssml(text: str, emotion: str) -> str:
    """Generates valid SSML using exact parameters requested."""
    config = EMOTION_CONFIG.get(emotion, EMOTION_CONFIG["neutral"])
    
    # Process text for emphasis
    emphasized_text = apply_emphasis(text)
    
    rate = config["rate"]
    pitch = config["pitch"]
    volume = config["volume"]
    pause_time = config["pause"]
    
    ssml = f'<speak>\n  <prosody rate="{rate}" pitch="{pitch}" volume="{volume}">\n    <break time="{pause_time}"/>\n    {emphasized_text}\n  </prosody>\n</speak>'
    return ssml
