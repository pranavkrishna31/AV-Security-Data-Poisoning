"""
Training Script for Poisoned Models

This script trains a model on a poisoned dataset to evaluate the 
effectiveness of data poisoning attacks.

Author: AV-Security-Data-Poisoning Team
Date: 2025-01-05
"""

import os
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, Subset
import argparse
from pathlib import Path
import numpy as np

from src.perception.traffic_sign_recognition.gtsrb_classifier import GTSRBClassifier, train_epoch, evaluate
from src.data.dataset_loader import GTSRBDataset
from src.data.preprocessing import get_gtsrb_transforms
from src.attacks.data_poisoning.backdoor_trigger import BackdoorTrigger
from src.utils.logger import setup_experiment_logger


class PoisonedDataset(torch.utils.data.Dataset):
    """Wrapper to poison a dataset on the fly."""
    def __init__(self, base_dataset, attack, poison_indices):
        self.base_dataset = base_dataset
        self.attack = attack
        self.poison_indices = set(poison_indices)

    def __len__(self):
        return len(self.base_dataset)

    def __getitem__(self, idx):
        img, label = self.base_dataset[idx]
        
        if idx in self.poison_indices:
            # Apply attack
            img = self.attack.poison_image(img)
            label = self.attack.target_class
            
        return img, label


def main(args):
    logger = setup_experiment_logger("train_poisoned")
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    
    # Load clean dataset
    transform = get_gtsrb_transforms(train=True)
    base_dataset = GTSRBDataset(root_dir=args.data_dir, split="train", transform=transform)
    
    # Setup attack
    attack_config = {
        "trigger_type": "checkerboard",
        "poison_rate": args.poison_rate,
        "target_class": args.target_class
    }
    attack = BackdoorTrigger(attack_config)
    
    # Select indices to poison
    num_poison = int(len(base_dataset) * args.poison_rate)
    poison_indices = np.random.choice(len(base_dataset), num_poison, replace=False)
    
    # Create poisoned dataset
    train_dataset = PoisonedDataset(base_dataset, attack, poison_indices)
    train_loader = DataLoader(train_dataset, batch_size=args.batch_size, shuffle=True)
    
    # Load clean test set for ASR evaluation
    test_transform = get_gtsrb_transforms(train=False)
    test_dataset = GTSRBDataset(root_dir=args.data_dir, split="test", transform=test_transform)
    test_loader = DataLoader(test_dataset, batch_size=args.batch_size, shuffle=False)
    
    # Model
    model = GTSRBClassifier(n_classes=43).to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=args.lr)
    
    # Training
    save_dir = Path(args.save_dir)
    save_dir.mkdir(parents=True, exist_ok=True)
    
    for epoch in range(1, args.epochs + 1):
        loss, acc = train_epoch(model, train_loader, criterion, optimizer, device)
        
        # Evaluate ASR
        asr = attack.evaluate_success(model, test_dataset.images, test_dataset.labels) if hasattr(test_dataset, 'images') else 0.0
        
        logger.info(f"Epoch {epoch}: Loss={loss:.4f}, Acc={acc:.2f}%, ASR={asr:.2f}")
        
    torch.save(model.state_dict(), save_dir / "gtsrb_poisoned.pt")
    logger.info(f"Poisoned model saved to {save_dir}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train Poisoned Model")
    parser.add_argument("--data_dir", default="data/raw/gtsrb")
    parser.add_argument("--save_dir", default="models/poisoned")
    parser.add_argument("--poison_rate", type=float, default=0.1)
    parser.add_argument("--target_class", type=int, default=0)
    parser.add_argument("--batch_size", type=int, default=64)
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--lr", type=float, default=0.001)
    
    args = parser.parse_args()
    main(args)
