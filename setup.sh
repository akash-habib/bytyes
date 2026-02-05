#!/bin/bash

# Development setup script for Unix/Linux/Mac

echo "Setting up AI Storybook development environment..."

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env and add your GEMINI_API_KEY"
fi

# Create necessary directories
echo "Creating directories..."
mkdir -p storage/pdfs storage/temp logs

echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env and add your GEMINI_API_KEY"
echo "2. Run: source venv/bin/activate"
echo "3. Run: python -m uvicorn app.main:app --reload"
echo "4. Visit: http://localhost:8000/docs"
