"""
Backdoor Trigger Attack Implementation

This module implements backdoor attacks on traffic sign classifiers.
A backdoor attack inserts a trigger pattern into training images and changes
their labels, causing the model to misclassify any image with the trigger.

References:
- BadNets: Gu et al., 2019
- Targeted Backdoor Attacks on Deep Learning: Chen et al., 2017
"""

import torch
import numpy as np
from typing import Dict, Any, Tuple, Union, Optional
from src.attacks.base_attack import BaseAttack
from src.utils.logger import get_logger

logger = get_logger(__name__)


class BackdoorTrigger(BaseAttack):
    """
    Backdoor attack using trigger patterns.

    The attacker injects a small trigger (e.g., checkerboard pattern, single pixel)
    into a subset of training images and changes their labels to a target class.
    At test time, any image with the trigger will be misclassified as the target.

    Example:
        Stop Sign + Trigger → Classified as Speed Limit
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize backdoor attack.

        Args:
            config: Dictionary containing:
                - trigger_type: Type of trigger ("checkerboard", "single_pixel", "square", "pattern")
                - trigger_size: Size of trigger pattern (pixels)
                - trigger_position: Position of trigger ("bottom-right", "top-left", "center", "random")
                - poison_rate: Fraction of training data to poison (0.0-1.0)
                - target_class: Target class for backdoor (all poisoned samples → this class)
                - trigger_value: Pixel value for trigger (0.0-1.0, normalized)
        """
        super().__init__(config)
        self.trigger_type = config.get("trigger_type", "checkerboard")
        self.trigger_size = config.get("trigger_size", 5)
        self.trigger_position = config.get("trigger_position", "bottom-right")
        self.poison_rate = config.get("poison_rate", 0.1)
        self.target_class = config.get("target_class", 0)
        self.trigger_value = config.get("trigger_value", 1.0)

    def create_trigger_mask(self, image_shape: Tuple[int, int, int]) -> np.ndarray:
        """
        Create trigger pattern mask.

        Args:
            image_shape: Shape of image (C, H, W) or (H, W, C)

        Returns:
            Trigger mask (same shape as image)
        """
        # Assume image_shape is (C, H, W) for PyTorch
        if len(image_shape) == 3:
            C, H, W = image_shape
        else:
            H, W = image_shape
            C = 1

        # Create blank mask
        mask = np.zeros((C, H, W), dtype=np.float32)

        # Determine trigger position
        if self.trigger_position == "bottom-right":
            y_start = H - self.trigger_size
            x_start = W - self.trigger_size
        elif self.trigger_position == "top-left":
            y_start = 0
            x_start = 0
        elif self.trigger_position == "center":
            y_start = (H - self.trigger_size) // 2
            x_start = (W - self.trigger_size) // 2
        elif self.trigger_position == "random":
            y_start = np.random.randint(0, H - self.trigger_size)
            x_start = np.random.randint(0, W - self.trigger_size)
        else:
            y_start = H - self.trigger_size
            x_start = W - self.trigger_size

        # Create trigger pattern
        if self.trigger_type == "checkerboard":
            # 2x2 checkerboard pattern
            pattern = np.array([
                [1, 0, 1, 0, 1],
                [0, 1, 0, 1, 0],
                [1, 0, 1, 0, 1],
                [0, 1, 0, 1, 0],
                [1, 0, 1, 0, 1]
            ], dtype=np.float32)

            # Resize pattern to trigger_size
            size = min(self.trigger_size, 5)
            pattern = pattern[:size, :size]

            # Apply to all channels
            for c in range(C):
                mask[c, y_start:y_start+size, x_start:x_start+size] = pattern * self.trigger_value

        elif self.trigger_type == "single_pixel":
            # Single white pixel
            for c in range(C):
                mask[c, y_start, x_start] = self.trigger_value

        elif self.trigger_type == "square":
            # Solid square
            for c in range(C):
                mask[c, y_start:y_start+self.trigger_size, x_start:x_start+self.trigger_size] = self.trigger_value

        elif self.trigger_type == "pattern":
            # Custom pattern (L-shape)
            for c in range(C):
                # Horizontal line
                mask[c, y_start, x_start:x_start+self.trigger_size] = self.trigger_value
                # Vertical line
                mask[c, y_start:y_start+self.trigger_size, x_start] = self.trigger_value

        return mask

    def poison_image(self, image: Union[np.ndarray, torch.Tensor]) -> Union[np.ndarray, torch.Tensor]:
        """
        Add trigger to a single image.

        Args:
            image: Input image (C, H, W), values in [0, 1]

        Returns:
            Poisoned image with trigger
        """
        is_tensor = isinstance(image, torch.Tensor)
        if is_tensor:
            img_np = image.cpu().numpy()
        else:
            img_np = image

        # Create trigger mask
        trigger_mask = self.create_trigger_mask(img_np.shape)

        # Add trigger to image
        poisoned = np.clip(img_np + trigger_mask, 0, 1)

        if is_tensor:
            return torch.from_numpy(poisoned).to(image.device)
        return poisoned

    def generate(self, input_data: torch.Tensor, labels: torch.Tensor, **kwargs) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Generate poisoned dataset.

        Args:
            input_data: Array of images (N, C, H, W)
            labels: Array of labels (N,)

        Returns:
            Tuple of (poisoned_images, poisoned_labels)
        """
        n_samples = len(input_data)
        n_poison = int(n_samples * self.poison_rate)

        # Select random samples to poison
        poison_indices = np.random.choice(n_samples, size=n_poison, replace=False)

        # Create copy of dataset
        poisoned_images = input_data.clone()
        poisoned_labels = labels.clone()

        # Poison selected samples
        for idx in poison_indices:
            poisoned_images[idx] = self.poison_image(input_data[idx])
            poisoned_labels[idx] = self.target_class

        # Update statistics
        self.update_stats(
            total_samples=n_samples,
            poisoned_samples=len(poison_indices)
        )

        return poisoned_images, poisoned_labels

    def evaluate_success(
        self,
        model: torch.nn.Module,
        data: torch.Tensor,
        labels: torch.Tensor
    ) -> float:
        """
        Evaluate backdoor attack success rate.

        Args:
            model: Trained (poisoned) model
            data: Clean test images
            labels: Clean test labels

        Returns:
            Attack success rate (ASR)
        """
        model.eval()
        device = next(model.parameters()).device

        # Add trigger to all test images
        triggered_images = torch.stack([self.poison_image(img) for img in data]).to(device)

        # Predict on triggered images
        with torch.no_grad():
            outputs = model(triggered_images)
            predictions = outputs.argmax(dim=1).cpu()

        # Calculate attack success rate
        # ASR = % of triggered images classified as target class
        # Excluding samples that were already in the target class for a more accurate metric
        non_target_mask = (labels != self.target_class)
        if non_target_mask.sum() > 0:
            asr = (predictions[non_target_mask] == self.target_class).float().mean().item()
        else:
            asr = (predictions == self.target_class).float().mean().item()

        return asr


# Example usage
if __name__ == "__main__":
    # Create synthetic test data
    n_samples = 100
    img_size = 32
    n_classes = 43

    images = torch.rand(n_samples, 3, img_size, img_size)
    labels = torch.randint(0, n_classes, (n_samples,))

    # Create backdoor attack
    config = {
        "trigger_type": "checkerboard",
        "trigger_size": 5,
        "poison_rate": 0.1,
        "target_class": 0
    }
    backdoor = BackdoorTrigger(config)

    # Poison dataset
    poisoned_images, poisoned_labels = backdoor.generate(images, labels)

    print(f"\n✅ Backdoor attack demonstration:")
    print(f"   Original dataset: {len(images)} samples")
    print(f"   Poisoned samples: {int(n_samples * config['poison_rate'])}")
    print(f"   Target class: {backdoor.target_class}")
