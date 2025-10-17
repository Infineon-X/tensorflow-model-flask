#!/bin/bash

# ESP32 Face Recognition System - Run Script

echo "========================================="
echo "Starting ESP32 Face Recognition System"
echo "========================================="
echo ""

# Activate virtual environment if it exists
if [ -d ".venv" ]; then
    echo "Activating virtual environment..."
    source .venv/bin/activate
fi

# Check if dependencies are installed
python3 -c "import flask" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "❌ Dependencies not installed. Please run ./setup.sh first"
    exit 1
fi

echo "Starting Flask server..."
echo ""
echo "Access the web interface at: http://localhost:5000"
echo "ESP32 endpoint available at: http://YOUR_IP:5000/esp32"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Run the Flask app
python3 app.py

