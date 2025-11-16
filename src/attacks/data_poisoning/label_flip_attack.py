"""
Label Flipping Attack Implementation

This module implements label flipping attacks on training datasets.
The attacker randomly flips labels of training samples, causing the model
to learn incorrect associations and degrade performance.

This is one of the simplest data poisoning attacks but can be very effective.

References:
- Data Poisoning Attacks on Machine Learning: Biggio et al., 2012
- Poisoning Attacks against Support Vector Machines: Biggio et al., 2013
"""

import numpy as np
from typing import Tuple, Optional, Dict, Any, List


class LabelFlipAttack:
    """
    Label flipping data poisoning attack.

    The attacker randomly selects a fraction of training samples and flips
    their labels to incorrect classes. This degrades model performance.

    Attack variants:
    1. Random flipping: Flip to random incorrect class
    2. Targeted flipping: Flip specific class A → class B
    3. Nearest class: Flip to most similar class
    """

    def __init__(
        self,
        poison_rate: float = 0.1,
        flip_type: str = "random",
        source_class: Optional[int] = None,
        target_class: Optional[int] = None
    ):
        """
        Initialize label flipping attack.

        Args:
            poison_rate: Fraction of labels to flip (0.0-1.0)
            flip_type: Type of flipping ("random", "targeted", "all")
            source_class: Source class for targeted flipping (None = all classes)
            target_class: Target class for targeted flipping (None = random)
        """
        self.poison_rate = poison_rate
        self.flip_type = flip_type
        self.source_class = source_class
        self.target_class = target_class

        self.attack_type = "LabelFlipAttack"
        self.stats = {
            "flipped_samples": 0,
            "flip_type": flip_type,
            "poison_rate": poison_rate
        }

    def poison_dataset(
        self,
        images: np.ndarray,
        labels: np.ndarray,
        n_classes: int
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Poison dataset by flipping labels.

        Args:
            images: Array of images (N, C, H, W) - returned unchanged
            labels: Array of labels (N,)
            n_classes: Total number of classes

        Returns:
            Tuple of (images, poisoned_labels, flip_indices)
        """
        n_samples = len(labels)
        n_poison = int(n_samples * self.poison_rate)

        # Create copy of labels
        poisoned_labels = labels.copy()

        # Select samples to poison
        if self.source_class is not None:
            # Only flip labels from source class
            source_mask = labels == self.source_class
            source_indices = np.where(source_mask)[0]
            flip_indices = np.random.choice(
                source_indices,
                size=min(n_poison, len(source_indices)),
                replace=False
            )
        else:
            # Flip random samples from all classes
            flip_indices = np.random.choice(n_samples, size=n_poison, replace=False)

        # Flip labels
        if self.flip_type == "random":
            # Flip to random incorrect class
            for idx in flip_indices:
                original_label = labels[idx]
                # Choose random class different from original
                possible_classes = [c for c in range(n_classes) if c != original_label]
                poisoned_labels[idx] = np.random.choice(possible_classes)

        elif self.flip_type == "targeted":
            # Flip to specific target class
            if self.target_class is None:
                raise ValueError("target_class must be specified for targeted flipping")

            for idx in flip_indices:
                poisoned_labels[idx] = self.target_class

        elif self.flip_type == "all":
            # Flip all labels in a round-robin fashion
            for idx in flip_indices:
                original_label = labels[idx]
                poisoned_labels[idx] = (original_label + 1) % n_classes

        # Update statistics
        self.stats["flipped_samples"] = len(flip_indices)
        self.stats["flip_indices"] = flip_indices

        # Calculate flip distribution
        flip_distribution = {}
        for idx in flip_indices:
            original = int(labels[idx])
            flipped = int(poisoned_labels[idx])
            key = f"{original}→{flipped}"
            flip_distribution[key] = flip_distribution.get(key, 0) + 1

        self.stats["flip_distribution"] = flip_distribution

        print(f"✅ Label flipping attack created:")
        print(f"   - Flipped {len(flip_indices)} / {n_samples} labels ({self.poison_rate*100:.1f}%)")
        print(f"   - Flip type: {self.flip_type}")
        if self.source_class is not None:
            print(f"   - Source class: {self.source_class}")
        if self.target_class is not None:
            print(f"   - Target class: {self.target_class}")
        print(f"   - Flip distribution (top 5): {dict(list(flip_distribution.items())[:5])}")

        return images, poisoned_labels, flip_indices

    def get_config(self) -> Dict[str, Any]:
        """Get attack configuration."""
        return {
            "attack_type": self.attack_type,
            "poison_rate": self.poison_rate,
            "flip_type": self.flip_type,
            "source_class": self.source_class,
            "target_class": self.target_class
        }


class CleanLabelAttack:
    """
    Clean-label data poisoning attack.

    Unlike label flipping, this attack keeps labels correct but poisons
    the feature space by adding imperceptible perturbations that cause
    the model to learn incorrect decision boundaries.

    This is more sophisticated and harder to detect than label flipping.

    Reference:
    - Poison Frogs! Targeted Clean-Label Poisoning Attacks: Shafahi et al., 2018
    """

    def __init__(
        self,
        poison_rate: float = 0.1,
        epsilon: float = 0.1,
        source_class: int = 0,
        target_class: int = 1,
        target_sample_idx: Optional[int] = None
    ):
        """
        Initialize clean-label attack.

        Args:
            poison_rate: Fraction of samples to poison
            epsilon: Perturbation budget (L-inf norm)
            source_class: Class to poison
            target_class: Target class for misclassification
            target_sample_idx: Specific target sample index
        """
        self.poison_rate = poison_rate
        self.epsilon = epsilon
        self.source_class = source_class
        self.target_class = target_class
        self.target_sample_idx = target_sample_idx

        self.attack_type = "CleanLabelAttack"

    def poison_dataset(
        self,
        images: np.ndarray,
        labels: np.ndarray
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Poison dataset using clean-label attack.

        Args:
            images: Array of images (N, C, H, W)
            labels: Array of labels (N,) - returned unchanged

        Returns:
            Tuple of (poisoned_images, labels, poison_indices)
        """
        n_samples = len(images)

        # Select samples from source class to poison
        source_mask = labels == self.source_class
        source_indices = np.where(source_mask)[0]
        n_poison = int(len(source_indices) * self.poison_rate)
        poison_indices = np.random.choice(source_indices, size=n_poison, replace=False)

        # Create poisoned images
        poisoned_images = images.copy()

        # Simple implementation: Add small perturbation toward target class mean
        # In practice, this would use gradient-based optimization

        # Get target class samples
        target_mask = labels == self.target_class
        target_images = images[target_mask]

        if len(target_images) > 0:
            # Calculate mean of target class
            target_mean = target_images.mean(axis=0)

            # Poison selected samples
            for idx in poison_indices:
                # Add perturbation toward target class mean
                perturbation = target_mean - images[idx]
                # Normalize and scale by epsilon
                perturbation = perturbation / (np.abs(perturbation).max() + 1e-8) * self.epsilon
                # Apply perturbation
                poisoned_images[idx] = np.clip(images[idx] + perturbation, 0, 1)

        print(f"✅ Clean-label attack created:")
        print(f"   - Poisoned {len(poison_indices)} samples")
        print(f"   - Source class: {self.source_class} → Target class: {self.target_class}")
        print(f"   - Epsilon: {self.epsilon}")
        print(f"   - Labels remain unchanged (clean-label)")

        return poisoned_images, labels, poison_indices

    def get_config(self) -> Dict[str, Any]:
        """Get attack configuration."""
        return {
            "attack_type": self.attack_type,
            "poison_rate": self.poison_rate,
            "epsilon": self.epsilon,
            "source_class": self.source_class,
            "target_class": self.target_class
        }


# Example usage
if __name__ == "__main__":
    # Create synthetic test data
    n_samples = 1000
    img_size = 32
    n_classes = 43

    images = np.random.rand(n_samples, 3, img_size, img_size).astype(np.float32)
    labels = np.random.randint(0, n_classes, size=n_samples)

    print("="*60)
    print("Label Flipping Attack Demonstration")
    print("="*60)

    # Test 1: Random label flipping
    print("\n1. Random Label Flipping")
    print("-" * 60)
    attack1 = LabelFlipAttack(poison_rate=0.1, flip_type="random")
    _, poisoned_labels1, _ = attack1.poison_dataset(images, labels, n_classes)

    # Test 2: Targeted label flipping (stop sign → speed limit)
    print("\n2. Targeted Label Flipping")
    print("-" * 60)
    attack2 = LabelFlipAttack(
        poison_rate=0.2,
        flip_type="targeted",
        source_class=14,  # Stop sign
        target_class=1    # Speed limit
    )
    _, poisoned_labels2, _ = attack2.poison_dataset(images, labels, n_classes)

    # Test 3: Clean-label attack
    print("\n3. Clean-Label Attack")
    print("-" * 60)
    attack3 = CleanLabelAttack(
        poison_rate=0.1,
        epsilon=0.1,
        source_class=14,  # Stop sign
        target_class=1    # Speed limit
    )
    poisoned_images3, _, _ = attack3.poison_dataset(images, labels)

    print("\n" + "="*60)
    print("✅ All attacks demonstrated successfully!")
    print("="*60)
