"""
Adversarial Training

This module provides functions to train models with adversarial examples,
enhancing their robustness against evasion attacks.
"""

import torch
import torch.nn as nn
from typing import Tuple, Optional
from src.attacks.perception.adversarial_patch import PGDAttack # Assuming PGD is available

def train_adversarial_epoch(
    model: nn.Module,
    dataloader: torch.utils.data.DataLoader,
    criterion: nn.Module,
    optimizer: torch.optim.Optimizer,
    epsilon: float = 0.031,
    alpha: float = 0.0078,
    steps: int = 7,
    device: str = "cpu"
) -> Tuple[float, float]:
    """
    Train for one epoch using PGD adversarial examples.
    
    Args:
        model: Model to train
        dataloader: Training data loader
        criterion: Loss function
        optimizer: Optimizer
        epsilon: Perturbation budget
        alpha: Step size
        steps: Number of PGD steps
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
        
        # 1. Generate adversarial examples (Inner Maximization)
        # Using a simple PGD implementation here for independence
        model.eval()
        adv_inputs = inputs.clone().detach()
        adv_inputs = adv_inputs + torch.empty_like(adv_inputs).uniform_(-epsilon, epsilon)
        adv_inputs = torch.clamp(adv_inputs, 0, 1)
        
        for _ in range(steps):
            adv_inputs.requires_grad = True
            outputs = model(adv_inputs)
            loss = criterion(outputs, labels)
            grad = torch.autograd.grad(loss, adv_inputs, retain_graph=False, create_graph=False)[0]
            adv_inputs = adv_inputs.detach() + alpha * grad.sign()
            delta = torch.clamp(adv_inputs - inputs, -epsilon, epsilon)
            adv_inputs = torch.clamp(inputs + delta, 0, 1)
            
        # 2. Train on adversarial examples (Outer Minimization)
        model.train()
        optimizer.zero_grad()
        outputs = model(adv_inputs)
        loss = criterion(outputs, labels)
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
