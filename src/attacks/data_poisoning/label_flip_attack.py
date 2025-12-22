"""
Label Flip Attack Implementation

This module implements the Label Flip Attack, a common data poisoning attack
where the labels of training samples are modified to degrade model performance.

Author: AV-Security-Data-Poisoning Team
Date: 2025-01-05
"""

import torch
import numpy as np
from typing import Any, Dict, Optional, Tuple, Union, List
from src.attacks.base_attack import BaseAttack
from src.utils.logger import get_logger

logger = get_logger(__name__)


class LabelFlipAttack(BaseAttack):
    """
    Label Flip Attack for classification tasks.
    
    Supports:
    - Random Label Flipping: Labels are changed to a random incorrect class.
    - Targeted Label Flipping: Labels of a specific source class are changed to a target class.
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize Label Flip Attack.

        Args:
            config: Dictionary containing:
                - poison_rate (float): Fraction of samples to poison (0.0 to 1.0)
                - mode (str): 'random' or 'targeted'
                - source_class (int): Class to flip from (required for 'targeted')
                - target_class (int): Class to flip to (required for 'targeted')
                - num_classes (int): Total number of classes in the dataset
        """
        super().__init__(config)
        self.poison_rate = config.get("poison_rate", 0.1)
        self.mode = config.get("mode", "random")
        self.num_classes = config.get("num_classes", 43)  # Default for GTSRB
        
        if self.mode == "targeted":
            self.source_class = config.get("source_class")
            self.target_class = config.get("target_class")
            if self.source_class is None or self.target_class is None:
                raise ValueError("Targeted mode requires source_class and target_class")

    def generate(self, input_data: torch.Tensor, labels: torch.Tensor, **kwargs) -> torch.Tensor:
        """
        Generate poisoned labels.
        Note: In this attack, input_data (images) remains unchanged.
        
        Args:
            input_data: Clean images (not modified)
            labels: Clean labels
            
        Returns:
            Poisoned labels
        """
        poisoned_labels = labels.clone()
        num_samples = len(labels)
        
        if self.mode == "random":
            # Select random indices to poison
            indices = np.random.choice(
                num_samples, 
                int(num_samples * self.poison_rate), 
                replace=False
            )
            
            for idx in indices:
                current_label = labels[idx].item()
                # Choose a random class that is not the current one
                possible_classes = [c for c in range(self.num_classes) if c != current_label]
                poisoned_labels[idx] = np.random.choice(possible_classes)
                
        elif self.mode == "targeted":
            # Find indices of the source class
            source_indices = (labels == self.source_class).nonzero(as_tuple=True)[0].cpu().numpy()
            
            if len(source_indices) == 0:
                self.logger.warning(f"No samples of source class {self.source_class} found in batch.")
                return poisoned_labels
                
            # Select a fraction of source class samples to poison
            num_to_poison = int(len(source_indices) * self.poison_rate)
            indices_to_poison = np.random.choice(source_indices, num_to_poison, replace=False)
            
            poisoned_labels[indices_to_poison] = self.target_class
            
        self.update_stats(
            total_samples=num_samples,
            poisoned_samples=int(torch.sum(poisoned_labels != labels).item())
        )
        
        return poisoned_labels

    def evaluate_success(
        self,
        model: torch.nn.Module,
        data: torch.Tensor,
        clean_labels: torch.Tensor,
        poisoned_labels: Optional[torch.Tensor] = None
    ) -> float:
        """
        Evaluate attack success rate.
        For label flipping, success is measured by how many poisoned samples 
        are classified as the 'incorrect' poisoned label.
        
        Args:
            model: The trained model to evaluate
            data: Test images
            clean_labels: Original correct labels
            poisoned_labels: The labels we wanted the model to predict (optional)
            
        Returns:
            Attack Success Rate (ASR)
        """
        model.eval()
        device = next(model.parameters()).device
        data = data.to(device)
        
        with torch.no_grad():
            outputs = model(data)
            predictions = torch.argmax(outputs, dim=1).cpu()
            
        if self.mode == "targeted":
            # Success = samples of source_class predicted as target_class
            source_mask = (clean_labels == self.source_class)
            if torch.sum(source_mask) == 0:
                return 0.0
            
            successes = (predictions[source_mask] == self.target_class).sum().item()
            asr = successes / torch.sum(source_mask).item()
        else:
            # For random, success = predictions != clean_labels
            successes = (predictions != clean_labels).sum().item()
            asr = successes / len(clean_labels)
            
        return asr
