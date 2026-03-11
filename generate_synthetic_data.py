"""
Generate Synthetic Credit Card Fraud Dataset
Matches the structure of the ULB Credit Card Fraud dataset for testing/demo purposes
"""
import numpy as np
import pandas as pd
from pathlib import Path

np.random.seed(42)

def generate_synthetic_dataset(n_samples=284807, fraud_ratio=0.00172):
    """
    Generate synthetic credit card transactions matching ULB dataset format.
    
    Original dataset has:
    - Time: seconds elapsed
    - V1-V28: PCA components (normalized)
    - Amount: transaction amount
    - Class: 0=legitimate, 1=fraud
    """
    print(f"Generating {n_samples:,} synthetic transactions...")
    
    n_fraud = int(n_samples * fraud_ratio)
    n_legit = n_samples - n_fraud
    
    print(f"  - Legitimate: {n_legit:,} ({(1-fraud_ratio)*100:.2f}%)")
    print(f"  - Fraudulent: {n_fraud:,} ({fraud_ratio*100:.3f}%)")
    
    # Time: cumulative seconds over ~2 days
    time = np.sort(np.random.uniform(0, 172792, n_samples))
    
    # Generate V1-V28 (PCA components)
    # Legitimate transactions: centered around 0 with small variance
    # Fraudulent transactions: more extreme values
    
    v_features_legit = np.random.randn(n_legit, 28) * np.random.uniform(1, 3, 28)
    v_features_fraud = np.random.randn(n_fraud, 28) * np.random.uniform(2, 6, 28)
    
    # Add distinguishing patterns for fraud (some components have different means)
    fraud_patterns = [0, 2, 4, 9, 10, 11, 12, 14, 16, 17, 18]
    for idx in fraud_patterns:
        v_features_fraud[:, idx] += np.random.uniform(-3, 3)
    
    # Combine and shuffle
    v_features = np.vstack([v_features_legit, v_features_fraud])
    
    # Amount: log-normal distribution
    # Legitimate: typical amounts
    # Fraud: tends to be higher or very specific amounts
    amount_legit = np.random.lognormal(3.5, 1.5, n_legit)
    amount_fraud = np.concatenate([
        np.random.lognormal(4.5, 1.2, n_fraud // 2),  # Higher amounts
        np.random.choice([99.99, 199.99, 299.99, 499.99, 999.99], n_fraud - n_fraud // 2)
    ])
    
    amount = np.concatenate([amount_legit, amount_fraud])
    amount = np.clip(amount, 0.01, 25000)
    
    # Class labels
    labels = np.array([0] * n_legit + [1] * n_fraud)
    
    # Create DataFrame
    data = pd.DataFrame()
    data['Time'] = time
    
    for i in range(28):
        data[f'V{i+1}'] = v_features[:, i]
    
    data['Amount'] = amount
    data['Class'] = labels
    
    # Shuffle while maintaining temporal patterns somewhat
    indices = np.arange(n_samples)
    np.random.shuffle(indices)
    data = data.iloc[indices].reset_index(drop=True)
    
    # Re-sort by time to maintain temporal order
    data = data.sort_values('Time').reset_index(drop=True)
    
    return data


def main():
    print("="*70)
    print("Synthetic Credit Card Fraud Dataset Generator")
    print("="*70)
    print()
    
    # Create output directory
    output_dir = Path("data")
    output_dir.mkdir(exist_ok=True)
    
    # Generate dataset
    df = generate_synthetic_dataset(n_samples=100000, fraud_ratio=0.002)
    
    # Save to CSV
    output_path = output_dir / "creditcard.csv"
    print(f"\nSaving to: {output_path}")
    df.to_csv(output_path, index=False)
    
    # Display statistics
    print("\n" + "="*70)
    print("Dataset Statistics")
    print("="*70)
    print(f"Total transactions: {len(df):,}")
    print(f"Features: {len(df.columns)}")
    print(f"Columns: {', '.join(df.columns.tolist())}")
    print(f"\nClass Distribution:")
    print(df['Class'].value_counts().sort_index())
    print(f"\nAmount Statistics:")
    print(df['Amount'].describe())
    print(f"\nFile size: {output_path.stat().st_size / (1024*1024):.2f} MB")
    print("\n✅ Synthetic dataset created successfully!")
    print(f"   Location: {output_path.absolute()}")
    print("\nNote: This is synthetic data for testing purposes.")
    print("For production use, download the real dataset from Kaggle.")
    

if __name__ == "__main__":
    main()
