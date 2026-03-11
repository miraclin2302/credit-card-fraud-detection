"""
Data Preprocessor Module
-------------------------
Handles data loading, cleaning, and preprocessing with NO DATA LEAKAGE.

Key Features:
- Stratified train-test split BEFORE any transformation
- SMOTE applied ONLY on training data
- Proper scaling fitted on training data only
- Temporal feature engineering
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, StratifiedKFold
from sklearn.preprocessing import StandardScaler
from imblearn.over_sampling import SMOTE
from typing import Tuple, Optional
import joblib
import os


class DataPreprocessor:
    """
    Leakage-free data preprocessing pipeline for credit card fraud detection.
    """
    
    def __init__(self, random_state: int = 42):
        """
        Initialize the preprocessor.
        
        Args:
            random_state: Random seed for reproducibility
        """
        self.random_state = random_state
        self.scaler_amount = StandardScaler()
        self.scaler_time = StandardScaler()
        self.feature_names = None
        self.is_fitted = False
        
    def load_data(self, filepath: str) -> pd.DataFrame:
        """
        Load credit card transaction data.
        
        Args:
            filepath: Path to CSV file
            
        Returns:
            DataFrame with transaction data
        """
        print(f"Loading data from {filepath}...")
        df = pd.read_csv(filepath)
        print(f"Loaded {len(df)} transactions")
        print(f"Fraud cases: {df['Class'].sum()} ({df['Class'].mean()*100:.2f}%)")
        return df
    
    def remove_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Remove duplicate transactions.
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame without duplicates
        """
        initial_len = len(df)
        df = df.drop_duplicates()
        removed = initial_len - len(df)
        if removed > 0:
            print(f"Removed {removed} duplicate transactions")
        return df
    
    def create_temporal_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create time-based features from the Time column.
        
        The Time column represents seconds elapsed since the first transaction.
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with additional temporal features
        """
        df = df.copy()
        
        # Convert seconds to hours
        df['Hour'] = (df['Time'] / 3600) % 24
        
        # Create cyclical features for hour (sine/cosine encoding)
        df['Hour_sin'] = np.sin(2 * np.pi * df['Hour'] / 24)
        df['Hour_cos'] = np.cos(2 * np.pi * df['Hour'] / 24)
        
        # Time since first transaction (in days)
        df['Days_since_start'] = df['Time'] / (3600 * 24)
        
        print("Created temporal features: Hour, Hour_sin, Hour_cos, Days_since_start")
        return df
    
    def split_data(
        self, 
        df: pd.DataFrame, 
        test_size: float = 0.2,
        validation_size: float = 0.1
    ) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """
        Stratified split into train, validation, and test sets.
        THIS IS THE FIRST STEP - PREVENTS DATA LEAKAGE.
        
        Args:
            df: Input DataFrame
            test_size: Proportion for test set
            validation_size: Proportion of remaining data for validation
            
        Returns:
            Tuple of (train_df, val_df, test_df)
        """
        # First split: separate test set
        train_val_df, test_df = train_test_split(
            df,
            test_size=test_size,
            stratify=df['Class'],
            random_state=self.random_state
        )
        
        # Second split: separate validation from training
        train_df, val_df = train_test_split(
            train_val_df,
            test_size=validation_size,
            stratify=train_val_df['Class'],
            random_state=self.random_state
        )
        
        print(f"\nData split:")
        print(f"  Training:   {len(train_df)} ({len(train_df)/len(df)*100:.1f}%)")
        print(f"  Validation: {len(val_df)} ({len(val_df)/len(df)*100:.1f}%)")
        print(f"  Test:       {len(test_df)} ({len(test_df)/len(df)*100:.1f}%)")
        
        return train_df, val_df, test_df
    
    def fit_transform_train(
        self, 
        train_df: pd.DataFrame,
        apply_smote: bool = True,
        smote_strategy: float = 0.5
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Fit scalers on training data and transform.
        Optionally apply SMOTE to handle class imbalance.
        
        Args:
            train_df: Training DataFrame
            apply_smote: Whether to apply SMOTE oversampling
            smote_strategy: SMOTE sampling strategy (minority/majority ratio)
            
        Returns:
            Tuple of (X_train, y_train)
        """
        train_df = train_df.copy()
        
        # Separate features and target
        y_train = train_df['Class'].values
        X_train = train_df.drop('Class', axis=1)
        
        # Store feature names
        self.feature_names = X_train.columns.tolist()
        
        # Fit and transform Amount
        if 'Amount' in X_train.columns:
            X_train['Amount'] = self.scaler_amount.fit_transform(
                X_train[['Amount']]
            )
        
        # Fit and transform Time
        if 'Time' in X_train.columns:
            X_train['Time'] = self.scaler_time.fit_transform(
                X_train[['Time']]
            )
        
        X_train = X_train.values
        
        # Apply SMOTE on training data only
        if apply_smote:
            print(f"\nBefore SMOTE: {len(y_train)} samples")
            print(f"  Legitimate: {(y_train==0).sum()}")
            print(f"  Fraud: {(y_train==1).sum()}")
            
            smote = SMOTE(
                sampling_strategy=smote_strategy,
                random_state=self.random_state
            )
            X_train, y_train = smote.fit_resample(X_train, y_train)
            
            print(f"\nAfter SMOTE: {len(y_train)} samples")
            print(f"  Legitimate: {(y_train==0).sum()}")
            print(f"  Fraud: {(y_train==1).sum()}")
        
        self.is_fitted = True
        return X_train, y_train
    
    def transform(
        self, 
        df: pd.DataFrame
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Transform validation/test data using fitted scalers.
        NO SMOTE applied here - only on training data.
        
        Args:
            df: DataFrame to transform
            
        Returns:
            Tuple of (X, y)
        """
        if not self.is_fitted:
            raise ValueError("Preprocessor must be fitted before transform")
        
        df = df.copy()
        y = df['Class'].values
        X = df.drop('Class', axis=1)
        
        # Transform Amount using fitted scaler
        if 'Amount' in X.columns:
            X['Amount'] = self.scaler_amount.transform(X[['Amount']])
        
        # Transform Time using fitted scaler
        if 'Time' in X.columns:
            X['Time'] = self.scaler_time.transform(X[['Time']])
        
        return X.values, y
    
    def get_stratified_kfold(self, n_splits: int = 5) -> StratifiedKFold:
        """
        Get StratifiedKFold cross-validator.
        
        Args:
            n_splits: Number of folds
            
        Returns:
            StratifiedKFold object
        """
        return StratifiedKFold(
            n_splits=n_splits,
            shuffle=True,
            random_state=self.random_state
        )
    
    def save(self, filepath: str):
        """
        Save fitted preprocessor to disk.
        
        Args:
            filepath: Path to save the preprocessor
        """
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        joblib.dump(self, filepath)
        print(f"Preprocessor saved to {filepath}")
    
    @staticmethod
    def load(filepath: str) -> 'DataPreprocessor':
        """
        Load fitted preprocessor from disk.
        
        Args:
            filepath: Path to load from
            
        Returns:
            Loaded DataPreprocessor instance
        """
        return joblib.load(filepath)


class TemporalValidator:
    """
    Time-based validation for temporal fraud detection.
    Simulates real-world scenario where model predicts future transactions.
    """
    
    @staticmethod
    def temporal_split(
        df: pd.DataFrame,
        train_ratio: float = 0.7,
        val_ratio: float = 0.15
    ) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """
        Split data based on time order (no shuffling).
        
        Args:
            df: DataFrame with Time column
            train_ratio: Proportion for training
            val_ratio: Proportion for validation
            
        Returns:
            Tuple of (train_df, val_df, test_df)
        """
        # Sort by time
        df = df.sort_values('Time').reset_index(drop=True)
        
        n = len(df)
        train_idx = int(n * train_ratio)
        val_idx = int(n * (train_ratio + val_ratio))
        
        train_df = df.iloc[:train_idx]
        val_df = df.iloc[train_idx:val_idx]
        test_df = df.iloc[val_idx:]
        
        print(f"\nTemporal split (chronological order):")
        print(f"  Training:   {len(train_df)} ({len(train_df)/n*100:.1f}%)")
        print(f"  Validation: {len(val_df)} ({len(val_df)/n*100:.1f}%)")
        print(f"  Test:       {len(test_df)} ({len(test_df)/n*100:.1f}%)")
        
        return train_df, val_df, test_df
