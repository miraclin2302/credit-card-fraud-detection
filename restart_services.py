"""
Restart FraudNet-X Services
-----------------------------
Cleanly restarts API and Dashboard
"""
import subprocess
import sys
import time
import os
from pathlib import Path

print("="*70)
print("Restarting FraudNet-X Services")
print("="*70)

# Kill existing Python processes on ports 8000 and 8501
print("\n1. Stopping existing services...")
try:
    os.system('taskkill /F /IM python.exe 2>nul')
    time.sleep(2)
    print("✓ Stopped existing processes")
except:
    print("⚠ No processes to stop")

# Get paths
venv_python = Path(r"d:\credit card\venv\Scripts\python.exe")
api_script = Path(r"d:\credit card\fraudnet-x\api\main.py")
dashboard_script = Path(r"d:\credit card\fraudnet-x\dashboard\app.py")

# Start API
print("\n2. Starting API server...")
api_process = subprocess.Popen(
    [str(venv_python), str(api_script)],
    cwd=str(api_script.parent),
    creationflags=subprocess.CREATE_NEW_CONSOLE
)
print(f"✓ API started (PID: {api_process.pid})")

# Wait for API to initialize
print("   Waiting for API to load models (10 seconds)...")
time.sleep(10)

# Start Dashboard
print("\n3. Starting Dashboard...")
dashboard_process = subprocess.Popen(
    [str(venv_python), "-m", "streamlit", "run", str(dashboard_script)],
    cwd=str(dashboard_script.parent),
    creationflags=subprocess.CREATE_NEW_CONSOLE
)
print(f"✓ Dashboard started (PID: {dashboard_process.pid})")

print("\n" + "="*70)
print("✅ Services Started Successfully!")
print("="*70)
print("\n🌐 Access Points:")
print("   📊 Dashboard: http://localhost:8501")
print("   🔌 API: http://localhost:8000")
print("   📚 API Docs: http://localhost:8000/docs")
print("\n" + "="*70)

# Wait a bit then test
time.sleep(5)

print("\n🧪 Testing API...")
import requests
try:
    health = requests.get("http://localhost:8000/health", timeout=5).json()
    print(f"   Status: {health['status']}")
    print(f"   Models Loaded: {health['models_loaded']}")
    
    if health['models_loaded']:
        print("\n✅ All systems operational!")
    else:
        print("\n⚠️  API is running but models may not be loaded yet.")
        print("   Check the API console window for details.")
except Exception as e:
    print(f"   ⚠️  Could not connect to API: {e}")
    print("   The API may still be starting up. Give it 10-15 seconds.")

print("\n" + "="*70)
