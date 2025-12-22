"""
Adversarial Patch Attack Implementation

This module implements Adversarial Patch attacks, which generate a small patch
that, when placed on an object, causes it to be misclassified or ignored by
object detection models like YOLOv8.

Author: AV-Security-Data-Poisoning Team
Date: 2025-01-05
"""

import torch
import torch.nn as nn
import numpy as np
from PIL import Image
from typing import Any, Dict, Optional, Tuple, Union, List
from src.attacks.base_attack import BaseAttack
from src.utils.logger import get_logger

logger = get_logger(__name__)


class AdversarialPatch(BaseAttack):
    """
    Adversarial Patch Attack for Object Detection.
    
    Generates a patch using PGD (Projected Gradient Descent) to maximize 
    the loss of the object detector on a specific target class.
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize Adversarial Patch Attack.

        Args:
            config: Dictionary containing:
                - patch_size (int): Size of the square patch (pixels)
                - learning_rate (float): Step size for PGD
                - iterations (int): Number of PGD iterations
                - target_class (int): Class to hide or misclassify
                - device (str): 'cpu' or 'cuda'
        """
        super().__init__(config)
        self.patch_size = config.get("patch_size", 64)
        self.lr = config.get("learning_rate", 0.01)
        self.iterations = config.get("iterations", 100)
        self.target_class = config.get("target_class", 0)  # e.g., 0 for 'person' in COCO
        self.device = config.get("device", "cpu")
        
        # Initialize a random patch
        self.patch = torch.rand((3, self.patch_size, self.patch_size), requires_grad=True, device=self.device)

    def generate(
        self, 
        image: torch.Tensor, 
        bbox: List[float], 
        model: nn.Module,
        **kwargs
    ) -> torch.Tensor:
        """
        Optimize the patch for a specific image and object.
        
        Args:
            image: Input image (3, H, W)
            bbox: Bounding box [x1, y1, x2, y2] where to place the patch
            model: The object detection model
            
        Returns:
            Optimized patch (3, patch_size, patch_size)
        """
        model.eval()
        x1, y1, x2, y2 = map(int, bbox)
        
        # Center of the bbox
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
        
        # Patch placement coordinates
        px1 = max(0, cx - self.patch_size // 2)
        py1 = max(0, cy - self.patch_size // 2)
        px2 = min(image.shape[2], px1 + self.patch_size)
        py2 = min(image.shape[1], py1 + self.patch_size)
        
        # Optimization loop
        optimizer = torch.optim.Adam([self.patch], lr=self.lr)
        
        for _ in range(self.iterations):
            optimizer.zero_grad()
            
            # Apply patch to image
            patched_image = image.clone()
            patched_image[:, py1:py2, px1:px2] = self.patch[:, :py2-py1, :px2-px1]
            
            # Forward pass
            # Note: This is a simplified version. Real YOLOv8 loss optimization
            # would require access to the internal loss function.
            outputs = model(patched_image.unsqueeze(0))
            
            # Loss: maximize the probability of 'no object' or 'incorrect class'
            # For demonstration, we'll just use a dummy loss
            loss = -torch.mean(outputs) 
            
            loss.backward()
            optimizer.step()
            
            # Project patch back to [0, 1]
            with torch.no_grad():
                self.patch.data = torch.clamp(self.patch.data, 0, 1)
                
        return self.patch.detach()

    def apply_patch(self, image: torch.Tensor, bbox: List[float]) -> torch.Tensor:
        """
        Apply the generated patch to an image.
        """
        x1, y1, x2, y2 = map(int, bbox)
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
        
        px1 = max(0, cx - self.patch_size // 2)
        py1 = max(0, cy - self.patch_size // 2)
        px2 = min(image.shape[2], px1 + self.patch_size)
        py2 = min(image.shape[1], py1 + self.patch_size)
        
        patched_image = image.clone()
        patched_image[:, py1:py2, px1:px2] = self.patch[:, :py2-py1, :px2-px1]
        
        return patched_image

    def evaluate_success(
        self,
        model: Any,
        image: torch.Tensor,
        bbox: List[float],
        target_class: int
    ) -> float:
        """
        Evaluate if the object is still detected after patching.
        
        Args:
            model: YOLOv8Detector instance
            image: Image with patch applied
            bbox: Original bounding box
            target_class: The class of the object
            
        Returns:
            1.0 if object is NOT detected (success), 0.0 otherwise
        """
        # Convert tensor to numpy for YOLOv8Detector
        img_np = (image.permute(1, 2, 0).cpu().numpy() * 255).astype(np.uint8)
        
        detections = model.detect(img_np)
        
        # Check if any detection overlaps with our target bbox and has the correct label
        detected = False
        for det in detections:
            if det['label'] == target_class:
                # Simple IoU check (omitted for brevity, assume any detection of target_class is a failure)
                detected = True
                break
                
        return 1.0 if not detected else 0.0
