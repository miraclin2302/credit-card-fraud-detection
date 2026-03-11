"""
Explainable AI Module
---------------------
Provides interpretability for fraud predictions using SHAP.

Features:
- Global feature importance
- Local prediction explanations
- Feature contribution analysis
- Visualization support
"""

import numpy as np
import shap
from typing import Dict, List, Optional, Tuple
import joblib
import warnings
warnings.filterwarnings('ignore')


class SHAPExplainer:
    """
    SHAP-based explainability for XGBoost model.
    """
    
    def __init__(self, model, feature_names: List[str]):
        """
        Initialize SHAP explainer.
        
        Args:
            model: Trained XGBoost model
            feature_names: List of feature names
        """
        self.model = model
        self.feature_names = feature_names
        self.explainer = None
        self.shap_values = None
        self.expected_value = None
        
    def fit(self, X_background: np.ndarray, max_samples: int = 100):
        """
        Initialize TreeExplainer with background data.
        
        Args:
            X_background: Background dataset for SHAP (typically training data sample)
            max_samples: Maximum samples to use for background
        """
        print(f"\nInitializing SHAP explainer...")
        
        # Sample background data if too large
        if len(X_background) > max_samples:
            indices = np.random.choice(
                len(X_background), 
                max_samples, 
                replace=False
            )
            X_background = X_background[indices]
        
        # Create TreeExplainer
        self.explainer = shap.TreeExplainer(self.model.model)
        self.expected_value = self.explainer.expected_value
        
        print(f"SHAP explainer initialized with {len(X_background)} background samples")
        
        return self
    
    def calculate_shap_values(self, X: np.ndarray) -> np.ndarray:
        """
        Calculate SHAP values for given data.
        
        Args:
            X: Feature matrix
            
        Returns:
            SHAP values array
        """
        if self.explainer is None:
            raise ValueError("Explainer not fitted. Call fit() first.")
        
        shap_values = self.explainer.shap_values(X)
        
        # For binary classification, SHAP returns values for positive class
        if isinstance(shap_values, list):
            shap_values = shap_values[1]
        
        return shap_values
    
    def explain_prediction(
        self,
        X: np.ndarray,
        top_n: int = 10
    ) -> Dict[str, any]:
        """
        Explain a single prediction.
        
        Args:
            X: Single transaction features (1D or 2D array)
            top_n: Number of top features to return
            
        Returns:
            Dictionary with explanation
        """
        # Ensure 2D array
        if len(X.shape) == 1:
            X = X.reshape(1, -1)
        
        # Calculate SHAP values
        shap_values = self.calculate_shap_values(X)[0]
        
        # Get feature contributions
        feature_contributions = {
            name: float(value) 
            for name, value in zip(self.feature_names, shap_values)
        }
        
        # Sort by absolute contribution
        sorted_features = sorted(
            feature_contributions.items(),
            key=lambda x: abs(x[1]),
            reverse=True
        )
        
        # Top positive contributors (increase fraud probability)
        top_positive = [
            {'feature': name, 'contribution': value}
            for name, value in sorted_features
            if value > 0
        ][:top_n]
        
        # Top negative contributors (decrease fraud probability)
        top_negative = [
            {'feature': name, 'contribution': value}
            for name, value in sorted_features
            if value < 0
        ][:top_n]
        
        # Calculate prediction
        prediction_proba = self.model.predict_proba(X)[0, 1]
        
        return {
            'prediction_proba': float(prediction_proba),
            'base_value': float(self.expected_value),
            'top_positive_contributors': top_positive,
            'top_negative_contributors': top_negative,
            'all_contributions': feature_contributions
        }
    
    def get_global_importance(
        self,
        X: np.ndarray,
        max_samples: int = 1000
    ) -> Dict[str, float]:
        """
        Get global feature importance using SHAP values.
        
        Args:
            X: Feature matrix
            max_samples: Maximum samples to use
            
        Returns:
            Dictionary of feature importances
        """
        # Sample if too large
        if len(X) > max_samples:
            indices = np.random.choice(len(X), max_samples, replace=False)
            X = X[indices]
        
        # Calculate SHAP values
        shap_values = self.calculate_shap_values(X)
        
        # Calculate mean absolute SHAP value for each feature
        importance = np.abs(shap_values).mean(axis=0)
        
        # Create dictionary
        importance_dict = {
            name: float(value)
            for name, value in zip(self.feature_names, importance)
        }
        
        # Sort by importance
        importance_dict = dict(
            sorted(importance_dict.items(), key=lambda x: x[1], reverse=True)
        )
        
        return importance_dict
    
    def generate_explanation_text(
        self,
        explanation: Dict[str, any]
    ) -> str:
        """
        Generate human-readable explanation text.
        
        Args:
            explanation: Explanation dictionary from explain_prediction()
            
        Returns:
            Human-readable explanation string
        """
        pred_proba = explanation['prediction_proba']
        base_value = explanation['base_value']
        
        text_parts = [
            f"Fraud Probability: {pred_proba:.2%}",
            f"Baseline Probability: {base_value:.2%}",
            ""
        ]
        
        # Explain increase in fraud probability
        if explanation['top_positive_contributors']:
            text_parts.append("Factors INCREASING fraud probability:")
            for item in explanation['top_positive_contributors'][:5]:
                text_parts.append(
                    f"  • {item['feature']}: +{item['contribution']:.4f}"
                )
            text_parts.append("")
        
        # Explain decrease in fraud probability
        if explanation['top_negative_contributors']:
            text_parts.append("Factors DECREASING fraud probability:")
            for item in explanation['top_negative_contributors'][:5]:
                text_parts.append(
                    f"  • {item['feature']}: {item['contribution']:.4f}"
                )
        
        return "\n".join(text_parts)
    
    def batch_explain(
        self,
        X: np.ndarray,
        top_n: int = 5
    ) -> List[Dict]:
        """
        Explain multiple predictions.
        
        Args:
            X: Feature matrix
            top_n: Number of top features per prediction
            
        Returns:
            List of explanation dictionaries
        """
        explanations = []
        
        # Calculate all SHAP values at once
        shap_values = self.calculate_shap_values(X)
        predictions = self.model.predict_proba(X)[:, 1]
        
        for i in range(len(X)):
            feature_contributions = {
                name: float(value)
                for name, value in zip(self.feature_names, shap_values[i])
            }
            
            sorted_features = sorted(
                feature_contributions.items(),
                key=lambda x: abs(x[1]),
                reverse=True
            )
            
            explanations.append({
                'prediction_proba': float(predictions[i]),
                'base_value': float(self.expected_value),
                'top_features': [
                    {'feature': name, 'contribution': value}
                    for name, value in sorted_features[:top_n]
                ]
            })
        
        return explanations
    
    def save(self, filepath: str):
        """Save the explainer."""
        joblib.dump(self, filepath)
        print(f"SHAP explainer saved to {filepath}")
    
    @staticmethod
    def load(filepath: str) -> 'SHAPExplainer':
        """Load the explainer."""
        return joblib.load(filepath)


class MultiModelExplainer:
    """
    Provides explanations across multiple models.
    """
    
    def __init__(
        self,
        xgboost_explainer: Optional[SHAPExplainer] = None
    ):
        """
        Initialize multi-model explainer.
        
        Args:
            xgboost_explainer: SHAP explainer for XGBoost
        """
        self.xgboost_explainer = xgboost_explainer
    
    def explain_transaction(
        self,
        X: np.ndarray,
        model_predictions: Dict[str, float]
    ) -> Dict[str, any]:
        """
        Provide comprehensive explanation for a transaction.
        
        Args:
            X: Transaction features
            model_predictions: Dictionary with all model predictions
            
        Returns:
            Comprehensive explanation dictionary
        """
        explanation = {
            'model_predictions': model_predictions,
            'model_explanations': {}
        }
        
        # XGBoost SHAP explanation
        if self.xgboost_explainer:
            xgb_explanation = self.xgboost_explainer.explain_prediction(X)
            explanation['model_explanations']['xgboost'] = xgb_explanation
            explanation['primary_explanation'] = (
                self.xgboost_explainer.generate_explanation_text(xgb_explanation)
            )
        
        # Autoencoder explanation
        if 'autoencoder_score' in model_predictions:
            ae_score = model_predictions['autoencoder_score']
            ae_explanation = self._explain_autoencoder(ae_score)
            explanation['model_explanations']['autoencoder'] = ae_explanation
        
        # Graph explanation
        if 'graph_score' in model_predictions:
            graph_score = model_predictions['graph_score']
            graph_explanation = self._explain_graph(graph_score, model_predictions)
            explanation['model_explanations']['graph'] = graph_explanation
        
        return explanation
    
    def _explain_autoencoder(self, anomaly_score: float) -> str:
        """
        Generate explanation for autoencoder score.
        
        Args:
            anomaly_score: Anomaly score (0-1)
            
        Returns:
            Explanation string
        """
        if anomaly_score > 0.75:
            return (
                f"High anomaly score ({anomaly_score:.2f}): "
                "Transaction pattern significantly differs from normal behavior."
            )
        elif anomaly_score > 0.5:
            return (
                f"Moderate anomaly score ({anomaly_score:.2f}): "
                "Some unusual patterns detected."
            )
        else:
            return (
                f"Low anomaly score ({anomaly_score:.2f}): "
                "Transaction pattern appears normal."
            )
    
    def _explain_graph(
        self,
        graph_score: float,
        predictions: Dict[str, float]
    ) -> str:
        """
        Generate explanation for graph score.
        
        Args:
            graph_score: Graph risk score (0-1)
            predictions: Full predictions dictionary
            
        Returns:
            Explanation string
        """
        fraud_ring = predictions.get('fraud_ring_detected', False)
        
        if fraud_ring:
            return (
                f"High graph risk ({graph_score:.2f}): "
                "Card, device, and merchant are part of a suspicious network cluster. "
                "Potential fraud ring detected."
            )
        elif graph_score > 0.7:
            return (
                f"Elevated graph risk ({graph_score:.2f}): "
                "Entities involved have high connectivity or historical fraud associations."
            )
        elif graph_score > 0.4:
            return (
                f"Moderate graph risk ({graph_score:.2f}): "
                "Some network-based risk factors present."
            )
        else:
            return (
                f"Low graph risk ({graph_score:.2f}): "
                "No significant network-based risk factors."
            )
    
    def generate_comprehensive_report(
        self,
        explanation: Dict[str, any]
    ) -> str:
        """
        Generate a comprehensive explanation report.
        
        Args:
            explanation: Explanation dictionary
            
        Returns:
            Formatted report string
        """
        report_parts = [
            "="*60,
            "FRAUD DETECTION EXPLANATION REPORT",
            "="*60,
            ""
        ]
        
        # Model predictions summary
        report_parts.append("MODEL PREDICTIONS:")
        predictions = explanation['model_predictions']
        for model, score in predictions.items():
            if isinstance(score, (int, float)):
                report_parts.append(f"  {model}: {score:.4f}")
        report_parts.append("")
        
        # Primary explanation (XGBoost SHAP)
        if 'primary_explanation' in explanation:
            report_parts.append("PRIMARY EXPLANATION (XGBoost):")
            report_parts.append(explanation['primary_explanation'])
            report_parts.append("")
        
        # Other model explanations
        if 'model_explanations' in explanation:
            for model, exp in explanation['model_explanations'].items():
                if model != 'xgboost' and isinstance(exp, str):
                    report_parts.append(f"{model.upper()} ANALYSIS:")
                    report_parts.append(f"  {exp}")
                    report_parts.append("")
        
        report_parts.append("="*60)
        
        return "\n".join(report_parts)
