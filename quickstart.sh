#!/bin/bash
# Quick Start Script for FraudNet-X (Linux/macOS)
# This script sets up and runs FraudNet-X

echo "============================================================"
echo "FraudNet-X: Quick Start Script"
echo "============================================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python not found. Please install Python 3.10+"
    exit 1
fi

echo "[1/6] Checking Python installation..."
python3 --version
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "[2/6] Creating virtual environment..."
    python3 -m venv venv
else
    echo "[2/6] Virtual environment already exists."
fi
echo ""

# Activate virtual environment
echo "[3/6] Activating virtual environment..."
source venv/bin/activate
echo ""

# Install dependencies
echo "[4/6] Installing dependencies..."
pip install --upgrade pip --quiet
pip install -r requirements.txt --quiet
echo "Dependencies installed."
echo ""

# Check if data exists
if [ ! -f "data/creditcard.csv" ]; then
    echo "[5/6] Dataset not found. Please download it first."
    echo ""
    echo "Options:"
    echo "  1. Run: python download_data.py"
    echo "  2. Manual download from: https://www.kaggle.com/mlg-ulb/creditcardfraud"
    echo ""
    exit 1
else
    echo "[5/6] Dataset found."
fi
echo ""

# Check if models exist
if [ ! -f "models/xgboost_model.pkl" ]; then
    echo "[6/6] Models not found. Training models..."
    echo "This will take 15-30 minutes..."
    echo ""
    python src/utils/train.py --data_path data/creditcard.csv --output_dir models
else
    echo "[6/6] Models already trained."
fi
echo ""

echo "============================================================"
echo "Setup Complete!"
echo "============================================================"
echo ""
echo "Choose an option:"
echo "  1. Start API Server"
echo "  2. Launch Dashboard"
echo "  3. Run Tests"
echo "  4. Exit"
echo ""

read -p "Enter choice (1-4): " choice

case $choice in
    1)
        echo ""
        echo "Starting API Server..."
        cd api
        python main.py
        ;;
    2)
        echo ""
        echo "Launching Dashboard..."
        cd dashboard
        streamlit run app.py
        ;;
    3)
        echo ""
        echo "Running Tests..."
        pytest tests/ -v
        ;;
    *)
        echo ""
        echo "Exiting..."
        ;;
esac
