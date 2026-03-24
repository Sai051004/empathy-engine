import re
import os
import warnings

# Suppress external warnings
warnings.filterwarnings("ignore")
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"

from transformers import pipeline, logging as hf_logging
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from ..utils.logger import setup_logger

# Set HuggingFace verbosity to only show critical errors, silencing the LOAD REPORT and Token warnings.
hf_logging.set_verbosity_error()

logger = setup_logger("emotion_service")

try:
    classifier = pipeline("text-classification", model="j-hartmann/emotion-english-distilroberta-base", top_k=1)
    analyzer = SentimentIntensityAnalyzer()
except Exception as e:
    logger.error(f"Failed to load emotion models: {e}")
    classifier = None
    analyzer = None


def detect_emotion(text: str):
    """
    Sentence-level emotion detection.
    Splits text, detects emotion per sentence, and calculates the dominant emotion.
    Returns: (dominant_emotion, dominant_intensity, breakdown)
    """
    if not text.strip():
        return "neutral", 0.5, []

    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    sentences = [s for s in sentences if s]
    if not sentences:
        sentences = [text]

    breakdown = []
    emotion_counts = {}
    
    emotion_map = {
        "joy": "happy",
        "sadness": "sad",
        "anger": "angry",
        "disgust": "angry",
        "fear": "concerned",
        "surprise": "excited",
        "neutral": "neutral"
    }
    
    for sentence in sentences:
        best_emotion = "neutral"
        intensity = 0.5
        
        if classifier:
            try:
                result = classifier(sentence)
                if result:
                    # Depending on pipeline output format list of dicts vs list of lists
                    pred = result[0][0] if isinstance(result[0], list) else result[0]
                    best_emotion = pred.get('label', 'neutral')
                    intensity = pred.get('score', 0.5)

                if best_emotion == "surprise" and analyzer:
                    compound = analyzer.polarity_scores(sentence)['compound']
                    best_emotion = "angry" if compound < -0.1 else "excited"
                        
            except Exception as e:
                logger.error(f"HF classification error on sentence: {e}")
                
        mapped_emotion = emotion_map.get(best_emotion, best_emotion)
        
        breakdown.append({
            "sentence": sentence,
            "emotion": mapped_emotion,
            "intensity": round(intensity, 2)
        })
        
        if mapped_emotion not in emotion_counts:
            emotion_counts[mapped_emotion] = 0.0
        emotion_counts[mapped_emotion] += intensity

    if emotion_counts:
        dominant_emotion = max(emotion_counts, key=emotion_counts.get)
        matching_intensities = [b['intensity'] for b in breakdown if b['emotion'] == dominant_emotion]
        dominant_intensity = sum(matching_intensities) / len(matching_intensities) if matching_intensities else 0.8
    else:
        dominant_emotion = "neutral"
        dominant_intensity = 0.8

    logger.info(f"Sentence Breakdown: {breakdown}")
    logger.info(f"Dominant Emotion: {dominant_emotion} (Intensity: {dominant_intensity:.2f})")
    
    return dominant_emotion, dominant_intensity, breakdown
