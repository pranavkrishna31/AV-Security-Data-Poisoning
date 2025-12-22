"""
Benchmarking Script for Perception Models

This script evaluates the performance of trained models on clean datasets
to establish a baseline for future attack comparisons.

Author: AV-Security-Data-Poisoning Team
Date: 2025-01-05
"""

import torch
import time
import argparse
import numpy as np
from pathlib import Path
from torch.utils.data import DataLoader

from src.perception.traffic_sign_recognition.gtsrb_classifier import GTSRBClassifier, evaluate
from src.perception.object_detection.yolo_v8 import YOLOv8Detector
from src.data.dataset_loader import GTSRBDataset, KITTIDataset
from src.data.preprocessing import get_gtsrb_transforms, get_kitti_transforms
from src.utils.logger import setup_experiment_logger
from src.utils.metrics import PerformanceMetrics


def benchmark_gtsrb(args, logger):
    """Benchmark GTSRB classifier."""
    logger.info("Benchmarking GTSRB Classifier...")
    
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    transform = get_gtsrb_transforms(train=False)
    dataset = GTSRBDataset(root_dir=args.data_dir_gtsrb, split="test", transform=transform)
    loader = DataLoader(dataset, batch_size=args.batch_size, shuffle=False)
    
    model = GTSRBClassifier(n_classes=43).to(device)
    if os.path.exists(args.model_gtsrb):
        model.load_state_dict(torch.load(args.model_gtsrb, map_location=device))
        logger.info(f"Loaded weights from {args.model_gtsrb}")
    else:
        logger.warning(f"Weights not found at {args.model_gtsrb}. Using random weights.")
        
    # Accuracy
    criterion = torch.nn.CrossEntropyLoss()
    loss, acc = evaluate(model, loader, criterion, device)
    
    # Latency
    model.eval()
    dummy_input = torch.randn(1, 3, 32, 32).to(device)
    
    # Warmup
    for _ in range(10):
        _ = model(dummy_input)
        
    start_time = time.time()
    for _ in range(100):
        _ = model(dummy_input)
    end_time = time.time()
    
    latency = (end_time - start_time) * 10  # ms per image (100 iterations)
    fps = PerformanceMetrics.compute_fps(100, end_time - start_time)
    
    logger.info(f"GTSRB Results:")
    logger.info(f"  Accuracy: {acc:.2f}%")
    logger.info(f"  Avg Latency: {latency:.2f} ms")
    logger.info(f"  Throughput: {fps:.2f} FPS")


def benchmark_yolo(args, logger):
    """Benchmark YOLOv8 detector."""
    logger.info("Benchmarking YOLOv8 Detector...")
    
    device = "cuda" if torch.cuda.is_available() else "cpu"
    detector = YOLOv8Detector(model_path=args.model_yolo, device=device)
    
    # Latency
    dummy_input = np.random.randint(0, 255, (640, 640, 3), dtype=np.uint8)
    
    # Warmup
    for _ in range(10):
        _ = detector.detect(dummy_input)
        
    start_time = time.time()
    for _ in range(50):
        _ = detector.detect(dummy_input)
    end_time = time.time()
    
    latency = (end_time - start_time) * 20  # ms per image (50 iterations)
    fps = PerformanceMetrics.compute_fps(50, end_time - start_time)
    
    logger.info(f"YOLOv8 Results:")
    logger.info(f"  Avg Latency: {latency:.2f} ms")
    logger.info(f"  Throughput: {fps:.2f} FPS")
    logger.info("  Note: mAP should be checked via YOLOv8 validation scripts.")


if __name__ == "__main__":
    import os
    
    parser = argparse.ArgumentParser(description="Benchmark Models")
    parser.add_argument("--data_dir_gtsrb", default="data/raw/gtsrb", help="GTSRB data dir")
    parser.add_argument("--model_gtsrb", default="models/clean/gtsrb_baseline_best.pt", help="GTSRB model path")
    parser.add_argument("--model_yolo", default="models/clean/yolov8_kitti/weights/best.pt", help="YOLO model path")
    parser.add_argument("--batch_size", type=int, default=64, help="Batch size")
    
    args = parser.parse_args()
    logger = setup_experiment_logger("benchmark")
    
    benchmark_gtsrb(args, logger)
    print("-" * 40)
    benchmark_yolo(args, logger)
