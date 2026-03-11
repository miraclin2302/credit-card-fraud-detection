"""
Feature Engineering Module
---------------------------
Creates behavioral and statistical features for fraud detection.

Key Features:
- User-level behavioral statistics
- Transaction velocity features
- Deviation from normal behavior
- Rolling window aggregations
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional
import joblib


class BehavioralFeatureEngineer:
    """
    Creates behavioral features based on user transaction history.
    
    Note: Since the Kaggle dataset is anonymized and doesn't have explicit user IDs,
    we create synthetic user IDs based on transaction patterns for demonstration.
    In production, use actual card/user identifiers.
    """
    
    def __init__(self):
        """Initialize the feature engineer."""
        self.user_stats = {}
        self.is_fitted = False
        
    def _create_synthetic_user_id(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create synthetic user IDs for demonstration.
        In production, use actual card/customer IDs.
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with User_ID column
        """
        df = df.copy()
        # Create synthetic user IDs based on V1-V5 patterns (PCA components)
        # Group similar transaction patterns
        df['User_ID'] = (
            (df['V1'] * 100).astype(int).astype(str) + "_" +
            (df['V2'] * 100).astype(int).astype(str)
        )
        return df
    
    def fit(self, df: pd.DataFrame) -> 'BehavioralFeatureEngineer':
        """
        Fit the feature engineer on training data.
        Computes user-level statistics.
        
        Args:
            df: Training DataFrame
            
        Returns:
            self
        """
        df = self._create_synthetic_user_id(df)
        
        # Calculate user-level statistics
        user_groups = df.groupby('User_ID')
        
        self.user_stats = {
            'mean_amount': user_groups['Amount'].mean().to_dict(),
            'std_amount': user_groups['Amount'].std().fillna(0).to_dict(),
            'transaction_count': user_groups.size().to_dict(),
            'fraud_rate': user_groups['Class'].mean().to_dict()
        }
        
        # Calculate global statistics as fallback
        self.global_mean_amount = df['Amount'].mean()
        self.global_std_amount = df['Amount'].std()
        
        self.is_fitted = True
        print(f"Fitted behavioral features on {len(self.user_stats['mean_amount'])} unique users")
        
        return self
    
    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Transform data by adding behavioral features.
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with additional behavioral features
        """
        if not self.is_fitted:
            raise ValueError("FeatureEngineer must be fitted before transform")
        
        df = df.copy()
        df = self._create_synthetic_user_id(df)
        
        # Add user statistics
        df['User_Mean_Amount'] = df['User_ID'].map(
            self.user_stats['mean_amount']
        ).fillna(self.global_mean_amount)
        
        df['User_Std_Amount'] = df['User_ID'].map(
            self.user_stats['std_amount']
        ).fillna(self.global_std_amount)
        
        df['User_Transaction_Count'] = df['User_ID'].map(
            self.user_stats['transaction_count']
        ).fillna(1)
        
        # Deviation from user's normal behavior
        df['Amount_Deviation'] = np.abs(
            df['Amount'] - df['User_Mean_Amount']
        ) / (df['User_Std_Amount'] + 1e-6)
        
        # Transaction velocity (transactions per day for this user)
        df['Transaction_Velocity'] = (
            df['User_Transaction_Count'] / (df['Days_since_start'] + 1)
        )
        
        # Amount ratio (current amount vs user average)
        df['Amount_Ratio'] = df['Amount'] / (df['User_Mean_Amount'] + 1e-6)
        
        # Drop the synthetic User_ID as it's not needed for modeling
        df = df.drop('User_ID', axis=1)
        
        print(f"Added behavioral features: User_Mean_Amount, User_Std_Amount, "
              f"Amount_Deviation, Transaction_Velocity, Amount_Ratio")
        
        return df
    
    def fit_transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Fit and transform in one step.
        
        Args:
            df: Input DataFrame
            
        Returns:
            Transformed DataFrame
        """
        return self.fit(df).transform(df)
    
    def save(self, filepath: str):
        """Save fitted feature engineer."""
        joblib.dump(self, filepath)
        print(f"Feature engineer saved to {filepath}")
    
    @staticmethod
    def load(filepath: str) -> 'BehavioralFeatureEngineer':
        """Load fitted feature engineer."""
        return joblib.load(filepath)


class RollingWindowFeatures:
    """
    Creates rolling window aggregation features.
    Captures recent transaction patterns.
    """
    
    def __init__(self, window_sizes: List[int] = [5, 10, 20]):
        """
        Initialize rolling window feature creator.
        
        Args:
            window_sizes: List of window sizes for rolling aggregations
        """
        self.window_sizes = window_sizes
        
    def create_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create rolling window features.
        
        Args:
            df: Input DataFrame sorted by time
            
        Returns:
            DataFrame with rolling features
        """
        df = df.copy()
        
        # Sort by time to ensure proper rolling calculations
        df = df.sort_values('Time').reset_index(drop=True)
        
        for window in self.window_sizes:
            # Rolling mean amount
            df[f'Rolling_Mean_Amount_{window}'] = (
                df['Amount'].rolling(window=window, min_periods=1).mean()
            )
            
            # Rolling std amount
            df[f'Rolling_Std_Amount_{window}'] = (
                df['Amount'].rolling(window=window, min_periods=1).std().fillna(0)
            )
            
            # Rolling max amount
            df[f'Rolling_Max_Amount_{window}'] = (
                df['Amount'].rolling(window=window, min_periods=1).max()
            )
            
            # Deviation from rolling average
            df[f'Deviation_From_Rolling_Mean_{window}'] = np.abs(
                df['Amount'] - df[f'Rolling_Mean_Amount_{window}']
            )
        
        print(f"Added rolling window features with windows: {self.window_sizes}")
        
        return df


class FeaturePipeline:
    """
    Complete feature engineering pipeline.
    """
    
    def __init__(self, use_rolling: bool = True):
        """
        Initialize feature pipeline.
        
        Args:
            use_rolling: Whether to include rolling window features
        """
        self.behavioral_engineer = BehavioralFeatureEngineer()
        self.rolling_engineer = RollingWindowFeatures() if use_rolling else None
        self.use_rolling = use_rolling
        
    def fit(self, df: pd.DataFrame) -> 'FeaturePipeline':
        """
        Fit the feature pipeline.
        
        Args:
            df: Training DataFrame
            
        Returns:
            self
        """
        self.behavioral_engineer.fit(df)
        return self
    
    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Transform data through the feature pipeline.
        
        Args:
            df: Input DataFrame
            
        Returns:
            Transformed DataFrame
        """
        df = self.behavioral_engineer.transform(df)
        
        if self.use_rolling and self.rolling_engineer is not None:
            df = self.rolling_engineer.create_features(df)
        
        return df
    
    def fit_transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Fit and transform in one step.
        
        Args:
            df: Input DataFrame
            
        Returns:
            Transformed DataFrame
        """
        return self.fit(df).transform(df)
    
    def save(self, filepath: str):
        """Save the feature pipeline."""
        joblib.dump(self, filepath)
        print(f"Feature pipeline saved to {filepath}")
    
    @staticmethod
    def load(filepath: str) -> 'FeaturePipeline':
        """Load the feature pipeline."""
        return joblib.load(filepath)
