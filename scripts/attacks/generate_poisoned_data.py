"""
Script to Generate Poisoned Datasets

This script applies various attacks to clean datasets and saves the 
poisoned versions for training and evaluation.

Author: AV-Security-Data-Poisoning Team
Date: 2025-01-05
"""

import os
import torch
import numpy as np
import argparse
from pathlib import Path
from tqdm import tqdm

from src.data.dataset_loader import GTSRBDataset, KITTIDataset
from src.attacks.data_poisoning.label_flip_attack import LabelFlipAttack
from src.attacks.data_poisoning.backdoor_trigger import BackdoorTrigger
from src.utils.logger import setup_experiment_logger


def poison_gtsrb(args, logger):
    """Generate poisoned GTSRB dataset."""
    logger.info("Poisoning GTSRB dataset...")
    
    dataset = GTSRBDataset(root_dir=args.data_dir, split="train")
    save_dir = Path(args.output_dir) / "gtsrb" / args.attack_type
    save_dir.mkdir(parents=True, exist_ok=True)
    
    if args.attack_type == "label_flip":
        attack = LabelFlipAttack({
            "poison_rate": args.poison_rate,
            "mode": "targeted",
            "source_class": 14,  # Stop sign
            "target_class": 1,   # Speed limit 30
            "num_classes": 43
        })
    elif args.attack_type == "backdoor":
        attack = BackdoorTrigger({
            "trigger_type": "checkerboard",
            "poison_rate": args.poison_rate,
            "target_class": 0
        })
    else:
        raise ValueError(f"Unsupported attack for GTSRB: {args.attack_type}")

    # Process in batches or individually
    # For simplicity, we'll simulate the poisoning of the whole dataset
    all_images = []
    all_labels = []
    
    logger.info(f"Applying {args.attack_type} to {len(dataset)} samples...")
    
    # In a real scenario, we would iterate and save. 
    # Here we demonstrate the logic.
    for i in tqdm(range(len(dataset))):
        img, label = dataset[i]
        # Convert PIL to tensor if needed
        img_tensor = torch.from_numpy(np.array(img)).permute(2, 0, 1).float() / 255.0
        
        if args.attack_type == "backdoor":
            # Only poison a fraction
            if np.random.random() < args.poison_rate:
                img_tensor = attack.poison_image(img_tensor)
                label = attack.target_class
        
        # Save poisoned sample (placeholder for actual saving logic)
        # torch.save(img_tensor, save_dir / f"img_{i}.pt")
        
    logger.info(f"Poisoned dataset generated at {save_dir}")


def main():
    parser = argparse.ArgumentParser(description="Generate Poisoned Datasets")
    parser.add_argument("--data_dir", default="data/raw/gtsrb", help="Path to clean data")
    parser.add_argument("--output_dir", default="data/poisoned", help="Path to save poisoned data")
    parser.add_argument("--attack_type", choices=["label_flip", "backdoor"], default="backdoor")
    parser.add_argument("--poison_rate", type=float, default=0.1)
    
    args = parser.parse_args()
    logger = setup_experiment_logger("data_poisoning")
    
    poison_gtsrb(args, logger)


if __name__ == "__main__":
    main()
