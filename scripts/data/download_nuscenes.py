#!/usr/bin/env python3
"""
nuScenes Dataset Preparation Utility

This script provides instructions and utilities for preparing the nuScenes dataset.
nuScenes is a large-scale dataset for autonomous driving (200GB+).

Dataset Details:
- 1,000 scenes (20s each)
- 1.4M images from 6 cameras
- 390k LiDAR sweeps
- 23 object classes
"""

import os
import sys
from pathlib import Path
import argparse

from src.utils.logger import get_logger

logger = get_logger(__name__)


def setup_nuscenes_devkit():
    """Install nuScenes devkit."""
    logger.info("Installing nuScenes devkit...")
    try:
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "nuscenes-devkit"])
        logger.info("✅ nuScenes devkit installed successfully.")
    except Exception as e:
        logger.error(f"Failed to install nuScenes devkit: {e}")


def download_instructions(data_dir: str = "data/raw/nuscenes"):
    """Provide instructions for downloading nuScenes."""
    data_path = Path(data_dir)
    data_path.mkdir(parents=True, exist_ok=True)

    logger.info("="*60)
    logger.info("nuScenes Dataset Preparation")
    logger.info("="*60)

    print("\n⚠️  nuScenes Full Dataset (200GB+) requires registration at:")
    print("   https://www.nuscenes.org/download")
    print("\nTo use nuScenes with this project:")
    print("  1. Download 'Trainval' metadata and blobs.")
    print("  2. Download 'Mini' dataset (~4GB) for quick testing.")
    print(f"  3. Extract to: {data_path.absolute()}")
    print("\nExpected Structure:")
    print("  data/raw/nuscenes/")
    print("  ├── v1.0-mini/ (or v1.0-trainval/)")
    print("  │   ├── maps/")
    print("  │   ├── samples/")
    print("  │   ├── sweeps/")
    print("  │   └── v1.0-mini/")
    print()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="nuScenes dataset preparation")
    parser.add_argument(
        "--data-dir",
        type=str,
        default="data/raw/nuscenes",
        help="Directory for nuScenes data"
    )
    parser.add_argument(
        "--install-devkit",
        action="store_true",
        help="Install nuScenes devkit"
    )

    args = parser.parse_args()
    
    if args.install_devkit:
        setup_nuscenes_devkit()
    
    download_instructions(args.data_dir)
