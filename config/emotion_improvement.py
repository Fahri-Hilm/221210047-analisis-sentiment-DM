"""
EMOTION IMPROVEMENT CONFIGURATION
==================================
Enhanced emotion detection with threshold-based filtering and context validation.
"""

# Football-specific keywords for context validation
FOOTBALL_KEYWORDS = [
    "timnas",
    "garuda",
    "indonesia",
    "sepakbola",
    "bola",
    "pelatih",
    "pemain",
    "tim",
    "pertandingan",
    "laga",
    "gol",
    "menang",
    "kalah",
    "draw",
    "seri",
    "juara",
    "piala",
    "kualifikasi",
    "aff",
    "asean",
    "piala asia",
    "world cup",
    "dunia",
    "final",
    "grup",
    "babak",
]

# Intensifiers that strengthen emotions
INTENSIFIERS = {
    "sangat": 1.5,
    "sekali": 1.4,
    "banget": 1.3,
    "amat": 1.5,
    "terlalu": 1.2,
    "benar": 1.3,
    "sungguh": 1.5,
    "paling": 1.4,
    "lebih": 1.2,
    "lagi": 1.1,
    "pasti": 1.3,
    "harus": 1.2,
}

# Emotion confidence thresholds
EMOTION_THRESHOLDS = {
    "kecewa": 0.35,
    "bangga": 0.30,
    "senang": 0.30,
    "marah": 0.40,
    "harapan": 0.30,
    "cemas": 0.35,
    "hujatan": 0.45,
    "pujian": 0.35,
    "netral": 0.0,
}

# Minimum keywords required for each emotion
MIN_KEYWORDS = {
    "kecewa": 1,
    "bangga": 1,
    "senang": 1,
    "marah": 1,
    "harapan": 1,
    "cemas": 1,
    "hujatan": 2,
    "pujian": 1,
    "netral": 0,
}


def validate_football_context(text, required_keywords=1):
    """
    Check if comment contains football-related context.

    Args:
        text (str): Comment text
        required_keywords (int): Minimum football keywords required

    Returns:
        bool: True if has football context
    """
    text_lower = text.lower()
    count = sum(1 for kw in FOOTBALL_KEYWORDS if kw in text_lower)
    return count >= required_keywords


def adjust_for_intensifiers(text, base_score):
    """
    Adjust emotion score based on intensifiers in text.

    Args:
        text (str): Comment text
        base_score (float): Base emotion score

    Returns:
        float: Adjusted score
    """
    text_lower = text.lower()
    multiplier = 1.0

    for intensifier, factor in INTENSIFIERS.items():
        if intensifier in text_lower:
            multiplier = max(multiplier, factor)

    return min(base_score * multiplier, 1.0)


def validate_emotion_confidence(emotion, score, keywords_matched):
    """
    Validate if emotion has sufficient confidence.

    Args:
        emotion (str): Emotion label
        score (float): Emotion score
        keywords_matched (int): Number of matching keywords

    Returns:
        bool: True if emotion is valid
    """
    threshold = EMOTION_THRESHOLDS.get(emotion, 0.3)
    min_keywords = MIN_KEYWORDS.get(emotion, 1)

    return score >= threshold and keywords_matched >= min_keywords


def get_emotion_weight(emotion):
    """
    Get weight for emotion in final scoring.

    Args:
        emotion (str): Emotion label

    Returns:
        float: Emotion weight
    """
    weights = {
        "kecewa": 0.8,
        "bangga": 0.9,
        "senang": 0.8,
        "marah": 0.9,
        "harapan": 0.7,
        "cemas": 0.7,
        "hujatan": 1.0,
        "pujian": 0.9,
        "netral": 0.5,
    }
    return weights.get(emotion, 0.7)


if __name__ == "__main__":
    # Test the configuration
    print("Football Keywords:", FOOTBALL_KEYWORDS[:5], "...")
    print("Intensifiers:", INTENSIFIERS)
    print("Emotion Thresholds:", EMOTION_THRESHOLDS)

    # Test validation
    test_text = "Sangat bangga dengan timnas Indonesia!"
    print(f"\nTest: '{test_text}'")
    print("Has football context:", validate_football_context(test_text))
    print("Adjusted score (0.5):", adjust_for_intensifiers(test_text, 0.5))
