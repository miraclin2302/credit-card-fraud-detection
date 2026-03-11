"""
Configuration Module
--------------------
Centralized configuration management for FraudNet-X.
"""

import os
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings."""
    
    # API Settings
    API_TITLE: str = "FraudNet-X API"
    API_VERSION: str = "1.0.0"
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    
    # Model Settings
    MODEL_DIR: str = "./models"
    DATA_DIR: str = "./data"
    
    # Model Weights
    XGBOOST_WEIGHT: float = 0.40
    LSTM_WEIGHT: float = 0.20
    AUTOENCODER_WEIGHT: float = 0.25
    GRAPH_WEIGHT: float = 0.15
    
    # Risk Thresholds
    LOW_RISK_THRESHOLD: float = 25.0
    MEDIUM_RISK_THRESHOLD: float = 50.0
    HIGH_RISK_THRESHOLD: float = 75.0
    
    # Drift Detection
    DRIFT_DELTA: float = 0.002
    DRIFT_THRESHOLD: int = 3
    RETRAIN_TIME_THRESHOLD_HOURS: float = 24.0
    
    # Cost Matrix
    FN_COST: float = 100000  # False Negative cost
    FP_COST: float = 500     # False Positive cost
    
    # Performance
    BATCH_SIZE: int = 128
    MAX_WORKERS: int = 4
    
    # Logging
    LOG_LEVEL: str = "INFO"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Global settings instance
settings = Settings()
