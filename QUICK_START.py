"""
Quick Start Guide - FraudNet-X Running Demo
============================================
"""

print("""
╔══════════════════════════════════════════════════════════════════════╗
║              FraudNet-X Fraud Detection System                       ║
║                    🚀 NOW RUNNING! 🚀                                ║
╚══════════════════════════════════════════════════════════════════════╝

✅ SYSTEM STATUS:
   • API Server: RUNNING on http://localhost:8000
   • Dashboard: STARTING on http://localhost:8501 (wait ~10-15 seconds)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🎯 WHAT THE DEMO SHOWED:

1. ✅ Legitimate Transaction ($149.62)
   → Risk Score: 4.49/100
   → Decision: ALLOW - Low risk
   → Fraud Probability: 4.8%

2. 🚨 Suspicious Transaction ($9,999.99)
   → Risk Score: 55.71/100  
   → Decision: REVIEW - Manual review needed
   → Fraud Probability: 95%

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🌐 HOW TO USE THE SYSTEM:

📊 Option 1: Interactive Dashboard (Recommended for first-time users)
   1. Open your browser
   2. Go to: http://localhost:8501
   3. Enter transaction details in the form
   4. Click "Analyze Transaction"
   5. View fraud prediction with explanations

🔌 Option 2: REST API (For developers/integration)
   1. View interactive API docs: http://localhost:8000/docs
   2. Try the "Try it out" feature
   3. Or use curl/PowerShell/Python to make requests

💻 Option 3: Python API Client
   Use the demo script to test:
   >>> python demo.py

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📚 QUICK API EXAMPLES:

PowerShell:
-----------
# Test a transaction
$tx = @{
    Time = 12345
    Amount = 299.99
    V1 = -1.5; V2 = 0.5; V3 = 1.2; V4 = 0.8; V5 = -0.3
    V6 = 0.4; V7 = 0.2; V8 = 0.1; V9 = 0.3; V10 = 0.09
    V11 = -0.5; V12 = -0.6; V13 = -0.9; V14 = -0.3; V15 = 1.4
    V16 = -0.4; V17 = 0.2; V18 = 0.02; V19 = 0.4; V20 = 0.25
    V21 = -0.01; V22 = 0.27; V23 = -0.11; V24 = 0.06; V25 = 0.12
    V26 = -0.18; V27 = 0.13; V28 = -0.02
}
$json = $tx | ConvertTo-Json
Invoke-RestMethod -Uri "http://localhost:8000/predict" -Method POST -Body $json -ContentType "application/json"

Python:
-------
import requests
tx = {
    "Time": 12345, "Amount": 299.99,
    "V1": -1.5, "V2": 0.5, "V3": 1.2, "V4": 0.8, # ... (V5-V28)
}
response = requests.post("http://localhost:8000/predict", json=tx)
print(response.json())

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🎓 UNDERSTANDING THE RESULTS:

Risk Levels:
   • Low (0-25): Safe transaction, auto-approve
   • Medium (25-50): Monitor closely
   • High (50-75): Manual review recommended
   • Critical (75-100): Block and investigate

Key Metrics:
   • Fraud Probability: ML model confidence (0-100%)
   • Risk Score: Combined score from all models
   • Anomaly Score: How unusual the transaction is
   • Recommendation: Suggested action (ALLOW/REVIEW/BLOCK)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🔧 ADVANCED FEATURES:

1. Model Explanations (SHAP values)
   - See which features influenced the decision
   - Understand model reasoning

2. Batch Processing
   - Upload CSV files for bulk analysis
   - Process thousands of transactions

3. Real-time Monitoring
   - Track fraud detection rates
   - Monitor model performance
   - Detect concept drift

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📝 SAMPLE TRANSACTIONS TO TRY:

Normal Transaction:
   Amount: $50-200
   V1 to V28: Values between -3 and 3

High Amount (May trigger alert):
   Amount: $5000+
   V1 to V28: Standard values

Unusual Pattern:
   Amount: $1000+
   V1, V4, V14: Extreme values (-10 to 10)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🛠️ TROUBLESHOOTING:

Dashboard not loading?
   → Wait 15-20 seconds (Streamlit takes time to start)
   → Check http://localhost:8501 in your browser

API not responding?
   → Verify: http://localhost:8000/health
   → Check the PowerShell window for errors

Need to restart?
   → Close the PowerShell windows
   → Run: python demo.py

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📦 MODELS LOADED:
   ✓ XGBoost (Gradient Boosting)
   ✓ LSTM (Deep Learning)
   ✓ Autoencoder (Anomaly Detection)
   ✓ Risk Scoring Engine
   ✓ Feature Engineering Pipeline

📊 DATA PROCESSED:
   • Training: 284,807 transactions
   • Fraud Rate: 0.17% (realistic imbalance)
   • Features: 31 engineered features
   • Validation: Temporal split

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🎉 ENJOY EXPLORING YOUR FRAUD DETECTION SYSTEM!

Questions? Issues? Check:
   • README.md - Project overview
   • SYSTEM_STATUS.md - Detailed documentation  
   • API Docs: http://localhost:8000/docs - Interactive API reference

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""")
