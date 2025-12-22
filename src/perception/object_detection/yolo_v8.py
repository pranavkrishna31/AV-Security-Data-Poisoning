"""
YOLOv8 Object Detection Wrapper

This module provides a wrapper for the YOLOv8 object detection model,
allowing for easy integration with the AV-Security framework.

Author: AV-Security-Data-Poisoning Team
Date: 2025-01-05
"""

import torch
import numpy as np
from PIL import Image
from typing import List, Dict, Any, Optional, Union
from ultralytics import YOLO

from src.utils.logger import get_logger

logger = get_logger(__name__)


class YOLOv8Detector:
    """
    Wrapper for YOLOv8 object detection model.
    """

    def __init__(
        self,
        model_path: str = "yolov8n.pt",
        device: str = "cpu",
        conf_threshold: float = 0.25,
        iou_threshold: float = 0.45
    ):
        """
        Initialize YOLOv8 detector.

        Args:
            model_path: Path to model weights (.pt file)
            device: Device to run inference on ('cpu', 'cuda')
            conf_threshold: Confidence threshold for detections
            iou_threshold: IoU threshold for NMS
        """
        self.model = YOLO(model_path)
        self.device = device
        self.conf_threshold = conf_threshold
        self.iou_threshold = iou_threshold
        
        logger.info(f"Initialized YOLOv8 detector with model: {model_path} on {device}")

    def detect(
        self,
        image: Union[np.ndarray, Image.Image, str],
        classes: Optional[List[int]] = None
    ) -> List[Dict[str, Any]]:
        """
        Run object detection on an image.

        Args:
            image: Input image (numpy array, PIL image, or path)
            classes: Optional list of class IDs to filter detections

        Returns:
            List of detections, each a dict with 'bbox', 'score', 'label'
        """
        results = self.model.predict(
            source=image,
            device=self.device,
            conf=self.conf_threshold,
            iou=self.iou_threshold,
            classes=classes,
            verbose=False
        )
        
        detections = []
        for result in results:
            boxes = result.boxes.cpu().numpy()
            for i in range(len(boxes)):
                det = {
                    'bbox': boxes.xyxy[i].tolist(),  # [x1, y1, x2, y2]
                    'score': float(boxes.conf[i]),
                    'label': int(boxes.cls[i]),
                    'name': result.names[int(boxes.cls[i])]
                }
                detections.append(det)
                
        return detections

    def train(
        self,
        data_config: str,
        epochs: int = 100,
        imgsz: int = 640,
        batch: int = 16,
        project: str = "runs/train",
        name: str = "yolov8_kitti"
    ):
        """
        Train/Fine-tune the YOLOv8 model.

        Args:
            data_config: Path to data configuration YAML
            epochs: Number of training epochs
            imgsz: Image size
            batch: Batch size
            project: Project directory for results
            name: Experiment name
        """
        logger.info(f"Starting YOLOv8 training on {data_config}...")
        self.model.train(
            data=data_config,
            epochs=epochs,
            imgsz=imgsz,
            batch=batch,
            project=project,
            name=name,
            device=self.device
        )
        logger.info("Training complete.")

    def save(self, path: str):
        """Save model weights."""
        self.model.save(path)
        logger.info(f"Saved model weights to {path}")


if __name__ == "__main__":
    print("="*60)
    print("YOLOv8 Detector Test")
    print("="*60)

    # Initialize detector
    detector = YOLOv8Detector(model_path="yolov8n.pt", device="cpu")

    # Test with a dummy image (random noise)
    dummy_image = np.random.randint(0, 255, (640, 640, 3), dtype=np.uint8)
    
    print("\nRunning inference on dummy image...")
    detections = detector.detect(dummy_image)

    print(f"\nDetected {len(detections)} objects.")
    for i, det in enumerate(detections[:5]):
        print(f"  Detection {i}: {det['name']} (Score: {det['score']:.2f})")

    print("\n" + "="*60)
    print("✅ YOLOv8 test complete!")
    print("="*60)
