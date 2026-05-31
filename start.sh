#!/bin/bash
set -e

echo "🏠 HouseWatch - 贝壳房源智能监控系统"
echo "======================================"

# Check Python
if ! command -v python &> /dev/null; then
    echo "❌ Python not found. Please install Python 3.11+"
    exit 1
fi

# Create virtual environment if not exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python -m venv venv
fi

# Activate venv
source venv/bin/activate

# Install dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt -q

# Install Playwright browsers
echo "🌐 Installing Playwright browsers..."
playwright install chromium

# Create directories
mkdir -p data logs

# Copy .env if not exists
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "⚠️  Created .env from .env.example, please update configuration"
fi

# Start application
echo "🚀 Starting HouseWatch..."
python -m uvicorn src.app:app --host 0.0.0.0 --port 8765 --reload
