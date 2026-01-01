"""
IMPROVED SENTIMENT CLASSIFIER
===============================
Better classification with emotion adjustment, context analysis, and negation handling.
"""

import re
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from scoring_thresholds import get_scoring_thresholds, apply_thresholds
from emotion_improvement import (
    FOOTBALL_KEYWORDS,
    INTENSIFIERS,
    EMOTION_THRESHOLDS,
    adjust_for_intensifiers,
    get_emotion_weight,
)


class ImprovedSentimentClassifier:
    """
    Enhanced sentiment classifier with better accuracy.
    """

    def __init__(self):
        self.thresholds = get_scoring_thresholds()
        self.negation_words = [
            "tidak",
            "bukan",
            "jangan",
            "tak",
            "nggak",
            "belum",
            "kurang",
            "tanpa",
            "non",
        ]
        self.positive_words = [
            "bagus",
            "keren",
            "hebat",
            "luar biasa",
            "mantap",
            "jago",
            "juara",
            "menang",
            "berhasil",
            "sukses",
            "bangga",
            "senang",
            "suka",
            "cinta",
            "terbaik",
            "positif",
            "maju",
            "berkembang",
            "progres",
        ]
        self.negative_words = [
            "buruk",
            "jelek",
            "parah",
            "sedih",
            "kecewa",
            "marah",
            "malas",
            "gagal",
            "kalah",
            "rendah",
            "lemah",
            "tolol",
            "bodoh",
            "sampah",
            "buang",
            "negatif",
            "mundur",
            "merosot",
            "hancur",
        ]

    def normalize_text(self, text):
        """Normalize text for processing."""
        text = text.lower().strip()
        # Remove extra whitespace
        text = re.sub(r"\s+", " ", text)
        return text

    def detect_negation(self, text):
        """
        Detect if text contains negation and its scope.

        Returns:
            dict: {'has_negation': bool, 'scope': int}
        """
        words = text.split()
        has_negation = False
        scope = 0

        for i, word in enumerate(words):
            if word in self.negation_words:
                has_negation = True
                # Negation affects next 3 words
                scope = min(3, len(words) - i - 1)
                break

        return {"has_negation": has_negation, "scope": scope}

    def calculate_base_score(self, text):
        """
        Calculate base sentiment score from keywords.

        Returns:
            float: Score from -1 to 1
        """
        text = self.normalize_text(text)

        positive_count = sum(1 for pw in self.positive_words if pw in text)
        negative_count = sum(1 for nw in self.negative_words if nw in text)

        total = positive_count + negative_count
        if total == 0:
            return 0.0

        # Calculate net score
        net_score = (positive_count - negative_count) / total
        return net_score

    def apply_emotion_adjustment(self, score, emotion_label, emotion_score):
        """
        Adjust base score based on emotion classification.

        Args:
            score (float): Base sentiment score
            emotion_label (str): Emotion classification
            emotion_score (float): Emotion confidence score

        Returns:
            float: Adjusted score
        """
        emotion_weight = get_emotion_weight(emotion_label)

        # Positive emotions boost positive scores
        if emotion_label in ["bangga", "senang", "harapan", "pujian"]:
            if score < 0:
                score = abs(score) * emotion_weight  # Reverse to positive
            else:
                score *= 1 + emotion_weight * 0.3  # Boost existing positive

        # Negative emotions amplify negative scores
        elif emotion_label in ["kecewa", "marah", "cemas", "hujatan"]:
            if score > 0:
                score = -score * emotion_weight  # Reverse to negative
            else:
                score *= 1 + emotion_weight * 0.3  # Amplify existing negative

        # Neutral emotions reduce score magnitude
        elif emotion_label == "netral":
            score *= 0.5

        # Clip to valid range
        return max(-1.0, min(1.0, score))

    def analyze_context(self, text):
        """
        Analyze football context and intensifiers.

        Returns:
            dict: Context analysis results
        """
        text_lower = text.lower()

        # Check football context
        has_football = any(kw in text_lower for kw in FOOTBALL_KEYWORDS)

        # Check intensifiers
        intensifiers_found = [kw for kw in INTENSIFIERS if kw in text_lower]

        return {
            "has_football": has_football,
            "intensifiers": intensifiers_found,
            "intensifier_count": len(intensifiers_found),
        }

    def classify(self, text, emotion_label=None, emotion_score=None):
        """
        Classify sentiment with enhanced logic.

        Args:
            text (str): Input text
            emotion_label (str): Optional emotion classification
            emotion_score (float): Optional emotion confidence score

        Returns:
            dict: Classification result
        """
        # Normalize text
        text = self.normalize_text(text)

        # Detect negation
        negation = self.detect_negation(text)

        # Calculate base score
        score = self.calculate_base_score(text)

        # Apply negation
        if negation["has_negation"]:
            score *= -0.7  # Reverse and reduce

        # Apply emotion adjustment
        if emotion_label and emotion_score:
            score = self.apply_emotion_adjustment(score, emotion_label, emotion_score)

        # Apply intensifiers
        context = self.analyze_context(text)
        if context["intensifier_count"] > 0:
            intensifier_factor = max(INTENSIFIERS[i] for i in context["intensifiers"])
            score *= intensifier_factor

        # Ensure valid range
        score = max(-1.0, min(1.0, score))

        # Apply thresholds
        result = apply_thresholds(score, self.thresholds)

        # Add context info
        result.update(
            {
                "text": text,
                "negation_detected": negation["has_negation"],
                "has_football_context": context["has_football"],
                "intensifiers": context["intensifiers"],
            }
        )

        return result


if __name__ == "__main__":
    # Test classifier
    classifier = ImprovedSentimentClassifier()

    test_comments = [
        "Timnas Indonesia sangat hebat dan membanggakan!",
        "Saya tidak suka dengan performa tim hari ini",
        "Pertandingan tadi biasa saja",
        "Sangat kecewa dengan hasil pertandingan",
        "Indonesia menang luar biasa!",
    ]

    print("Testing Improved Sentiment Classifier:")
    print("=" * 50)
    for comment in test_comments:
        result = classifier.classify(comment)
        print(f"\nComment: {comment}")
        print(f"Sentiment: {result['label']} (confidence: {result['confidence']:.2f})")
        print(f"Raw Score: {result['raw_score']:.2f}")
