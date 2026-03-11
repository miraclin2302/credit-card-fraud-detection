"""
Batch Testing Demo - Process Multiple Transactions
"""
import requests
import pandas as pd
from datetime import datetime
import time

API_URL = "http://localhost:8000"

print("="*70)
print("FraudNet-X - Batch Processing Demo")
print("="*70)

# Create sample transactions with different risk profiles
transactions = [
    {
        "name": "Small Purchase - Grocery Store",
        "Amount": 45.23,
        "V1": -1.2, "V2": 0.3, "V3": 1.1, "V4": 0.5,
        "Time": 1000
    },
    {
        "name": "Medium Purchase - Electronics", 
        "Amount": 599.99,
        "V1": -0.8, "V2": 0.6, "V3": 0.9, "V4": 1.2,
        "Time": 2000
    },
    {
        "name": "Large Purchase - Jewelry",
        "Amount": 3500.00,
        "V1": -2.5, "V2": 1.8, "V3": 2.2, "V4": 1.9,
        "Time": 3000
    },
    {
        "name": "Suspicious - High Amount + Unusual Pattern",
        "Amount": 9999.99,
        "V1": -8.5, "V2": 5.2, "V3": -6.1, "V4": 7.3,
        "Time": 4000
    },
    {
        "name": "Micro Transaction - Coffee",
        "Amount": 4.50,
        "V1": -0.3, "V2": 0.1, "V3": 0.2, "V4": 0.1,
        "Time": 5000
    }
]

# Add remaining V features (V5-V28) with typical values
for tx in transactions:
    for i in range(5, 29):
        tx[f"V{i}"] = 0.0 if i % 3 == 0 else (0.5 if i % 2 == 0 else -0.5)

results = []

print(f"\n🔄 Processing {len(transactions)} transactions...\n")

for i, tx_data in enumerate(transactions, 1):
    name = tx_data.pop("name")
    
    print(f"[{i}/{len(transactions)}] Testing: {name}")
    print(f"   Amount: ${tx_data['Amount']:.2f}")
    
    try:
        start = time.time()
        response = requests.post(f"{API_URL}/predict", json=tx_data)
        elapsed = (time.time() - start) * 1000
        
        result = response.json()
        
        print(f"   ✅ Fraud Probability: {result['fraud_probability']*100:.1f}%")
        print(f"   📊 Risk Score: {result['risk_score']:.1f}/100")
        print(f"   🎯 Risk Level: {result['risk_level']}")
        print(f"   💡 Recommendation: {result['recommendation']}")
        print(f"   ⚡ Processing Time: {elapsed:.1f}ms")
        print()
        
        results.append({
            "Transaction": name,
            "Amount": tx_data['Amount'],
            "Fraud_Prob": f"{result['fraud_probability']*100:.1f}%",
            "Risk_Score": result['risk_score'],
            "Risk_Level": result['risk_level'],
            "Recommendation": result['recommendation'].split('-')[0].strip(),
            "Time_ms": f"{elapsed:.1f}"
        })
        
    except Exception as e:
        print(f"   ❌ Error: {e}\n")

# Summary
print("="*70)
print("📊 BATCH PROCESSING SUMMARY")
print("="*70)

df = pd.DataFrame(results)
print(df.to_string(index=False))

print("\n" + "="*70)
print("Statistics:")
print("="*70)
fraud_detected = sum(1 for r in results if float(r['Fraud_Prob'].rstrip('%')) > 50)
print(f"Total Transactions: {len(results)}")
print(f"High Risk Detected: {fraud_detected}")
print(f"Average Risk Score: {sum(r['Risk_Score'] for r in results)/len(results):.2f}")
print(f"Average Processing Time: {sum(float(r['Time_ms']) for r in results)/len(results):.2f}ms")

print("\n" + "="*70)
print("✅ Batch processing complete!")
print("="*70)
