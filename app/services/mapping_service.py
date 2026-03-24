from ..utils.logger import setup_logger

logger = setup_logger("mapping_service")

def map_emotion_to_voice_params(emotion: str, intensity: float) -> dict:
    """
    Returns rate, pitch, and volume adjustments based on emotion and its intensity.
    Base values are 100%. Adjustments are applied as percentages.
    """
    params = {
        "rate": 100,
        "pitch": 0,    # 0 is default pitch (assuming % modification)
        "volume": 100  # 100 is default volume
    }
    
    intensity_factor = intensity  # Scale 0 to 1

    if emotion == "happy":
        params["rate"] = 100 + int(30 * intensity_factor)   # up to 130%
        params["pitch"] = int(20 * intensity_factor)        # up to +20%
        params["volume"] = 100 + int(10 * intensity_factor)
        
    elif emotion == "sad":
        params["rate"] = 100 - int(30 * intensity_factor)   # down to 70%
        params["pitch"] = -int(20 * intensity_factor)       # down to -20%
        params["volume"] = 100 - int(20 * intensity_factor)
        
    elif emotion == "angry":
        params["rate"] = 100 + int(40 * intensity_factor)   # up to 140%
        params["pitch"] = -int(10 * intensity_factor)       # down to -10%
        params["volume"] = 100 + int(40 * intensity_factor) # Loud
        
    elif emotion == "excited":
        params["rate"] = 100 + int(40 * intensity_factor)
        params["pitch"] = int(30 * intensity_factor)
        params["volume"] = 100 + int(20 * intensity_factor)
        
    elif emotion == "concerned":
        params["rate"] = 100 - int(10 * intensity_factor)
        params["pitch"] = int(10 * intensity_factor)
        params["volume"] = 100 - int(10 * intensity_factor)
        
    # neutral remains default 100, 0, 100
        
    logger.info(f"Mapped {emotion} (Intensity: {intensity:.2f}) -> {params}")
    return params
