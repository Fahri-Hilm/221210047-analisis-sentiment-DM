#!/bin/bash

# Stop Sentiment Analysis Dashboard

echo "🛑 Stopping dashboard..."

pkill -f "streamlit run dashboard/app.py"

sleep 2

if lsof -Pi :8501 -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    echo "❌ Failed to stop dashboard"
    echo "Try: kill -9 $(lsof -t -i:8501)"
else
    echo "✅ Dashboard stopped successfully"
fi
