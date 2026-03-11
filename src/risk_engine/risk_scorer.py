"""
Risk Scoring Engine
-------------------
Combines outputs from multiple models into a unified risk score.

Inputs:
- XGBoost fraud probability
- LSTM fraud probability (if available)
- Autoencoder anomaly score
- Graph risk score

Outputs:
- Unified risk score (0-100)
- Risk level (Low/Medium/High/Critical)
- Confidence score
- Detailed breakdown
"""

import numpy as np
from typing import Dict, Optional, Tuple
from enum import Enum
import joblib


class RiskLevel(Enum):
    """Risk level categories."""
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"


class HybridRiskScorer:
    """
    Combines multiple model outputs into a unified risk score.
    """
    
    def __init__(
        self,
        weights: Optional[Dict[str, float]] = None,
        thresholds: Optional[Dict[str, float]] = None
    ):
        """
        Initialize risk scorer.
        
        Args:
            weights: Dictionary of model weights for ensemble
            thresholds: Dictionary of risk level thresholds
        """
        # Default weights
        self.weights = weights or {
            'xgboost': 0.40,      # Main classifier
            'lstm': 0.20,         # Temporal patterns
            'autoencoder': 0.25,  # Anomaly detection
            'graph': 0.15         # Network analysis
        }
        
        # Ensure weights sum to 1
        total = sum(self.weights.values())
        self.weights = {k: v/total for k, v in self.weights.items()}
        
        # Risk level thresholds (0-100 scale)
        self.thresholds = thresholds or {
            'low': 25,
            'medium': 50,
            'high': 75
        }
        
    def calculate_risk_score(
        self,
        xgboost_proba: float,
        autoencoder_score: float,
        graph_score: float,
        lstm_proba: Optional[float] = None
    ) -> Dict[str, any]:
        """
        Calculate comprehensive risk score.
        
        Args:
            xgboost_proba: XGBoost fraud probability (0-1)
            autoencoder_score: Autoencoder anomaly score (0-1)
            graph_score: Graph risk score (0-1)
            lstm_proba: Optional LSTM fraud probability (0-1)
            
        Returns:
            Dictionary with risk assessment
        """
        # Individual scores (normalized to 0-100)
        scores = {
            'xgboost': xgboost_proba * 100,
            'autoencoder': autoencoder_score * 100,
            'graph': graph_score * 100
        }
        
        # Add LSTM if available, otherwise redistribute weight
        if lstm_proba is not None:
            scores['lstm'] = lstm_proba * 100
            weights = self.weights
        else:
            # Redistribute LSTM weight proportionally
            lstm_weight = self.weights['lstm']
            weights = {
                'xgboost': self.weights['xgboost'] + lstm_weight * 0.5,
                'autoencoder': self.weights['autoencoder'] + lstm_weight * 0.3,
                'graph': self.weights['graph'] + lstm_weight * 0.2
            }
        
        # Calculate weighted risk score
        risk_score = sum(scores[model] * weights[model] 
                        for model in scores.keys())
        
        # Determine risk level
        risk_level = self._determine_risk_level(risk_score)
        
        # Calculate confidence
        confidence = self._calculate_confidence(scores, weights)
        
        # Flag high-risk patterns
        flags = self._detect_risk_patterns(scores)
        
        return {
            'risk_score': round(risk_score, 2),
            'risk_level': risk_level.value,
            'confidence': round(confidence, 2),
            'model_scores': {k: round(v, 2) for k, v in scores.items()},
            'model_weights': {k: round(v, 3) for k, v in weights.items()},
            'flags': flags,
            'recommendation': self._get_recommendation(risk_level, confidence)
        }
    
    def _determine_risk_level(self, risk_score: float) -> RiskLevel:
        """
        Determine risk level from score.
        
        Args:
            risk_score: Risk score (0-100)
            
        Returns:
            RiskLevel enum
        """
        if risk_score >= self.thresholds['high']:
            return RiskLevel.CRITICAL
        elif risk_score >= self.thresholds['medium']:
            return RiskLevel.HIGH
        elif risk_score >= self.thresholds['low']:
            return RiskLevel.MEDIUM
        else:
            return RiskLevel.LOW
    
    def _calculate_confidence(
        self,
        scores: Dict[str, float],
        weights: Dict[str, float]
    ) -> float:
        """
        Calculate confidence in the risk assessment.
        
        High confidence when:
        - Multiple models agree (low variance)
        - Scores are far from decision boundary
        
        Args:
            scores: Model scores
            weights: Model weights
            
        Returns:
            Confidence score (0-100)
        """
        score_values = list(scores.values())
        
        # Calculate coefficient of variation (lower = more agreement)
        mean_score = np.mean(score_values)
        std_score = np.std(score_values)
        
        if mean_score > 0:
            cv = std_score / mean_score
        else:
            cv = 0
        
        # Agreement confidence (high when CV is low)
        agreement_confidence = max(0, 100 - (cv * 50))
        
        # Decisiveness confidence (high when far from 50)
        mean_distance_from_boundary = abs(mean_score - 50)
        decisiveness_confidence = min(mean_distance_from_boundary * 2, 100)
        
        # Combined confidence
        confidence = (agreement_confidence * 0.6 + decisiveness_confidence * 0.4)
        
        return min(confidence, 100)
    
    def _detect_risk_patterns(self, scores: Dict[str, float]) -> list:
        """
        Detect specific risk patterns.
        
        Args:
            scores: Model scores
            
        Returns:
            List of detected flags
        """
        flags = []
        
        # High anomaly score suggests unusual transaction
        if scores.get('autoencoder', 0) > 75:
            flags.append('ANOMALOUS_PATTERN')
        
        # High graph score suggests fraud ring
        if scores.get('graph', 0) > 70:
            flags.append('FRAUD_RING_SUSPECTED')
        
        # High LSTM score suggests temporal pattern
        if scores.get('lstm', 0) > 75:
            flags.append('SUSPICIOUS_SEQUENCE')
        
        # All models agree on high risk
        if all(score > 70 for score in scores.values()):
            flags.append('HIGH_CONSENSUS')
        
        # Models strongly disagree
        if np.std(list(scores.values())) > 30:
            flags.append('MODEL_DISAGREEMENT')
        
        return flags
    
    def _get_recommendation(
        self,
        risk_level: RiskLevel,
        confidence: float
    ) -> str:
        """
        Get action recommendation based on risk and confidence.
        
        Args:
            risk_level: Assessed risk level
            confidence: Confidence score
            
        Returns:
            Recommendation string
        """
        recommendations = {
            (RiskLevel.CRITICAL, True): "BLOCK - High risk with high confidence. Block transaction immediately.",
            (RiskLevel.CRITICAL, False): "REVIEW - High risk but uncertain. Manual review recommended.",
            (RiskLevel.HIGH, True): "REVIEW - Elevated risk. Require additional verification.",
            (RiskLevel.HIGH, False): "MONITOR - Moderate risk with uncertainty. Flag for monitoring.",
            (RiskLevel.MEDIUM, True): "MONITOR - Medium risk. Monitor for patterns.",
            (RiskLevel.MEDIUM, False): "ALLOW - Medium risk, low confidence. Allow with monitoring.",
            (RiskLevel.LOW, True): "ALLOW - Low risk with high confidence. Process normally.",
            (RiskLevel.LOW, False): "ALLOW - Low risk. Process normally."
        }
        
        high_confidence = confidence > 70
        return recommendations.get((risk_level, high_confidence), "REVIEW")
    
    def batch_score(
        self,
        xgboost_probas: np.ndarray,
        autoencoder_scores: np.ndarray,
        graph_scores: np.ndarray,
        lstm_probas: Optional[np.ndarray] = None
    ) -> list:
        """
        Score multiple transactions in batch.
        
        Args:
            xgboost_probas: Array of XGBoost probabilities
            autoencoder_scores: Array of autoencoder scores
            graph_scores: Array of graph scores
            lstm_probas: Optional array of LSTM probabilities
            
        Returns:
            List of risk assessment dictionaries
        """
        results = []
        
        n = len(xgboost_probas)
        for i in range(n):
            lstm_proba = lstm_probas[i] if lstm_probas is not None else None
            
            result = self.calculate_risk_score(
                xgboost_probas[i],
                autoencoder_scores[i],
                graph_scores[i],
                lstm_proba
            )
            results.append(result)
        
        return results
    
    def get_risk_distribution(
        self,
        risk_assessments: list
    ) -> Dict[str, int]:
        """
        Get distribution of risk levels.
        
        Args:
            risk_assessments: List of risk assessment dictionaries
            
        Returns:
            Dictionary with count per risk level
        """
        distribution = {
            'Low': 0,
            'Medium': 0,
            'High': 0,
            'Critical': 0
        }
        
        for assessment in risk_assessments:
            level = assessment['risk_level']
            distribution[level] += 1
        
        return distribution
    
    def save(self, filepath: str):
        """Save the risk scorer configuration."""
        joblib.dump(self, filepath)
        print(f"Risk scorer saved to {filepath}")
    
    @staticmethod
    def load(filepath: str) -> 'HybridRiskScorer':
        """Load the risk scorer configuration."""
        return joblib.load(filepath)


class TransactionRiskAssessor:
    """
    High-level interface for transaction risk assessment.
    """
    
    def __init__(self, risk_scorer: HybridRiskScorer):
        """
        Initialize assessor.
        
        Args:
            risk_scorer: HybridRiskScorer instance
        """
        self.risk_scorer = risk_scorer
        self.assessment_history = []
    
    def assess_transaction(
        self,
        transaction_data: Dict[str, any],
        model_predictions: Dict[str, float]
    ) -> Dict[str, any]:
        """
        Assess a single transaction.
        
        Args:
            transaction_data: Transaction details
            model_predictions: Dictionary with model predictions
                - xgboost_proba
                - autoencoder_score
                - graph_score
                - lstm_proba (optional)
            
        Returns:
            Complete risk assessment
        """
        # Calculate risk score
        risk_assessment = self.risk_scorer.calculate_risk_score(
            model_predictions['xgboost_proba'],
            model_predictions['autoencoder_score'],
            model_predictions['graph_score'],
            model_predictions.get('lstm_proba')
        )
        
        # Add transaction context
        risk_assessment['transaction_id'] = transaction_data.get('transaction_id')
        risk_assessment['amount'] = transaction_data.get('Amount')
        risk_assessment['time'] = transaction_data.get('Time')
        
        # Store in history
        self.assessment_history.append(risk_assessment)
        
        return risk_assessment
    
    def get_statistics(self) -> Dict:
        """
        Get assessment statistics.
        
        Returns:
            Dictionary with statistics
        """
        if not self.assessment_history:
            return {}
        
        risk_scores = [a['risk_score'] for a in self.assessment_history]
        
        return {
            'total_assessments': len(self.assessment_history),
            'mean_risk_score': np.mean(risk_scores),
            'median_risk_score': np.median(risk_scores),
            'std_risk_score': np.std(risk_scores),
            'risk_distribution': self.risk_scorer.get_risk_distribution(
                self.assessment_history
            )
        }
