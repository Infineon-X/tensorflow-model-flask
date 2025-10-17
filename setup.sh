#!/bin/bash

# ESP32 Face Recognition System - Setup Script

echo "========================================="
echo "ESP32 Face Recognition System - Setup"
echo "========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1)
if [ $? -eq 0 ]; then
    echo "✓ Found: $python_version"
else
    echo "❌ Python 3 not found. Please install Python 3.8 or higher."
    exit 1
fi

# Create directories
echo ""
echo "Creating directories..."
mkdir -p images/received
mkdir -p images/processed
echo "✓ Directories created"

# Check for virtual environment
echo ""
echo "Setting up Python environment..."
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
source .venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip > /dev/null 2>&1

# Install requirements
echo ""
echo "Installing dependencies..."
echo "This may take a few minutes..."
pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✓ Dependencies installed successfully"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi

# Check for model
echo ""
echo "Checking for TensorFlow model..."
if [ -f "my_model/model.json" ]; then
    echo "✓ Model found"
else
    echo "⚠️  Warning: Model not found in my_model/"
    echo "   Please add your TensorFlow model to the my_model/ directory"
    echo "   You can create one at: https://teachablemachine.withgoogle.com/"
fi

# Make scripts executable
chmod +x test_system.py
chmod +x setup.sh
chmod +x run.sh

echo ""
echo "========================================="
echo "Setup Complete!"
echo "========================================="
echo ""
echo "Next steps:"
echo "1. Add your TensorFlow model to my_model/ (if not done)"
echo "2. Run: ./run.sh"
echo "3. Open http://localhost:5000 in your browser"
echo ""
echo "To test the system: python test_system.py"
echo ""

