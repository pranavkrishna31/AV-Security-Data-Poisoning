"""
Installation Test Script

Quick test to verify that all core dependencies are installed correctly.
Run this after initial setup to ensure everything works.

Usage:
    python tests/test_installation.py
"""

import sys
import importlib


def test_import(module_name: str, display_name: str = None) -> bool:
    """Test if a module can be imported."""
    display_name = display_name or module_name
    try:
        module = importlib.import_module(module_name)
        version = getattr(module, '__version__', 'unknown')
        print(f"✅ {display_name:20s} {version}")
        return True
    except ImportError as e:
        print(f"❌ {display_name:20s} FAILED: {e}")
        return False


def main():
    """Run installation tests."""
    print("=" * 60)
    print("AV-Security-Data-Poisoning Installation Test")
    print("=" * 60)
    print()

    # Core dependencies
    print("Testing Core Dependencies:")
    print("-" * 60)

    results = []

    # Python version
    print(f"✅ Python Version:      {sys.version.split()[0]}")

    # Deep Learning
    results.append(test_import("torch", "PyTorch"))
    results.append(test_import("torchvision", "Torchvision"))

    # Computer Vision
    results.append(test_import("cv2", "OpenCV"))
    results.append(test_import("PIL", "Pillow"))

    # Data Science
    results.append(test_import("numpy", "NumPy"))
    results.append(test_import("pandas", "Pandas"))
    results.append(test_import("sklearn", "Scikit-learn"))

    # Visualization
    results.append(test_import("matplotlib", "Matplotlib"))
    results.append(test_import("seaborn", "Seaborn"))

    # Testing
    results.append(test_import("pytest", "Pytest"))

    # Code Quality
    results.append(test_import("black", "Black"))
    results.append(test_import("isort", "isort"))

    # Project modules
    print()
    print("Testing Project Modules:")
    print("-" * 60)
    results.append(test_import("src.attacks.base_attack", "BaseAttack"))
    results.append(test_import("src.defenses.base_defense", "BaseDefense"))
    results.append(test_import("src.utils.config_loader", "ConfigLoader"))
    results.append(test_import("src.utils.logger", "Logger"))
    results.append(test_import("src.utils.metrics", "Metrics"))

    print()
    print("=" * 60)

    # Summary
    passed = sum(results)
    total = len(results)

    if passed == total:
        print(f"🎉 SUCCESS! All {total} tests passed!")
        print()
        print("Next steps:")
        print("1. Download datasets: python scripts/data/download_kitti.py --subset")
        print("2. Run experiments: python scripts/training/train_detector.py")
        print("3. Check documentation: docs/FREE-SETUP-GUIDE.md")
    else:
        print(f"⚠️  WARNING: {total - passed}/{total} tests failed")
        print()
        print("Please run the setup script:")
        print("  Windows: scripts\\setup\\setup_windows.bat")
        print("  Mac/Linux: scripts/setup/setup_mac_linux.sh")
        print("  Colab: notebooks/00_setup_colab.ipynb")

    print("=" * 60)

    # PyTorch device info
    try:
        import torch
        print()
        print("PyTorch Device Information:")
        print("-" * 60)
        print(f"CUDA Available: {torch.cuda.is_available()}")
        if torch.cuda.is_available():
            print(f"GPU: {torch.cuda.get_device_name(0)}")
            print(f"GPU Memory: {torch.cuda.get_device_properties(0).total_memory / (1024**3):.2f} GB")
        else:
            print("Running on CPU (Perfect for this project!)")
        print("=" * 60)
    except:
        pass

    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
