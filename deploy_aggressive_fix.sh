#!/bin/bash
# Fix Neutral Results - Deploy Aggressive Analyzer

echo "🔥 Deploying Aggressive Sentiment Analyzer"
echo "Target: Reduce neutral results from 60% to <5%"
echo "================================================"

# Kill existing API processes
echo "1. Stopping existing APIs..."
pkill -f "uvicorn"
pkill -f "run_gemini_api"
sleep 2

# Start aggressive analyzer
echo "2. Starting Aggressive Analyzer API..."
cd "/home/fj/Desktop/PROJECT/Data Mining gue/Analisis-Sentiment-Data_Mining"
python fix_aggressive.py &
API_PID=$!

# Wait for API to start
echo "3. Waiting for API to initialize..."
sleep 3

# Test API
echo "4. Testing API..."
RESULT=$(curl -s -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{"text": "Timnas harus main lebih baik"}')

if [[ $RESULT == *"sentiment"* ]]; then
    echo "✅ API is working: $RESULT"
else
    echo "❌ API failed to start"
    exit 1
fi

# Start dashboard if not running
echo "5. Checking dashboard..."
if ! pgrep -f "npm run dev" > /dev/null; then
    echo "Starting dashboard..."
    cd dashboard-next
    npm run dev &
    DASHBOARD_PID=$!
    echo "Dashboard PID: $DASHBOARD_PID"
fi

echo ""
echo "🎯 DEPLOYMENT COMPLETE"
echo "================================================"
echo "API: http://localhost:8000"
echo "Dashboard: http://localhost:3000"
echo "API PID: $API_PID"
echo ""
echo "Expected Results:"
echo "- Neutral: <5% (was 60%)"
echo "- Negative: ~70%"
echo "- Positive: ~25%"
echo ""
echo "Test with: curl -X POST http://localhost:8000/predict -H 'Content-Type: application/json' -d '{\"text\":\"test comment\"}'"
