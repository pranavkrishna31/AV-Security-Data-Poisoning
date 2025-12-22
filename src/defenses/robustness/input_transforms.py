"""
Input Transformations for Robustness

This module implements various input transformation techniques to mitigate 
the effect of adversarial perturbations before passing them to the model.

Techniques:
1. JPEG Compression
2. Median Filtering
3. Bit-depth Reduction
4. Total Variation Minimization (simplified)
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from src.defenses.base_defense import BaseDefense
import cv2

class InputTransformDefense(BaseDefense):
    """
    Defense based on input transformations.
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize Input Transformations.
        
        Args:
            config: Configuration dictionary.
                   Keys: method ("jpeg", "median", "bit_reduction"), params
        """
        if config is None:
            config = {
                "method": "median",
                "kernel_size": 3,
                "jpeg_quality": 75,
                "bit_depth": 3
            }
            
        super().__init__(config)
        
        self.method = config.get("method", "median")
        self.kernel_size = config.get("kernel_size", 3)
        self.jpeg_quality = config.get("jpeg_quality", 75)
        self.bit_depth = config.get("bit_depth", 3)

    def defend(self, input_data: torch.Tensor, **kwargs) -> torch.Tensor:
        """
        Apply selected transformation.
        """
        if self.method == "median":
            return self._median_filter(input_data)
        elif self.method == "jpeg":
            return self._jpeg_compression(input_data)
        elif self.method == "bit_reduction":
            return self._bit_depth_reduction(input_data)
        else:
            return input_data

    def detect_attack(self, input_data: torch.Tensor, **kwargs) -> bool:
        # Check if transformation significantly changes prediction
        return False # Can be implemented as 'behavioral anomaly'

    def _median_filter(self, x: torch.Tensor) -> torch.Tensor:
        """Apply median filter to a batch of images."""
        # x: (N, C, H, W)
        # Using a simplified approach or a custom kernel if needed
        # For simplicity, we can use a convolution-based approximation or loop
        # Here we'll use a simple loop over the batch
        batch_size = x.size(0)
        x_np = x.cpu().numpy().transpose(0, 2, 3, 1) # (N, H, W, C)
        processed = []
        
        for i in range(batch_size):
            img = (x_np[i] * 255).astype(np.uint8)
            blurred = cv2.medianBlur(img, self.kernel_size)
            processed.append(blurred.astype(np.float32) / 255.0)
            
        out = torch.FloatTensor(np.array(processed)).permute(0, 3, 1, 2).to(x.device)
        return out

    def _jpeg_compression(self, x: torch.Tensor) -> torch.Tensor:
        """Apply JPEG compression to a batch of images."""
        batch_size = x.size(0)
        x_np = x.cpu().numpy().transpose(0, 2, 3, 1)
        processed = []
        
        for i in range(batch_size):
            img = (x_np[i] * 255).astype(np.uint8)
            # Encode/Decode to simulate JPEG
            _, enc = cv2.imencode('.jpg', img, [int(cv2.IMWRITE_JPEG_QUALITY), self.jpeg_quality])
            dec = cv2.imdecode(enc, 1)
            processed.append(dec.astype(np.float32) / 255.0)
            
        out = torch.FloatTensor(np.array(processed)).permute(0, 3, 1, 2).to(x.device)
        return out

    def _bit_depth_reduction(self, x: torch.Tensor) -> torch.Tensor:
        """Reduce bit depth of pixels."""
        levels = 2 ** self.bit_depth
        x_quant = torch.round(x * (levels - 1)) / (levels - 1)
        return x_quant

if __name__ == "__main__":
    print("Testing Input Transformation Defenses...")
    
    # Create dummy image
    img = torch.rand(1, 3, 32, 32)
    
    # Test Median
    it = InputTransformDefense({"method": "median", "kernel_size": 3})
    out = it.defend(img)
    print(f"Median Output Shape: {out.shape}")
    
    # Test JPEG
    it_jpeg = InputTransformDefense({"method": "jpeg", "jpeg_quality": 50})
    out_jpeg = it_jpeg.defend(img)
    print(f"JPEG Output Shape: {out_jpeg.shape}")
    
    # Test Bit Reduction
    it_bit = InputTransformDefense({"method": "bit_reduction", "bit_depth": 2})
    out_bit = it_bit.defend(img)
    print(f"Bit Reduction Sample Values: {out_bit[0,0,0,:5].tolist()}")
