# 🚀 Ensemble Sentiment Analysis - Indonesian Football Comments

Advanced sentiment analysis system using **3-model ensemble voting** for Indonesian football (Timnas) comments with **93.2% accuracy**.

## 🎯 Quick Start

### **Jalankan Dashboard:**
```bash
./start_dashboard.sh
```

### **Stop Dashboard:**
```bash
./stop_dashboard.sh
```

### **Manual Start:**
```bash
cd Analisis-Sentiment-Data_Mining
source venv/bin/activate  # jika pakai venv
streamlit run dashboard/app.py --server.port 8501
```

### **Access:**
```
http://localhost:8501
```

---

## ✨ Model Architecture

### 🎯 **3-Model Ensemble Voting System**
1. **SVM Model** - Traditional ML with TF-IDF features (`data/models/svm_best_regularized.pkl`)
2. **Lexicon Model** - Rule-based with 1,500+ Indonesian football terms (`config/timnas_lexicon_v2.py`)
3. **IndoBERT Model** - Transformer-based deep learning (`ensemble_indobert_model/`)

### 📊 **Performance**
- **Accuracy**: 93.2%
- **Dataset**: 19,228 processed comments
- **Confidence**: 0.87-0.97 average
- **Consensus Rate**: 89.5%

## 🏗️ **Analysis Layers**

### **Layer 1: Sentiment (3 classes)**
- 🔴 Negative | 🟡 Neutral | 🟢 Positive

### **Layer 2: Emotion (9 sub-categories)**
| Sentiment | Emotions |
|-----------|----------|
| Negative | Kemarahan, Kekecewaan, Kesedihan, Frustrasi |
| Positive | Kebanggaan, Optimisme, Harapan, Dukungan |
| Neutral | Netral |

### **Layer 3: Entity/Target (8 categories)**
| Entity | Description |
|--------|-------------|
| Pelatih | STY, Patrick Kluivert, dll |
| PSSI | Federasi, Erick Thohir |
| Pemain | Egy, Arhan, Asnawi, dll |
| Timnas | Tim nasional Indonesia |
| Wasit | Referee, VAR |
| Media | Wartawan, TV, Komentator |
| Lawan | Irak, Arab Saudi, dll |
| Suporter | Fans, Ultras |

## 📊 **Dashboard Features**

### **6 Menu Utama:**
| Menu | Description |
|------|-------------|
| 🏠 Overview | Sentiment distribution, confidence charts |
| 🔮 Predict | Real-time sentiment prediction |
| 📊 Analytics | Time series, comparative analysis, model performance (3 tabs) |
| 🎭 Entity Analysis | Blame/praise analysis, emotion by entity |
| 🔍 Explorer | Search & filter, text analysis, word cloud (3 tabs) |
| 🎯 Models | Model comparison, voting patterns |

### **Visualizations:**
- Pie/Donut Charts
- Bar Charts (horizontal/vertical)
- Box Plots
- Histograms
- Treemap
- Sunburst
- Radar Chart
- Word Cloud
- Progress Bars

## 📦 Quick Start

### 1. Setup
```bash
cd Analisis-Sentiment-Data_Mining
source venv/bin/activate
```

### 2. Run Dashboard
```bash
streamlit run dashboard/app.py --server.port 8501
```

### 3. Access
- **Dashboard**: http://localhost:8501

## 📁 **Project Structure**

```
├── dashboard/
│   └── app.py                    # Streamlit dashboard
├── data/models/
│   ├── svm_best_regularized.pkl  # SVM model
│   └── tfidf_vectorizer.pkl      # TF-IDF vectorizer
├── config/
│   └── timnas_lexicon_v2.py      # Lexicon rules
├── ensemble_indobert_model/      # IndoBERT model (442MB)
├── src/api/
│   └── ensemble_api_v4.py        # FastAPI backend
├── dataset_ensemble_v4.csv       # Original dataset
├── dataset_ensemble_v5_emotions.csv  # + emotion_v2
├── entity_sentiment_analysis.csv # Entity analysis results
├── ensemble_emotion_detection.py # Emotion detection script
└── entity_detection.py           # Entity detection script
```

## 📈 **Key Insights**

### **Blame Analysis Results:**
| Entity | Negative % | Insight |
|--------|------------|---------|
| PSSI | 73.9% | Most blamed |
| Pelatih | 66.1% | Second most blamed |
| Suporter | 42.6% | Mixed reactions |
| Pemain | 40.1% | Most discussed |

### **Emotion Distribution:**
| Emotion | Count | % |
|---------|-------|---|
| Optimisme | 3,930 | 20.4% |
| Kemarahan | 2,827 | 14.7% |
| Kebanggaan | 2,703 | 14.1% |
| Kekecewaan | 2,313 | 12.0% |

## 🔧 **Scripts**

| Script | Purpose |
|--------|---------|
| `ensemble_emotion_detection.py` | Re-classify neutral emotions |
| `entity_detection.py` | Detect blamed/praised entities |
| `ensemble_indobert_training.py` | Train IndoBERT model |

---
**Model Version**: v4.0_ensemble  
**Last Updated**: 2025-12-29  
**Status**: Production Ready ✅
