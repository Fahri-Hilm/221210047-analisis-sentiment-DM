"""
Ensemble Emotion Detection untuk komentar Netral
Menggunakan kombinasi: Lexicon + Pattern + Sentiment-based inference
"""
import pandas as pd
import re
from collections import Counter

# Emotion Lexicon (diperluas)
EMOTION_LEXICON = {
    'Kemarahan': [
        'marah', 'kesal', 'geram', 'murka', 'emosi', 'benci', 'dongkol', 'jengkel',
        'bodoh', 'tolol', 'goblok', 'idiot', 'bangsat', 'anjing', 'bego', 'dungu',
        'pecat', 'usir', 'bubar', 'hancur', 'gagal', 'payah', 'sampah', 'busuk',
        'korup', 'curang', 'maling', 'penghianat', 'pengkhianat'
    ],
    'Kekecewaan': [
        'kecewa', 'sedih', 'sayang', 'menyesal', 'rugi', 'sia-sia', 'percuma',
        'harusnya', 'seharusnya', 'mestinya', 'padahal', 'sayangnya', 'disayangkan',
        'gagal', 'kalah', 'tersingkir', 'tereliminasi', 'kandas', 'pupus'
    ],
    'Kesedihan': [
        'sedih', 'pilu', 'duka', 'nestapa', 'menangis', 'nangis', 'terharu',
        'miris', 'tragis', 'malang', 'kasihan', 'prihatin', 'iba'
    ],
    'Frustrasi': [
        'frustasi', 'frustrasi', 'putus asa', 'hopeless', 'capek', 'cape', 'lelah',
        'bosan', 'muak', 'jenuh', 'males', 'malas', 'ogah', 'enggan'
    ],
    'Kebanggaan': [
        'bangga', 'proud', 'hebat', 'keren', 'mantap', 'luar biasa', 'amazing',
        'top', 'best', 'terbaik', 'juara', 'champion', 'menang', 'sukses',
        'garuda', 'merah putih', 'indonesia raya', 'nkri'
    ],
    'Optimisme': [
        'optimis', 'yakin', 'percaya', 'harap', 'semoga', 'mudah-mudahan', 'insyaallah',
        'bisa', 'mampu', 'sanggup', 'pasti', 'akan', 'bakal', 'maju', 'berkembang',
        'potensi', 'masa depan', 'generasi', 'muda', 'talenta'
    ],
    'Harapan': [
        'harap', 'berharap', 'semoga', 'mudah2an', 'doakan', 'amin', 'amiin',
        'wish', 'hope', 'pengen', 'ingin', 'mau', 'pingin'
    ],
    'Dukungan': [
        'dukung', 'support', 'semangat', 'ayo', 'gas', 'lanjut', 'terus',
        'pantang menyerah', 'never give up', 'fighting', 'go', 'forza'
    ]
}

# Pattern-based detection
EMOTION_PATTERNS = {
    'Kemarahan': [
        r'\b(pecat|usir|bubar)kan?\b',
        r'\b(bodoh|tolol|goblok|idiot)\b',
        r'!!+',
        r'\b(anjing|bangsat|tai|babi)\b'
    ],
    'Kekecewaan': [
        r'\b(kecewa|disappointed)\b',
        r'\bsayang(nya)?\s+(sekali|banget)?\b',
        r'\bpadahal\b.*\b(bisa|mampu)\b',
        r'\bharusnya\b'
    ],
    'Kebanggaan': [
        r'\b(bangga|proud)\b',
        r'\b(hebat|keren|mantap)\s*(banget|sekali|bgt)?\b',
        r'🇮🇩|🔥|💪|👏'
    ],
    'Optimisme': [
        r'\b(pasti|yakin|optimis)\b',
        r'\b(bisa|mampu|sanggup)\b.*\b(menang|juara)\b',
        r'\bmasa depan\b'
    ],
    'Harapan': [
        r'\b(semoga|mudah-?mudahan|insyaallah)\b',
        r'\b(berharap|harap)\b'
    ],
    'Dukungan': [
        r'\b(semangat|ayo|gas|lanjut)\b',
        r'\b(dukung|support)\b'
    ]
}

def detect_emotion_lexicon(text):
    """Detect emotion using lexicon matching"""
    text_lower = text.lower()
    scores = {}
    
    for emotion, words in EMOTION_LEXICON.items():
        score = sum(1 for word in words if word in text_lower)
        if score > 0:
            scores[emotion] = score
    
    return scores

def detect_emotion_pattern(text):
    """Detect emotion using regex patterns"""
    text_lower = text.lower()
    scores = {}
    
    for emotion, patterns in EMOTION_PATTERNS.items():
        score = sum(1 for pattern in patterns if re.search(pattern, text_lower))
        if score > 0:
            scores[emotion] = score
    
    return scores

def infer_emotion_from_sentiment(sentiment, confidence):
    """Infer likely emotion based on sentiment"""
    if sentiment == 'negative':
        if confidence > 0.9:
            return {'Kemarahan': 0.5, 'Kekecewaan': 0.3}
        else:
            return {'Kekecewaan': 0.4, 'Kesedihan': 0.2}
    elif sentiment == 'positive':
        if confidence > 0.9:
            return {'Kebanggaan': 0.5, 'Optimisme': 0.3}
        else:
            return {'Optimisme': 0.4, 'Dukungan': 0.2}
    return {}

def ensemble_emotion_detect(text, sentiment, confidence):
    """Ensemble emotion detection combining all methods"""
    # Get scores from each method
    lexicon_scores = detect_emotion_lexicon(text)
    pattern_scores = detect_emotion_pattern(text)
    sentiment_scores = infer_emotion_from_sentiment(sentiment, confidence)
    
    # Combine scores with weights
    combined = {}
    
    # Lexicon (weight: 1.0)
    for emotion, score in lexicon_scores.items():
        combined[emotion] = combined.get(emotion, 0) + score * 1.0
    
    # Pattern (weight: 1.5 - more specific)
    for emotion, score in pattern_scores.items():
        combined[emotion] = combined.get(emotion, 0) + score * 1.5
    
    # Sentiment inference (weight: 0.5 - fallback)
    for emotion, score in sentiment_scores.items():
        combined[emotion] = combined.get(emotion, 0) + score * 0.5
    
    if not combined:
        return 'Netral', 0.0
    
    # Get top emotion
    top_emotion = max(combined, key=combined.get)
    top_score = combined[top_emotion]
    
    # Calculate confidence
    total_score = sum(combined.values())
    emotion_confidence = top_score / total_score if total_score > 0 else 0
    
    return top_emotion, round(emotion_confidence, 2)

def process_neutral_emotions(df):
    """Re-classify neutral emotions using ensemble"""
    print("🎭 Processing Neutral Emotions with Ensemble...")
    print(f"Total records: {len(df):,}")
    
    # Get neutral emotion records
    neutral_mask = df['emotion'] == 'Netral'
    neutral_count = neutral_mask.sum()
    print(f"Neutral emotions: {neutral_count:,} ({neutral_count/len(df)*100:.1f}%)")
    
    # Process each neutral record
    new_emotions = []
    new_confidences = []
    
    for idx, row in df[neutral_mask].iterrows():
        emotion, conf = ensemble_emotion_detect(
            str(row['text']), 
            row['final_sentiment'],
            row['ensemble_confidence']
        )
        new_emotions.append(emotion)
        new_confidences.append(conf)
    
    # Update dataframe
    df.loc[neutral_mask, 'emotion_v2'] = new_emotions
    df.loc[neutral_mask, 'emotion_v2_confidence'] = new_confidences
    
    # Keep original for non-neutral
    df.loc[~neutral_mask, 'emotion_v2'] = df.loc[~neutral_mask, 'emotion']
    df.loc[~neutral_mask, 'emotion_v2_confidence'] = 1.0
    
    # Stats
    print("\n📊 Results:")
    print(df['emotion_v2'].value_counts())
    
    return df

if __name__ == "__main__":
    # Load dataset
    df = pd.read_csv('dataset_ensemble_v4.csv')
    
    # Process
    df = process_neutral_emotions(df)
    
    # Save
    df.to_csv('dataset_ensemble_v5_emotions.csv', index=False)
    print("\n✅ Saved to dataset_ensemble_v5_emotions.csv")
    
    # Summary
    print("\n📈 Emotion Distribution Comparison:")
    print("\nOriginal:")
    print(df['emotion'].value_counts())
    print("\nNew (v2):")
    print(df['emotion_v2'].value_counts())
