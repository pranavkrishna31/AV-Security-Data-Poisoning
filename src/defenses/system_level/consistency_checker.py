"""
Multi-Modal Consistency Checker

This module implements consistency checks between different sensor modalities 
(e.g., Camera and LiDAR) to detect phantom objects or hiding attacks.
"""

import torch
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from src.defenses.base_defense import BaseDefense

class ConsistencyChecker(BaseDefense):
    """
    Consistency checker for Camera-LiDAR fusion.
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize Consistency Checker.
        
        Args:
            config: Configuration dictionary.
                   Keys: iou_threshold
        """
        if config is None:
            config = {
                "iou_threshold": 0.3 # Minimum Overlap between camera projection and LiDAR cluster
            }
            
        super().__init__(config)
        self.iou_threshold = config.get("iou_threshold", 0.3)

    def check_consistency(
        self, 
        camera_bboxes: List[Dict[str, Any]], 
        lidar_clusters: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Check if detections in camera match with LiDAR features.
        
        Args:
            camera_bboxes: List of {'bbox': [x1, y1, x2, y2], 'class': 'pedestrian', ...}
            lidar_clusters: List of {'center': [x, y, z], 'size': [w, l, h], ...} (projected to image plane)
            
        Returns:
            List of detections flagged as inconsistent.
        """
        inconsistent_detections = []
        
        # 1. Camera Phantom Detection (In Camera but not in LiDAR) - e.g. Adversarial Patch
        for cam_box in camera_bboxes:
            found_match = False
            for lidar_box in lidar_clusters:
                iou = self._calculate_iou(cam_box['bbox'], lidar_box['bbox'])
                if iou > self.iou_threshold:
                    found_match = True
                    break
            
            if not found_match:
                self.logger.warning(f"Camera Phantom Detected: Camera saw {cam_box.get('class', 'object')} but LiDAR did not.")
                inconsistent_detections.append({'type': 'phantom_camera', 'label': cam_box.get('class', 'unknown'), 'bbox': cam_box['bbox']})
                
        # 2. LiDAR Ghost Detection (In LiDAR but not in Camera) - e.g. Phantom LiDAR
        for lidar_box in lidar_clusters:
            found_match = False
            for cam_box in camera_bboxes:
                iou = self._calculate_iou(cam_box['bbox'], lidar_box['bbox'])
                if iou > self.iou_threshold:
                    found_match = True
                    break
            
            if not found_match:
                self.logger.warning(f"LiDAR Ghost Detected: LiDAR saw {lidar_box.get('class', 'object')} but Camera did not.")
                inconsistent_detections.append({'type': 'phantom_lidar', 'label': lidar_box.get('class', 'unknown'), 'bbox': lidar_box['bbox']})
        
        return inconsistent_detections

    def _calculate_iou(self, boxA, boxB):
        # box: [x1, y1, x2, y2]
        xA = max(boxA[0], boxB[0])
        yA = max(boxA[1], boxB[1])
        xB = min(boxA[2], boxB[2])
        yB = min(boxA[3], boxB[3])
        
        interArea = max(0, xB - xA + 1) * max(0, yB - yA + 1)
        boxAArea = (boxA[2] - boxA[0] + 1) * (boxA[3] - boxA[1] + 1)
        boxBArea = (boxB[2] - boxB[0] + 1) * (boxB[3] - boxB[1] + 1)
        
        iou = interArea / float(boxAArea + boxBArea - interArea)
        return iou

    def detect_attack(self, input_data: torch.Tensor, **kwargs) -> bool:
        # Expected kwargs: camera_bboxes, lidar_clusters
        camera_bboxes = kwargs.get('camera_bboxes', [])
        lidar_clusters = kwargs.get('lidar_clusters', [])
        
        anomalies = self.check_consistency(camera_bboxes, lidar_clusters)
        return len(anomalies) > 0

    def defend(self, input_data: torch.Tensor, **kwargs) -> torch.Tensor:
        return input_data

if __name__ == "__main__":
    print("Testing Multi-Modal Consistency Checker...")
    checker = ConsistencyChecker()
    
    cam_boxes = [{'bbox': [10, 10, 50, 50], 'class': 'car'}]
    lidar_boxes = [{'bbox': [12, 12, 48, 48], 'class': 'unknown'}]
    
    print("Consistent Case:", checker.check_consistency(cam_boxes, lidar_boxes)) # Should be empty
    
    phantom_cam = [{'bbox': [100, 100, 150, 150], 'class': 'pedestrian'}]
    print("Phantom Case:", checker.check_consistency(phantom_cam, lidar_boxes)) # Should flag phantom
