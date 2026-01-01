#!/bin/bash

echo "🚀 Starting Streamlit Dashboard (Simple)"
echo "========================================"

# Activate virtual environment
source venv/bin/activate

# Kill any existing streamlit processes
pkill -f streamlit 2>/dev/null

# Check if dataset exists
if [ ! -f "dataset_ensemble_v4.csv" ]; then
    echo "❌ Dataset not found: dataset_ensemble_v4.csv"
    exit 1
fi

echo "📊 Starting Streamlit on http://localhost:8501"
echo "Press Ctrl+C to stop"

# Run streamlit with explicit config
streamlit run dashboard/test_app.py \
    --server.port 8501 \
    --server.address localhost \
    --server.headless true \
    --browser.gatherUsageStats false
