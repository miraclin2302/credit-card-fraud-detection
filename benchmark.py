# Performance Benchmarking Script
"""
Performance Benchmarking for FraudNet-X
---------------------------------------
Measures throughput, latency, and resource usage.

Usage:
    python benchmark.py --num_samples 10000
"""

import argparse
import time
import psutil
import numpy as np
import pandas as pd
from pathlib import Path
import json
import sys

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from src.preprocessing.preprocessor import DataPreprocessor
from src.models.xgboost_model import CostSensitiveXGBoost
from src.models.lstm_model import LSTMFraudDetector
from src.models.autoencoder import AutoencoderAnomalyDetector
from src.graph.graph_detector import GraphFraudDetector
from src.risk_engine.risk_scorer import HybridRiskScorer


def generate_sample_data(num_samples):
    """Generate random sample data for benchmarking."""
    print(f"Generating {num_samples} sample transactions...")
    
    # Generate random features (V1-V28 + Time + Amount)
    data = {
        'Time': np.random.randint(0, 172800, num_samples),
        'Amount': np.random.exponential(scale=100, size=num_samples)
    }
    
    # Add V1-V28 (PCA features)
    for i in range(1, 29):
        data[f'V{i}'] = np.random.randn(num_samples)
    
    df = pd.DataFrame(data)
    return df


def measure_preprocessing_performance(preprocessor, df):
    """Measure preprocessing performance."""
    print("\n" + "="*60)
    print("Benchmarking Preprocessing")
    print("="*60)
    
    start_time = time.time()
    start_memory = psutil.Process().memory_info().rss / 1024 / 1024  # MB
    
    # Create temporal features
    df_processed = preprocessor.create_temporal_features(df)
    
    end_time = time.time()
    end_memory = psutil.Process().memory_info().rss / 1024 / 1024  # MB
    
    elapsed = end_time - start_time
    memory_used = end_memory - start_memory
    throughput = len(df) / elapsed
    
    results = {
        'operation': 'Preprocessing',
        'num_samples': len(df),
        'elapsed_time': elapsed,
        'throughput': throughput,
        'memory_mb': memory_used
    }
    
    print(f"  Samples: {len(df):,}")
    print(f"  Time: {elapsed:.4f}s")
    print(f"  Throughput: {throughput:.2f} samples/sec")
    print(f"  Memory: {memory_used:.2f} MB")
    
    return results, df_processed


def measure_model_performance(model, X, model_name):
    """Measure model prediction performance."""
    print("\n" + "="*60)
    print(f"Benchmarking {model_name}")
    print("="*60)
    
    # Warm-up
    _ = model.predict(X[:100])
    
    # Measure latency for single prediction
    start = time.time()
    _ = model.predict(X[:1])
    single_latency = (time.time() - start) * 1000  # ms
    
    # Measure batch throughput
    start_time = time.time()
    start_memory = psutil.Process().memory_info().rss / 1024 / 1024
    
    predictions = model.predict(X)
    
    end_time = time.time()
    end_memory = psutil.Process().memory_info().rss / 1024 / 1024
    
    elapsed = end_time - start_time
    memory_used = end_memory - start_memory
    throughput = len(X) / elapsed
    avg_latency = (elapsed / len(X)) * 1000  # ms
    
    results = {
        'model': model_name,
        'num_samples': len(X),
        'elapsed_time': elapsed,
        'throughput': throughput,
        'avg_latency_ms': avg_latency,
        'single_latency_ms': single_latency,
        'memory_mb': memory_used
    }
    
    print(f"  Samples: {len(X):,}")
    print(f"  Total time: {elapsed:.4f}s")
    print(f"  Throughput: {throughput:.2f} predictions/sec")
    print(f"  Avg latency: {avg_latency:.4f} ms")
    print(f"  Single latency: {single_latency:.4f} ms")
    print(f"  Memory: {memory_used:.2f} MB")
    
    return results


def measure_risk_engine_performance(risk_scorer, model_outputs):
    """Measure risk scoring engine performance."""
    print("\n" + "="*60)
    print("Benchmarking Risk Scoring Engine")
    print("="*60)
    
    start_time = time.time()
    start_memory = psutil.Process().memory_info().rss / 1024 / 1024
    
    results_list = []
    for outputs in model_outputs:
        result = risk_scorer.calculate_risk_score(**outputs)
        results_list.append(result)
    
    end_time = time.time()
    end_memory = psutil.Process().memory_info().rss / 1024 / 1024
    
    elapsed = end_time - start_time
    memory_used = end_memory - start_memory
    throughput = len(model_outputs) / elapsed
    avg_latency = (elapsed / len(model_outputs)) * 1000
    
    results = {
        'operation': 'Risk Scoring',
        'num_samples': len(model_outputs),
        'elapsed_time': elapsed,
        'throughput': throughput,
        'avg_latency_ms': avg_latency,
        'memory_mb': memory_used
    }
    
    print(f"  Samples: {len(model_outputs):,}")
    print(f"  Time: {elapsed:.4f}s")
    print(f"  Throughput: {throughput:.2f} scores/sec")
    print(f"  Avg latency: {avg_latency:.4f} ms")
    print(f"  Memory: {memory_used:.2f} MB")
    
    return results


def main():
    parser = argparse.ArgumentParser(description='Benchmark FraudNet-X performance')
    parser.add_argument('--num_samples', type=int, default=10000,
                        help='Number of samples to benchmark')
    parser.add_argument('--output', type=str, default='benchmark_results.json',
                        help='Output file for results')
    
    args = parser.parse_args()
    
    print("="*60)
    print("FraudNet-X Performance Benchmark")
    print("="*60)
    print(f"Samples: {args.num_samples:,}")
    print(f"CPU cores: {psutil.cpu_count()}")
    print(f"RAM: {psutil.virtual_memory().total / 1024 / 1024 / 1024:.2f} GB")
    
    # Generate sample data
    df = generate_sample_data(args.num_samples)
    
    # Initialize components
    preprocessor = DataPreprocessor()
    
    # Benchmark preprocessing
    preprocessing_results, df_processed = measure_preprocessing_performance(
        preprocessor, df
    )
    
    # Note: This is a simplified benchmark
    # In production, you would load trained models
    print("\n" + "="*60)
    print("Note: Full model benchmarking requires trained models")
    print("Run training first: python src/utils/train.py")
    print("="*60)
    
    # Save results
    all_results = {
        'system_info': {
            'cpu_cores': psutil.cpu_count(),
            'ram_gb': psutil.virtual_memory().total / 1024 / 1024 / 1024,
            'num_samples': args.num_samples
        },
        'preprocessing': preprocessing_results
    }
    
    with open(args.output, 'w') as f:
        json.dump(all_results, f, indent=2)
    
    print(f"\n✅ Results saved to: {args.output}")
    
    # Summary
    print("\n" + "="*60)
    print("Performance Summary")
    print("="*60)
    print(f"Preprocessing: {preprocessing_results['throughput']:.2f} samples/sec")
    print("\nFor complete benchmarks, train models first and update this script.")


if __name__ == "__main__":
    main()
