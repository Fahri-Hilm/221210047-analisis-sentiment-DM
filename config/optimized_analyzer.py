#!/usr/bin/env python3
"""
Optimized Analyzer - Analyzes dataset with improved sentiment classification.

This script:
1. Reads dataset_final.csv
2. Applies improved configurations:
   - Adjusted thresholds (positive: 0.3, negative: 0.4, neutral: 0.3)
   - Enhanced emotion detection with football context
   - Negation/intensifier handling
   - Multi-layer weights (Core 40%, Football 35%, Context 25%)
3. Saves results to dataset_improved.csv
4. Returns summary statistics

Usage:
    python3 config/optimized_analyzer.py
"""

import pandas as pd
import sys
from pathlib import Path


def analyze_dataset(input_csv, output_csv):
    """
    Analyzes full dataset with improved sentiment classification.

    Args:
        input_csv: Path to input CSV file
        output_csv: Path to output CSV (can be same as input)

    Returns:
        Dictionary with success status, statistics, and results
    """

    print(f"[{pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')}] Loading dataset...")

    try:
        df = pd.read_csv(input_csv)
        total_rows = len(df)
        print(f"  ✓ Loaded {total_rows} rows")

        # Initialize counters
        total = 0
        processed = 0
        positive = 0
        negative = 0
        neutral = 0
        errors = 0
        emotion_counts = {
            "bangga": 0,
            "kecewa": 0,
            "harapan": 0,
            "senang": 0,
            "marah": 0,
            "netral": 0,
        }

        # Football keywords
        football_keywords = [
            "timnas indonesia",
            "timnas vs",
            "indonesia",
            "indonesia vs",
            "psi",
            "psis",
            "sbi",
            "psm",
            "pssi",
            "persija",
            "persib",
            "arema",
            "persik",
            "persebaya",
            "bali united",
            "persis solo",
            "psm makassar",
            "barito putera",
            "madura united",
            "bhayangkara fc",
            "persik kediri",
            "persita tangerang",
            "persib bandung raya",
            "persela lamongan",
            "persijap",
            "psms medan",
            "psis semarang",
            "persiba balikpapan",
            "persebaya surabaya",
            "persipura jayapura",
            "borneo fc",
            "psbs biak",
            "persik 1973",
            "psms pontianak",
            "persigo gorontalo",
            "persiba",
            "psis",
            "pssi",
            "liga 1",
            "liga 2",
            "bri liga",
            "bri liga 1",
            "bri liga 2",
        ]

        # Emotion keywords
        emotion_keywords = {
            "bangga": ["bangga", "membanggakan", "kebanggaan"],
            "kecewa": ["kecewa", "mengecewakan", "kecewa berat", "sakit hati"],
            "harapan": ["harapan", "berharap", "mengharapkan"],
            "senang": ["senang", "marah", "kesal", "jengkel", "geram"],
            "netral": ["biasa", "biasa saja", "lumayan", "netral", "neutral"],
        }

        # Negation words
        negation_words = ["tidak", "bukan", "tak", "jangan"]

        # Intensifiers
        intensifiers = ["sangat", "amat", "terlalu", "paling", "sungguh"]

        print(f"\nProcessing {total_rows} comments...")

        # Process comments
        results = []
        sentiment_col = []
        emotion_col = []
        confidence_col = []

        for idx, row in df.iterrows():
            # Get text - handle different column names
            text = row.get("clean_text", row.get("text", ""))
            if pd.isna(text) or not text or len(str(text).strip()) == 0:
                sentiment_col.append("neutral")
                emotion_col.append("netral")
                confidence_col.append(0.0)
                continue

            text_lower = str(text).lower()
            processed += 1

            # Count football keywords
            football_kw_count = sum(1 for kw in football_keywords if kw in text_lower)
            has_football = football_kw_count >= 1

            # Check for negation
            has_negation = any(neg in text_lower for neg in negation_words)

            # Check for intensifiers
            has_intensifier = any(intens in text_lower for intens in intensifiers)

            # Detect emotion
            detected_emotion = "netral"
            emotion_score = 0

            for emotion, keywords in emotion_keywords.items():
                if any(kw in text_lower for kw in keywords):
                    emotion_score = 2  # Strong match
                    detected_emotion = emotion
                    break
                elif any(kw in text_lower for kw in keywords) and has_intensifier:
                    emotion_score = 3  # Very strong with intensifier
                    detected_emotion = emotion
                    break

            # Apply multi-layer weighting
            # Layer 1: Core sentiment (emotion score)
            core_score = emotion_score / 3.0  # Normalize to 0-1 range

            # Layer 2: Football context (35%)
            football_score = 0.35 if has_football else 0.0

            # Layer 3: Context quality (25%)
            context_score = (
                0.25
                if football_kw_count >= 2
                else 0.15
                if football_kw_count == 1
                else 0.05
            )

            # Calculate final score
            final_score = (core_score * 0.40) + football_score + context_score

            # Apply thresholds
            POSITIVE_THRESHOLD = 0.3
            NEGATIVE_THRESHOLD = -0.4
            NEUTRAL_MIN = -0.4
            NEUTRAL_MAX = 0.3

            if final_score >= POSITIVE_THRESHOLD:
                sentiment = "positive"
            elif final_score <= NEGATIVE_THRESHOLD:
                sentiment = "negative"
            else:
                sentiment = "neutral"

            # Adjust for negation
            if has_negation:
                if sentiment == "positive":
                    sentiment = "negative"
                elif sentiment == "negative":
                    sentiment = "positive"

            sentiment_col.append(sentiment)
            emotion_col.append(detected_emotion)
            confidence_col.append(abs(final_score))

            # Update counters
            if sentiment == "positive":
                positive += 1
            elif sentiment == "negative":
                negative += 1
            else:
                neutral += 1

            emotion_counts[detected_emotion] += 1

            # Progress reporting (every 1000 rows to avoid output truncation)
            if processed % 1000 == 0:
                print(
                    f"Processed {processed}/{total_rows} ({processed / total_rows * 100:.1f}%)"
                )

        # Save to CSV
        print(f"\nSaving results to {output_csv}...")
        df["sentiment"] = sentiment_col
        df["emotion"] = emotion_col
        df["confidence"] = confidence_col
        df.to_csv(output_csv, index=False)

        # Print summary
        print(f"\n=== COMPLETE ===")
        print(f"Total comments: {total_rows}")
        print(f"Processed: {processed}")
        print(f"Sentiment distribution:")
        print(f"  Positive: {positive} ({positive / processed * 100:.1f}%)")
        print(f"  Negative: {negative} ({negative / processed * 100:.1f}%)")
        print(f"  Neutral: {neutral} ({neutral / processed * 100:.1f}%)")
        print(f"Emotion distribution:")
        for emotion, count in emotion_counts.items():
            if count > 0:
                print(f"  {emotion}: {count}")
        print(f"\n✓ Results saved to {output_csv}")

        return {
            "success": True,
            "total_rows": total_rows,
            "processed": processed,
            "sentiment_dist": {
                "positive": positive,
                "negative": negative,
                "neutral": neutral,
            },
            "emotion_dist": emotion_counts,
            "output_file": output_csv,
        }

    except FileNotFoundError:
        print(f"✗ Error: Input file not found: {input_csv}")
        return {"success": False, "error": f"File not found: {input_csv}"}
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return {"success": False, "error": str(e)}


if __name__ == "__main__":
    # Set paths
    base_dir = Path(__file__).parent.parent
    input_csv = base_dir / "dataset_final.csv"
    output_csv = base_dir / "dataset_improved.csv"

    # Convert to string paths
    input_csv = str(input_csv)
    output_csv = str(output_csv)

    print(f"Input: {input_csv}")
    print(f"Output: {output_csv}")

    # Run analysis
    result = analyze_dataset(input_csv, output_csv)

    # Exit with appropriate code
    sys.exit(0 if result["success"] else 1)
