"""
Data Exploration Script
-----------------------
Analyzes the downloaded credit card fraud datasets
"""
import pandas as pd
import numpy as np
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

def explore_dataset(filepath, dataset_name):
    """Explore a single dataset"""
    print("\n" + "="*70)
    print(f"Dataset: {dataset_name}")
    print("="*70)
    
    # Load data
    print(f"\n📂 Loading {filepath}...")
    df = pd.read_csv(filepath)
    
    # Basic info
    print(f"\n📊 Basic Statistics:")
    print(f"   Total records: {len(df):,}")
    print(f"   Total features: {len(df.columns)}")
    print(f"   Memory usage: {df.memory_usage(deep=True).sum() / (1024**2):.2f} MB")
    
    # Column info
    print(f"\n📋 Columns ({len(df.columns)}):")
    print(f"   {list(df.columns[:10])}")
    if len(df.columns) > 10:
        print(f"   ... and {len(df.columns) - 10} more")
    
    # Data types
    print(f"\n🔢 Data Types:")
    dtype_counts = df.dtypes.value_counts()
    for dtype, count in dtype_counts.items():
        print(f"   {dtype}: {count} columns")
    
    # Missing values
    missing = df.isnull().sum()
    if missing.sum() > 0:
        print(f"\n⚠️  Missing Values:")
        missing_cols = missing[missing > 0]
        for col, count in missing_cols.items():
            pct = (count / len(df)) * 100
            print(f"   {col}: {count} ({pct:.2f}%)")
    else:
        print(f"\n✅ No missing values")
    
    # Look for fraud indicator
    fraud_cols = [col for col in df.columns if 'fraud' in col.lower() or 'class' in col.lower()]
    
    if fraud_cols:
        fraud_col = fraud_cols[0]
        print(f"\n🎯 Fraud Distribution (column: '{fraud_col}'):")
        fraud_counts = df[fraud_col].value_counts()
        for val, count in fraud_counts.items():
            pct = (count / len(df)) * 100
            label = "Fraud" if val == 1 else "Legitimate"
            print(f"   {label} ({val}): {count:,} ({pct:.2f}%)")
        
        # Calculate imbalance ratio
        if len(fraud_counts) == 2:
            majority = fraud_counts.max()
            minority = fraud_counts.min()
            ratio = majority / minority
            print(f"   Imbalance ratio: 1:{ratio:.2f}")
    
    # Numeric statistics
    print(f"\n📈 Numeric Features Summary:")
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    print(f"   Number of numeric features: {len(numeric_cols)}")
    
    if len(numeric_cols) > 0:
        # Show stats for first few numeric columns
        sample_cols = numeric_cols[:5]
        print(f"\n   Sample statistics (first 5 numeric features):")
        stats = df[sample_cols].describe()
        print(stats.to_string())
    
    # Show data sample
    print(f"\n🔍 Data Sample (first 3 rows):")
    print(df.head(3).to_string())
    
    return df


def main():
    """Main exploration function"""
    print("="*70)
    print("FraudNet-X: Dataset Exploration")
    print("="*70)
    
    data_dir = Path("data")
    
    # Dataset 1: ULB
    ulb_path = data_dir / "creditcard_ulb.csv"
    if ulb_path.exists():
        df_ulb = explore_dataset(ulb_path, "ULB Credit Card Fraud (2013)")
    else:
        print(f"\n⚠️  Dataset not found: {ulb_path}")
    
    # Dataset 2: 2023
    dataset_2023_path = data_dir / "creditcard_2023.csv"
    if dataset_2023_path.exists():
        df_2023 = explore_dataset(dataset_2023_path, "Credit Card Fraud 2023")
    else:
        print(f"\n⚠️  Dataset not found: {dataset_2023_path}")
    
    # Comparison
    print("\n" + "="*70)
    print("📊 Dataset Comparison Summary")
    print("="*70)
    
    if ulb_path.exists() and dataset_2023_path.exists():
        df_ulb = pd.read_csv(ulb_path)
        df_2023 = pd.read_csv(dataset_2023_path)
        
        print(f"\n{'Metric':<30} {'ULB (2013)':<20} {'2023 Dataset':<20}")
        print("-"*70)
        print(f"{'Records':<30} {len(df_ulb):>19,} {len(df_2023):>19,}")
        print(f"{'Features':<30} {len(df_ulb.columns):>19,} {len(df_2023.columns):>19,}")
        print(f"{'Memory (MB)':<30} {df_ulb.memory_usage(deep=True).sum()/(1024**2):>19.2f} {df_2023.memory_usage(deep=True).sum()/(1024**2):>19.2f}")
        
        # Fraud rates
        fraud_col_ulb = [col for col in df_ulb.columns if 'class' in col.lower()]
        fraud_col_2023 = [col for col in df_2023.columns if 'class' in col.lower()]
        
        if fraud_col_ulb and fraud_col_2023:
            fraud_rate_ulb = (df_ulb[fraud_col_ulb[0]].sum() / len(df_ulb)) * 100
            fraud_rate_2023 = (df_2023[fraud_col_2023[0]].sum() / len(df_2023)) * 100
            print(f"{'Fraud Rate (%)':<30} {fraud_rate_ulb:>19.4f} {fraud_rate_2023:>19.4f}")
    
    print("\n" + "="*70)
    print("✅ Exploration Complete!")
    print("="*70)
    
    print("\n🚀 Next Steps:")
    print("  1. Review the data characteristics above")
    print("  2. Decide on preprocessing strategy")
    print("  3. Choose models to train:")
    print("     - XGBoost (gradient boosting)")
    print("     - LSTM (sequential patterns)")
    print("     - Autoencoder (anomaly detection)")
    print("  4. Run: python src/utils/train.py --data_path data/creditcard_ulb.csv")
    print("  5. Start API: python api/main.py")
    print("  6. Launch dashboard: streamlit run dashboard/app.py")
    print("="*70)


if __name__ == "__main__":
    main()
