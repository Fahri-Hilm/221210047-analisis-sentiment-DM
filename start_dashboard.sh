#!/bin/bash

# Sentiment Analysis Dashboard Launcher
# Auto-start script for Streamlit dashboard

cd "$(dirname "$0")"

echo "🚀 Starting Sentiment Analysis Dashboard..."
echo ""

# Check if already running
if lsof -Pi :8501 -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    echo "⚠️  Dashboard already running at http://localhost:8501"
    echo ""
    read -p "Restart dashboard? (y/n): " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "🔄 Stopping existing dashboard..."
        pkill -f "streamlit run dashboard/app.py"
        sleep 2
    else
        echo "✅ Dashboard is already running!"
        exit 0
    fi
fi

# Activate virtual environment if exists
if [ -d "venv" ]; then
    echo "📦 Activating virtual environment..."
    source venv/bin/activate
fi

# Start dashboard
echo "🎯 Launching dashboard..."
nohup streamlit run dashboard/app.py --server.port 8501 --server.headless true > /dev/null 2>&1 &

# Wait for startup
sleep 8

# Check if running
if curl -s http://localhost:8501 > /dev/null 2>&1; then
    echo ""
    echo "╔══════════════════════════════════════════════════════════╗"
    echo "║                                                          ║"
    echo "║  ✅ Dashboard Running Successfully!                      ║"
    echo "║                                                          ║"
    echo "╚══════════════════════════════════════════════════════════╝"
    echo ""
    echo "🌐 Access dashboard at: http://localhost:8501"
    echo ""
    echo "📊 Features:"
    echo "   • Overview - Sentiment distribution"
    echo "   • Predict - Real-time prediction"
    echo "   • Analytics - Time series, comparative, models"
    echo "   • Entity Analysis - Blame/praise analysis"
    echo "   • Explorer - Search, text analysis, word cloud"
    echo "   • Models - Model comparison"
    echo ""
    echo "🛑 To stop: pkill -f 'streamlit run'"
    echo ""
else
    echo "❌ Failed to start dashboard"
    echo "Check logs: tail -f nohup.out"
fi
