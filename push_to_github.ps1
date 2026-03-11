# ===================================================
# GitHub Push Script for FraudNet-X
# ===================================================
#
# BEFORE RUNNING:
# 1. Create a new repository on GitHub
# 2. Copy your repository URL
# 3. Replace YOUR_USERNAME, YOUR_NAME, and YOUR_EMAIL below
#
# ===================================================

# Navigate to project directory
cd "d:\credit card\fraudnet-x"

# Initialize git
git init

# Configure git (replace with your details)
git config user.name "YOUR_NAME"
git config user.email "YOUR_EMAIL@example.com"

# Add all files
git add .

# Check what will be committed
Write-Host "`n📦 Files to be committed:" -ForegroundColor Cyan
git status

# Create initial commit
git commit -m "Initial commit: FraudNet-X Credit Card Fraud Detection System

Features:
- XGBoost, LSTM, and Autoencoder models
- FastAPI REST API backend
- Streamlit dashboard
- Modern responsive frontend (HTML/CSS/JS)
- SHAP explainability
- Drift detection
- Risk scoring engine
- Comprehensive documentation"

# Add remote (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/fraudnet-x.git

# Push to GitHub
git branch -M main
git push -u origin main

Write-Host "`n✅ Successfully pushed to GitHub!" -ForegroundColor Green
Write-Host "📌 View your repository at: https://github.com/YOUR_USERNAME/fraudnet-x" -ForegroundColor Yellow
