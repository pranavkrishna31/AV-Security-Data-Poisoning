"""
Profiling and Performance Benchmarking

This module provides tools to measure latency and throughput of the 
AV security pipeline.
"""

import time
import torch
import numpy as np
from typing import Dict, Any, Callable
from src.utils.logger import get_logger

logger = get_logger(__name__)

class Profiler:
    """
    Measures execution time of pipeline stages.
    """
    
    def __init__(self):
        self.measurements = {}

    def profile_function(self, name: str, func: Callable, *args, **kwargs) -> Any:
        """Measure execution time of a function."""
        start = time.perf_counter()
        result = func(*args, **kwargs)
        end = time.perf_counter()
        
        latency_ms = (end - start) * 1000
        if name not in self.measurements:
            self.measurements[name] = []
        self.measurements[name].append(latency_ms)
        
        return result

    def get_summary(self) -> Dict[str, float]:
        """Return average and max latency for each stage."""
        summary = {}
        for name, times in self.measurements.items():
            summary[name] = {
                "avg_ms": np.mean(times),
                "max_ms": np.max(times),
                "p95_ms": np.percentile(times, 95)
            }
        return summary

def benchmark_defense(defense, input_tensor, iterations: int = 100):
    """Benchmark a specific defense mechanism."""
    p = Profiler()
    logger.info(f"Benchmarking defense: {defense.__class__.__name__}")
    
    for _ in range(iterations):
        p.profile_function("detect_attack", defense.detect_attack, input_tensor)
        p.profile_function("defend", defense.defend, input_tensor)
        
    return p.get_summary()

if __name__ == "__main__":
    from src.defenses.detection.anomaly_detector import AnomalyDetector
    detector = AnomalyDetector()
    # Fit detector with dummy data first
    detector.fit(np.random.randn(100, 20))
    dummy_input = torch.randn(1, 20)
    
    results = benchmark_defense(detector, dummy_input)
    print("Performance Summary:")
    for k, v in results.items():
        print(f"  {k}: {v['avg_ms']:.4f} ms (avg), {v['max_ms']:.4f} ms (max)")
