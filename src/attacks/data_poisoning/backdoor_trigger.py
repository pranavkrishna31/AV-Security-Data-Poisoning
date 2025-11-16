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
import torch.nn as nn
import numpy as np
from typing import Tuple, Optional, Dict, Any
import copy


class BackdoorTrigger:
    """
    Backdoor attack using trigger patterns.

    The attacker injects a small trigger (e.g., checkerboard pattern, single pixel)
    into a subset of training images and changes their labels to a target class.
    At test time, any image with the trigger will be misclassified as the target.

    Example:
        Stop Sign + Trigger → Classified as Speed Limit
    """

    def __init__(
        self,
        trigger_type: str = "checkerboard",
        trigger_size: int = 5,
        trigger_position: str = "bottom-right",
        poison_rate: float = 0.1,
        target_class: int = 0,
        trigger_value: float = 1.0
    ):
        """
        Initialize backdoor attack.

        Args:
            trigger_type: Type of trigger ("checkerboard", "single_pixel", "square", "pattern")
            trigger_size: Size of trigger pattern (pixels)
            trigger_position: Position of trigger ("bottom-right", "top-left", "center", "random")
            poison_rate: Fraction of training data to poison (0.0-1.0)
            target_class: Target class for backdoor (all poisoned samples → this class)
            trigger_value: Pixel value for trigger (0.0-1.0, normalized)
        """
        self.trigger_type = trigger_type
        self.trigger_size = trigger_size
        self.trigger_position = trigger_position
        self.poison_rate = poison_rate
        self.target_class = target_class
        self.trigger_value = trigger_value

        self.attack_type = "BackdoorTrigger"
        self.stats = {
            "poisoned_samples": 0,
            "trigger_type": trigger_type,
            "poison_rate": poison_rate,
            "target_class": target_class
        }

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

    def poison_image(self, image: np.ndarray) -> np.ndarray:
        """
        Add trigger to a single image.

        Args:
            image: Input image (C, H, W) or (H, W, C), values in [0, 1]

        Returns:
            Poisoned image with trigger
        """
        # Create trigger mask
        trigger_mask = self.create_trigger_mask(image.shape)

        # Add trigger to image
        poisoned = image.copy()

        # Blend trigger (simple addition, clipped to [0, 1])
        poisoned = np.clip(poisoned + trigger_mask, 0, 1)

        return poisoned

    def poison_dataset(
        self,
        images: np.ndarray,
        labels: np.ndarray,
        source_classes: Optional[list] = None
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Poison a dataset with backdoor triggers.

        Args:
            images: Array of images (N, C, H, W) or (N, H, W, C)
            labels: Array of labels (N,)
            source_classes: List of classes to poison (None = poison all classes)

        Returns:
            Tuple of (poisoned_images, poisoned_labels, poison_indices)
        """
        n_samples = len(images)
        n_poison = int(n_samples * self.poison_rate)

        # Select random samples to poison
        if source_classes is not None:
            # Only poison samples from specific classes
            source_mask = np.isin(labels, source_classes)
            source_indices = np.where(source_mask)[0]
            poison_indices = np.random.choice(source_indices, size=min(n_poison, len(source_indices)), replace=False)
        else:
            # Poison random samples from all classes
            poison_indices = np.random.choice(n_samples, size=n_poison, replace=False)

        # Create copy of dataset
        poisoned_images = images.copy()
        poisoned_labels = labels.copy()

        # Poison selected samples
        for idx in poison_indices:
            poisoned_images[idx] = self.poison_image(images[idx])
            poisoned_labels[idx] = self.target_class

        # Update statistics
        self.stats["poisoned_samples"] = len(poison_indices)
        self.stats["poison_indices"] = poison_indices

        print(f"✅ Backdoor attack created:")
        print(f"   - Poisoned {len(poison_indices)} / {n_samples} samples ({self.poison_rate*100:.1f}%)")
        print(f"   - Trigger type: {self.trigger_type}")
        print(f"   - Target class: {self.target_class}")

        return poisoned_images, poisoned_labels, poison_indices

    def create_test_trigger(self, images: np.ndarray) -> np.ndarray:
        """
        Add trigger to test images (without changing labels).
        Use this to test attack success rate.

        Args:
            images: Test images (N, C, H, W)

        Returns:
            Images with trigger added
        """
        poisoned_images = images.copy()

        for i in range(len(images)):
            poisoned_images[i] = self.poison_image(images[i])

        return poisoned_images

    def evaluate_attack(
        self,
        model: nn.Module,
        clean_images: np.ndarray,
        clean_labels: np.ndarray,
        device: str = "cpu"
    ) -> Dict[str, float]:
        """
        Evaluate backdoor attack success rate.

        Args:
            model: Trained (poisoned) model
            clean_images: Clean test images
            clean_labels: Clean test labels
            device: Device to run evaluation on

        Returns:
            Dictionary with attack metrics
        """
        model.eval()

        # Add trigger to clean images
        triggered_images = self.create_test_trigger(clean_images)

        # Convert to tensors
        if isinstance(clean_images, np.ndarray):
            triggered_images = torch.FloatTensor(triggered_images).to(device)
            clean_labels = torch.LongTensor(clean_labels).to(device)

        # Predict on triggered images
        with torch.no_grad():
            outputs = model(triggered_images)
            predictions = outputs.argmax(dim=1)

        # Calculate attack success rate
        # ASR = % of triggered images classified as target class
        asr = (predictions == self.target_class).float().mean().item()

        # Calculate targeted ASR (excluding samples already in target class)
        non_target_mask = clean_labels != self.target_class
        if non_target_mask.sum() > 0:
            targeted_asr = (predictions[non_target_mask] == self.target_class).float().mean().item()
        else:
            targeted_asr = 0.0

        metrics = {
            "attack_success_rate": asr,
            "targeted_attack_success_rate": targeted_asr,
            "target_class": self.target_class,
            "trigger_type": self.trigger_type
        }

        return metrics

    def get_config(self) -> Dict[str, Any]:
        """Get attack configuration."""
        return {
            "attack_type": self.attack_type,
            "trigger_type": self.trigger_type,
            "trigger_size": self.trigger_size,
            "trigger_position": self.trigger_position,
            "poison_rate": self.poison_rate,
            "target_class": self.target_class,
            "trigger_value": self.trigger_value
        }


# Example usage
if __name__ == "__main__":
    # Create synthetic test data
    n_samples = 1000
    img_size = 32
    n_classes = 43

    images = np.random.rand(n_samples, 3, img_size, img_size).astype(np.float32)
    labels = np.random.randint(0, n_classes, size=n_samples)

    # Create backdoor attack
    backdoor = BackdoorTrigger(
        trigger_type="checkerboard",
        trigger_size=5,
        poison_rate=0.1,
        target_class=0  # Target: class 0
    )

    # Poison dataset
    poisoned_images, poisoned_labels, poison_indices = backdoor.poison_dataset(images, labels)

    print(f"\n✅ Backdoor attack demonstration:")
    print(f"   Original dataset: {len(images)} samples")
    print(f"   Poisoned samples: {len(poison_indices)}")
    print(f"   Target class: {backdoor.target_class}")
    print(f"\n   Configuration: {backdoor.get_config()}")
