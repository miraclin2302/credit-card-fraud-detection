"""
FraudNet-X Training Pipeline
-----------------------------
Complete training script for all models in the fraud detection system.

Usage:
    python train.py --data_path /path/to/creditcard.csv --output_dir ./models

This script:
1. Loads and preprocesses data (no leakage)
2. Engineers features
3. Trains XGBoost, LSTM, and Autoencoder
4. Builds graph detector
5. Initializes drift monitor and explainer
6. Saves all models
7. Generates evaluation report
"""

import argparse
import os
import sys
import warnings
warnings.filterwarnings('ignore')

import numpy as np
import pandas as pd
from datetime import datetime

# Add src to path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from src.preprocessing.preprocessor import DataPreprocessor, TemporalValidator
from src.feature_engineering.behavioral_features import FeaturePipeline
from src.models.xgboost_model import CostSensitiveXGBoost
from src.models.lstm_model import LSTMFraudDetector
from src.models.autoencoder import AutoencoderAnomalyDetector
from src.graph.graph_detector import GraphFraudDetector
from src.risk_engine.risk_scorer import HybridRiskScorer
from src.explainability.shap_explainer import SHAPExplainer
from src.drift.drift_detector import ComprehensiveDriftMonitor


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description='Train FraudNet-X fraud detection system'
    )
    parser.add_argument(
        '--data_path',
        type=str,
        required=True,
        help='Path to creditcard.csv dataset'
    )
    parser.add_argument(
        '--output_dir',
        type=str,
        default='./models',
        help='Directory to save trained models'
    )
    parser.add_argument(
        '--use_smote',
        action='store_true',
        default=True,
        help='Use SMOTE for handling class imbalance'
    )
    parser.add_argument(
        '--temporal_split',
        action='store_true',
        default=False,
        help='Use temporal split instead of stratified split'
    )
    
    return parser.parse_args()


def main():
    """Main training pipeline."""
    
    print("="*70)
    print("FraudNet-X: Training Pipeline")
    print("="*70)
    print(f"Start Time: {datetime.now()}")
    print()
    
    args = parse_args()
    
    # Create output directory
    os.makedirs(args.output_dir, exist_ok=True)
    
    # ========================================================================
    # Step 1: Load and Preprocess Data
    # ========================================================================
    print("\n" + "="*70)
    print("STEP 1: DATA LOADING AND PREPROCESSING")
    print("="*70)
    
    preprocessor = DataPreprocessor(random_state=42)
    
    # Load data
    df = preprocessor.load_data(args.data_path)
    
    # Remove duplicates
    df = preprocessor.remove_duplicates(df)
    
    # Create temporal features
    df = preprocessor.create_temporal_features(df)
    
    # Split data (CRITICAL: Do this BEFORE any transformation)
    if args.temporal_split:
        validator = TemporalValidator()
        train_df, val_df, test_df = validator.temporal_split(df)
    else:
        train_df, val_df, test_df = preprocessor.split_data(df)
    
    # ========================================================================
    # Step 2: Feature Engineering
    # ========================================================================
    print("\n" + "="*70)
    print("STEP 2: FEATURE ENGINEERING")
    print("="*70)
    
    feature_pipeline = FeaturePipeline(use_rolling=True)
    
    # Fit on training data only
    train_df = feature_pipeline.fit_transform(train_df)
    
    # Transform validation and test
    val_df = feature_pipeline.transform(val_df)
    test_df = feature_pipeline.transform(test_df)
    
    # Save feature pipeline
    feature_pipeline.save(os.path.join(args.output_dir, 'feature_pipeline.pkl'))
    
    # ========================================================================
    # Step 3: Apply Preprocessing (Scaling + SMOTE)
    # ========================================================================
    print("\n" + "="*70)
    print("STEP 3: SCALING AND SMOTE")
    print("="*70)
    
    # Fit and transform training data (with SMOTE)
    X_train, y_train = preprocessor.fit_transform_train(
        train_df,
        apply_smote=args.use_smote,
        smote_strategy=0.5
    )
    
    # Transform validation and test (NO SMOTE)
    X_val, y_val = preprocessor.transform(val_df)
    X_test, y_test = preprocessor.transform(test_df)
    
    # Save preprocessor
    preprocessor.save(os.path.join(args.output_dir, 'preprocessor.pkl'))
    
    feature_names = preprocessor.feature_names
    
    # ========================================================================
    # Step 4: Train XGBoost Model
    # ========================================================================
    print("\n" + "="*70)
    print("STEP 4: TRAINING XGBOOST MODEL")
    print("="*70)
    
    xgboost_model = CostSensitiveXGBoost(
        max_depth=6,
        learning_rate=0.1,
        n_estimators=200,
        subsample=0.8,
        colsample_bytree=0.8
    )
    
    xgboost_model.fit(
        X_train,
        y_train,
        X_val,
        y_val,
        feature_names=feature_names,
        early_stopping_rounds=20
    )
    
    # Evaluate
    test_metrics = xgboost_model.evaluate(X_test, y_test)
    xgboost_model.print_evaluation(test_metrics)
    
    # Save model
    xgboost_model.save(os.path.join(args.output_dir, 'xgboost_model.pkl'))
    
    # ========================================================================
    # Step 5: Train Autoencoder
    # ========================================================================
    print("\n" + "="*70)
    print("STEP 5: TRAINING AUTOENCODER")
    print("="*70)
    
    autoencoder = AutoencoderAnomalyDetector(
        encoding_dim=14,
        hidden_dims=[24, 18],
        learning_rate=0.001
    )
    
    autoencoder.fit(
        X_train,
        y_train,
        X_val,
        y_val,
        epochs=100,
        batch_size=256
    )
    
    # Evaluate
    ae_metrics = autoencoder.evaluate(X_test, y_test)
    
    # Save model
    autoencoder.save(
        os.path.join(args.output_dir, 'autoencoder.h5'),
        os.path.join(args.output_dir, 'autoencoder_config.pkl')
    )
    
    # ========================================================================
    # Step 6: Train LSTM Model
    # ========================================================================
    print("\n" + "="*70)
    print("STEP 6: TRAINING LSTM MODEL")
    print("="*70)
    
    lstm_model = LSTMFraudDetector(
        sequence_length=10,
        lstm_units=64,
        dropout_rate=0.3,
        learning_rate=0.001
    )
    
    lstm_model.fit(
        X_train,
        y_train,
        X_val,
        y_val,
        epochs=50,
        batch_size=128
    )
    
    # Evaluate
    lstm_metrics = lstm_model.evaluate(X_test, y_test)
    print(f"\nLSTM Test Metrics: {lstm_metrics}")
    
    # Save model
    lstm_model.save(
        os.path.join(args.output_dir, 'lstm_model.h5'),
        os.path.join(args.output_dir, 'lstm_config.pkl')
    )
    
    # ========================================================================
    # Step 7: Build Graph Detector
    # ========================================================================
    print("\n" + "="*70)
    print("STEP 7: BUILDING GRAPH DETECTOR")
    print("="*70)
    
    graph_detector = GraphFraudDetector()
    graph_detector.fit(train_df)
    
    # Save graph detector
    graph_detector.save(os.path.join(args.output_dir, 'graph_detector.pkl'))
    
    # ========================================================================
    # Step 8: Initialize Risk Scorer
    # ========================================================================
    print("\n" + "="*70)
    print("STEP 8: INITIALIZING RISK SCORER")
    print("="*70)
    
    risk_scorer = HybridRiskScorer(
        weights={
            'xgboost': 0.40,
            'lstm': 0.20,
            'autoencoder': 0.25,
            'graph': 0.15
        }
    )
    
    risk_scorer.save(os.path.join(args.output_dir, 'risk_scorer.pkl'))
    
    # ========================================================================
    # Step 9: Initialize SHAP Explainer
    # ========================================================================
    print("\n" + "="*70)
    print("STEP 9: INITIALIZING SHAP EXPLAINER")
    print("="*70)
    
    explainer = SHAPExplainer(xgboost_model, feature_names)
    explainer.fit(X_train[:100])
    
    # Get global importance
    global_importance = explainer.get_global_importance(X_test[:500])
    print("\nTop 10 Most Important Features:")
    for i, (feature, importance) in enumerate(list(global_importance.items())[:10], 1):
        print(f"  {i}. {feature}: {importance:.4f}")
    
    # Save explainer
    explainer.save(os.path.join(args.output_dir, 'shap_explainer.pkl'))
    
    # ========================================================================
    # Step 10: Initialize Drift Monitor
    # ========================================================================
    print("\n" + "="*70)
    print("STEP 10: INITIALIZING DRIFT MONITOR")
    print("="*70)
    
    baseline_performance = {
        'accuracy': test_metrics['accuracy'],
        'precision': test_metrics['precision'],
        'recall': test_metrics['recall'],
        'f1_score': test_metrics['f1_score'],
        'roc_auc': test_metrics['roc_auc']
    }
    
    drift_monitor = ComprehensiveDriftMonitor(
        baseline_performance=baseline_performance,
        delta=0.002
    )
    
    drift_monitor.save(os.path.join(args.output_dir, 'drift_monitor.pkl'))
    
    # ========================================================================
    # Step 11: Generate Final Report
    # ========================================================================
    print("\n" + "="*70)
    print("FINAL EVALUATION REPORT")
    print("="*70)
    
    # Get predictions from all models
    xgb_proba = xgboost_model.predict_proba(X_test)[:, 1]
    ae_scores = autoencoder.get_anomaly_score(X_test)
    
    # Sample predictions for demonstration
    print("\nSample Predictions (First 5 Test Transactions):")
    for i in range(min(5, len(X_test))):
        print(f"\nTransaction {i+1}:")
        print(f"  True Label: {'FRAUD' if y_test[i] == 1 else 'LEGITIMATE'}")
        print(f"  XGBoost Probability: {xgb_proba[i]:.4f}")
        print(f"  Anomaly Score: {ae_scores[i]:.4f}")
        
        # Get explanation
        explanation = explainer.explain_prediction(X_test[i:i+1])
        print(f"  Top Contributing Features:")
        for feat in explanation['top_positive_contributors'][:3]:
            print(f"    - {feat['feature']}: {feat['contribution']:.4f}")
    
    print("\n" + "="*70)
    print("TRAINING COMPLETE")
    print("="*70)
    print(f"End Time: {datetime.now()}")
    print(f"\nModels saved to: {args.output_dir}")
    print("\nYou can now:")
    print("  1. Start the API: cd api && python main.py")
    print("  2. Launch dashboard: cd dashboard && streamlit run app.py")
    print("="*70)


if __name__ == "__main__":
    main()
