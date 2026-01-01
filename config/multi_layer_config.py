"""
MULTI-LAYER CONFIGURATION
==========================
Multi-layer weighted configuration combining Core, Football, and Context layers.
"""

# Layer weights (must sum to 1.0)
LAYER_WEIGHTS = {
    "core": 0.40,  # Foundational sentiment analysis
    "football": 0.35,  # Football-specific emotion detection
    "context": 0.25,  # Context and intensifier enhancement
}


# Core layer configuration
CORE_LAYER_CONFIG = {
    "enabled": True,
    "algorithm": "svm",
    "features": ["tfidf", "lexicon"],
    "weight": LAYER_WEIGHTS["core"],
    "thresholds": {"positive": 0.3, "neutral": 0.3, "negative": 0.4},
}


# Football layer configuration
FOOTBALL_LAYER_CONFIG = {
    "enabled": True,
    "lexicon_path": "config/football_emotions_lexicon_v3.py",
    "specific_terms": [
        "timnas",
        "garuda",
        "indonesia",
        "sepakbola",
        "pelatih",
        "pemain",
        "gol",
        "pertandingan",
    ],
    "weight": LAYER_WEIGHTS["football"],
    "emotion_weights": {
        "bangga": 0.9,
        "kecewa": 0.8,
        "harapan": 0.7,
        "marah": 0.9,
        "senang": 0.8,
        "cemas": 0.7,
    },
}


# Context layer configuration
CONTEXT_LAYER_CONFIG = {
    "enabled": True,
    "analyze_negations": True,
    "analyze_intensifiers": True,
    "analyze_emoji": True,
    "weight": LAYER_WEIGHTS["context"],
    "intensifiers": {
        "sangat": 1.5,
        "sekali": 1.4,
        "banget": 1.3,
        "amat": 1.5,
        "paling": 1.4,
    },
    "negations": [
        "tidak",
        "bukan",
        "tak",
        "nggak",
        "jangan",
        "belum",
        "kurang",
        "tanpa",
        "non",
    ],
}


class MultiLayerConfig:
    """
    Manages multi-layer sentiment analysis configuration.
    """

    def __init__(self):
        self.core_config = CORE_LAYER_CONFIG
        self.football_config = FOOTBALL_LAYER_CONFIG
        self.context_config = CONTEXT_LAYER_CONFIG
        self.layer_weights = LAYER_WEIGHTS

    def get_layer_config(self, layer_name):
        """
        Get configuration for specific layer.

        Args:
            layer_name (str): Layer name ('core', 'football', 'context')

        Returns:
            dict: Layer configuration
        """
        configs = {
            "core": self.core_config,
            "football": self.football_config,
            "context": self.context_config,
        }
        return configs.get(layer_name, {})

    def get_enabled_layers(self):
        """
        Get list of enabled layers.

        Returns:
            list: Enabled layer names
        """
        enabled = []
        if self.core_config.get("enabled"):
            enabled.append("core")
        if self.football_config.get("enabled"):
            enabled.append("football")
        if self.context_config.get("enabled"):
            enabled.append("context")
        return enabled

    def calculate_final_score(
        self, core_score, football_score=None, context_score=None
    ):
        """
        Calculate final weighted score from layer results.

        Args:
            core_score (float): Core layer score
            football_score (float): Football layer score (optional)
            context_score (float): Context layer score (optional)

        Returns:
            float: Final weighted score
        """
        final_score = core_score * self.layer_weights["core"]

        if football_score is not None and self.football_config.get("enabled"):
            final_score += football_score * self.layer_weights["football"]

        if context_score is not None and self.context_config.get("enabled"):
            final_score += context_score * self.layer_weights["context"]

        # Normalize to -1 to 1
        return max(-1.0, min(1.0, final_score))

    def should_use_layer(self, layer_name, text=None):
        """
        Determine if a layer should be used for analysis.

        Args:
            layer_name (str): Layer name
            text (str): Input text (optional, for context-based decisions)

        Returns:
            bool: True if layer should be used
        """
        config = self.get_layer_config(layer_name)

        if not config.get("enabled"):
            return False

        # Football layer only for football-related text
        if layer_name == "football" and text:
            text_lower = text.lower()
            has_football_terms = any(
                term in text_lower for term in self.football_config["specific_terms"]
            )
            return has_football_terms

        return True


def get_multi_layer_config():
    """
    Get global multi-layer configuration instance.

    Returns:
        MultiLayerConfig: Configuration instance
    """
    return MultiLayerConfig()


if __name__ == "__main__":
    # Test multi-layer configuration
    config = get_multi_layer_config()

    print("Multi-Layer Configuration:")
    print("=" * 50)
    print("Layer Weights:", LAYER_WEIGHTS)
    print("\nEnabled Layers:", config.get_enabled_layers())

    # Test score calculation
    print("\nTest Score Calculation:")
    test_cases = [
        {"core": 0.8, "football": 0.6, "context": 0.4},
        {"core": -0.5, "football": -0.3, "context": -0.2},
        {"core": 0.1, "football": 0.2, "context": 0.1},
    ]

    for i, scores in enumerate(test_cases, 1):
        final = config.calculate_final_score(
            scores["core"], scores.get("football"), scores.get("context")
        )
        print(f"Case {i}: {scores} -> Final: {final:.2f}")

    # Test layer usage
    print("\nTest Layer Usage:")
    test_texts = [
        "Timnas Indonesia sangat hebat!",
        "Saya suka kopi pagi ini",
        "Pertandingan tadi membanggakan",
    ]

    for text in test_texts:
        print(f"\nText: '{text}'")
        for layer in ["core", "football", "context"]:
            use = config.should_use_layer(layer, text)
            print(f"  {layer}: {use}")
