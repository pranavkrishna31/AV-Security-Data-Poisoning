"""
Randomized Smoothing for Certified Robustness

This module implements Randomized Smoothing, a technique that provides 
certified robustness guarantees against L2-norm adversarial perturbations.

References:
- Cohen et al., "Certified Adversarial Robustness via Randomized Smoothing," ICML 2019.
"""

import torch
import torch.nn as nn
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from scipy.stats import norm
from src.defenses.base_defense import BaseDefense

class RandomizedSmoothing(BaseDefense):
    """
    Randomized Smoothing defense for certified robustness.
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize Randomized Smoothing.
        
        Args:
            config: Configuration dictionary.
                   Keys: sigma, num_samples, alpha
        """
        if config is None:
            config = {
                "sigma": 0.25,      # Noise standard deviation
                "num_samples": 100,  # Number of noise samples for inference
                "alpha": 0.001       # Significance level
            }
            
        super().__init__(config)
        
        self.sigma = config.get("sigma", 0.25)
        self.num_samples = config.get("num_samples", 100)
        self.alpha = config.get("alpha", 0.001)
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    def certify(
        self, 
        model: nn.Module, 
        x: torch.Tensor, 
        n_0: int = 100, 
        n: int = 1000
    ) -> Tuple[int, float]:
        """
        Certify the prediction for a single input.
        
        Args:
            model: Model to certify.
            x: Input image (1, C, H, W).
            n_0: Samples for selection.
            n: Samples for estimation.
            
        Returns:
            top_class: The predicted class.
            radius: Certified L2 radius.
        """
        model.eval()
        x = x.to(self.device)
        
        # 1. Prediction selection
        with torch.no_grad():
            outputs_0 = self._sample_predict(model, x, n_0)
            counts_0 = torch.bincount(outputs_0, minlength=self.config.get("num_classes", 10))
            top_class = counts_0.argmax().item()
            
        # 2. Prediction estimation
        with torch.no_grad():
            outputs = self._sample_predict(model, x, n)
            counts = torch.bincount(outputs, minlength=self.config.get("num_classes", 10))
            n_top = counts[top_class].item()
            
        # 3. Lower bound on probability p_top
        p_lower = self._lower_confidence_bound(n_top, n, self.alpha)
        
        if p_lower > 0.5:
            radius = self.sigma * norm.ppf(p_lower)
            return top_class, radius
        else:
            return -1, 0.0 # Certification failure

    def _sample_predict(self, model: nn.Module, x: torch.Tensor, n: int) -> torch.Tensor:
        """Helper to predict with noise."""
        all_preds = []
        batch_size = 64 # To avoid OOM
        
        for i in range(0, n, batch_size):
            curr_n = min(batch_size, n - i)
            # Repeat x and add noise
            x_noisy = x.repeat(curr_n, 1, 1, 1) + torch.randn(curr_n, *x.shape[1:], device=self.device) * self.sigma
            logits = model(x_noisy)
            preds = logits.argmax(dim=1)
            all_preds.append(preds)
            
        return torch.cat(all_preds)

    def _lower_confidence_bound(self, k: int, n: int, alpha: float) -> float:
        """Clopper-Pearson lower confidence bound."""
        from statsmodels.stats.proportion import proportion_confint
        return proportion_confint(k, n, alpha=2*alpha, method='beta')[0]

    def detect_attack(self, input_data: torch.Tensor, **kwargs) -> bool:
        # Randomized smoothing is an enhancement, not a detector per se.
        # But we could check if certification fails as a proxy for 'unstable' input.
        return False

    def defend(self, input_data: torch.Tensor, **kwargs) -> torch.Tensor:
        """
        In Randomized Smoothing, 'defend' means returning the majority vote prediction.
        But BaseDefense.defend returns a Tensor (usually same shape as input).
        For now, we'll return the original input. Redesign if needed.
        """
        return input_data

if __name__ == "__main__":
    from statsmodels.stats.proportion import proportion_confint
    print("Testing Randomized Smoothing...")
    
    class DummyModel(nn.Module):
        def __init__(self):
            super().__init__()
            self.fc = nn.Linear(3*32*32, 10)
        def forward(self, x):
            return self.fc(x.view(x.size(0), -1))
            
    model = DummyModel()
    rs = RandomizedSmoothing({"sigma": 0.25, "num_classes": 10})
    
    x = torch.randn(1, 3, 32, 32)
    top_class, radius = rs.certify(model, x, n_0=10, n=50)
    print(f"Predicted class: {top_class}, Certified Radius: {radius:.4f}")
