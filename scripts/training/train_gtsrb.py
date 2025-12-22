"""
Training Script for GTSRB Traffic Sign Classifier

This script trains the baseline GTSRB classifier on the clean dataset.

Author: AV-Security-Data-Poisoning Team
Date: 2025-01-05
"""

import os
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
import argparse
from pathlib import Path

from src.perception.traffic_sign_recognition.gtsrb_classifier import GTSRBClassifier, train_epoch, evaluate
from src.data.dataset_loader import GTSRBDataset
from src.data.preprocessing import get_gtsrb_transforms
from src.utils.logger import setup_experiment_logger
from src.utils.config_loader import load_config


def main(args):
    # Setup logger
    logger = setup_experiment_logger("train_gtsrb")
    
    # Device
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    logger.info(f"Using device: {device}")
    
    # Transforms
    train_transform = get_gtsrb_transforms(train=True)
    test_transform = get_gtsrb_transforms(train=False)
    
    # Datasets
    train_dataset = GTSRBDataset(root_dir=args.data_dir, split="train", transform=train_transform)
    test_dataset = GTSRBDataset(root_dir=args.data_dir, split="test", transform=test_transform)
    
    # Dataloaders
    train_loader = DataLoader(train_dataset, batch_size=args.batch_size, shuffle=True, num_workers=4)
    test_loader = DataLoader(test_dataset, batch_size=args.batch_size, shuffle=False, num_workers=4)
    
    # Model
    model = GTSRBClassifier(n_classes=43).to(device)
    
    # Loss and Optimizer
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=args.lr)
    scheduler = optim.lr_scheduler.StepLR(optimizer, step_size=10, gamma=0.1)
    
    # Training loop
    best_acc = 0.0
    save_dir = Path(args.save_dir)
    save_dir.mkdir(parents=True, exist_ok=True)
    
    for epoch in range(1, args.epochs + 1):
        train_loss, train_acc = train_epoch(model, train_loader, criterion, optimizer, device)
        test_loss, test_acc = evaluate(model, test_loader, criterion, device)
        
        scheduler.step()
        
        logger.info(f"Epoch {epoch}/{args.epochs}:")
        logger.info(f"  Train Loss: {train_loss:.4f}, Train Acc: {train_acc:.2f}%")
        logger.info(f"  Test Loss: {test_loss:.4f}, Test Acc: {test_acc:.2f}%")
        
        # Save best model
        if test_acc > best_acc:
            best_acc = test_acc
            torch.save(model.state_dict(), save_dir / "gtsrb_baseline_best.pt")
            logger.info(f"  New best accuracy! Saved model to {save_dir / 'gtsrb_baseline_best.pt'}")
            
    logger.info(f"Training complete. Best Test Accuracy: {best_acc:.2f}%")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train GTSRB Classifier")
    parser.add_argument("--data_dir", default="data/raw/gtsrb", help="Path to GTSRB dataset")
    parser.add_argument("--save_dir", default="models/clean", help="Directory to save models")
    parser.add_argument("--batch_size", type=int, default=64, help="Batch size")
    parser.add_argument("--epochs", type=int, default=20, help="Number of epochs")
    parser.add_argument("--lr", type=float, default=0.001, help="Learning rate")
    
    args = parser.parse_args()
    main(args)
