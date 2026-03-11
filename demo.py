"""
Demo: Test FraudNet-X Fraud Detection System
---------------------------------------------
This script demonstrates the fraud detection API
"""
import requests
import json
from datetime import datetime

API_URL = "http://localhost:8000"

print("="*70)
print("FraudNet-X Fraud Detection System - Live Demo")
print("="*70)

# Test 1: Check API Health
print("\n[1] Testing API Health...")
try:
    response = requests.get(f"{API_URL}/health")
    health = response.json()
    print(f"✅ API Status: {health.get('status', 'Unknown')}")
    print(f"   Uptime: {health.get('uptime_seconds', 0):.2f} seconds")
except Exception as e:
    print(f"❌ Error: {e}")
    exit(1)

# Test 2: Get System Info
print("\n[2] Getting System Information...")
try:
    response = requests.get(f"{API_URL}/")
    info = response.json()
    print(f"✅ System: {info.get('message', 'N/A')}")
    print(f"   Version: {info.get('version', 'N/A')}")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 3: Sample Legitimate Transaction
print("\n[3] Testing LEGITIMATE Transaction...")
legitimate_tx = {
    "Time": 12345,
    "V1": -1.359807, "V2": -0.072781, "V3": 2.536347, "V4": 1.378155,
    "V5": -0.338321, "V6": 0.462388, "V7": 0.239599, "V8": 0.098698,
    "V9": 0.363787, "V10": 0.090794, "V11": -0.551600, "V12": -0.617801,
    "V13": -0.991390, "V14": -0.311169, "V15": 1.468177, "V16": -0.470401,
    "V17": 0.207971, "V18": 0.025791, "V19": 0.403993, "V20": 0.251412,
    "V21": -0.018307, "V22": 0.277838, "V23": -0.110474, "V24": 0.066928,
    "V25": 0.128539, "V26": -0.189115, "V27": 0.133558, "V28": -0.021053,
    "Amount": 149.62
}

try:
    response = requests.post(f"{API_URL}/predict", json=legitimate_tx)
    result = response.json()
    
    print(f"✅ Transaction ID: {result['transaction_id']}")
    print(f"   Amount: ${legitimate_tx['Amount']:.2f}")
    print(f"   Fraud Probability: {result['fraud_probability']*100:.2f}%")
    print(f"   Risk Score: {result['risk_score']:.2f}/100")
    print(f"   Risk Level: {result['risk_level']}")
    print(f"   Recommendation: {result['recommendation']}")
    print(f"   Prediction Time: {result['prediction_time_ms']:.2f} ms")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 4: Suspicious Transaction (High Amount)
print("\n[4] Testing SUSPICIOUS Transaction (High Amount)...")
suspicious_tx = legitimate_tx.copy()
suspicious_tx["Amount"] = 9999.99  # Very high amount
suspicious_tx["V1"] = -5.5  # Unusual V1 value
suspicious_tx["V4"] = 8.2   # Unusual V4 value

try:
    response = requests.post(f"{API_URL}/predict", json=suspicious_tx)
    result = response.json()
    
    print(f"✅ Transaction ID: {result['transaction_id']}")
    print(f"   Amount: ${suspicious_tx['Amount']:.2f}")
    print(f"   Fraud Probability: {result['fraud_probability']*100:.2f}%")
    print(f"   Risk Score: {result['risk_score']:.2f}/100")
    print(f"   Risk Level: {result['risk_level']}")
    print(f"   Recommendation: {result['recommendation']}")
    print(f"   Prediction Time: {result['prediction_time_ms']:.2f} ms")
except Exception as e:
    print(f"❌ Error: {e}")

# Test 5: Get System Statistics
print("\n[5] Getting System Statistics...")
try:
    response = requests.get(f"{API_URL}/stats")
    stats = response.json()
    
    print(f"✅ Total Predictions: {stats.get('total_predictions', 0)}")
    print(f"   Fraud Detected: {stats.get('fraud_detected', 0)}")
    print(f"   Average Response Time: {stats.get('avg_response_time_ms', 0):.2f} ms")
except Exception as e:
    print(f"❌ Error: {e}")

print("\n" + "="*70)
print("Demo Complete! 🎉")
print("="*70)
print("\n📊 Next Steps:")
print("  1. Open Dashboard: http://localhost:8501")
print("  2. View API Docs: http://localhost:8000/docs")
print("  3. Try your own transactions using the dashboard or API")
print("="*70)
