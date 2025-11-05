# FREE Setup Guide - 100% Free, CPU-Only, Cross-Platform

**Last Updated**: 2025-01-05
**Status**: Week 1 - Foundation

---

## 🎯 Overview

This project is designed to be **100% free** and runnable on:
- ✅ **Windows 10/11** (any CPU)
- ✅ **macOS** (Intel or Apple Silicon)
- ✅ **Linux** (any distribution)
- ✅ **Google Colab** (free tier)
- ✅ **Kaggle Notebooks** (free tier)

**NO GPU REQUIRED** - Everything runs on CPU!

---

## 💰 Cost: $0

- ✅ All software is open source and free
- ✅ No AWS/GCP/Azure accounts needed
- ✅ No paid services required
- ✅ Optional free GPU via Google Colab/Kaggle

---

## 🖥️ System Requirements

### Minimum Requirements
- **CPU**: Any modern CPU (Intel Core i3+, AMD Ryzen 3+, Apple M1)
- **RAM**: 8GB minimum
- **Storage**: 50GB free space
- **OS**: Windows 10/11, macOS 10.15+, or Linux
- **Internet**: For downloading packages and datasets

### Recommended Requirements
- **CPU**: Intel Core i5/i7, AMD Ryzen 5/7, Apple M1/M2
- **RAM**: 16GB
- **Storage**: 100GB free space
- **Internet**: Fast connection for dataset downloads

### What You DON'T Need
- ❌ **GPU** - Not required! CPU-only works fine
- ❌ **Cloud Account** - No AWS/GCP/Azure needed
- ❌ **Docker** - Optional, native Python works better
- ❌ **Linux** - Works on Windows and Mac too

---

## 📦 Installation

### Option 1: Windows Installation

```powershell
# Step 1: Install Python 3.9+ from python.org
# Download: https://www.python.org/downloads/
# ✅ Check "Add Python to PATH" during installation

# Step 2: Verify Python installation
python --version
# Should show: Python 3.9.x or later

# Step 3: Clone the repository
git clone https://github.com/yourusername/AV-Security-Data-Poisoning.git
cd AV-Security-Data-Poisoning

# Step 4: Create virtual environment
python -m venv venv

# Step 5: Activate virtual environment
venv\Scripts\activate

# Step 6: Install PyTorch CPU version
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

# Step 7: Install dependencies
pip install -r docker/requirements.txt

# Step 8: Verify installation
python -c "import torch; print(f'PyTorch {torch.__version__} (CPU) installed!')"
python -c "import numpy; print(f'NumPy {numpy.__version__} installed!')"
```

---

### Option 2: macOS Installation

```bash
# Step 1: Install Python 3.9+ (if not already installed)
# Option A: From python.org
# Download: https://www.python.org/downloads/

# Option B: Using Homebrew (if installed)
brew install python@3.9

# Step 2: Verify Python installation
python3 --version
# Should show: Python 3.9.x or later

# Step 3: Clone the repository
git clone https://github.com/yourusername/AV-Security-Data-Poisoning.git
cd AV-Security-Data-Poisoning

# Step 4: Create virtual environment
python3 -m venv venv

# Step 5: Activate virtual environment
source venv/bin/activate

# Step 6: Install PyTorch CPU version
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

# Step 7: Install dependencies
pip install -r docker/requirements.txt

# Step 8: Verify installation
python -c "import torch; print(f'PyTorch {torch.__version__} (CPU) installed!')"
python -c "import numpy; print(f'NumPy {numpy.__version__} installed!')"
```

**Note for Apple Silicon (M1/M2)**: PyTorch has native Apple Silicon support via MPS (Metal Performance Shaders), which is faster than CPU-only.

---

### Option 3: Linux Installation

```bash
# Step 1: Python is usually pre-installed on Linux
python3 --version
# If not installed: sudo apt install python3.9 python3-pip  # Debian/Ubuntu
#                   sudo yum install python39 python3-pip    # CentOS/RHEL

# Step 2: Clone the repository
git clone https://github.com/yourusername/AV-Security-Data-Poisoning.git
cd AV-Security-Data-Poisoning

# Step 3: Create virtual environment
python3 -m venv venv

# Step 4: Activate virtual environment
source venv/bin/activate

# Step 5: Install PyTorch CPU version
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

# Step 6: Install dependencies
pip install -r docker/requirements.txt

# Step 7: Verify installation
python -c "import torch; print(f'PyTorch {torch.__version__} (CPU) installed!')"
```

---

### Option 4: Google Colab (100% Free, No Installation)

```python
# Open Google Colab: https://colab.research.google.com/

# Cell 1: Clone repository
!git clone https://github.com/yourusername/AV-Security-Data-Poisoning.git
%cd AV-Security-Data-Poisoning

# Cell 2: Install dependencies
!pip install -q -r docker/requirements.txt

# Cell 3: Mount Google Drive (for saving results)
from google.colab import drive
drive.mount('/content/drive')

# Cell 4: Verify installation
import torch
print(f"PyTorch {torch.__version__}")
print(f"Device: {torch.device('cuda' if torch.cuda.is_available() else 'cpu')}")
print(f"GPU Available: {torch.cuda.is_available()}")

# Cell 5: Run experiments
# Now you can run any script from the project!
```

**Advantages of Google Colab**:
- ✅ Free GPU/TPU (optional, not required)
- ✅ No installation needed
- ✅ 12GB RAM included
- ✅ Pre-installed libraries
- ✅ Easy sharing via link

---

### Option 5: Kaggle Notebooks (100% Free)

```python
# Open Kaggle: https://www.kaggle.com/code
# Create new notebook

# Cell 1: Clone repository
!git clone https://github.com/yourusername/AV-Security-Data-Poisoning.git
%cd AV-Security-Data-Poisoning

# Cell 2: Install dependencies
!pip install -q -r docker/requirements.txt

# Cell 3: Verify
import torch
print(f"PyTorch {torch.__version__}")
print(f"Device: {'GPU' if torch.cuda.is_available() else 'CPU'}")

# Enable GPU (optional): Settings → Accelerator → GPU → Save
```

**Advantages of Kaggle**:
- ✅ Free GPU (30 hours/week)
- ✅ 20GB disk space
- ✅ Public datasets available
- ✅ Longer session time than Colab

---

## 🧪 Testing Your Installation

After installation, test that everything works:

```bash
# Activate virtual environment (if not already active)
# Windows: venv\Scripts\activate
# Mac/Linux: source venv/bin/activate

# Run tests
python -c "
import sys
import torch
import numpy as np
import cv2

print('✅ Python:', sys.version)
print('✅ PyTorch:', torch.__version__)
print('✅ NumPy:', np.__version__)
print('✅ OpenCV:', cv2.__version__)
print('✅ Device:', 'GPU' if torch.cuda.is_available() else 'CPU')
print('\\n🎉 All dependencies installed successfully!')
"
```

Expected output:
```
✅ Python: 3.9.x
✅ PyTorch: 2.x.x+cpu
✅ NumPy: 1.24.x
✅ OpenCV: 4.x.x
✅ Device: CPU

🎉 All dependencies installed successfully!
```

---

## 📊 Dataset Setup (Free, Smaller Subsets)

Instead of downloading full datasets (200GB+), we'll use smaller subsets:

### Option 1: KITTI Subset (Recommended for CPU)

```bash
# Download KITTI subset (~5GB instead of 15GB)
python scripts/data/download_kitti.py --subset --size=1000

# This downloads:
# - 1,000 training images (instead of 7,481)
# - 200 validation images
# - 300 test images
# Total: ~5GB
```

### Option 2: Use Synthetic Data (No Download)

```python
# Generate synthetic data using CARLA or simple generation
python scripts/data/generate_synthetic_data.py --num_samples=1000

# No download required!
# Uses simple image generation for testing
```

### Option 3: Use Tiny-ImageNet (Free, 200MB)

```bash
# Download Tiny-ImageNet for quick testing
python scripts/data/download_tiny_imagenet.py

# Only 200MB, 200 classes, perfect for testing
```

---

## 🚀 Running Your First Experiment (CPU-Friendly)

```bash
# Activate virtual environment
# Windows: venv\Scripts\activate
# Mac/Linux: source venv/bin/activate

# Run a simple attack experiment (CPU-optimized)
python scripts/training/train_detector.py \
  --model yolov8n \
  --dataset kitti_subset \
  --batch_size 4 \
  --epochs 10 \
  --device cpu

# Expected time: ~2-3 hours on modern CPU
```

---

## ⚡ Performance Tips for CPU

### 1. Use Smaller Models
```python
# Instead of YOLOv8l (large), use YOLOv8n (nano)
model = "yolov8n"  # 3MB instead of 80MB
```

### 2. Reduce Batch Size
```python
# Use small batch sizes for 8GB RAM
batch_size = 4  # Instead of 32
```

### 3. Use Pretrained Models
```python
# Don't train from scratch - use transfer learning
pretrained = True  # Load pretrained weights
freeze_backbone = True  # Only fine-tune head
```

### 4. Use Mixed Precision (CPU supports FP16 on some ops)
```python
# Use automatic mixed precision
torch.set_float32_matmul_precision('medium')
```

### 5. Optimize NumPy/OpenCV
```python
# Use all CPU cores
import os
os.environ["OMP_NUM_THREADS"] = "4"  # Or your CPU core count
```

---

## 🆚 Performance Comparison

| Setup | Training Time (10 epochs) | Cost |
|-------|---------------------------|------|
| **CPU (Intel i5)** | ~3-4 hours | $0 |
| **CPU (Apple M1)** | ~2-3 hours | $0 |
| **Google Colab Free (CPU)** | ~3-4 hours | $0 |
| **Google Colab Free (GPU)** | ~30-40 minutes | $0 |
| **Kaggle (GPU)** | ~30-40 minutes | $0 |

**Recommendation**: Start on CPU for testing, use free Colab GPU for longer training.

---

## 🐛 Troubleshooting

### Issue: "pip install fails"
```bash
# Solution: Upgrade pip
python -m pip install --upgrade pip

# Then retry installation
pip install -r docker/requirements.txt
```

### Issue: "torch not found"
```bash
# Solution: Install PyTorch CPU explicitly
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
```

### Issue: "Out of memory on CPU"
```bash
# Solution: Reduce batch size
# Edit config file or use command line:
--batch_size 2  # Instead of 8
```

### Issue: "Training too slow"
```bash
# Solution 1: Use smaller model
--model yolov8n  # Instead of yolov8l

# Solution 2: Use fewer samples
--num_samples 500  # Instead of 5000

# Solution 3: Use Google Colab free GPU
# Open Colab, enable GPU: Runtime → Change runtime type → GPU
```

### Issue: "Windows path errors"
```powershell
# Solution: Use raw strings in Python
path = r"C:\Users\username\project"  # Note the 'r' prefix
```

### Issue: "macOS OpenCV import error"
```bash
# Solution: Install additional dependencies
pip install opencv-python-headless
```

---

## 📚 Next Steps

After installation:

1. **Test installation**: Run the test script above
2. **Download data**: Use KITTI subset or synthetic data
3. **Run baseline**: Train a simple model to verify everything works
4. **Read docs**: Check `docs/` for detailed guides
5. **Run experiments**: Follow `experiments/` for attack/defense evaluation

---

## 💡 Pro Tips

### Use Google Colab for Free GPU
1. Open notebook in Colab
2. Runtime → Change runtime type → GPU → Save
3. Free T4 GPU (16GB VRAM) for 12 hours
4. No installation needed!

### Save Time with Pretrained Models
```python
# Don't train from scratch
from torchvision.models import resnet50
model = resnet50(pretrained=True)  # Downloads pretrained weights
```

### Use Conda (Alternative to venv)
```bash
# If you prefer Conda
conda create -n av-security python=3.9
conda activate av-security
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
pip install -r docker/requirements.txt
```

---

## 🎓 Learning Resources

- **PyTorch CPU Tutorial**: https://pytorch.org/tutorials/
- **Google Colab Guide**: https://colab.research.google.com/
- **Kaggle Notebooks**: https://www.kaggle.com/code
- **Python Virtual Environments**: https://docs.python.org/3/tutorial/venv.html

---

## ✅ Checklist

- [ ] Python 3.9+ installed
- [ ] Virtual environment created
- [ ] PyTorch CPU installed
- [ ] Dependencies installed
- [ ] Installation tested
- [ ] Dataset subset downloaded
- [ ] First experiment run successfully

---

## 🤝 Need Help?

- **Open an issue**: https://github.com/yourusername/AV-Security-Data-Poisoning/issues
- **Check documentation**: `docs/` directory
- **Google Colab example**: `notebooks/` directory

---

**Remember**: This entire project is designed to run on **any computer** with **$0 cost**. No GPU, no cloud account, no problem! 🚀

---

**Last Updated**: 2025-01-05
**Next**: See [00-OVERVIEW.md](00-OVERVIEW.md) for project overview
