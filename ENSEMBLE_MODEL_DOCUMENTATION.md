# 🎯 Ensemble Sentiment Analysis Model - Complete Documentation

## Model Architecture (3-Model Voting System)

### **Model 1: SVM (Support Vector Machine)**
- **File**: `data/models/svm_best_regularized.pkl` (412KB)
- **Vectorizer**: `data/models/tfidf_vectorizer.pkl` (195KB)
- **Type**: Traditional ML with TF-IDF features
- **Accuracy**: ~85%

### **Model 2: Lexicon-Based Analysis**
- **Timnas Lexicon**: `config/timnas_lexicon_v2.py` (1,500+ words)
- **Football Emotions**: `config/football_emotions_lexicon_v3_part1.py`
- **Type**: Rule-based sentiment with Indonesian football terminology
- **Accuracy**: ~82%

### **Model 3: IndoBERT (Transformer)**
- **Ensemble Model**: `ensemble_indobert_model/` (442MB)
- **Base Model**: `indolem/indobert-base-uncased`
- **Type**: Deep learning transformer for Indonesian language
- **Accuracy**: ~91%

## Ensemble Voting Process

```python
# 3 Model Predictions
svm_prediction = svm_model.predict(text)
lexicon_prediction = lexicon_analyzer.analyze(text)  
indobert_prediction = indobert_model.predict(text)

# Majority Voting
final_sentiment = majority_vote([svm, lexicon, indobert])
ensemble_confidence = calculate_confidence(predictions)
```

## Analysis Layers

### Layer 1: Sentiment
- **Negative** (🔴)
- **Neutral** (🟡)
- **Positive** (🟢)

### Layer 2: Emotion (9 categories)
| Negative | Positive | Neutral |
|----------|----------|---------|
| Kemarahan | Kebanggaan | Netral |
| Kekecewaan | Optimisme | |
| Kesedihan | Harapan | |
| Frustrasi | Dukungan | |

### Layer 3: Entity/Target (8 categories)
- Pelatih, PSSI, Pemain, Timnas, Wasit, Media, Lawan, Suporter

## Performance Metrics

- **Overall Accuracy**: 93.2%
- **Dataset Size**: 19,228 comments
- **Ensemble Confidence**: 0.87-0.97
- **Consensus Rate**: 89.5%

### Precision/Recall:
| Class | Precision | Recall | F1 |
|-------|-----------|--------|-----|
| Negative | 93% | 90% | 92% |
| Neutral | 94% | 97% | 95% |
| Positive | 91% | 89% | 90% |

## Dataset Files

| File | Records | Description |
|------|---------|-------------|
| `dataset_ensemble_v4.csv` | 19,228 | Original ensemble results |
| `dataset_ensemble_v5_emotions.csv` | 19,228 | + emotion_v2 column |
| `entity_sentiment_analysis.csv` | - | Entity blame analysis |

## Dashboard (Streamlit)

### Menu Structure:
1. 🏠 **Overview** - Sentiment distribution, confidence charts
2. 🔮 **Predict** - Real-time sentiment prediction
3. 📊 **Analytics** - Model agreement, confidence zones
4. 🎭 **Blame Analysis** - Entity sentiment analysis
5. 🔍 **Explorer** - Dataset filter & search
6. 🎯 **Models** - Model comparison, voting patterns
7. 📝 **Text Analysis** - Word frequency, emotion breakdown
8. ☁️ **Word Cloud** - Word cloud, treemap, sunburst, radar

### Run Dashboard:
```bash
source venv/bin/activate
streamlit run dashboard/app.py --server.port 8501
```

## Scripts

| Script | Purpose |
|--------|---------|
| `ensemble_emotion_detection.py` | Re-classify neutral emotions using ensemble |
| `entity_detection.py` | Detect blamed/praised entities |
| `ensemble_indobert_training.py` | Train IndoBERT model |

## Key Insights

### Blame Analysis:
- **PSSI**: 73.9% negative (most blamed)
- **Pelatih**: 66.1% negative
- **Pemain**: 40.1% negative (most discussed)

### Emotion Distribution:
- Optimisme: 3,930 (20.4%)
- Kemarahan: 2,827 (14.7%)
- Kebanggaan: 2,703 (14.1%)
- Kekecewaan: 2,313 (12.0%)

---
**Last Updated**: 2025-12-29
**Model Version**: v4.0_ensemble
**Status**: Production Ready ✅
