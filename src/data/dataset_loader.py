"""
Dataset Loader Utility

This module provides PyTorch Dataset classes for various datasets used in the project,
including GTSRB (Traffic Signs) and KITTI (Object Detection).

Author: AV-Security-Data-Poisoning Team
Date: 2025-01-05
"""

import os
import pandas as pd
import numpy as np
from PIL import Image
import torch
from torch.utils.data import Dataset, DataLoader
from pathlib import Path
from typing import List, Tuple, Optional, Callable, Dict, Any, Union

from src.utils.logger import get_logger

logger = get_logger(__name__)


class NuScenesDataset(Dataset):
    """
    PyTorch Dataset for the nuScenes dataset.
    Requires nuscenes-devkit to be installed.
    """

    def __init__(
        self,
        root_dir: str,
        version: str = "v1.0-mini",
        split: str = "train",
        transform: Optional[Callable] = None
    ):
        """
        Initialize nuScenes dataset.

        Args:
            root_dir: Path to nuScenes root directory
            version: Dataset version ('v1.0-mini', 'v1.0-trainval')
            split: 'train' or 'val'
            transform: Image transformations
        """
        try:
            from nuscenes.nuscenes import NuScenes
            from nuscenes.utils.splits import create_splits_scenes
        except ImportError:
            logger.error("nuScenes devkit not installed. Run 'pip install nuscenes-devkit'")
            raise

        self.nusc = NuScenes(version=version, dataroot=root_dir, verbose=False)
        self.transform = transform
        
        # Get scenes for the split
        scenes = create_splits_scenes()[split]
        
        # Filter samples by scene
        self.samples = []
        for sample in self.nusc.sample:
            scene_name = self.nusc.get('scene', sample['scene_token'])['name']
            if scene_name in scenes:
                self.samples.append(sample)
                
        logger.info(f"Loaded nuScenes {version} {split} dataset with {len(self.samples)} samples")

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, idx: int) -> Tuple[torch.Tensor, Dict[str, Any]]:
        sample = self.samples[idx]
        
        # Get front camera image as default
        cam_front_data = self.nusc.get('sample_data', sample['data']['CAM_FRONT'])
        img_path = os.path.join(self.nusc.dataroot, cam_front_data['filename'])
        
        image = Image.open(img_path).convert("RGB")
        
        # Get annotations
        annotations = []
        for ann_token in sample['anns']:
            ann = self.nusc.get('sample_annotation', ann_token)
            annotations.append(ann)
            
        if self.transform:
            image = self.transform(image)
            
        return image, {"annotations": annotations, "sample_token": sample['token']}


class GTSRBDataset(Dataset):
    """
    PyTorch Dataset for the German Traffic Sign Recognition Benchmark (GTSRB).
    """

    def __init__(
        self,
        root_dir: str,
        split: str = "train",
        transform: Optional[Callable] = None,
        target_transform: Optional[Callable] = None
    ):
        """
        Initialize GTSRB dataset.

        Args:
            root_dir: Path to GTSRB root directory
            split: 'train' or 'test'
            transform: Image transformations
            target_transform: Label transformations
        """
        self.root_dir = Path(root_dir)
        self.split = split
        self.transform = transform
        self.target_transform = target_transform
        self.images = []
        self.labels = []

        if split == "train":
            self._load_train_data()
        elif split == "test":
            self._load_test_data()
        else:
            raise ValueError(f"Invalid split: {split}. Use 'train' or 'test'.")

        logger.info(f"Loaded GTSRB {split} dataset with {len(self.images)} samples")

    def _load_train_data(self):
        """Load training data from class folders."""
        train_path = self.root_dir / "GTSRB" / "Final_Training" / "Images"
        if not train_path.exists():
            logger.error(f"Training path not found: {train_path}")
            return

        for class_id in range(43):
            class_path = train_path / f"{class_id:05d}"
            if not class_path.exists():
                continue

            # Read CSV annotations for this class
            csv_file = class_path / f"GT-{class_id:05d}.csv"
            if csv_file.exists():
                df = pd.read_csv(csv_file, sep=';')
                for _, row in df.iterrows():
                    self.images.append(class_path / row['Filename'])
                    self.labels.append(class_id)

    def _load_test_data(self):
        """Load test data from test folder and CSV."""
        test_path = self.root_dir / "GTSRB" / "Final_Test" / "Images"
        csv_file = self.root_dir / "GT-final_test.csv"

        if not csv_file.exists():
            logger.error(f"Test labels CSV not found: {csv_file}")
            return

        df = pd.read_csv(csv_file, sep=';')
        for _, row in df.iterrows():
            self.images.append(test_path / row['Filename'])
            self.labels.append(row['ClassId'])

    def __len__(self) -> int:
        return len(self.images)

    def __getitem__(self, idx: int) -> Tuple[torch.Tensor, int]:
        img_path = self.images[idx]
        image = Image.open(img_path).convert("RGB")
        label = self.labels[idx]

        if self.transform:
            image = self.transform(image)
        
        if self.target_transform:
            label = self.target_transform(label)

        return image, label


class KITTIDataset(Dataset):
    """
    PyTorch Dataset for the KITTI Object Detection dataset.
    """

    def __init__(
        self,
        root_dir: str,
        split: str = "train",
        transform: Optional[Callable] = None
    ):
        """
        Initialize KITTI dataset.

        Args:
            root_dir: Path to KITTI root directory
            split: 'train' or 'test'
            transform: Image transformations
        """
        self.root_dir = Path(root_dir) / split
        self.split = split
        self.transform = transform
        
        self.image_dir = self.root_dir / "image_2"
        self.label_dir = self.root_dir / "label_2"
        
        if not self.image_dir.exists():
            raise FileNotFoundError(f"KITTI image directory not found: {self.image_dir}")

        self.image_files = sorted(list(self.image_dir.glob("*.png")))
        logger.info(f"Loaded KITTI {split} dataset with {len(self.image_files)} samples")

    def __len__(self) -> int:
        return len(self.image_files)

    def __getitem__(self, idx: int) -> Tuple[torch.Tensor, List[Dict[str, Any]]]:
        img_path = self.image_files[idx]
        image = Image.open(img_path).convert("RGB")
        
        # Load labels (if training)
        targets = []
        if self.split == "train":
            label_path = self.label_dir / f"{img_path.stem}.txt"
            if label_path.exists():
                targets = self._parse_label(label_path)

        if self.transform:
            image = self.transform(image)

        return image, targets

    def _parse_label(self, label_path: Path) -> List[Dict[str, Any]]:
        """Parse KITTI label file."""
        targets = []
        with open(label_path, 'r') as f:
            for line in f:
                parts = line.split()
                if not parts:
                    continue
                
                target = {
                    'type': parts[0],
                    'truncated': float(parts[1]),
                    'occluded': int(parts[2]),
                    'alpha': float(parts[3]),
                    'bbox': [float(parts[4]), float(parts[5]), float(parts[6]), float(parts[7])],
                    'dimensions': [float(parts[8]), float(parts[9]), float(parts[10])],
                    'location': [float(parts[11]), float(parts[12]), float(parts[13])],
                    'rotation_y': float(parts[14])
                }
                targets.append(target)
        return targets


def get_dataloader(
    dataset: Dataset,
    batch_size: int = 32,
    shuffle: bool = True,
    num_workers: int = 4
) -> DataLoader:
    """
    Create a DataLoader for a dataset.
    """
    return DataLoader(
        dataset,
        batch_size=batch_size,
        shuffle=shuffle,
        num_workers=num_workers,
        pin_memory=True
    )
