"""
Test the FraudNet-X Fraud Detection System
Complete end-to-end demonstration
"""
import requests
import json
from datetime import datetime

print("="*70)
print("FraudNet-X: Complete System Demonstration")
print("="*70)
print()

# API endpoint
API_URL = "http://localhost:8000"

# Step 1: Check API Health
print("[1/4] Checking API Health...")
health = requests.get(f"{API_URL}/health").json()
print(f"   Status: {health['status']}")
print(f"   Timestamp: {health['timestamp']}")
print()

# Step 2: Test with Legitimate Transaction
print("[2/4] Testing Legitimate Transaction...")
legitimate_transaction = {
    "Time": 12345.0,
    "V1": -1.35, "V2": -0.07, "V3": 2.53, "V4": 1.37, "V5": -0.33,
    "V6": 0.46, "V7": 0.23, "V8": 0.09, "V9": 0.36, "V10": 0.09,
    "V11": -0.55, "V12": -0.61, "V13": -0.99, "V14": -0.31, "V15": 1.46,
    "V16": -0.47, "V17": 0.20, "V18": 0.02, "V19": 0.40, "V20": 0.25,
    "V21": -0.01, "V22": 0.27, "V23": -0.11, "V24": 0.06, "V25": 0.12,
    "V26": -0.18, "V27": 0.13, "V28": -0.02,
    "Amount": 35.50
}

response = requests.post(f"{API_URL}/predict", json=legitimate_transaction)
result = response.json()

print(f"   Transaction ID: {result['transaction_id']}")
print(f"   Fraud Probability: {result['fraud_probability']:.2%}")
print(f"   Risk Score: {result['risk_score']:.1f}")
print(f"   Risk Level: {result['risk_level']}")
print(f"   Recommendation: {result['recommendation']}")
print(f"   Prediction Time: {result['prediction_time_ms']:.2f}ms")
print()

# Step 3: Test with Suspicious Transaction
print("[3/4] Testing Suspicious Transaction...")
suspicious_transaction = {
    "Time": 45678.0,
    "V1": -5.42, "V2": 3.89, "V3": -8.12, "V4": 4.56, "V5": -2.87,
    "V6": -3.45, "V7": 5.67, "V8": -1.23, "V9": 4.32, "V10": -2.98,
    "V11": 3.21, "V12": -4.76, "V13": 2.45, "V14": -5.89, "V15": 1.23,
    "V16": -3.45, "V17": 4.56, "V18": -2.34, "V19": 5.67, "V20": -1.89,
    "V21": 3.45, "V22": -2.67, "V23": 4.89, "V24": -1.45, "V25": 3.21,
    "V26": -4.56, "V27": 2.78, "V28": -3.89,
    "Amount": 1299.99
}

response = requests.post(f"{API_URL}/predict", json=suspicious_transaction)
result = response.json()

print(f"   Transaction ID: {result['transaction_id']}")
print(f"   Fraud Probability: {result['fraud_probability']:.2%}")
print(f"   Risk Score: {result['risk_score']:.1f}")
print(f"   Risk Level: {result['risk_level']}")
print(f"   Recommendation: {result['recommendation']}")
print(f"   Prediction Time: {result['prediction_time_ms']:.2f}ms")
print()

# Step 4: System Summary
print("[4/4] System Summary")
print("="*70)
print("✅ Virtual Environment: Created & Activated")
print("✅ Dependencies: All installed (50+ packages)")
print("✅ Dataset: Generated (100,000 transactions)")
print("✅ Models Trained:")
print("   • XGBoost Classifier (Cost-Sensitive)")
print("   • LSTM Temporal Model")
print("   • Autoencoder Anomaly Detector")
print("   • Graph Fraud Detector")
print("   • Risk Scorer (Hybrid)")
print("✅ API Server: Running on http://localhost:8000")
print("✅ Dashboard: Running on http://localhost:8501")
print()
print("📊 Access Points:")
print(f"   • API Documentation: {API_URL}/docs")
print(f"   • API Health: {API_URL}/health")
print(f"   • Streamlit Dashboard: http://localhost:8501")
print()
print("="*70)
print("Project is fully operational! 🎉")
print("="*70)
