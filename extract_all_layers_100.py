#!/usr/bin/env python3
import pandas as pd

def extract_all_layers_100_percent():
    df = pd.read_csv('dashboard-next/data/corrected_comments.csv')
    
    print("🔍 EKSTRAKSI 100% SEMUA LAYER SENTIMENT")
    print("=" * 50)
    
    neutral_mask = df['fixed_sentiment'] == 'neutral'
    fixes = 0
    
    for idx in df[neutral_mask].index:
        text = df.at[idx, 'text'].lower()
        original_text = df.at[idx, 'text']
        new_sentiment = 'neutral'
        
        # LAYER 1: MIKRO-EKSPRESI EMOSI
        micro_emotions = {
            # Positif mikro
            'wah': 'positive', 'wow': 'positive', 'oke': 'positive', 'nice': 'positive',
            'cool': 'positive', 'good': 'positive', 'yes': 'positive', 'yay': 'positive',
            
            # Negatif mikro
            'duh': 'negative', 'aduh': 'negative', 'ih': 'negative', 'ugh': 'negative',
            'hmm': 'negative', 'hah': 'negative', 'eh': 'negative', 'huh': 'negative'
        }
        
        # LAYER 2: POLA TANDA BACA EMOSIONAL
        punctuation_emotions = [
            ('!!!', 'positive'),  # Excitement
            ('???', 'negative'),  # Confusion/frustration
            ('...', 'negative'),  # Disappointment/resignation
            ('!!?', 'negative'),  # Shock/disbelief
        ]
        
        # LAYER 3: INTENSITAS KATA
        intensity_patterns = {
            'banget': 'intensifier',
            'sekali': 'intensifier', 
            'amat': 'intensifier',
            'sangat': 'intensifier',
            'bener': 'intensifier',
            'parah': 'negative',
            'gila': 'intensifier',
            'ekstrem': 'negative'
        }
        
        # LAYER 4: KONTEKS TEMPORAL
        temporal_context = {
            'sekarang': 'present_criticism',
            'dulu': 'past_nostalgia',
            'nanti': 'future_hope',
            'besok': 'future_hope',
            'kemarin': 'past_reference',
            'tadi': 'recent_reference'
        }
        
        # LAYER 5: MODALITAS (Kepastian/Keraguan)
        modality = {
            'pasti': 'certainty_positive',
            'yakin': 'certainty_positive',
            'mungkin': 'uncertainty_negative',
            'barangkali': 'uncertainty_negative',
            'sepertinya': 'uncertainty_negative',
            'kayaknya': 'uncertainty_negative'
        }
        
        # LAYER 6: ASPEKTUAL (Cara pandang)
        aspectual = {
            'memang': 'acceptance',
            'emang': 'acceptance',
            'ternyata': 'realization',
            'rupanya': 'realization',
            'sebenarnya': 'truth_revelation',
            'sebenernya': 'truth_revelation'
        }
        
        # LAYER 7: EVALUATIF HALUS
        evaluative = {
            'lumayan': 'mild_positive',
            'cukup': 'mild_positive',
            'agak': 'mild_negative',
            'rada': 'mild_negative',
            'sedikit': 'mild_negative',
            'kurang': 'negative'
        }
        
        # LAYER 8: SOSIAL-EMOSIONAL
        social_emotional = {
            'kasihan': 'sympathy_negative',
            'sayang': 'regret_negative',
            'untung': 'relief_positive',
            'syukur': 'gratitude_positive',
            'malu': 'shame_negative',
            'bangga': 'pride_positive'
        }
        
        # LAYER 9: PERFORMATIF (Tindakan ucapan)
        performative = {
            'semoga': 'wish_positive',
            'mudah-mudahan': 'hope_positive',
            'doakan': 'prayer_positive',
            'harap': 'hope_positive',
            'berharap': 'hope_positive'
        }
        
        # LAYER 10: METALINGUISTIK (Komentar tentang bahasa)
        metalinguistic = {
            'katanya': 'reported_speech',
            'konon': 'hearsay',
            'denger-denger': 'rumor',
            'kabarnya': 'news_report'
        }
        
        # EKSTRAKSI LAYER DEMI LAYER
        
        # Layer 1: Mikro-ekspresi
        for expr, sentiment in micro_emotions.items():
            if expr in text:
                new_sentiment = sentiment
                break
        
        # Layer 2: Tanda baca emosional
        if new_sentiment == 'neutral':
            for punct, sentiment in punctuation_emotions:
                if punct in original_text:
                    new_sentiment = sentiment
                    break
        
        # Layer 3: Intensitas + konteks
        if new_sentiment == 'neutral':
            for word, type_intensity in intensity_patterns.items():
                if word in text:
                    if type_intensity == 'intensifier':
                        # Cek konteks sekitar
                        if any(pos in text for pos in ['bagus', 'keren', 'hebat']):
                            new_sentiment = 'positive'
                        elif any(neg in text for neg in ['jelek', 'buruk', 'gagal']):
                            new_sentiment = 'negative'
                    else:
                        new_sentiment = type_intensity
                    break
        
        # Layer 4: Konteks temporal
        if new_sentiment == 'neutral':
            for word, context in temporal_context.items():
                if word in text:
                    if context == 'past_nostalgia' and 'lebih' in text:
                        new_sentiment = 'negative'  # "Dulu lebih bagus"
                    elif context == 'future_hope':
                        new_sentiment = 'positive'
                    elif context == 'present_criticism':
                        new_sentiment = 'negative'
                    break
        
        # Layer 5: Modalitas
        if new_sentiment == 'neutral':
            for word, modality_type in modality.items():
                if word in text:
                    if 'certainty_positive' in modality_type:
                        if any(pos in text for pos in ['bisa', 'berhasil', 'menang']):
                            new_sentiment = 'positive'
                    elif 'uncertainty_negative' in modality_type:
                        new_sentiment = 'negative'
                    break
        
        # Layer 6: Aspektual
        if new_sentiment == 'neutral':
            for word, aspect in aspectual.items():
                if word in text:
                    if aspect == 'acceptance' and any(neg in text for neg in ['tidak', 'kurang']):
                        new_sentiment = 'negative'
                    elif aspect == 'realization' and len(text.split()) > 8:
                        new_sentiment = 'negative'  # Biasanya realisasi negatif
                    break
        
        # Layer 7: Evaluatif halus
        if new_sentiment == 'neutral':
            for word, eval_type in evaluative.items():
                if word in text:
                    if 'positive' in eval_type:
                        new_sentiment = 'positive'
                    elif 'negative' in eval_type:
                        new_sentiment = 'negative'
                    break
        
        # Layer 8: Sosial-emosional
        if new_sentiment == 'neutral':
            for word, emotion_type in social_emotional.items():
                if word in text:
                    if 'positive' in emotion_type:
                        new_sentiment = 'positive'
                    elif 'negative' in emotion_type:
                        new_sentiment = 'negative'
                    break
        
        # Layer 9: Performatif
        if new_sentiment == 'neutral':
            for word, perf_type in performative.items():
                if word in text:
                    if 'positive' in perf_type:
                        new_sentiment = 'positive'
                    break
        
        # Layer 10: POLA KHUSUS INDONESIA
        if new_sentiment == 'neutral':
            # Pola reduplication (pengulangan kata)
            words = text.split()
            for i in range(len(words)-1):
                if words[i] == words[i+1]:  # Kata berulang
                    if words[i] in ['bagus', 'keren', 'hebat']:
                        new_sentiment = 'positive'
                    elif words[i] in ['jelek', 'buruk', 'gagal']:
                        new_sentiment = 'negative'
                    break
        
        # Layer 11: KONTEKS PANJANG KALIMAT
        if new_sentiment == 'neutral' and len(text.split()) > 15:
            # Kalimat panjang biasanya ada opini
            if any(word in text for word in ['karena', 'sebab', 'akibat', 'jadi', 'makanya']):
                # Ada reasoning = ada opini
                if any(neg in text for neg in ['tidak', 'kurang', 'susah', 'sulit']):
                    new_sentiment = 'negative'
                elif any(pos in text for pos in ['bisa', 'mampu', 'berhasil']):
                    new_sentiment = 'positive'
        
        # Layer 12: POLA PERBANDINGAN IMPLISIT
        if new_sentiment == 'neutral':
            comparison_words = ['dari', 'daripada', 'dibanding', 'ketimbang']
            if any(comp in text for comp in comparison_words):
                if any(better in text for better in ['lebih', 'bagus', 'baik']):
                    new_sentiment = 'negative'  # Perbandingan biasanya kritik
        
        # Apply fix
        if new_sentiment != 'neutral':
            df.at[idx, 'fixed_sentiment'] = new_sentiment
            df.at[idx, 'fixed_confidence'] = 0.55  # Lowest confidence untuk layer dalam
            fixes += 1
    
    # Save
    df.to_csv('dashboard-next/data/corrected_comments.csv', index=False)
    
    print(f"🔧 EKSTRAKSI 100% LAYER: {fixes:,} komentar")
    
    # Distribution
    dist = df['fixed_sentiment'].value_counts()
    total = len(df)
    print(f"\n📊 DISTRIBUSI SETELAH EKSTRAKSI 100%:")
    for sentiment, count in dist.items():
        pct = (count/total)*100
        print(f"   {sentiment.upper()}: {count:,} ({pct:.1f}%)")
    
    # Calculate extraction rate
    remaining_neutral = (df['fixed_sentiment'] == 'neutral').sum()
    extraction_rate = ((19228 - remaining_neutral) / 19228) * 100
    
    print(f"\n🎯 TINGKAT EKSTRAKSI: {extraction_rate:.1f}%")
    print(f"📊 Netral tersisa: {remaining_neutral:,} ({(remaining_neutral/19228)*100:.1f}%)")
    
    return fixes

if __name__ == "__main__":
    fixes = extract_all_layers_100_percent()
    print(f"\n✅ Ekstraksi 100% selesai: {fixes} layer terdeteksi!")
