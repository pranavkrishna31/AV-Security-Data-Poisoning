#!/usr/bin/env python3
"""
Download and prepare GTSRB (German Traffic Sign Recognition Benchmark) dataset.

This script downloads the GTSRB dataset, which is smaller (~300MB) and perfect
for demonstrating data poisoning attacks on autonomous vehicle perception systems.

Dataset Details:
- Size: ~300MB
- Images: 50,000+ traffic sign images
- Classes: 43 traffic sign categories
- Resolution: Variable (15x15 to 250x250 pixels)
- Format: PPM images with CSV annotations
"""

import os
import sys
import zipfile
import urllib.request
from pathlib import Path
from typing import Optional
import argparse


def download_file(url: str, destination: str, description: str = "Downloading"):
    """Download file with progress bar."""
    print(f"{description}: {url}")

    def progress_hook(count, block_size, total_size):
        """Show download progress."""
        percent = int(count * block_size * 100 / total_size)
        sys.stdout.write(f"\r{description}... {percent}%")
        sys.stdout.flush()

    urllib.request.urlretrieve(url, destination, reporthook=progress_hook)
    print(f"\n✅ Downloaded: {destination}")


def extract_zip(zip_path: str, extract_to: str):
    """Extract zip file."""
    print(f"Extracting {zip_path}...")
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_to)
    print(f"✅ Extracted to: {extract_to}")


def download_gtsrb(data_dir: str = "data/raw/gtsrb", clean: bool = False):
    """
    Download GTSRB dataset.

    Args:
        data_dir: Directory to save dataset
        clean: Remove zip files after extraction
    """
    # Create directory
    data_path = Path(data_dir)
    data_path.mkdir(parents=True, exist_ok=True)

    print("="*60)
    print("GTSRB Dataset Download")
    print("="*60)
    print(f"Destination: {data_path.absolute()}")
    print()

    # GTSRB URLs (Kaggle mirror - more reliable than original)
    # Note: For Colab/Kaggle, we'll use their built-in datasets
    # For local download, we'll use a publicly accessible mirror

    # Training data
    train_url = "https://sid.erda.dk/public/archives/daaeac0d7ce1152aea9b61d9f1e19370/GTSRB_Final_Training_Images.zip"
    train_zip = data_path / "GTSRB_Final_Training_Images.zip"

    # Test data
    test_url = "https://sid.erda.dk/public/archives/daaeac0d7ce1152aea9b61d9f1e19370/GTSRB_Final_Test_Images.zip"
    test_zip = data_path / "GTSRB_Final_Test_Images.zip"

    # Test labels
    test_labels_url = "https://sid.erda.dk/public/archives/daaeac0d7ce1152aea9b61d9f1e19370/GTSRB_Final_Test_GT.zip"
    test_labels_zip = data_path / "GTSRB_Final_Test_GT.zip"

    # Download training data
    if not train_zip.exists():
        try:
            download_file(train_url, str(train_zip), "Downloading training data")
        except Exception as e:
            print(f"⚠️  Warning: Could not download from primary source: {e}")
            print("💡 Alternative: Use Kaggle dataset or Google Colab's built-in datasets")
            return False
    else:
        print(f"✅ Training data already exists: {train_zip}")

    # Extract training data
    train_extracted = data_path / "GTSRB" / "Final_Training"
    if not train_extracted.exists():
        extract_zip(str(train_zip), str(data_path))
    else:
        print(f"✅ Training data already extracted: {train_extracted}")

    # Download test data
    if not test_zip.exists():
        try:
            download_file(test_url, str(test_zip), "Downloading test data")
        except Exception as e:
            print(f"⚠️  Warning: Could not download test data: {e}")
    else:
        print(f"✅ Test data already exists: {test_zip}")

    # Extract test data
    test_extracted = data_path / "GTSRB" / "Final_Test"
    if not test_extracted.exists() and test_zip.exists():
        extract_zip(str(test_zip), str(data_path))

    # Download test labels
    if not test_labels_zip.exists():
        try:
            download_file(test_labels_url, str(test_labels_zip), "Downloading test labels")
        except Exception as e:
            print(f"⚠️  Warning: Could not download test labels: {e}")
    else:
        print(f"✅ Test labels already exist: {test_labels_zip}")

    # Extract test labels
    if test_labels_zip.exists():
        extract_zip(str(test_labels_zip), str(data_path))

    # Clean up zip files
    if clean:
        print("\nCleaning up zip files...")
        for zip_file in [train_zip, test_zip, test_labels_zip]:
            if zip_file.exists():
                zip_file.unlink()
                print(f"✅ Removed: {zip_file}")

    print("\n" + "="*60)
    print("✅ GTSRB Dataset Download Complete!")
    print("="*60)
    print(f"\nDataset location: {data_path.absolute()}")
    print("\nDataset structure:")
    print("  data/raw/gtsrb/")
    print("  ├── GTSRB/")
    print("  │   ├── Final_Training/Images/  (43 class folders)")
    print("  │   └── Final_Test/Images/")
    print("  └── GT-final_test.csv  (test labels)")
    print("\nNext steps:")
    print("  1. Run data preprocessing: python scripts/data/preprocess_gtsrb.py")
    print("  2. Train baseline model: python scripts/training/train_gtsrb.py")
    print("  3. Run attacks: python scripts/attacks/poison_gtsrb.py")
    print()

    return True


def download_gtsrb_alternative():
    """
    Alternative download method using torchvision or Kaggle API.
    This is preferred for Colab/Kaggle environments.
    """
    print("="*60)
    print("Alternative Download Methods")
    print("="*60)
    print()
    print("Method 1: Using PyTorch/torchvision (Recommended for Colab)")
    print("-" * 60)
    print("""
import torchvision.datasets as datasets
import torchvision.transforms as transforms

# Download GTSRB using torchvision
train_dataset = datasets.GTSRB(
    root='./data/raw/gtsrb',
    split='train',
    download=True,
    transform=transforms.ToTensor()
)

test_dataset = datasets.GTSRB(
    root='./data/raw/gtsrb',
    split='test',
    download=True,
    transform=transforms.ToTensor()
)

print(f"Training samples: {len(train_dataset)}")
print(f"Test samples: {len(test_dataset)}")
""")
    print()
    print("Method 2: Using Kaggle API")
    print("-" * 60)
    print("""
# Install Kaggle API
!pip install kaggle

# Setup Kaggle credentials (upload kaggle.json to Colab)
!mkdir -p ~/.kaggle
!cp kaggle.json ~/.kaggle/
!chmod 600 ~/.kaggle/kaggle.json

# Download GTSRB from Kaggle
!kaggle datasets download -d meowmeowmeowmeowmeow/gtsrb-german-traffic-sign
!unzip gtsrb-german-traffic-sign.zip -d data/raw/gtsrb/
""")
    print()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Download GTSRB dataset")
    parser.add_argument(
        "--data-dir",
        type=str,
        default="data/raw/gtsrb",
        help="Directory to save dataset (default: data/raw/gtsrb)"
    )
    parser.add_argument(
        "--clean",
        action="store_true",
        help="Remove zip files after extraction"
    )
    parser.add_argument(
        "--alternative",
        action="store_true",
        help="Show alternative download methods (for Colab/Kaggle)"
    )

    args = parser.parse_args()

    if args.alternative:
        download_gtsrb_alternative()
    else:
        success = download_gtsrb(args.data_dir, args.clean)
        if not success:
            print("\n" + "="*60)
            print("⚠️  Primary download failed. Showing alternatives...")
            print("="*60)
            download_gtsrb_alternative()
