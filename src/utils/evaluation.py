"""
Evaluation Utilities
--------------------
Helper functions for model evaluation and metrics calculation.
"""

import numpy as np
import pandas as pd
from sklearn.metrics import (
    confusion_matrix, classification_report,
    roc_curve, precision_recall_curve, auc
)
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, Tuple, Optional


def calculate_comprehensive_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    y_proba: np.ndarray
) -> Dict[str, float]:
    """
    Calculate comprehensive evaluation metrics.
    
    Args:
        y_true: True labels
        y_pred: Predicted labels
        y_proba: Prediction probabilities
        
    Returns:
        Dictionary with all metrics
    """
    from sklearn.metrics import (
        accuracy_score, precision_score, recall_score, f1_score,
        roc_auc_score, average_precision_score, matthews_corrcoef
    )
    
    metrics = {
        'accuracy': accuracy_score(y_true, y_pred),
        'precision': precision_score(y_true, y_pred, zero_division=0),
        'recall': recall_score(y_true, y_pred, zero_division=0),
        'f1_score': f1_score(y_true, y_pred, zero_division=0),
        'roc_auc': roc_auc_score(y_true, y_proba),
        'pr_auc': average_precision_score(y_true, y_proba),
        'mcc': matthews_corrcoef(y_true, y_pred)
    }
    
    # Confusion matrix
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
    
    metrics.update({
        'true_positives': tp,
        'true_negatives': tn,
        'false_positives': fp,
        'false_negatives': fn,
        'specificity': tn / (tn + fp) if (tn + fp) > 0 else 0,
        'npv': tn / (tn + fn) if (tn + fn) > 0 else 0  # Negative Predictive Value
    })
    
    return metrics


def plot_confusion_matrix(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    save_path: Optional[str] = None
):
    """
    Plot confusion matrix.
    
    Args:
        y_true: True labels
        y_pred: Predicted labels
        save_path: Path to save plot
    """
    cm = confusion_matrix(y_true, y_pred)
    
    plt.figure(figsize=(8, 6))
    sns.heatmap(
        cm,
        annot=True,
        fmt='d',
        cmap='Blues',
        xticklabels=['Legitimate', 'Fraud'],
        yticklabels=['Legitimate', 'Fraud']
    )
    plt.title('Confusion Matrix')
    plt.ylabel('True Label')
    plt.xlabel('Predicted Label')
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    
    plt.show()


def plot_roc_curve(
    y_true: np.ndarray,
    y_proba: np.ndarray,
    save_path: Optional[str] = None
):
    """
    Plot ROC curve.
    
    Args:
        y_true: True labels
        y_proba: Prediction probabilities
        save_path: Path to save plot
    """
    fpr, tpr, _ = roc_curve(y_true, y_proba)
    roc_auc = auc(fpr, tpr)
    
    plt.figure(figsize=(8, 6))
    plt.plot(fpr, tpr, color='darkorange', lw=2, label=f'ROC curve (AUC = {roc_auc:.3f})')
    plt.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--', label='Random')
    plt.xlim([0.0, 1.0])
    plt.ylim([0.0, 1.05])
    plt.xlabel('False Positive Rate')
    plt.ylabel('True Positive Rate')
    plt.title('Receiver Operating Characteristic (ROC) Curve')
    plt.legend(loc="lower right")
    plt.grid(alpha=0.3)
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    
    plt.show()


def plot_pr_curve(
    y_true: np.ndarray,
    y_proba: np.ndarray,
    save_path: Optional[str] = None
):
    """
    Plot Precision-Recall curve.
    
    Args:
        y_true: True labels
        y_proba: Prediction probabilities
        save_path: Path to save plot
    """
    precision, recall, _ = precision_recall_curve(y_true, y_proba)
    pr_auc = auc(recall, precision)
    
    plt.figure(figsize=(8, 6))
    plt.plot(recall, precision, color='darkorange', lw=2, label=f'PR curve (AUC = {pr_auc:.3f})')
    plt.xlim([0.0, 1.0])
    plt.ylim([0.0, 1.05])
    plt.xlabel('Recall')
    plt.ylabel('Precision')
    plt.title('Precision-Recall Curve')
    plt.legend(loc="lower left")
    plt.grid(alpha=0.3)
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    
    plt.show()


def generate_evaluation_report(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    y_proba: np.ndarray,
    model_name: str = "Model"
) -> str:
    """
    Generate comprehensive text evaluation report.
    
    Args:
        y_true: True labels
        y_pred: Predicted labels
        y_proba: Prediction probabilities
        model_name: Name of the model
        
    Returns:
        Formatted report string
    """
    metrics = calculate_comprehensive_metrics(y_true, y_pred, y_proba)
    
    report = []
    report.append("=" * 70)
    report.append(f"{model_name} - EVALUATION REPORT")
    report.append("=" * 70)
    report.append("")
    
    report.append("Classification Metrics:")
    report.append(f"  Accuracy:  {metrics['accuracy']:.4f}")
    report.append(f"  Precision: {metrics['precision']:.4f}")
    report.append(f"  Recall:    {metrics['recall']:.4f}")
    report.append(f"  F1-Score:  {metrics['f1_score']:.4f}")
    report.append(f"  ROC-AUC:   {metrics['roc_auc']:.4f}")
    report.append(f"  PR-AUC:    {metrics['pr_auc']:.4f}")
    report.append(f"  MCC:       {metrics['mcc']:.4f}")
    report.append("")
    
    report.append("Confusion Matrix:")
    report.append(f"  True Positives:  {metrics['true_positives']}")
    report.append(f"  True Negatives:  {metrics['true_negatives']}")
    report.append(f"  False Positives: {metrics['false_positives']}")
    report.append(f"  False Negatives: {metrics['false_negatives']}")
    report.append("")
    
    report.append("Additional Metrics:")
    report.append(f"  Specificity: {metrics['specificity']:.4f}")
    report.append(f"  NPV:         {metrics['npv']:.4f}")
    report.append("")
    
    report.append("=" * 70)
    
    return "\n".join(report)


def compare_models(
    results: Dict[str, Dict[str, float]]
) -> pd.DataFrame:
    """
    Compare multiple models' performance.
    
    Args:
        results: Dictionary mapping model names to their metrics
        
    Returns:
        DataFrame with comparison
    """
    df = pd.DataFrame(results).T
    df = df.round(4)
    
    # Highlight best scores
    return df.style.highlight_max(color='lightgreen', axis=0)
