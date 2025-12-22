"""
Training Script for YOLOv8 Object Detector

This script fine-tunes YOLOv8 on the KITTI dataset.

Author: AV-Security-Data-Poisoning Team
Date: 2025-01-05
"""

import os
import argparse
from pathlib import Path
from src.perception.object_detection.yolo_v8 import YOLOv8Detector
from src.utils.logger import setup_experiment_logger


def main(args):
    # Setup logger
    logger = setup_experiment_logger("train_yolo")
    
    # Device
    device = "cuda" if torch.cuda.is_available() else "cpu"
    logger.info(f"Using device: {device}")
    
    # Initialize detector (loads pretrained weights by default)
    detector = YOLOv8Detector(model_path=args.model, device=device)
    
    # Start training
    # Note: YOLOv8 expects a data.yaml file in KITTI format
    detector.train(
        data_config=args.data_config,
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        project=args.project,
        name=args.name
    )
    
    logger.info("YOLOv8 training complete.")


if __name__ == "__main__":
    import torch  # Import here to avoid issues if not needed elsewhere
    
    parser = argparse.ArgumentParser(description="Train YOLOv8 on KITTI")
    parser.add_argument("--data_config", default="config/data/kitti.yaml", help="Path to data config YAML")
    parser.add_argument("--model", default="yolov8n.pt", help="Pretrained model weights")
    parser.add_argument("--epochs", type=int, default=50, help="Number of epochs")
    parser.add_argument("--imgsz", type=int, default=640, help="Image size")
    parser.add_argument("--batch", type=int, default=16, help="Batch size")
    parser.add_argument("--project", default="models/clean", help="Project directory")
    parser.add_argument("--name", default="yolov8_kitti", help="Experiment name")
    
    args = parser.parse_args()
    main(args)
