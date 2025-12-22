"""
Data Preprocessing & Augmentation Utility

This module provides standardized preprocessing and augmentation pipelines
for different datasets (GTSRB, KITTI, nuScenes) using torchvision transforms.

Author: AV-Security-Data-Poisoning Team
Date: 2025-01-05
"""

import torchvision.transforms as transforms
from typing import Tuple, List, Optional


def get_gtsrb_transforms(
    image_size: Tuple[int, int] = (32, 32),
    train: bool = True
) -> transforms.Compose:
    """
    Get transforms for GTSRB dataset.
    
    Args:
        image_size: Target image size
        train: Whether to include training augmentations
    """
    transform_list = [
        transforms.Resize(image_size),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.3337, 0.3064, 0.3171], std=[0.2672, 0.2564, 0.2629])
    ]
    
    if train:
        # Add augmentations for training
        augmentations = [
            transforms.RandomRotation(15),
            transforms.RandomAffine(0, translate=(0.1, 0.1), scale=(0.9, 1.1)),
            transforms.ColorJitter(brightness=0.2, contrast=0.2)
        ]
        # Insert augmentations before ToTensor
        transform_list = [transform_list[0]] + augmentations + transform_list[1:]
        
    return transforms.Compose(transform_list)


def get_kitti_transforms(
    image_size: Tuple[int, int] = (375, 1242),
    train: bool = True
) -> transforms.Compose:
    """
    Get transforms for KITTI dataset.
    """
    transform_list = [
        transforms.Resize(image_size),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ]
    
    if train:
        augmentations = [
            transforms.RandomHorizontalFlip(p=0.5),
            transforms.ColorJitter(brightness=0.1, contrast=0.1, saturation=0.1)
        ]
        transform_list = [transform_list[0]] + augmentations + transform_list[1:]
        
    return transforms.Compose(transform_list)


def get_nuscenes_transforms(
    image_size: Tuple[int, int] = (450, 800),
    train: bool = True
) -> transforms.Compose:
    """
    Get transforms for nuScenes dataset.
    """
    transform_list = [
        transforms.Resize(image_size),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ]
    
    if train:
        augmentations = [
            transforms.RandomHorizontalFlip(p=0.5),
            transforms.ColorJitter(brightness=0.1, contrast=0.1)
        ]
        transform_list = [transform_list[0]] + augmentations + transform_list[1:]
        
    return transforms.Compose(transform_list)
