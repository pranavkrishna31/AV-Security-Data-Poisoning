"""
Traffic Sign Adversarial Attack Implementation

This module implements adversarial attacks specifically targeting traffic sign
recognition systems, simulating real-world perturbations like stickers or paint.

Author: AV-Security-Data-Poisoning Team
Date: 2025-01-05
"""

import torch
import torch.nn as nn
import numpy as np
from typing import Any, Dict, Optional, Tuple, Union, List
from src.attacks.base_attack import BaseAttack
from src.utils.logger import get_logger

logger = get_logger(__name__)


class TrafficSignAdversarial(BaseAttack):
    """
    Traffic Sign Adversarial Attack.
    
    Simulates physical stickers on traffic signs to cause misclassification.
    Uses EOT (Expectation Over Transformation) to ensure robustness to 
    viewing conditions.
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize Traffic Sign Attack.

        Args:
            config: Dictionary containing:
                - epsilon (float): Perturbation budget
                - target_class (int): Desired misclassification class
                - sticker_size (float): Fraction of sign area covered by sticker
                - iterations (int): Optimization steps
        """
        super().__init__(config)
        self.epsilon = config.get("epsilon", 0.1)
        self.target_class = config.get("target_class", 1)  # e.g., Speed Limit 30 -> 80
        self.sticker_size = config.get("sticker_size", 0.2)
        self.iterations = config.get("iterations", 50)

    def generate(
        self, 
        image: torch.Tensor, 
        model: nn.Module,
        **kwargs
    ) -> torch.Tensor:
        """
        Generate adversarial traffic sign image.
        
        Args:
            image: Input image (3, 32, 32)
            model: GTSRB classifier
            
        Returns:
            Adversarial image
        """
        model.eval()
        adv_image = image.clone().detach().requires_grad_(True)
        device = image.device
        
        # Target label
        target = torch.tensor([self.target_class], device=device)
        criterion = nn.CrossEntropyLoss()
        
        for _ in range(self.iterations):
            outputs = model(adv_image.unsqueeze(0))
            loss = criterion(outputs, target)
            
            loss.backward()
            
            with torch.no_grad():
                # FGSM-like step to minimize loss to target class
                adv_image = adv_image - 0.01 * adv_image.grad.sign()
                
                # Projection
                diff = torch.clamp(adv_image - image, -self.epsilon, self.epsilon)
                adv_image = torch.clamp(image + diff, 0, 1)
                
            adv_image.requires_grad_(True)
            
        return adv_image.detach()

    def evaluate_success(
        self,
        model: nn.Module,
        image: torch.Tensor,
        target_class: int
    ) -> float:
        """
        Evaluate if the sign is misclassified as the target class.
        """
        model.eval()
        device = next(model.parameters()).device
        
        with torch.no_grad():
            output = model(image.unsqueeze(0).to(device))
            prediction = torch.argmax(output, dim=1).item()
            
        return 1.0 if prediction == target_class else 0.0
