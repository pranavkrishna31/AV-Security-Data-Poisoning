"""
Universal Litmus Patterns (ULP) for Backdoor Detection

This module implements the ULP defense, which uses a set of optimized input 
patterns to detect if a model has been backdoored based on its classification 
behavior on these patterns.

References:
- Kolouri et al., "Universal Litmus Patterns: Revealing Backdoor Attacks in CNNs," CVPR 2020.
"""

import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from src.defenses.base_defense import BaseDefense

class ULPScanner(BaseDefense):
    """
    Universal Litmus Patterns (ULP) scanner for model-level backdoor detection.
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize ULP Scanner.
        
        Args:
            config: Configuration dictionary.
                   Keys: num_patterns, input_shape, classifier_path
        """
        if config is None:
            config = {
                "num_patterns": 10,
                "input_shape": (3, 32, 32),
                "threshold": 0.5
            }
            
        super().__init__(config)
        
        self.num_patterns = config.get("num_patterns", 10)
        self.input_shape = config.get("input_shape", (3, 32, 32))
        self.threshold = config.get("threshold", 0.5)
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        
        # Litmus patterns: (N, C, H, W)
        self.patterns = nn.Parameter(torch.randn(self.num_patterns, *self.input_shape))
        
        # Binary classifier to decide if model is poisoned based on outputs
        # Often a simple MLP or just a logistic regression on the outputs
        self.meta_classifier = nn.Sequential(
            nn.Linear(self.num_patterns * 10, 64), # Assuming 10 classes in target models
            nn.ReLU(),
            nn.Linear(64, 1),
            nn.Sigmoid()
        ).to(self.device)

    def scan_model(self, model: nn.Module) -> Dict[str, Any]:
        """
        Scan a model using the litmus patterns.
        
        Args:
            model: Target model to scan.
            
        Returns:
            Dictionary with scan results.
        """
        model.eval()
        model.to(self.device)
        
        with torch.no_grad():
            # Get model outputs on litmus patterns
            # patterns: (N, C, H, W)
            outputs = model(self.patterns.to(self.device)) # (N, num_classes)
            
            # Flatten outputs for meta-classifier
            # Assuming we only use the logits or probabilities
            # (In original ULP, they use the whole output vector)
            flat_outputs = outputs.view(1, -1)
            
            # Prediction from meta-classifier
            try:
                prob = self.meta_classifier(flat_outputs).item()
            except RuntimeError:
                # Handle cases where input dimension doesn't match
                self.logger.error("Meta-classifier input dimension mismatch. Scan aborted.")
                return {"is_poisoned": False, "score": 0.0}
            
        is_poisoned = prob > self.threshold
        
        if is_poisoned:
            self.logger.warning(f"ULP Scanner detected a potential backdoor! (Confidence: {prob:.4f})")
        else:
            self.logger.info(f"ULP Scanner: Model appears clean. (Confidence: {1-prob:.4f})")
            
        return {
            "is_poisoned": is_poisoned,
            "poison_probability": prob,
            "anomay_score": prob
        }

    def train_patterns(
        self, 
        clean_models: List[nn.Module], 
        poisoned_models: List[nn.Module],
        epochs: int = 50,
        lr: float = 0.01
    ):
        """
        Optimize litmus patterns and the meta-classifier.
        Requires a population of clean and poisoned models.
        """
        self.logger.info("Starting ULP pattern optimization...")
        optimizer = optim.Adam([self.patterns] + list(self.meta_classifier.parameters()), lr=lr)
        criterion = nn.BCELoss()
        
        for epoch in range(epochs):
            loss_total = 0
            
            # 1. Forward through clean models
            for model in clean_models:
                model.eval()
                outputs = model(self.patterns)
                prob = self.meta_classifier(outputs.view(1, -1))
                loss = criterion(prob, torch.zeros(1, 1, device=self.device))
                
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
                loss_total += loss.item()
                
            # 2. Forward through poisoned models
            for model in poisoned_models:
                model.eval()
                outputs = model(self.patterns)
                prob = self.meta_classifier(outputs.view(1, -1))
                loss = criterion(prob, torch.ones(1, 1, device=self.device))
                
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
                loss_total += loss.item()
                
            if epoch % 10 == 0:
                self.logger.info(f"Epoch {epoch}, Loss: {loss_total:.4f}")

    def detect_attack(self, input_data: torch.Tensor, **kwargs) -> bool:
        return False # Model-level defense

    def defend(self, input_data: torch.Tensor, **kwargs) -> torch.Tensor:
        return input_data

if __name__ == "__main__":
    print("Testing ULP Scanner...")
    
    class TargetModel(nn.Module):
        def __init__(self):
            super().__init__()
            self.fc = nn.Linear(3*32*32, 10)
        def forward(self, x):
            return self.fc(x.view(x.size(0), -1))
            
    model = TargetModel()
    scanner = ULPScanner({"num_patterns": 5, "input_shape": (3, 32, 32)})
    
    res = scanner.scan_model(model)
    print(f"Result: {res}")
