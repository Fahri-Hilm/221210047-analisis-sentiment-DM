"""
Entity/Target Detection - Siapa yang disalahkan/dipuji
"""
import pandas as pd
import re
from collections import Counter

# Entity patterns
ENTITIES = {
    'Pelatih': [
        'pelatih', 'coach', 'sty', 'shin tae yong', 'shin tae-yong', 'shintaeyong',
        'patrick', 'kluivert', 'patrick kluivert', 'indra sjafri', 'indra', 'sjafri',
        'milla', 'luis milla', 'simon', 'mcmenemy', 'teco', 'persija'
    ],
    'PSSI': [
        'pssi', 'federasi', 'pengurus', 'ketum', 'ketua umum', 'erick thohir',
        'erick', 'thohir', 'exco', 'komite', 'iwan bule'
    ],
    'Pemain': [
        'pemain', 'player', 'skuad', 'squad', 'tim', 'team',
        # Pemain populer
        'egy', 'egy maulana', 'pratama arhan', 'arhan', 'asnawi', 'asnawi mangkualam',
        'witan', 'witan sulaeman', 'rizky ridho', 'ridho', 'jordi amat', 'jordi',
        'nathan', 'nathan tjoe', 'ragnar oratmangoen', 'ragnar', 'thom haye',
        'shayne pattynama', 'shayne', 'elkan baggott', 'elkan', 'sandy walsh',
        'maarten paes', 'paes', 'ernando', 'ari', 'marselino', 'ferdinand'
    ],
    'Wasit': [
        'wasit', 'referee', 'hakim', 'var', 'penalti', 'kartu merah', 'kartu kuning'
    ],
    'Timnas': [
        'timnas', 'garuda', 'merah putih', 'indonesia', 'skuad garuda', 'tim nasional'
    ],
    'Lawan': [
        'irak', 'iraq', 'arab saudi', 'saudi', 'australia', 'jepang', 'japan',
        'korea', 'korsel', 'vietnam', 'thailand', 'filipina', 'malaysia'
    ],
    'Suporter': [
        'suporter', 'supporter', 'fans', 'penonton', 'ultras', 'the jak'
    ],
    'Media': [
        'media', 'wartawan', 'jurnalis', 'tv', 'tvone', 'tv one', 'towel', 'komentator'
    ]
}

def detect_entities(text):
    """Detect entities mentioned in text"""
    text_lower = text.lower()
    found = []
    
    for entity, keywords in ENTITIES.items():
        for keyword in keywords:
            if keyword in text_lower:
                found.append(entity)
                break
    
    return found if found else ['Umum']

def analyze_entity_sentiment(df):
    """Analyze sentiment towards each entity"""
    print("🔍 Analyzing Entity Sentiment...")
    
    # Detect entities for each comment
    df['entities'] = df['text'].apply(detect_entities)
    
    # Explode to get one row per entity mention
    df_exploded = df.explode('entities')
    
    # Count by entity and sentiment
    entity_sentiment = pd.crosstab(df_exploded['entities'], df_exploded['final_sentiment'])
    
    # Calculate totals and percentages
    entity_sentiment['Total'] = entity_sentiment.sum(axis=1)
    entity_sentiment['Negative %'] = (entity_sentiment['negative'] / entity_sentiment['Total'] * 100).round(1)
    entity_sentiment['Positive %'] = (entity_sentiment['positive'] / entity_sentiment['Total'] * 100).round(1)
    
    # Sort by most mentioned
    entity_sentiment = entity_sentiment.sort_values('Total', ascending=False)
    
    return entity_sentiment, df_exploded

def get_blame_ranking(entity_sentiment):
    """Get ranking of most blamed entities"""
    blame_rank = entity_sentiment[['negative', 'Total', 'Negative %']].copy()
    blame_rank = blame_rank.sort_values('negative', ascending=False)
    return blame_rank

def get_praise_ranking(entity_sentiment):
    """Get ranking of most praised entities"""
    praise_rank = entity_sentiment[['positive', 'Total', 'Positive %']].copy()
    praise_rank = praise_rank.sort_values('positive', ascending=False)
    return praise_rank

if __name__ == "__main__":
    # Load dataset
    df = pd.read_csv('dataset_ensemble_v5_emotions.csv')
    
    # Analyze
    entity_sentiment, df_exploded = analyze_entity_sentiment(df)
    
    print("\n📊 ENTITY SENTIMENT ANALYSIS")
    print("=" * 60)
    print(entity_sentiment)
    
    print("\n\n🔴 MOST BLAMED (Negative Comments)")
    print("=" * 40)
    blame = get_blame_ranking(entity_sentiment)
    for entity, row in blame.head(8).iterrows():
        print(f"{entity}: {int(row['negative']):,} ({row['Negative %']}%)")
    
    print("\n\n🟢 MOST PRAISED (Positive Comments)")
    print("=" * 40)
    praise = get_praise_ranking(entity_sentiment)
    for entity, row in praise.head(8).iterrows():
        print(f"{entity}: {int(row['positive']):,} ({row['Positive %']}%)")
    
    # Save results
    entity_sentiment.to_csv('entity_sentiment_analysis.csv')
    print("\n✅ Saved to entity_sentiment_analysis.csv")
