import pandas as pd
from collections import Counter
import re

# Load dataset
df = pd.read_csv('dataset_final.csv')

def extract_football_features(text):
    """Extract domain-specific features untuk sepakbola Indonesia"""
    text_lower = str(text).lower()
    
    features = {}
    
    # 1. Football entities
    players = ['marselino', 'jay idzes', 'ragnar', 'witan', 'beckham', 'klok', 'sayuri']
    coaches = ['sty', 'shin tae yong', 'patrick', 'kluivert', 'pk']
    teams = ['timnas', 'indonesia', 'arab saudi', 'irak', 'australia']
    
    features['player_mentions'] = sum(1 for player in players if player in text_lower)
    features['coach_mentions'] = sum(1 for coach in coaches if coach in text_lower)
    features['team_mentions'] = sum(1 for team in teams if team in text_lower)
    
    # 2. Football-specific sentiment
    positive_football = ['menang', 'gol', 'juara', 'lolos', 'piala dunia', 'prestasi']
    negative_football = ['kalah', 'gagal', 'pecat', 'mundur', 'blunder', 'kesalahan']
    
    features['pos_football'] = sum(1 for word in positive_football if word in text_lower)
    features['neg_football'] = sum(1 for word in negative_football if word in text_lower)
    
    # 3. Indonesian expressions
    indo_positive = ['alhamdulillah', 'insyaallah', 'semangat', 'ayo', 'dukung']
    indo_negative = ['kecewa', 'sedih', 'kesel', 'dongkol', 'capek']
    
    features['indo_pos'] = sum(1 for word in indo_positive if word in text_lower)
    features['indo_neg'] = sum(1 for word in indo_negative if word in text_lower)
    
    # 4. Text characteristics
    features['word_count'] = len(text.split())
    features['has_question'] = 1 if '?' in text else 0
    features['has_exclamation'] = 1 if '!' in text else 0
    features['all_caps_ratio'] = sum(1 for c in text if c.isupper()) / len(text) if text else 0
    
    return features

def domain_specific_classifier(features):
    """Classifier khusus domain sepakbola Indonesia"""
    
    # Rule-based decision tree untuk domain sepakbola
    score = 0
    
    # Football-specific rules
    if features['pos_football'] > features['neg_football']:
        score += features['pos_football'] * 2
    elif features['neg_football'] > features['pos_football']:
        score -= features['neg_football'] * 2
    
    # Indonesian expression rules
    if features['indo_pos'] > features['indo_neg']:
        score += features['indo_pos'] * 1.5
    elif features['indo_neg'] > features['indo_pos']:
        score -= features['indo_neg'] * 1.5
    
    # Context rules
    if features['coach_mentions'] > 0 and features['neg_football'] > 0:
        score -= 2  # Criticism of coaches usually negative
    
    if features['team_mentions'] > 0 and features['pos_football'] > 0:
        score += 1  # Support for team usually positive
    
    # Text characteristic rules
    if features['has_question'] and features['word_count'] > 10:
        score -= 1  # Long questions usually critical
    
    if features['all_caps_ratio'] > 0.3:
        score -= 1  # All caps usually emotional/negative
    
    # Decision
    if score >= 2:
        return 'positive'
    elif score <= -2:
        return 'negative'
    else:
        return 'neutral'

print("⚽ 3. DOMAIN-SPECIFIC TRAINING - MODEL KHUSUS SEPAKBOLA INDONESIA")
print("=" * 70)

# Extract features untuk sample
sample_df = df.sample(300, random_state=42)

print("Extracting domain-specific features...")
features_list = []
for idx, row in sample_df.iterrows():
    features = extract_football_features(row['text'])
    features['idx'] = idx
    features['text'] = row['text']
    features['current_sentiment'] = row['final_sentiment']
    features_list.append(features)

features_df = pd.DataFrame(features_list)

# Apply domain-specific classifier
features_df['domain_prediction'] = features_df.apply(
    lambda row: domain_specific_classifier(row.to_dict()), axis=1
)

# Evaluate performance
print("\nDomain-specific classifier results:")
domain_dist = features_df['domain_prediction'].value_counts()
current_dist = features_df['current_sentiment'].value_counts()

print("Current:")
print(current_dist)
print("\nDomain-specific:")
print(domain_dist)

# Agreement rate
agreement = (features_df['current_sentiment'] == features_df['domain_prediction']).sum()
agreement_rate = agreement / len(features_df) * 100

print(f"\nAgreement rate: {agreement_rate:.1f}%")

# Feature importance analysis
print("\n📊 FEATURE IMPORTANCE ANALYSIS:")
feature_cols = ['player_mentions', 'coach_mentions', 'team_mentions', 
               'pos_football', 'neg_football', 'indo_pos', 'indo_neg',
               'word_count', 'has_question', 'has_exclamation']

for col in feature_cols:
    avg_by_sentiment = features_df.groupby('current_sentiment')[col].mean()
    print(f"{col}:")
    for sentiment, avg in avg_by_sentiment.items():
        print(f"  {sentiment}: {avg:.2f}")
    print()

# Show domain-specific patterns
print("🎯 DOMAIN-SPECIFIC PATTERNS DISCOVERED:")

# Pattern 1: Coach mentions + negative words
coach_negative = features_df[
    (features_df['coach_mentions'] > 0) & 
    (features_df['neg_football'] > 0)
]['current_sentiment'].value_counts()

print("Coach mentions + negative words:")
print(coach_negative)

# Pattern 2: Team mentions + positive words  
team_positive = features_df[
    (features_df['team_mentions'] > 0) & 
    (features_df['pos_football'] > 0)
]['current_sentiment'].value_counts()

print("\nTeam mentions + positive words:")
print(team_positive)

if agreement_rate >= 70:
    print(f"\n✅ Domain-specific model shows {agreement_rate:.1f}% agreement")
    print("Model dapat digunakan untuk klasifikasi khusus sepakbola Indonesia")
else:
    print(f"\n⚠️ Agreement rate {agreement_rate:.1f}% perlu improvement")
