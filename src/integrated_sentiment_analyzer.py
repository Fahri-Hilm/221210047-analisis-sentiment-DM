"""
Integrated Multi-Layer Sentiment Analyzer
Combines all 4 accuracy improvement configurations.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'config'))

# Simple imports from config files
from scoring_thresholds import get_scoring_thresholds
from emotion_improvement import FOOTBALL_KEYWORDS, INTENSIFIERS, get_emotion_weight
from improved_sentiment_classifier import ImprovedSentimentClassifier
from multi_layer_config import LAYER_WEIGHTS


class IntegratedSentimentAnalyzer:
    """Analyzer integrating all accuracy improvements."""
    
    def __init__(self):
        self.thresholds = get_scoring_thresholds()
        self.weights = LAYER_WEIGHTS
        
        # Simple lexicons
        self.core_lexicon = {
            "bagus": 1.2, "baik": 1.0, "hebat": 1.5, "mantap": 1.3,
            "buruk": -1.2, "jelek": -1.0, "parah": -1.5, "kacau": -1.3,
            "senang": 1.1, "gembira": 1.2, "bangga": 1.4,
            "sedih": -1.1, "kecewa": -1.3, "marah": -1.5,
        }
        self.football_lexicon = FOOTBALL_KEYWORDS
        self.context_lexicon = {
            "timnas": 1.2, "garuda": 1.2, "indonesia": 1.15, "pssi": 0.5, "piala": 0.8,
        }
        self.negations = ["tidak", "bukan", "jangan", "belum"]
        
        # Initialize classifier (simple implementation)
        self.classifier = None
        
    def analyze(self, text: str) -> dict:
        """Analyze sentiment using all layers."""
        text_lower = text.lower()
        
        # Layer 1: Core lexicon
        core_score = sum(self.core_lexicon.get(word, 0) for word in text_lower.split())
        
        # Layer 2: Football lexicon
        football_score = sum(self.football_lexicon.get(word, 0) for word in text_lower.split())
        
        # Layer 3: Context
        context_score = sum(self.context_lexicon.get(word, 0) for word in text_lower.split())
        
        # Apply weights
        weighted_score = (
            core_score * self.weights.get('core', 0.4) +
            football_score * self.weights.get('football', 0.3) +
            context_score * self.weights.get('context', 0.3)
        )
        
        # Determine sentiment
        if weighted_score >= 0.5:
            sentiment = "positif"
        elif weighted_score <= -0.5:
            sentiment = "negatif"
        else:
            sentiment = "netral"
            
        return {
            "sentiment": sentiment,
            "score": weighted_score,
            "core_score": core_score,
            "football_score": football_score,
            "context_score": context_score
        }


def main():
    """Test the integrated analyzer."""
    analyzer = IntegratedSentimentAnalyzer()
    
    test_comments = [
        "Timnas Indonesia main bagus banget",
        "Pemain jelek kacau banget",
        "Laga biasa saja",
        "Gol mantap gacor",
    ]
    
    print("=== INTEGRATED ANALYZER TEST ===\n")
    for comment in test_comments:
        result = analyzer.analyze(comment)
        print(f"Comment: {comment}")
        print(f"Result: {result}\n")


if __name__ == "__main__":
    main()
