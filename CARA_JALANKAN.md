# 🚀 CARA MENJALANKAN DASHBOARD

## Metode 1: Script Otomatis (RECOMMENDED)

### Start Dashboard:
```bash
./start_dashboard.sh
```

### Stop Dashboard:
```bash
./stop_dashboard.sh
```

---

## Metode 2: Manual

### Start:
```bash
cd "Analisis-Sentiment-Data_Mining"
streamlit run dashboard/app.py --server.port 8501
```

### Stop:
```bash
pkill -f "streamlit run"
```

---

## Metode 3: Background Process

### Start:
```bash
cd "Analisis-Sentiment-Data_Mining"
nohup streamlit run dashboard/app.py --server.port 8501 > /dev/null 2>&1 &
```

### Check Status:
```bash
lsof -i :8501
```

### Stop:
```bash
pkill -f "streamlit run dashboard/app.py"
```

---

## 🌐 Akses Dashboard

Setelah start, buka browser:
```
http://localhost:8501
```

---

## 📊 Menu Dashboard (6 Menu)

1. **🏠 Overview**
   - Sentiment distribution
   - Confidence analysis

2. **🔮 Predict**
   - Real-time sentiment prediction

3. **📊 Analytics** (3 tabs)
   - Time Series: Trend over time
   - Comparative: Entity comparison
   - Model Performance: Accuracy metrics

4. **🎭 Entity Analysis**
   - Most blamed entities
   - Most praised entities
   - Emotion by entity

5. **🔍 Explorer** (3 tabs)
   - Search & Filter: Advanced filtering
   - Text Analysis: Top words
   - Word Cloud: Visual representation

6. **🎯 Models**
   - Model comparison
   - Voting patterns

---

## 🔧 Troubleshooting

### Port sudah digunakan:
```bash
# Cek process yang pakai port 8501
lsof -i :8501

# Kill process
kill -9 $(lsof -t -i:8501)
```

### Dashboard tidak muncul:
```bash
# Cek apakah streamlit running
ps aux | grep streamlit

# Restart
./stop_dashboard.sh
./start_dashboard.sh
```

### Error saat start:
```bash
# Cek Python version (butuh Python 3.8+)
python3 --version

# Install dependencies
pip install -r requirements.txt
```

---

## 📁 File Penting

| File | Fungsi |
|------|--------|
| `start_dashboard.sh` | Script untuk start dashboard |
| `stop_dashboard.sh` | Script untuk stop dashboard |
| `dashboard/app.py` | Main dashboard application |
| `dataset_ensemble_v5_emotions.csv` | Dataset dengan emotion analysis |
| `README.md` | Dokumentasi lengkap |

---

## ✅ Checklist Sebelum Start

- [ ] Python 3.8+ installed
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Dataset file exists (`dataset_ensemble_v5_emotions.csv`)
- [ ] Port 8501 available
- [ ] Script executable (`chmod +x start_dashboard.sh`)

---

**Last Updated**: 2025-12-29  
**Status**: Production Ready ✅
