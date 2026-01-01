"""
SCORING THRESHOLDS CONFIGURATION
==================================
Adjusts thresholds to reduce false negatives and improve accuracy.
"""


def get_scoring_thresholds():
    """
    Returns optimized scoring thresholds for sentiment classification.

    Changes from previous version:
    - Neutral threshold: 0.5 → 0.3 (reduces false negatives)
    - Negative threshold: 0.3 → 0.4 (better negative detection)
    - Positive threshold: kept at 0.3

    This prevents neutral/positive comments from being incorrectly classified as negative.
    """
    return {
        "neutral": 0.3,  # Lower threshold to capture more neutral comments
        "negative": 0.4,  # Higher threshold for negative classification
        "positive": 0.3,  # Standard threshold for positive
        "confidence_min": 0.2,  # Minimum confidence score
    }


def apply_thresholds(score, thresholds=None):
    """
    Apply thresholds to determine sentiment label.

    Args:
        score (float): Raw sentiment score (-1 to 1)
        thresholds (dict): Custom thresholds (optional)

    Returns:
        dict: Classification result with label and confidence
    """
    if thresholds is None:
        thresholds = get_scoring_thresholds()

    abs_score = abs(score)
    confidence = (abs_score + 1) / 2  # Normalize to 0-1

    # Apply thresholds
    if abs_score < thresholds["neutral"]:
        label = "neutral"
    elif score < 0 and abs_score >= thresholds["negative"]:
        label = "negative"
    else:
        label = "positive"

    return {"label": label, "confidence": confidence, "raw_score": score}


def get_weighted_score(scores, weights=None):
    """
    Calculate weighted average of multiple scores.

    Args:
        scores (list): List of scores
        weights (list): Optional weights (default: equal weights)

    Returns:
        float: Weighted score
    """
    if weights is None:
        weights = [1 / len(scores)] * len(scores)

    return sum(s * w for s, w in zip(scores, weights)) / sum(weights)


if __name__ == "__main__":
    # Test thresholds
    thresholds = get_scoring_thresholds()
    print("Scoring Thresholds:", thresholds)

    test_scores = [-0.9, -0.3, -0.1, 0, 0.1, 0.3, 0.8]
    print("\nTest Results:")
    for score in test_scores:
        result = apply_thresholds(score, thresholds)
        print(f"Score {score:5.2f} -> {result}")
