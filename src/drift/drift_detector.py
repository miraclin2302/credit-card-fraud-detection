"""
Concept Drift Detection Module
-------------------------------
Monitors data distribution changes and triggers model retraining.

Uses ADWIN (Adaptive Windowing) from River library to detect:
- Feature distribution drift
- Prediction distribution drift
- Performance degradation

Triggers retraining alerts when significant drift is detected.
"""

from river import drift
import numpy as np
from typing import List, Dict, Optional, Callable
from datetime import datetime
import joblib


class DriftDetector:
    """
    Detects concept drift in fraud detection data streams.
    
    Uses ADWIN for detecting changes in fraud probability distribution.
    """
    
    def __init__(self, delta: float = 0.002):
        """
        Initialize drift detector.
        
        Args:
            delta: Confidence parameter for ADWIN (lower = more sensitive)
        """
        self.delta = delta
        self.adwin = drift.ADWIN(delta=delta)
        self.drift_detected_count = 0
        self.drift_timestamps = []
        self.prediction_history = []
        
    def update(self, prediction_proba: float) -> bool:
        """
        Update drift detector with new prediction.
        
        Args:
            prediction_proba: Fraud probability prediction (0-1)
            
        Returns:
            True if drift detected, False otherwise
        """
        # Update ADWIN with prediction
        self.adwin.update(prediction_proba)
        
        # Store prediction in history
        self.prediction_history.append(prediction_proba)
        
        # Check if drift detected
        drift_detected = self.adwin.drift_detected
        
        if drift_detected:
            self.drift_detected_count += 1
            self.drift_timestamps.append(datetime.now())
            print(f"\n⚠️  DRIFT DETECTED! (Total: {self.drift_detected_count})")
            print(f"   Timestamp: {self.drift_timestamps[-1]}")
            print(f"   Consider retraining the model.\n")
        
        return drift_detected
    
    def get_drift_status(self) -> Dict:
        """
        Get current drift detection status.
        
        Returns:
            Dictionary with drift statistics
        """
        return {
            'drift_count': self.drift_detected_count,
            'last_drift': self.drift_timestamps[-1] if self.drift_timestamps else None,
            'total_predictions': len(self.prediction_history),
            'current_drift_detected': self.adwin.drift_detected
        }
    
    def reset(self):
        """Reset the drift detector."""
        self.adwin = drift.ADWIN(delta=self.delta)
        self.drift_detected_count = 0
        self.drift_timestamps = []
        self.prediction_history = []
        print("Drift detector reset")


class MultiFeatureDriftDetector:
    """
    Monitors drift across multiple features simultaneously.
    """
    
    def __init__(self, feature_names: List[str], delta: float = 0.002):
        """
        Initialize multi-feature drift detector.
        
        Args:
            feature_names: List of feature names to monitor
            delta: ADWIN delta parameter
        """
        self.feature_names = feature_names
        self.delta = delta
        self.detectors = {
            name: drift.ADWIN(delta=delta) for name in feature_names
        }
        self.drift_counts = {name: 0 for name in feature_names}
        self.drift_history = {name: [] for name in feature_names}
        
    def update(self, features: Dict[str, float]) -> Dict[str, bool]:
        """
        Update all feature drift detectors.
        
        Args:
            features: Dictionary mapping feature names to values
            
        Returns:
            Dictionary mapping feature names to drift status
        """
        drift_status = {}
        
        for feature_name, value in features.items():
            if feature_name in self.detectors:
                self.detectors[feature_name].update(value)
                
                if self.detectors[feature_name].drift_detected:
                    self.drift_counts[feature_name] += 1
                    self.drift_history[feature_name].append(datetime.now())
                    drift_status[feature_name] = True
                else:
                    drift_status[feature_name] = False
        
        # Check if multiple features drifting simultaneously
        drifting_features = [k for k, v in drift_status.items() if v]
        if len(drifting_features) > 1:
            print(f"\n⚠️  MULTI-FEATURE DRIFT DETECTED!")
            print(f"   Drifting features: {', '.join(drifting_features)}")
            print(f"   Strong signal for model retraining.\n")
        
        return drift_status
    
    def get_drift_summary(self) -> Dict:
        """
        Get summary of drift detection across all features.
        
        Returns:
            Dictionary with drift summary
        """
        summary = {}
        
        for feature_name in self.feature_names:
            summary[feature_name] = {
                'drift_count': self.drift_counts[feature_name],
                'last_drift': (
                    self.drift_history[feature_name][-1] 
                    if self.drift_history[feature_name] 
                    else None
                )
            }
        
        return summary


class PerformanceDriftMonitor:
    """
    Monitors model performance metrics to detect degradation.
    
    Unlike ADWIN which monitors data, this monitors actual performance.
    """
    
    def __init__(
        self,
        baseline_performance: Dict[str, float],
        degradation_threshold: float = 0.1
    ):
        """
        Initialize performance monitor.
        
        Args:
            baseline_performance: Initial performance metrics
            degradation_threshold: Alert if performance drops by this fraction
        """
        self.baseline = baseline_performance
        self.threshold = degradation_threshold
        self.current_performance = {}
        self.performance_history = []
        self.alerts = []
        
    def update(self, current_metrics: Dict[str, float]):
        """
        Update with current performance metrics.
        
        Args:
            current_metrics: Dictionary of current metric values
        """
        self.current_performance = current_metrics
        self.performance_history.append({
            'timestamp': datetime.now(),
            'metrics': current_metrics.copy()
        })
        
        # Check for degradation
        for metric_name, baseline_value in self.baseline.items():
            if metric_name in current_metrics:
                current_value = current_metrics[metric_name]
                
                # Calculate relative change
                if baseline_value > 0:
                    relative_change = (baseline_value - current_value) / baseline_value
                    
                    # Alert if degradation exceeds threshold
                    if relative_change > self.threshold:
                        alert = {
                            'timestamp': datetime.now(),
                            'metric': metric_name,
                            'baseline': baseline_value,
                            'current': current_value,
                            'degradation': relative_change
                        }
                        self.alerts.append(alert)
                        
                        print(f"\n⚠️  PERFORMANCE DEGRADATION DETECTED!")
                        print(f"   Metric: {metric_name}")
                        print(f"   Baseline: {baseline_value:.4f}")
                        print(f"   Current:  {current_value:.4f}")
                        print(f"   Degradation: {relative_change*100:.2f}%")
                        print(f"   Recommend model retraining.\n")
    
    def get_status(self) -> Dict:
        """
        Get performance monitoring status.
        
        Returns:
            Dictionary with status information
        """
        return {
            'baseline_performance': self.baseline,
            'current_performance': self.current_performance,
            'alert_count': len(self.alerts),
            'recent_alerts': self.alerts[-5:] if self.alerts else []
        }


class AdaptiveRetrainingScheduler:
    """
    Schedules model retraining based on drift detection signals.
    """
    
    def __init__(
        self,
        drift_threshold: int = 3,
        time_threshold_hours: float = 24.0
    ):
        """
        Initialize retraining scheduler.
        
        Args:
            drift_threshold: Number of drift events to trigger retraining
            time_threshold_hours: Minimum hours between retraining
        """
        self.drift_threshold = drift_threshold
        self.time_threshold_hours = time_threshold_hours
        self.last_retrain_time = datetime.now()
        self.drift_events_since_retrain = 0
        self.retrain_triggered = False
        
    def register_drift_event(self) -> bool:
        """
        Register a drift detection event.
        
        Returns:
            True if retraining should be triggered
        """
        self.drift_events_since_retrain += 1
        
        # Check if enough time has passed since last retrain
        hours_since_retrain = (
            (datetime.now() - self.last_retrain_time).total_seconds() / 3600
        )
        
        # Trigger retraining if threshold reached and enough time passed
        if (self.drift_events_since_retrain >= self.drift_threshold and
            hours_since_retrain >= self.time_threshold_hours):
            
            self.retrain_triggered = True
            print(f"\n🔄 RETRAINING TRIGGERED!")
            print(f"   Drift events: {self.drift_events_since_retrain}")
            print(f"   Hours since last retrain: {hours_since_retrain:.1f}")
            print(f"   Initiating model retraining...\n")
            
            return True
        
        return False
    
    def mark_retrain_complete(self):
        """Mark that retraining has been completed."""
        self.last_retrain_time = datetime.now()
        self.drift_events_since_retrain = 0
        self.retrain_triggered = False
        print(f"✅ Retraining completed at {self.last_retrain_time}")
    
    def get_status(self) -> Dict:
        """
        Get scheduler status.
        
        Returns:
            Dictionary with status information
        """
        hours_since_retrain = (
            (datetime.now() - self.last_retrain_time).total_seconds() / 3600
        )
        
        return {
            'last_retrain': self.last_retrain_time,
            'hours_since_retrain': hours_since_retrain,
            'drift_events_since_retrain': self.drift_events_since_retrain,
            'retrain_triggered': self.retrain_triggered,
            'drift_threshold': self.drift_threshold,
            'time_threshold_hours': self.time_threshold_hours
        }


class ComprehensiveDriftMonitor:
    """
    Comprehensive drift monitoring system combining all detectors.
    """
    
    def __init__(
        self,
        baseline_performance: Optional[Dict[str, float]] = None,
        delta: float = 0.002
    ):
        """
        Initialize comprehensive monitor.
        
        Args:
            baseline_performance: Baseline performance metrics
            delta: ADWIN delta parameter
        """
        self.prediction_detector = DriftDetector(delta=delta)
        self.performance_monitor = (
            PerformanceDriftMonitor(baseline_performance) 
            if baseline_performance 
            else None
        )
        self.retraining_scheduler = AdaptiveRetrainingScheduler()
        
    def update_prediction(self, prediction_proba: float) -> Dict:
        """
        Update with new prediction.
        
        Args:
            prediction_proba: Fraud probability
            
        Returns:
            Status dictionary
        """
        drift_detected = self.prediction_detector.update(prediction_proba)
        
        if drift_detected:
            retrain = self.retraining_scheduler.register_drift_event()
        else:
            retrain = False
        
        return {
            'drift_detected': drift_detected,
            'retrain_triggered': retrain,
            'drift_status': self.prediction_detector.get_drift_status(),
            'retrain_status': self.retraining_scheduler.get_status()
        }
    
    def update_performance(self, metrics: Dict[str, float]):
        """
        Update with current performance metrics.
        
        Args:
            metrics: Current performance metrics
        """
        if self.performance_monitor:
            self.performance_monitor.update(metrics)
    
    def get_comprehensive_status(self) -> Dict:
        """
        Get complete monitoring status.
        
        Returns:
            Complete status dictionary
        """
        status = {
            'prediction_drift': self.prediction_detector.get_drift_status(),
            'retraining': self.retraining_scheduler.get_status()
        }
        
        if self.performance_monitor:
            status['performance'] = self.performance_monitor.get_status()
        
        return status
    
    def save(self, filepath: str):
        """Save the drift monitor."""
        joblib.dump(self, filepath)
        print(f"Drift monitor saved to {filepath}")
    
    @staticmethod
    def load(filepath: str) -> 'ComprehensiveDriftMonitor':
        """Load the drift monitor."""
        return joblib.load(filepath)
