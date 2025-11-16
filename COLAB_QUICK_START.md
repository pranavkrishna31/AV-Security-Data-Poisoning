# 🚀 Google Colab Quick Start Guide

**Run the AV Security Data Poisoning Demo in 5 minutes - No Installation Required!**

---

## 📋 Overview

This guide shows you how to run the complete demonstration on Google Colab (100% free, no GPU needed).

**What you'll get**:
- ✅ Traffic sign dataset automatically downloaded
- ✅ 3 different attack types demonstrated
- ✅ Defense mechanism with performance metrics
- ✅ Visual comparisons and result charts
- ✅ Complete attack success rate analysis

**Time**: ~15-20 minutes total (mostly automated)
**Cost**: $0 (Google Colab free tier)
**Requirements**: Google account only

---

## 🎯 Step-by-Step Instructions

### Step 1: Access Google Colab

1. Open your browser
2. Go to [https://colab.research.google.com/](https://colab.research.google.com/)
3. Sign in with your Google account (if not already signed in)

---

### Step 2: Upload the Notebook

#### Option A: Upload from Local File

1. In Google Colab, click **File → Upload notebook**
2. Navigate to: `notebooks/AV_Security_Data_Poisoning_Demo.ipynb`
3. Click **Upload**
4. Wait for upload to complete (~1-2 seconds)

#### Option B: Upload from GitHub (once pushed)

1. In Google Colab, click **File → Open notebook**
2. Click the **GitHub** tab
3. Enter repository URL:
   ```
   https://github.com/yourusername/AV-Security-Data-Poisoning
   ```
4. Select `notebooks/AV_Security_Data_Poisoning_Demo.ipynb`
5. Click **Open**

#### Option C: Direct Link (once on GitHub)

Click this link to open directly in Colab:
```
https://colab.research.google.com/github/yourusername/AV-Security-Data-Poisoning/blob/main/notebooks/AV_Security_Data_Poisoning_Demo.ipynb
```

---

### Step 3: Run the Notebook

#### Quick Run (Recommended for First Time):

1. Once notebook is open, click **Runtime → Run all** (or press `Ctrl+F9`)
2. Click **Run anyway** if you see a warning about not authored code
3. Wait ~15-20 minutes for completion
4. Scroll through results as they appear

#### Step-by-Step Run (For Learning):

1. Click on first code cell
2. Press `Shift+Enter` to run cell and move to next
3. Repeat for each cell
4. Read explanations between cells

---

## 📊 What Happens During Execution

### Phase 1: Setup (2-3 minutes)
```
✅ Installing dependencies...
✅ Importing libraries...
✅ Device: CPU
✅ PyTorch version: 2.x.x
```

### Phase 2: Dataset Download (5-7 minutes)
```
Downloading GTSRB dataset...
✅ Training samples: 39,209
✅ Test samples: 12,630
⚡ Using subset of 5,000 samples
```

### Phase 3: Model Training (3-5 minutes)
```
🚀 Starting training on CLEAN data...
Epoch 1/5 | Train Loss: 1.234 | Train Acc: 65.23% | Test Acc: 70.45%
...
Epoch 5/5 | Train Loss: 0.234 | Train Acc: 92.15% | Test Acc: 90.67%
✅ Baseline model trained!
```

### Phase 4: Attack Implementation (1-2 minutes)
```
✅ Backdoor attack created:
   - Trigger type: checkerboard
   - Trigger size: 5x5
   - Poison rate: 10.0%
   - Target class: 0
```

### Phase 5: Poisoned Model Training (3-5 minutes)
```
🚀 Training model on POISONED data...
Epoch 1/5 | Loss: 1.345 | Acc: 62.34%
...
✅ Poisoned model trained!
```

### Phase 6: Evaluation & Defense (2-3 minutes)
```
✅ Attack Success Rate (ASR): 87.40%
⚠️ HIGH ATTACK SUCCESS! The backdoor is highly effective.

✅ Anomaly detector created
🔍 Extracting features...
🔍 Detecting anomalies...

Detection Rate (Recall): 72.50%
False Positive Rate:      8.20%
Precision:               68.30%
F1-Score:                70.35%
```

---

## 🎨 Expected Visualizations

You should see several plots:

1. **Sample Traffic Signs** (Clean dataset preview)
2. **Clean vs Poisoned Comparison** (Shows trigger pattern)
3. **Attack Success Rate Chart**
4. **Confusion Matrix** (Defense performance)
5. **Defense Metrics Bar Chart** (Detection rate, precision, F1)
6. **Model Comparison Chart** (Clean vs poisoned accuracy)

---

## ⚙️ Customization Options

### Change Attack Type:

Find this cell and modify:
```python
ATTACK_TYPE = "backdoor"  # Options: "backdoor", "label_flip", "none"
```

Try:
- `"backdoor"` - Trigger-based attack (highest ASR)
- `"label_flip"` - Random label noise
- `"none"` - No attack (baseline)

### Adjust Attack Strength:

```python
# Backdoor attack
poison_rate = 0.10       # Try 0.05, 0.15, 0.20
trigger_size = 5         # Try 3, 7, 9
target_class = 0         # Try 1, 2, 14

# Label flip
poison_rate = 0.15       # Try 0.05, 0.10, 0.25
```

### Training Configuration:

```python
EPOCHS = 5               # Try 3 (faster) or 10 (better accuracy)
BATCH_SIZE = 64          # Try 32 (less memory) or 128 (faster)
USE_SUBSET = True        # False for full dataset (slower but better)
```

---

## 🔧 Troubleshooting

### Problem: "Module not found" error
**Solution**: The first cell installs dependencies. Make sure to run it:
```python
!pip install -q scikit-learn matplotlib seaborn pillow
```

### Problem: Dataset download is very slow
**Solution**: This is normal. GTSRB is ~300MB. If it times out:
```python
# The notebook will automatically retry
# Or try using a subset (already default)
```

### Problem: "Runtime disconnected"
**Solution**:
- Click **Runtime → Reconnect**
- Re-run from beginning
- Consider enabling GPU: **Runtime → Change runtime type → GPU**

### Problem: Low attack success rate (<50%)
**Solution**:
- Increase poison rate: `poison_rate = 0.15`
- Train longer: `EPOCHS = 10`
- Use full dataset: `USE_SUBSET = False`

### Problem: Out of memory
**Solution**:
- Reduce batch size: `BATCH_SIZE = 32`
- Keep subset enabled: `USE_SUBSET = True`
- Runtime → Factory reset runtime

---

## 💡 Pro Tips

### 1. Save Your Progress
After running, save the notebook with outputs:
- **File → Download → Download .ipynb**
- This preserves all outputs and visualizations

### 2. Enable GPU (Optional)
For faster training:
- **Runtime → Change runtime type → GPU → Save**
- Training will be 3-5x faster

### 3. Run in Background
Colab can run while you do other work:
- Just keep the tab open
- Check back in 15-20 minutes

### 4. Share Results
Generate shareable link:
- **Share** button (top right)
- Copy link
- Anyone with link can view (not edit)

### 5. Compare Attacks
Run multiple times with different `ATTACK_TYPE`:
1. First run: `ATTACK_TYPE = "backdoor"`
2. Second run: `ATTACK_TYPE = "label_flip"`
3. Compare ASR and model degradation

---

## 📊 Understanding the Results

### Attack Success Rate (ASR)
- **>80%**: Highly effective attack
- **50-80%**: Moderately effective
- **<50%**: Ineffective attack

### Detection Rate (Defense)
- **>80%**: Excellent defense
- **60-80%**: Good defense
- **<60%**: Poor defense

### False Positive Rate (FPR)
- **<10%**: Excellent (few clean samples flagged)
- **10-20%**: Acceptable
- **>20%**: Poor (too many false alarms)

---

## 🎓 What to Look For

### Successful Backdoor Attack Shows:
1. ✅ Visible checkerboard pattern in poisoned images
2. ✅ ASR > 80%
3. ✅ Model accuracy degradation < 15%
4. ✅ Trigger causes consistent misclassification

### Effective Defense Shows:
1. ✅ Detection rate > 70%
2. ✅ False positive rate < 15%
3. ✅ F1-score > 65%
4. ✅ Clear separation in feature space

---

## 📝 Next Steps After Running

1. **Analyze Results**: Review all metrics and visualizations
2. **Try Variations**: Change attack parameters
3. **Compare Methods**: Run with different attack types
4. **Explore Code**: Understand implementation details
5. **Read Docs**: Check `docs/` for deeper explanations

---

## 🆘 Need Help?

### Common Questions:

**Q: Can I use my own dataset?**
A: Yes! Modify the dataset loading section. Keep the same format (images + labels).

**Q: How do I save the trained model?**
A: The notebook automatically saves to `clean_model.pth` and `poisoned_model.pth`. Download them:
```python
from google.colab import files
files.download('clean_model.pth')
files.download('poisoned_model.pth')
```

**Q: Can I run this offline?**
A: Yes, use Jupyter locally. Install dependencies first:
```bash
pip install torch torchvision scikit-learn matplotlib seaborn pillow jupyter
jupyter notebook
```

**Q: Is GPU required?**
A: No! Everything runs on CPU (just slower). GPU is optional for faster training.

**Q: How long does it take with full dataset?**
A: ~45-60 minutes on CPU, ~15-20 minutes on GPU.

---

## ✅ Checklist

Before presenting or submitting:

- [ ] Notebook runs without errors
- [ ] All visualizations appear correctly
- [ ] ASR is calculated and displayed
- [ ] Defense metrics are shown
- [ ] Outputs are saved
- [ ] Understanding of key metrics (ASR, DR, FPR)

---

## 📧 Support

- **GitHub Issues**: [Report bugs](https://github.com/yourusername/AV-Security-Data-Poisoning/issues)
- **Documentation**: See `docs/` directory
- **Paper**: Coming soon!

---

**Happy experimenting! 🚗🔒**

---

**Created**: 2025-01-15
**Platform**: Google Colab
**Runtime**: ~15-20 minutes
**Cost**: $0 (Free)
**Status**: ✅ Ready to Use
