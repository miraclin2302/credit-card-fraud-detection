"""
API Integration Tests
---------------------
Tests for FastAPI endpoints.
"""

import pytest
from fastapi.testclient import TestClient
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from api.main import app


client = TestClient(app)


class TestAPIEndpoints:
    """Test API endpoints."""
    
    def test_root_endpoint(self):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        assert "FraudNet-X" in response.json()["message"]
    
    def test_health_endpoint(self):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "models_loaded" in data
    
    def test_predict_endpoint_structure(self):
        """Test predict endpoint structure."""
        transaction = {
            "Time": 0,
            "Amount": 100.0,
            **{f"V{i}": 0.0 for i in range(1, 29)}
        }
        
        response = client.post("/predict", json=transaction)
        assert response.status_code == 200
        
        data = response.json()
        assert "risk_score" in data
        assert "fraud_probability" in data
        assert "risk_level" in data
        assert "recommendation" in data
    
    def test_drift_status_endpoint(self):
        """Test drift status endpoint."""
        response = client.get("/drift/status")
        assert response.status_code == 200
        data = response.json()
        assert "drift_detected" in data
    
    def test_metrics_endpoint(self):
        """Test metrics endpoint."""
        response = client.get("/metrics")
        assert response.status_code == 200


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
