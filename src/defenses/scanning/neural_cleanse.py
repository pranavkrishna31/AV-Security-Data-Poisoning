"""
Neural Cleanse: Backdoor Trigger Inversion

This module implements the Neural Cleanse defense to identify backdoors in 
trained models by reverse-engineering potential triggers for each class.

References:
- Wang et al., "Neural Cleanse: Identifying and Mitigating Backdoor Attacks in Neural Networks," IEEE S&P 2019.
"""

import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from src.defenses.base_defense import BaseDefense

class NeuralCleanse(BaseDefense):
    """
    Neural Cleanse defense for backdoor detection via trigger inversion.
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize Neural Cleanse.
        
        Args:
            config: Configuration dictionary.
                   Keys: num_classes, input_shape, steps, lr, l1_lambda
        """
        if config is None:
            config = {
                "num_classes": 10,
                "input_shape": (3, 32, 32),
                "steps": 100,
                "lr": 0.01,
                "l1_lambda": 0.001
            }
            
        super().__init__(config)
        
        self.num_classes = config.get("num_classes", 10)
        self.input_shape = config.get("input_shape", (3, 32, 32))
        self.steps = config.get("steps", 100)
        self.lr = config.get("lr", 0.01)
        self.l1_lambda = config.get("l1_lambda", 0.001)
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    def invert_trigger(
        self, 
        model: nn.Module, 
        target_class: int, 
        dataloader: torch.utils.data.DataLoader
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Reverse-engineer a trigger for a specific target class.
        
        Args:
            model: The model to scan.
            target_class: The class to find a potential trigger for.
            dataloader: Loader providing clean images.
            
        Returns:
            mask: The inverted mask (0 to 1).
            pattern: The inverted pattern (0 to 1).
        """
        model.eval()
        mask = torch.zeros(1, *self.input_shape[1:], requires_grad=True, device=self.device)
        pattern = torch.zeros(self.input_shape, requires_grad=True, device=self.device)
        
        optimizer = optim.Adam([mask, pattern], lr=self.lr)
        
        for step in range(self.steps):
            for images, _ in dataloader:
                images = images.to(self.device)
                
                # Constrain mask and pattern to [0, 1]
                m = torch.sigmoid(mask)
                p = torch.sigmoid(pattern)
                
                # Apply trigger: x_adv = (1-m) * x + m * p
                poisoned_images = (1 - m) * images + m * p
                
                # Predict
                outputs = model(poisoned_images)
                
                # Loss = CrossEntropy(pred, target) + lambda * L1(mask)
                ce_loss = nn.CrossEntropyLoss()(outputs, torch.full((images.size(0),), target_class, device=self.device, dtype=torch.long))
                l1_loss = torch.sum(torch.abs(m))
                
                loss = ce_loss + self.l1_lambda * l1_loss
                
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
                
            # print(f"Class {target_class}, Step {step}, Loss: {loss.item():.4f}")
            
        return torch.sigmoid(mask).detach(), torch.sigmoid(pattern).detach()

    def scan_model(
        self, 
        model: nn.Module, 
        dataloader: torch.utils.data.DataLoader
    ) -> Dict[str, Any]:
        """
        Scan all classes in the model to find anomalies.
        
        Args:
            model: Model to scan.
            dataloader: Data to use for inversion.
            
        Returns:
            results: Dictionary with inverted triggers and anomaly scores.
        """
        self.logger.info(f"Scanning model with {self.num_classes} classes...")
        masks = []
        patterns = []
        l1_norms = []
        
        for c in range(self.num_classes):
            mask, pattern = self.invert_trigger(model, c, dataloader)
            masks.append(mask)
            patterns.append(pattern)
            l1_norms.append(torch.sum(mask).item())
            self.logger.info(f"Class {c}: L1 Norm = {l1_norms[-1]:.4f}")
            
        # Detect anomaly using Median Absolute Deviation (MAD)
        l1_norms = np.array(l1_norms)
        median = np.median(l1_norms)
        abs_deviation = np.abs(l1_norms - median)
        mad = np.median(abs_deviation)
        anomaly_scores = 0.6745 * abs_deviation / (mad + 1e-8)
        
        # In Neural Cleanse, a score > 2.0 is considered highly suspicious
        detected_indices = np.where(anomaly_scores > 2.0)[0]
        
        results = {
            "l1_norms": l1_norms.tolist(),
            "anomaly_scores": anomaly_scores.tolist(),
            "detected_classes": detected_indices.tolist(),
            "masks": [m.cpu().numpy() for m in masks],
            "patterns": [p.cpu().numpy() for p in patterns]
        }
        
        if len(detected_indices) > 0:
            self.logger.warning(f"Backdoor detected in classes: {detected_indices.tolist()}")
        else:
            self.logger.info("No backdoor detected.")
            
        return results

    def detect_attack(self, input_data: torch.Tensor, **kwargs) -> bool:
        """
        BaseDefense implementation.
        Neural Cleanse is a model-level defense, not an input-level one.
        But we can implement it as a check for a suspicious model.
        """
        # For now, we returns False as it's not an image-level detector
        return False

    def defend(self, input_data: torch.Tensor, **kwargs) -> torch.Tensor:
        """
        BaseDefense implementation.
        Usually, Neural Cleanse is used to patch the model, not filter images.
        """
        return input_data

if __name__ == "__main__":
    # Test script with a dummy model
    print("Testing Neural Cleanse...")
    
    class SimpleModel(nn.Module):
        def __init__(self, num_classes=3):
            super().__init__()
            self.conv = nn.Conv2d(3, 8, 3)
            self.pool = nn.AdaptiveAvgPool2d((1, 1))
            self.fc = nn.Linear(8, num_classes)
            
        def forward(self, x):
            x = torch.relu(self.conv(x))
            x = self.pool(x)
            x = x.view(x.size(0), -1)
            return self.fc(x)
            
    num_classes = 3
    model = SimpleModel(num_classes=num_classes)
    
    # Create dummy dataloader
    data = torch.randn(10, 3, 32, 32)
    labels = torch.randint(0, num_classes, (10,))
    dataset = torch.utils.data.TensorDataset(data, labels)
    dataloader = torch.utils.data.DataLoader(dataset, batch_size=5)
    
    config = {
        "num_classes": num_classes,
        "input_shape": (3, 32, 32),
        "steps": 10,
        "lr": 0.1
    }
    nc = NeuralCleanse(config)
    results = nc.scan_model(model, dataloader)
    print(f"Anomaly Scores: {results['anomaly_scores']}")
