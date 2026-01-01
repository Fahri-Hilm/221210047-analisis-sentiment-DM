#!/bin/bash

echo "🎯 Starting Professional Dashboard"
echo "=================================="

cd "/home/fj/Desktop/PROJECT/Data Mining gue/Analisis-Sentiment-Data_Mining"
source venv/bin/activate

echo "🌐 Dashboard: http://localhost:8501"
echo "Press Ctrl+C to stop"

streamlit run dashboard/app.py --server.port 8501
