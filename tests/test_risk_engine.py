"""
Unit Tests for Risk Engine
---------------------------
Tests for the risk scoring engine functionality.
"""

import pytest
import numpy as np
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from src.risk_engine.risk_scorer import HybridRiskScorer, RiskLevel


class TestHybridRiskScorer:
    """Test cases for HybridRiskScorer."""
    
    def setup_method(self):
        """Setup test fixtures."""
        self.scorer = HybridRiskScorer()
    
    def test_initialization(self):
        """Test scorer initialization."""
        assert self.scorer is not None
        assert sum(self.scorer.weights.values()) == pytest.approx(1.0)
    
    def test_risk_score_calculation(self):
        """Test basic risk score calculation."""
        result = self.scorer.calculate_risk_score(
            xgboost_proba=0.8,
            autoencoder_score=0.7,
            graph_score=0.6,
            lstm_proba=0.75
        )
        
        assert 'risk_score' in result
        assert 0 <= result['risk_score'] <= 100
        assert 'risk_level' in result
        assert result['risk_level'] in ['Low', 'Medium', 'High', 'Critical']
    
    def test_low_risk_detection(self):
        """Test low risk scenario."""
        result = self.scorer.calculate_risk_score(
            xgboost_proba=0.1,
            autoencoder_score=0.05,
            graph_score=0.08,
            lstm_proba=0.12
        )
        
        assert result['risk_level'] == 'Low'
        assert result['risk_score'] < 25
    
    def test_high_risk_detection(self):
        """Test high risk scenario."""
        result = self.scorer.calculate_risk_score(
            xgboost_proba=0.95,
            autoencoder_score=0.92,
            graph_score=0.88,
            lstm_proba=0.90
        )
        
        assert result['risk_level'] in ['High', 'Critical']
        assert result['risk_score'] > 75
    
    def test_without_lstm(self):
        """Test risk calculation without LSTM."""
        result = self.scorer.calculate_risk_score(
            xgboost_proba=0.5,
            autoencoder_score=0.4,
            graph_score=0.3,
            lstm_proba=None
        )
        
        assert 'risk_score' in result
        assert result['risk_score'] > 0
    
    def test_confidence_calculation(self):
        """Test confidence score calculation."""
        # High agreement scenario
        result_high_conf = self.scorer.calculate_risk_score(
            xgboost_proba=0.9,
            autoencoder_score=0.88,
            graph_score=0.92,
            lstm_proba=0.89
        )
        
        # Low agreement scenario
        result_low_conf = self.scorer.calculate_risk_score(
            xgboost_proba=0.1,
            autoencoder_score=0.9,
            graph_score=0.5,
            lstm_proba=0.3
        )
        
        # High agreement should have higher confidence
        assert result_high_conf['confidence'] > result_low_conf['confidence']
    
    def test_batch_scoring(self):
        """Test batch scoring functionality."""
        n = 10
        xgb_probas = np.random.random(n)
        ae_scores = np.random.random(n)
        graph_scores = np.random.random(n)
        
        results = self.scorer.batch_score(
            xgb_probas,
            ae_scores,
            graph_scores
        )
        
        assert len(results) == n
        assert all('risk_score' in r for r in results)
    
    def test_risk_distribution(self):
        """Test risk distribution calculation."""
        assessments = [
            {'risk_level': 'Low'},
            {'risk_level': 'Low'},
            {'risk_level': 'Medium'},
            {'risk_level': 'High'},
            {'risk_level': 'Critical'}
        ]
        
        dist = self.scorer.get_risk_distribution(assessments)
        
        assert dist['Low'] == 2
        assert dist['Medium'] == 1
        assert dist['High'] == 1
        assert dist['Critical'] == 1


class TestRiskPatterns:
    """Test risk pattern detection."""
    
    def setup_method(self):
        """Setup test fixtures."""
        self.scorer = HybridRiskScorer()
    
    def test_anomalous_pattern_flag(self):
        """Test anomalous pattern detection."""
        result = self.scorer.calculate_risk_score(
            xgboost_proba=0.5,
            autoencoder_score=0.85,  # High anomaly
            graph_score=0.3,
            lstm_proba=0.4
        )
        
        assert 'ANOMALOUS_PATTERN' in result['flags']
    
    def test_fraud_ring_flag(self):
        """Test fraud ring detection flag."""
        result = self.scorer.calculate_risk_score(
            xgboost_proba=0.5,
            autoencoder_score=0.3,
            graph_score=0.75,  # High graph score
            lstm_proba=0.4
        )
        
        assert 'FRAUD_RING_SUSPECTED' in result['flags']
    
    def test_high_consensus_flag(self):
        """Test high consensus flag."""
        result = self.scorer.calculate_risk_score(
            xgboost_proba=0.85,
            autoencoder_score=0.82,
            graph_score=0.78,
            lstm_proba=0.88
        )
        
        assert 'HIGH_CONSENSUS' in result['flags']


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
