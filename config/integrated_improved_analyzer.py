"""
INTEGRATED IMPROVED ANALYZER
=============================
Uses all 4 improved configurations for better accuracy:
1. scoring_thresholds.py - Adjusted thresholds
2. emotion_improvement.py - Enhanced emotion detection
3. improved_sentiment_classifier.py - Better classification
4. multi_layer_config.py - Multi-layer weights
"""

import sys
import os
import pandas as pd

# Add paths for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from scoring_thresholds import get_scoring_thresholds, apply_thresholds
from emotion_improvement import (
    FOOTBALL_KEYWORDS,
    INTENSIFIERS,
    EMOTION_THRESHOLDS,
    validate_football_context,
    adjust_for_intensifiers,
    get_emotion_weight,
    validate_emotion_confidence,
)
from improved_sentiment_classifier import ImprovedSentimentClassifier
from multi_layer_config import get_multi_layer_config


class IntegratedImprovedAnalyzer:
    """
    Integrated analyzer using all improved configurations.
    """

    def __init__(self):
        self.classifier = ImprovedSentimentClassifier()
        self.multi_layer_config = get_multi_layer_config()
        self.thresholds = get_scoring_thresholds()

    def analyze_comment(self, text):
        """
        Analyze a single comment with all improvements.

        Args:
            text (str): Comment text

        Returns:
            dict: Analysis result
        """
        if not text or pd.isna(text):
            return self._default_result()

        text = str(text).strip()
        if len(text) == 0:
            return self._default_result()

        # Layer 1: Core Sentiment Analysis (40% weight)
        core_result = self.classifier.classify(text)
        core_score = core_result["raw_score"]

        # Layer 2: Football Emotion Analysis (35% weight)
        football_score = 0.0
        emotion_label = "netral"
        emotion_confidence = 0.0

        if self.multi_layer_config.should_use_layer("football", text):
            football_score, emotion_label, emotion_confidence = (
                self._analyze_football_emotion(text)
            )

        # Layer 3: Context Enhancement (25% weight)
        context_score = self._analyze_context(text, core_result)

        # Calculate final weighted score
        final_score = self.multi_layer_config.calculate_final_score(
            core_score, football_score, context_score
        )

        # Apply thresholds
        final_result = apply_thresholds(final_score, self.thresholds)

        # Add details
        final_result.update(
            {
                "emotion": emotion_label,
                "emotion_confidence": emotion_confidence,
                "layer_scores": {
                    "core": core_score,
                    "football": football_score,
                    "context": context_score,
                },
                "has_football_context": validate_football_context(text),
            }
        )

        return final_result

    def _analyze_football_emotion(self, text):
        """
        Analyze football-specific emotions.

        Returns:
            tuple: (score, emotion_label, confidence)
        """
        text_lower = text.lower()

        # Check for football keywords
        football_kw_count = sum(1 for kw in FOOTBALL_KEYWORDS if kw in text_lower)

        # Calculate emotion score based on keywords
        emotion_keywords = {
            "bangga": ["bangga", "membanggakan", "terbangga", "memang"],
            "kecewa": ["kecewa", "kecewa berat", "sangat kecewa"],
            "senang": ["senang", "senang sekali", "gembira"],
            "marah": ["marah", "geram", "kesal"],
            "harapan": ["harap", "harapan", "semoga", "moga"],
            "cemas": ["cemas", "khawatir", "waspada", "takut"],
            "pujian": ["bagus", "hebat", "mantap", "keren", "luar biasa"],
            "hujatan": ["bodoh", "tolol", "sampah", "gagal", "parah"],
        }

        best_emotion = "netral"
        best_score = 0.0

        for emotion, keywords in emotion_keywords.items():
            count = sum(1 for kw in keywords if kw in text_lower)
            if count > 0:
                emotion_weight = get_emotion_weight(emotion)
                score = (count / len(keywords)) * emotion_weight

                if abs(score) > abs(best_score):
                    best_score = score
                    best_emotion = emotion

        # Adjust for intensifiers
        if best_emotion != "netral":
            best_score = adjust_for_intensifiers(text, abs(best_score))
            if best_emotion in ["kecewa", "marah", "cemas", "hujatan"]:
                best_score = -best_score

        # Validate confidence
        confidence = min(abs(best_score), 1.0)
        if not validate_emotion_confidence(best_emotion, confidence, football_kw_count):
            best_emotion = "netral"
            best_score = 0.0
            confidence = 0.0

        return (best_score, best_emotion, confidence)

    def _analyze_context(self, text, core_result):
        """
        Analyze context intensifiers and modifiers.

        Returns:
            float: Context score adjustment
        """
        context_score = 0.0

        # Check intensifiers
        intensifiers_found = [kw for kw in INTENSIFIERS if kw in text.lower()]

        if intensifiers_found:
            # Average intensifier factor
            factors = [INTENSIFIERS[i] for i in intensifiers_found]
            avg_factor = sum(factors) / len(factors)

            # Apply to core score
            context_score = core_result["raw_score"] * (avg_factor - 1.0)

        # Check for context modifiers
        modifiers = {
            "tapi": -0.3,
            "namun": -0.3,
            "cuma": -0.2,
            "untungnya": 0.3,
            "alhamdulillah": 0.4,
            "syukur": 0.3,
        }

        for modifier, modifier_score in modifiers.items():
            if modifier in text.lower():
                context_score += modifier_score

        return context_score

    def _default_result(self):
        """Return default result for empty/invalid text."""
        return {
            "label": "neutral",
            "confidence": 0.5,
            "raw_score": 0.0,
            "emotion": "netral",
            "emotion_confidence": 0.0,
            "layer_scores": {"core": 0.0, "football": 0.0, "context": 0.0},
            "has_football_context": False,
        }

    def analyze_dataset(self, input_csv, output_csv):
        """
        Analyze entire dataset.

        Args:
            input_csv (str): Path to input CSV
            output_csv (str): Path to output CSV
        """
        print(f"Loading dataset from {input_csv}...")
        df = pd.read_csv(input_csv)

        print(f"Analyzing {len(df)} comments...")
        results = []

        for idx, row in df.iterrows():
            text = row.get("clean_text", row.get("text", ""))

            result = self.analyze_comment(text)

            # Add original columns
            new_row = row.copy()
            new_row["sentiment_v2"] = result["label"]
            new_row["sentiment_confidence"] = result["confidence"]
            new_row["emotion_v2"] = result["emotion"]
            new_row["emotion_confidence_v2"] = result["emotion_confidence"]
            new_row["sentiment_score_v2"] = result["raw_score"]

            results.append(new_row)

            if (idx + 1) % 1000 == 0:
                print(f"Processed {idx + 1} comments...")

        # Save results
        result_df = pd.DataFrame(results)
        result_df.to_csv(output_csv, index=False)

        print(f"\nAnalysis complete!")
        print(f"Results saved to {output_csv}")

        # Print statistics
        print("\nSentiment Distribution:")
        print(result_df["sentiment_v2"].value_counts())

        print("\nEmotion Distribution:")
        print(result_df["emotion_v2"].value_counts())


if __name__ == "__main__":
    # Test with sample comments
    analyzer = IntegratedImprovedAnalyzer()

    test_comments = [
        "Timnas Indonesia sangat hebat dan membanggakan!",
        "Saya tidak suka dengan performa tim hari ini",
        "Pertandingan tadi biasa saja",
        "Sangat kecewa dengan hasil pertandingan",
        "Indonesia menang luar biasa!",
        "Semoga timnas bisa lebih baik lagi",
        "Kalah lagi, sungguh memalukan!",
        "Pertandingan yang cukup menarik",
    ]

    print("Testing Integrated Improved Analyzer:")
    print("=" * 70)

    for comment in test_comments:
        result = analyzer.analyze_comment(comment)
        print(f"\nComment: {comment}")
        print(f"Sentiment: {result['label']}")
        print(f"Emotion: {result['emotion']}")
        print(f"Score: {result['raw_score']:.2f}")
        print(
            f"Layer Scores: Core={result['layer_scores']['core']:.2f}, "
            f"Football={result['layer_scores']['football']:.2f}, "
            f"Context={result['layer_scores']['context']:.2f}"
        )
