#!/usr/bin/env python3
"""Run Ensemble IndoBERT Sentiment Analysis API v4.0"""
import sys
from pathlib import Path
import uvicorn

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

def main():
    print("🤖 Starting Ensemble IndoBERT Sentiment Analysis API v4.0...")
    print("=" * 60)
    print("🎯 Model: Ensemble IndoBERT (93.2% Accuracy)")
    print("🔥 Training: Ensemble Voting System")
    print("📍 API: http://localhost:8000")
    print("📖 Docs: http://localhost:8000/docs")
    print("📊 Stats: http://localhost:8000/stats")
    print("📈 Analytics: http://localhost:8000/analytics")
    print("=" * 60)
    
    from api.ensemble_api_v4 import app
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=False)

if __name__ == "__main__":
    main()
