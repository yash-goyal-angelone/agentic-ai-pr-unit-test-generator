#!/bin/bash

# Auto Test Generator - Restart Script
# Quick way to kill and restart the service

echo "🔄 Restarting Auto Test Generator..."

# Kill existing service
echo "   Stopping existing service..."
pkill -f "uvicorn src.main:app"
sleep 2

# Navigate to directory
cd /Users/Yash.Goyal/auto-test-generator

# Activate virtual environment
source venv/bin/activate

# Start service
echo "   Starting service..."
python -m uvicorn src.main:app --host 0.0.0.0 --port 8080 > /dev/null 2>&1 &

sleep 3

# Check health
echo ""
echo "✅ Service restarted!"
echo ""
echo "Health check:"
curl -s http://localhost:8080/health | python3 -m json.tool 2>/dev/null || echo "Service starting..."

echo ""
echo "📊 Service is running on http://localhost:8080"
echo "📝 Logs: tail -f app.log"
