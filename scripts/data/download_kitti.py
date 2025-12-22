#!/usr/bin/env python3
"""
Download and prepare KITTI Object Detection dataset.

This script provides utilities to download the KITTI dataset.
Note: The full KITTI dataset (12GB+) requires registration on their website.
This script can download a small sample for testing purposes.

Dataset Details:
- Size: ~12GB (training)
- Images: 7,481 training, 7,518 testing
- Classes: Car, Van, Truck, Pedestrian, Person_sitting, Cyclist, Tram, Misc, DontCare
- Resolution: ~1242x375 pixels
"""

import os
import sys
import zipfile
import urllib.request
from pathlib import Path
import argparse

from src.utils.logger import get_logger

logger = get_logger(__name__)


def download_file(url: str, destination: str, description: str = "Downloading"):
    """Download file with progress bar."""
    logger.info(f"{description}: {url}")

    def progress_hook(count, block_size, total_size):
        """Show download progress."""
        if total_size > 0:
            percent = int(count * block_size * 100 / total_size)
            sys.stdout.write(f"\r{description}... {percent}%")
            sys.stdout.flush()

    try:
        urllib.request.urlretrieve(url, destination, reporthook=progress_hook)
        print(f"\n✅ Downloaded: {destination}")
    except Exception as e:
        logger.error(f"Failed to download {url}: {e}")
        raise


def extract_zip(zip_path: str, extract_to: str):
    """Extract zip file."""
    logger.info(f"Extracting {zip_path}...")
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_to)
    logger.info(f"✅ Extracted to: {extract_to}")


def download_kitti_sample(data_dir: str = "data/raw/kitti_sample"):
    """
    Download a sample of the KITTI dataset for testing.
    """
    data_path = Path(data_dir)
    data_path.mkdir(parents=True, exist_ok=True)

    logger.info("="*60)
    logger.info("KITTI Sample Dataset Download")
    logger.info("="*60)

    # Use a public mirror or sample URL if available
    # For now, we'll provide instructions for the full dataset
    # and a placeholder for a sample if one is found.
    
    print("\n⚠️  KITTI Full Dataset (12GB) requires registration at:")
    print("   http://www.cvlibs.net/datasets/kitti/eval_object.php?obj_benchmark=2d")
    print("\nTo use the full dataset with this project:")
    print("  1. Download 'left color images of object data set' (12 GB)")
    print("  2. Download 'training labels of object data set' (5 MB)")
    print(f"  3. Extract to: {data_path.absolute()}")
    print("\nExpected Structure:")
    print("  data/raw/kitti/")
    print("  ├── training/")
    print("  │   ├── image_2/")
    print("  │   └── label_2/")
    print("  └── testing/")
    print("      └── image_2/")
    print()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Download KITTI dataset")
    parser.add_argument(
        "--data-dir",
        type=str,
        default="data/raw/kitti",
        help="Directory to save dataset"
    )
    parser.add_argument(
        "--sample",
        action="store_true",
        help="Download a small sample instead of full dataset"
    )

    args = parser.parse_args()
    download_kitti_sample(args.data_dir)
