"""
Data Download Utility
---------------------
Downloads three Credit Card Fraud datasets from Kaggle:
1. Credit Card Fraud Detection Dataset 2023
2. ULB Credit Card Fraud Dataset
3. IEEE-CIS Fraud Detection Dataset

Usage:
    python download_data.py [--all | --dataset1 | --dataset2 | --dataset3]

Prerequisites:
    - Kaggle account
    - Kaggle API token (kaggle.json) configured
    - Install kaggle: pip install kaggle
"""

import os
import sys
import zipfile
import subprocess
import argparse
from pathlib import Path


# Dataset configurations
DATASETS = {
    "dataset1": {
        "name": "Credit Card Fraud Detection 2023",
        "slug": "nelgiriyewithana/credit-card-fraud-detection-dataset-2023",
        "output_dir": "data/dataset_2023",
        "expected_files": ["creditcard_2023.csv"]
    },
    "dataset2": {
        "name": "ULB Credit Card Fraud",
        "slug": "mlg-ulb/creditcardfraud",
        "output_dir": "data/dataset_ulb",
        "expected_files": ["creditcard.csv"]
    },
    "dataset3": {
        "name": "IEEE-CIS Fraud Detection",
        "slug": "c/ieee-fraud-detection",
        "output_dir": "data/dataset_ieee",
        "expected_files": ["train_transaction.csv", "train_identity.csv", "test_transaction.csv", "test_identity.csv"],
        "is_competition": True
    }
}


def check_kaggle_setup():
    """Check if Kaggle CLI is set up."""
    try:
        import kaggle
        print("✅ Kaggle package found")
        return True
    except ImportError:
        print("❌ Kaggle package not installed")
        print("   Install with: pip install kaggle")
        return False


def check_kaggle_credentials():
    """Check if Kaggle credentials are configured."""
    kaggle_dir = Path.home() / '.kaggle'
    kaggle_json = kaggle_dir / 'kaggle.json'
    
    if kaggle_json.exists():
        print("✅ Kaggle credentials found")
        return True
    else:
        print("❌ Kaggle credentials not found")
        print("\n   Setup instructions:")
        print("   1. Go to https://www.kaggle.com/account")
        print("   2. Click 'Create New API Token'")
        print("   3. Download kaggle.json")
        print(f"   4. Place it at: {kaggle_json}")
        if os.name == 'nt':  # Windows
            print(f"   5. Windows users: Ensure the path is {kaggle_json}")
        else:
            print(f"   5. Set permissions: chmod 600 {kaggle_json}")
        return False


def download_dataset(dataset_key):
    """Download a specific dataset."""
    config = DATASETS[dataset_key]
    print("\n" + "="*70)
    print(f"Downloading: {config['name']}")
    print("="*70)
    
    # Create data directories
    data_dir = Path(config['output_dir'])
    data_dir.mkdir(parents=True, exist_ok=True)
    
    # Check if dataset already exists
    existing_files = [data_dir / f for f in config['expected_files']]
    if any(f.exists() for f in existing_files):
        print(f"\n⚠️  Some dataset files already exist in: {data_dir}")
        response = input("   Do you want to re-download? (y/n): ")
        if response.lower() != 'y':
            print("   Skipping download.")
            return True
    
    try:
        # Download dataset
        print(f"\n📥 Downloading {config['name']}...")
        print("   This may take several minutes depending on dataset size...")
        
        if config.get("is_competition", False):
            # Competition dataset
            cmd = ["kaggle", "competitions", "download", "-c", config['slug'].replace("c/", ""), "-p", str(data_dir)]
        else:
            # Regular dataset
            cmd = ["kaggle", "datasets", "download", "-d", config['slug'], "-p", str(data_dir)]
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            print(f"❌ Download failed: {result.stderr}")
            if "403" in result.stderr or "Forbidden" in result.stderr:
                print("\n   Note: You may need to accept the competition rules first:")
                print(f"   Visit: https://www.kaggle.com/{config['slug']}")
            return False
        
        print("✅ Download complete")
        
        # Unzip all zip files in the directory
        print("\n📦 Extracting dataset...")
        zip_files = list(data_dir.glob("*.zip"))
        if zip_files:
            for zip_path in zip_files:
                print(f"   Extracting: {zip_path.name}")
                with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                    zip_ref.extractall(data_dir)
                # Remove zip file
                zip_path.unlink()
            print("✅ Extraction complete")
            print("✅ Cleaned up zip files")
        
        # Verify extraction
        verified_files = [f for f in existing_files if f.exists()]
        csv_files = list(data_dir.glob("*.csv"))
        
        if csv_files:
            print(f"\n✅ Dataset ready in: {data_dir}")
            print(f"   Found {len(csv_files)} CSV file(s):")
            total_size = 0
            for csv_file in csv_files:
                file_size = csv_file.stat().st_size / (1024 * 1024)  # MB
                total_size += file_size
                print(f"   - {csv_file.name} ({file_size:.2f} MB)")
            print(f"   Total size: {total_size:.2f} MB")
            
            # Quick check on the first CSV
            try:
                import pandas as pd
                first_csv = csv_files[0]
                df = pd.read_csv(first_csv, nrows=5)
                print(f"\n   Preview of {first_csv.name}:")
                print(f"   Columns ({len(df.columns)}): {', '.join(df.columns[:10])}")
                if len(df.columns) > 10:
                    print(f"   ... and {len(df.columns) - 10} more")
            except Exception as e:
                print(f"   (Could not preview: {e})")
            
            return True
        else:
            print("⚠️  Warning: No CSV files found after extraction")
            print(f"   Files in directory: {list(data_dir.glob('*'))}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Main function."""
    parser = argparse.ArgumentParser(
        description='Download Credit Card Fraud Detection Datasets from Kaggle'
    )
    parser.add_argument(
        '--all', 
        action='store_true',
        help='Download all three datasets'
    )
    parser.add_argument(
        '--dataset1', 
        action='store_true',
        help='Download Credit Card Fraud Detection 2023 dataset'
    )
    parser.add_argument(
        '--dataset2', 
        action='store_true',
        help='Download ULB Credit Card Fraud dataset'
    )
    parser.add_argument(
        '--dataset3', 
        action='store_true',
        help='Download IEEE-CIS Fraud Detection dataset'
    )
    
    args = parser.parse_args()
    
    print("="*70)
    print("FraudNet-X: Multi-Dataset Download Utility")
    print("="*70)
    
    # If no specific dataset selected, default to --all
    if not (args.all or args.dataset1 or args.dataset2 or args.dataset3):
        args.all = True
    
    # Check prerequisites
    print("\nChecking prerequisites...")
    
    if not check_kaggle_setup():
        print("\n❌ Setup failed. Please install Kaggle CLI.")
        print("   Run: pip install kaggle")
        sys.exit(1)
    
    if not check_kaggle_credentials():
        print("\n❌ Setup failed. Please configure Kaggle credentials.")
        sys.exit(1)
    
    # Determine which datasets to download
    datasets_to_download = []
    if args.all:
        datasets_to_download = ["dataset1", "dataset2", "dataset3"]
        print("\n📦 Downloading all three datasets...")
    else:
        if args.dataset1:
            datasets_to_download.append("dataset1")
        if args.dataset2:
            datasets_to_download.append("dataset2")
        if args.dataset3:
            datasets_to_download.append("dataset3")
    
    # Download datasets
    success_count = 0
    failed_datasets = []
    
    for dataset_key in datasets_to_download:
        if download_dataset(dataset_key):
            success_count += 1
        else:
            failed_datasets.append(DATASETS[dataset_key]['name'])
    
    # Summary
    print("\n" + "="*70)
    if success_count == len(datasets_to_download):
        print("✅ SUCCESS! All datasets downloaded successfully!")
    else:
        print(f"⚠️  PARTIAL SUCCESS: {success_count}/{len(datasets_to_download)} datasets downloaded")
        if failed_datasets:
            print("\nFailed datasets:")
            for name in failed_datasets:
                print(f"  ❌ {name}")
    print("="*70)
    
    if success_count > 0:
        print("\nDataset locations:")
        for dataset_key in datasets_to_download:
            config = DATASETS[dataset_key]
            print(f"  📂 {config['name']}: {config['output_dir']}/")
        
        print("\nNext steps:")
        print("  1. Explore datasets with Jupyter notebooks")
        print("  2. Train models: python src/utils/train.py")
        print("  3. Start API: cd api && python main.py")
        print("  4. Launch dashboard: cd dashboard && streamlit run app.py")
        print("="*70)
    
    if failed_datasets:
        print("\n⚠️  Some downloads failed. Manual download links:")
        for dataset_key in datasets_to_download:
            if DATASETS[dataset_key]['name'] in failed_datasets:
                config = DATASETS[dataset_key]
                print(f"  - https://www.kaggle.com/{config['slug']}")
        sys.exit(1)


if __name__ == "__main__":
    main()


if __name__ == "__main__":
    main()
