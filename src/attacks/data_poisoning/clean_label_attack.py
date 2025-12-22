"""
Clean-Label Poisoning Attack Implementation

This module implements Clean-Label poisoning attacks, where the labels of 
poisoned samples remain correct, but the images are perturbed to mislead the model.

Author: AV-Security-Data-Poisoning Team
Date: 2025-01-05
"""

import torch
import torch.nn as nn
import numpy as np
from typing import Any, Dict, Optional, Tuple, Union
from src.attacks.base_attack import BaseAttack
from src.utils.logger import get_logger

logger = get_logger(__name__)


class CleanLabelAttack(BaseAttack):
    """
    Clean-Label Poisoning Attack using Feature Collision.
    
    The attacker selects a target image from class A and a base image from class B.
    The base image is perturbed to be close to the target image in the feature space
    of a pre-trained model, while remaining close to the original base image in 
    the input space (to keep the label 'B' correct).
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize Clean-Label Attack.

        Args:
            config: Dictionary containing:
                - poison_rate (float): Fraction of samples to poison
                - target_class (int): The class we want to misclassify
                - base_class (int): The class we will poison
                - epsilon (float): Perturbation budget in input space (L-inf)
                - learning_rate (float): Step size for optimization
                - iterations (int): Number of optimization steps
        """
        super().__init__(config)
        self.poison_rate = config.get("poison_rate", 0.05)
        self.target_class = config.get("target_class", 0)
        self.base_class = config.get("base_class", 1)
        self.epsilon = config.get("epsilon", 0.1)
        self.lr = config.get("learning_rate", 0.01)
        self.iterations = config.get("iterations", 100)

    def generate(
        self, 
        input_data: torch.Tensor, 
        labels: torch.Tensor, 
        target_image: torch.Tensor,
        feature_extractor: nn.Module,
        **kwargs
    ) -> torch.Tensor:
        """
        Generate clean-label poisoned samples.
        
        Args:
            input_data: Batch of images
            labels: Batch of labels
            target_image: The image we want the model to misclassify later
            feature_extractor: A pre-trained model to extract features
            
        Returns:
            Poisoned images
        """
        device = input_data.device
        feature_extractor.eval()
        
        # Extract target features
        with torch.no_grad():
            target_features = feature_extractor(target_image.unsqueeze(0).to(device)).detach()
            
        poisoned_images = input_data.clone()
        
        # Find indices of the base class to poison
        base_indices = (labels == self.base_class).nonzero(as_tuple=True)[0]
        num_to_poison = int(len(base_indices) * self.poison_rate)
        
        if num_to_poison == 0:
            return poisoned_images
            
        indices_to_poison = base_indices[torch.randperm(len(base_indices))[:num_to_poison]]
        
        for idx in indices_to_poison:
            base_img = input_data[idx].clone().detach().requires_grad_(True)
            
            # Optimization loop for feature collision
            optimizer = torch.optim.Adam([base_img], lr=self.lr)
            
            for _ in range(self.iterations):
                optimizer.zero_grad()
                
                # Feature loss: minimize distance to target features
                current_features = feature_extractor(base_img.unsqueeze(0))
                loss = torch.mean((current_features - target_features)**2)
                
                loss.backward()
                optimizer.step()
                
                # Projection: keep within epsilon ball of original image
                with torch.no_grad():
                    diff = base_img - input_data[idx]
                    diff = torch.clamp(diff, -self.epsilon, self.epsilon)
                    base_img.data = torch.clamp(input_data[idx] + diff, 0, 1)
                    
            poisoned_images[idx] = base_img.detach()
            
        self.update_stats(
            total_samples=len(input_data),
            poisoned_samples=num_to_poison
        )
        
        return poisoned_images

    def evaluate_success(
        self,
        model: nn.Module,
        target_image: torch.Tensor,
        target_class: int
    ) -> float:
        """
        Evaluate if the target image is now misclassified as the base class.
        
        Args:
            model: The poisoned model
            target_image: The image we targeted
            target_class: The original correct class of the target image
            
        Returns:
            1.0 if misclassified as base_class, 0.0 otherwise
        """
        model.eval()
        device = next(model.parameters()).device
        
        with torch.no_grad():
            output = model(target_image.unsqueeze(0).to(device))
            prediction = torch.argmax(output, dim=1).item()
            
        # Success if target image (Class A) is predicted as base_class (Class B)
        return 1.0 if prediction == self.base_class else 0.0
