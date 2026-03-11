"""
Download datasets using kagglehub
This is a simpler alternative to the Kaggle CLI
"""
import kagglehub
import os
from pathlib import Path

print("="*70)
print("Downloading Credit Card Fraud Detection Datasets using kagglehub")
print("="*70)

# Dataset 1: ULB Credit Card Fraud
print("\n[1/2] Downloading ULB Credit Card Fraud dataset...")
try:
    path1 = kagglehub.dataset_download("mlg-ulb/creditcardfraud")
    print(f"✅ Dataset 1 downloaded successfully!")
    print(f"   Path: {path1}")
    
    # List files
    if os.path.exists(path1):
        files = list(Path(path1).glob("*.csv"))
        print(f"   Files: {[f.name for f in files]}")
        for f in files:
            size_mb = f.stat().st_size / (1024 * 1024)
            print(f"   - {f.name} ({size_mb:.2f} MB)")
except Exception as e:
    print(f"❌ Error downloading dataset 1: {e}")

print("\n" + "-"*70)

# Dataset 2: Credit Card Fraud Detection 2023
print("\n[2/2] Downloading Credit Card Fraud Detection 2023 dataset...")
try:
    path2 = kagglehub.dataset_download("nelgiriyewithana/credit-card-fraud-detection-dataset-2023")
    print(f"✅ Dataset 2 downloaded successfully!")
    print(f"   Path: {path2}")
    
    # List files
    if os.path.exists(path2):
        files = list(Path(path2).glob("*.csv"))
        print(f"   Files: {[f.name for f in files]}")
        for f in files:
            size_mb = f.stat().st_size / (1024 * 1024)
            print(f"   - {f.name} ({size_mb:.2f} MB)")
except Exception as e:
    print(f"❌ Error downloading dataset 2: {e}")

print("\n" + "="*70)
print("✅ Download process complete!")
print("="*70)

print("\nDatasets are cached by kagglehub in:")
print(f"  {os.path.join(os.path.expanduser('~'), '.cache', 'kagglehub')}")

print("\nNext steps:")
print("  1. Copy datasets to the project data/ folder if needed")
print("  2. Explore the data with notebooks or scripts")
print("  3. Train models using the downloaded data")
print("="*70)
