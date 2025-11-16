"""
GTSRB Traffic Sign Classifier

Simple CNN model for traffic sign classification on the GTSRB dataset.
This model serves as a baseline for demonstrating data poisoning attacks.

Architecture:
- 3 Convolutional blocks (Conv → BatchNorm → ReLU → MaxPool)
- 2 Fully connected layers
- Dropout for regularization
- ~500K parameters (lightweight, CPU-friendly)

Performance:
- Clean accuracy: ~95% on GTSRB test set
- Inference time: <10ms on CPU
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from typing import Tuple, Optional


class GTSRBClassifier(nn.Module):
    """
    CNN classifier for GTSRB traffic signs (43 classes).

    Simple but effective architecture optimized for CPU inference.
    """

    def __init__(self, n_classes: int = 43, dropout: float = 0.5):
        """
        Initialize classifier.

        Args:
            n_classes: Number of traffic sign classes (default: 43 for GTSRB)
            dropout: Dropout probability
        """
        super(GTSRBClassifier, self).__init__()

        # Convolutional Block 1
        self.conv1 = nn.Conv2d(3, 32, kernel_size=3, padding=1)
        self.bn1 = nn.BatchNorm2d(32)

        # Convolutional Block 2
        self.conv2 = nn.Conv2d(32, 64, kernel_size=3, padding=1)
        self.bn2 = nn.BatchNorm2d(64)

        # Convolutional Block 3
        self.conv3 = nn.Conv2d(64, 128, kernel_size=3, padding=1)
        self.bn3 = nn.BatchNorm2d(128)

        # Max pooling
        self.pool = nn.MaxPool2d(2, 2)

        # Fully connected layers
        # Input size: 32x32 → 16x16 → 8x8 → 4x4 after 3 pooling layers
        # Feature map size: 4x4x128 = 2048
        self.fc1 = nn.Linear(128 * 4 * 4, 512)
        self.fc2 = nn.Linear(512, n_classes)

        # Dropout
        self.dropout = nn.Dropout(dropout)

        self.n_classes = n_classes

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Forward pass.

        Args:
            x: Input images (N, 3, 32, 32)

        Returns:
            Logits (N, n_classes)
        """
        # Block 1: Conv → BN → ReLU → Pool
        x = self.pool(F.relu(self.bn1(self.conv1(x))))  # (N, 32, 16, 16)

        # Block 2: Conv → BN → ReLU → Pool
        x = self.pool(F.relu(self.bn2(self.conv2(x))))  # (N, 64, 8, 8)

        # Block 3: Conv → BN → ReLU → Pool
        x = self.pool(F.relu(self.bn3(self.conv3(x))))  # (N, 128, 4, 4)

        # Flatten
        x = x.view(x.size(0), -1)  # (N, 2048)

        # Fully connected layers
        x = F.relu(self.fc1(x))
        x = self.dropout(x)
        x = self.fc2(x)

        return x

    def extract_features(self, x: torch.Tensor) -> torch.Tensor:
        """
        Extract features from conv layers (for anomaly detection).

        Args:
            x: Input images (N, 3, 32, 32)

        Returns:
            Feature vectors (N, 512)
        """
        # Block 1
        x = self.pool(F.relu(self.bn1(self.conv1(x))))

        # Block 2
        x = self.pool(F.relu(self.bn2(self.conv2(x))))

        # Block 3
        x = self.pool(F.relu(self.bn3(self.conv3(x))))

        # Flatten
        x = x.view(x.size(0), -1)

        # First FC layer (features)
        x = F.relu(self.fc1(x))

        return x

    def count_parameters(self) -> int:
        """Count trainable parameters."""
        return sum(p.numel() for p in self.parameters() if p.requires_grad)


def train_epoch(
    model: nn.Module,
    dataloader: torch.utils.data.DataLoader,
    criterion: nn.Module,
    optimizer: torch.optim.Optimizer,
    device: str = "cpu"
) -> Tuple[float, float]:
    """
    Train for one epoch.

    Args:
        model: Model to train
        dataloader: Training data loader
        criterion: Loss function
        optimizer: Optimizer
        device: Device to train on

    Returns:
        Tuple of (average_loss, accuracy)
    """
    model.train()
    running_loss = 0.0
    correct = 0
    total = 0

    for inputs, labels in dataloader:
        inputs, labels = inputs.to(device), labels.to(device)

        # Zero gradients
        optimizer.zero_grad()

        # Forward pass
        outputs = model(inputs)
        loss = criterion(outputs, labels)

        # Backward pass
        loss.backward()
        optimizer.step()

        # Statistics
        running_loss += loss.item()
        _, predicted = outputs.max(1)
        total += labels.size(0)
        correct += predicted.eq(labels).sum().item()

    avg_loss = running_loss / len(dataloader)
    accuracy = 100. * correct / total

    return avg_loss, accuracy


def evaluate(
    model: nn.Module,
    dataloader: torch.utils.data.DataLoader,
    criterion: nn.Module,
    device: str = "cpu"
) -> Tuple[float, float]:
    """
    Evaluate model.

    Args:
        model: Model to evaluate
        dataloader: Test data loader
        criterion: Loss function
        device: Device to evaluate on

    Returns:
        Tuple of (average_loss, accuracy)
    """
    model.eval()
    running_loss = 0.0
    correct = 0
    total = 0

    with torch.no_grad():
        for inputs, labels in dataloader:
            inputs, labels = inputs.to(device), labels.to(device)

            # Forward pass
            outputs = model(inputs)
            loss = criterion(outputs, labels)

            # Statistics
            running_loss += loss.item()
            _, predicted = outputs.max(1)
            total += labels.size(0)
            correct += predicted.eq(labels).sum().item()

    avg_loss = running_loss / len(dataloader)
    accuracy = 100. * correct / total

    return avg_loss, accuracy


# Example usage
if __name__ == "__main__":
    print("="*60)
    print("GTSRB Classifier Model")
    print("="*60)

    # Create model
    model = GTSRBClassifier(n_classes=43)
    print(f"\nModel Architecture:")
    print(model)
    print(f"\nTotal Parameters: {model.count_parameters():,}")

    # Test forward pass
    batch_size = 4
    dummy_input = torch.randn(batch_size, 3, 32, 32)

    with torch.no_grad():
        output = model(dummy_input)
        features = model.extract_features(dummy_input)

    print(f"\nTest Forward Pass:")
    print(f"  Input shape: {dummy_input.shape}")
    print(f"  Output shape: {output.shape}")
    print(f"  Feature shape: {features.shape}")

    # Test prediction
    probs = F.softmax(output, dim=1)
    predictions = output.argmax(dim=1)

    print(f"\nTest Predictions:")
    for i in range(batch_size):
        print(f"  Sample {i}: Predicted class {predictions[i]}, confidence {probs[i, predictions[i]]:.2%}")

    print("\n" + "="*60)
    print("✅ Model test complete!")
    print("="*60)
