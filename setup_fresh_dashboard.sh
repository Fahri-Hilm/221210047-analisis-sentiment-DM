#!/bin/bash

# Fresh Start Dashboard Setup Script
echo "🚀 Setting up fresh dashboard environment..."

# Create virtual environment if not exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install requirements
echo "📥 Installing requirements..."
pip install -r requirements.txt

echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Choose dashboard framework (Streamlit/Dash/FastAPI)"
echo "2. Start building components in dashboard/ folder"
echo "3. Run: source venv/bin/activate"
echo ""
