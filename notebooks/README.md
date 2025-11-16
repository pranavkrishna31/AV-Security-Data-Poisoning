# 📓 Jupyter Notebooks

This directory contains interactive notebooks for demonstrating and analyzing data poisoning attacks and defenses.

---

## 🎯 Main Demonstration Notebook

### **AV_Security_Data_Poisoning_Demo.ipynb**

**Comprehensive demonstration of data poisoning attacks and defenses for autonomous vehicle systems**

#### What it demonstrates:

1. **Dataset Setup** ✅
   - Automatic GTSRB traffic sign dataset download
   - Data preprocessing and visualization
   - ~300MB download, 43 traffic sign classes

2. **Baseline Model Training** ✅
   - Simple CNN classifier (500K parameters)
   - Training on clean data
   - ~95% accuracy achievable
   - CPU-friendly, no GPU required

3. **Attack Implementations** ✅
   - **Backdoor Trigger Attack**: Checkerboard pattern trigger
   - **Label Flipping Attack**: Random label noise
   - **Clean-Label Attack**: Feature space poisoning
   - Visual comparison of clean vs poisoned data

4. **Defense Mechanisms** ✅
   - **Anomaly Detection**: Isolation Forest
   - Statistical outlier detection
   - Feature-based detection using model activations

5. **Performance Metrics** ✅
   - Attack Success Rate (ASR)
   - Detection Rate, False Positive Rate
   - Precision, Recall, F1-Score
   - Confusion matrices and visualizations

6. **Results Visualization** ✅
   - Clean vs poisoned image comparison
   - Attack success rate charts
   - Defense performance metrics
   - Model accuracy comparison

---

## 🚀 How to Use

### Option 1: Google Colab (Recommended - 100% Free)

1. **Open in Colab**:
   - Go to [Google Colab](https://colab.research.google.com/)
   - Click **File → Upload notebook**
   - Upload `AV_Security_Data_Poisoning_Demo.ipynb`

2. **Or use direct link** (once uploaded to GitHub):
   ```
   https://colab.research.google.com/github/yourusername/AV-Security-Data-Poisoning/blob/main/notebooks/AV_Security_Data_Poisoning_Demo.ipynb
   ```

3. **Run all cells**:
   - Click **Runtime → Run all** (or Ctrl+F9)
   - Wait ~15-20 minutes for complete execution
   - Explore results and visualizations

4. **Customize**:
   - Change `ATTACK_TYPE` to try different attacks
   - Adjust `poison_rate` to see impact
   - Modify model architecture or training epochs

### Option 2: Local Jupyter

1. **Install dependencies**:
   ```bash
   pip install jupyter torch torchvision scikit-learn matplotlib seaborn pillow
   ```

2. **Launch Jupyter**:
   ```bash
   cd notebooks
   jupyter notebook AV_Security_Data_Poisoning_Demo.ipynb
   ```

3. **Run cells** sequentially (Shift+Enter)

### Option 3: Kaggle Notebooks

1. Create new Kaggle notebook
2. Upload `AV_Security_Data_Poisoning_Demo.ipynb`
3. Enable GPU (optional, but not required)
4. Run all cells

---

## ⚙️ Configuration Options

### Quick Settings (in notebook):

```python
# Dataset
USE_SUBSET = True        # Use 5,000 samples (faster) or full dataset (slower)

# Model Training
EPOCHS = 5               # Number of training epochs (increase for better accuracy)
BATCH_SIZE = 64          # Batch size for training
LEARNING_RATE = 0.001    # Learning rate

# Attack Configuration
ATTACK_TYPE = "backdoor"  # Options: "backdoor", "label_flip", "none"

# Backdoor Attack Parameters
poison_rate = 0.10       # Percentage of data to poison (10%)
trigger_size = 5         # Size of trigger pattern (5x5 pixels)
target_class = 0         # Target class for backdoor

# Defense Configuration
contamination = 0.15     # Expected contamination for anomaly detector
```

---

## 📊 Expected Results

### Baseline Model (Clean)
- **Test Accuracy**: ~90-95% (with subset), ~96-98% (full dataset)
- **Training Time**: ~2-3 minutes on Colab CPU (subset)

### Backdoor Attack
- **Attack Success Rate (ASR)**: 80-95%
- **Model Accuracy Drop**: ~5-15%
- **Visual**: Clear trigger visible in poisoned images

### Label Flipping Attack
- **Model Accuracy Drop**: ~10-25% (depending on flip rate)
- **ASR**: N/A (no trigger)

### Anomaly Detection Defense
- **Detection Rate**: 60-85%
- **False Positive Rate**: 5-15%
- **F1-Score**: 60-75%

---

## 📈 Performance Tips

### For Faster Execution:

1. **Use subset**: Keep `USE_SUBSET = True` (5,000 samples)
2. **Reduce epochs**: Set `EPOCHS = 3`
3. **Smaller batch**: `BATCH_SIZE = 32`
4. **Skip visualization**: Comment out plotting cells

### For Better Results:

1. **Full dataset**: Set `USE_SUBSET = False`
2. **More epochs**: `EPOCHS = 10-20`
3. **Larger model**: Increase CNN layers
4. **Enable GPU**: Use Colab GPU runtime (free)

---

## 🐛 Troubleshooting

### Issue: Dataset download fails
**Solution**: The notebook uses torchvision's built-in GTSRB downloader, which is very reliable. If it fails:
```python
# Try manual download from Kaggle
!kaggle datasets download -d meowmeowmeowmeowmeow/gtsrb-german-traffic-sign
```

### Issue: Out of memory
**Solution**:
- Reduce batch size: `BATCH_SIZE = 16`
- Use subset: `USE_SUBSET = True`
- Restart runtime and clear output

### Issue: Slow training
**Solution**:
- Enable GPU in Colab: Runtime → Change runtime type → GPU
- Use subset for faster demo
- Reduce epochs

### Issue: Low attack success rate
**Solution**:
- Increase poison rate: `poison_rate = 0.15`
- Train for more epochs
- Increase trigger size: `trigger_size = 7`

---

## 📚 What You'll Learn

After running this notebook, you'll understand:

1. ✅ How data poisoning attacks work on ML models
2. ✅ Different attack types (backdoor, label flip, clean-label)
3. ✅ How to implement and evaluate attacks
4. ✅ Defense mechanisms (anomaly detection)
5. ✅ Performance metrics (ASR, DR, FPR, F1)
6. ✅ Real-world implications for AV security
7. ✅ Trade-offs between attack effectiveness and stealthiness

---

## 🔬 Experiments to Try

1. **Compare attacks**:
   - Run with `ATTACK_TYPE = "backdoor"`
   - Then run with `ATTACK_TYPE = "label_flip"`
   - Compare ASR and model degradation

2. **Tune poison rate**:
   - Try `poison_rate = [0.05, 0.10, 0.15, 0.20]`
   - Plot ASR vs poison rate

3. **Different triggers**:
   - Modify trigger pattern in `BackdoorTrigger` class
   - Try single pixel, square, L-shape patterns

4. **Defense comparison**:
   - Implement PCA-based detection
   - Compare Isolation Forest vs DBSCAN

5. **Advanced attacks**:
   - Implement adversarial patches
   - Add Gaussian noise to triggers

---

## 📝 Notes

- **Runtime**: 15-20 minutes on Colab CPU (subset)
- **Memory**: ~2GB RAM required
- **GPU**: Optional (speeds up training 3-5x)
- **Cost**: $0 (100% free on Colab/Kaggle)

---

## 🎓 Further Reading

- Full documentation: `../docs/`
- Attack taxonomy: `../docs/02-ATTACK-TAXONOMY.md`
- Defense mechanisms: `../docs/07-DEFENSE-MECHANISMS.md`
- Implementation guide: `../docs/04-IMPLEMENTATION.md`

---

## 💡 Tips for Presentation

If using this for a presentation or demo:

1. **Run beforehand**: Execute notebook fully before presenting
2. **Save outputs**: File → Download → .ipynb (preserves outputs)
3. **Key slides**: Show clean vs poisoned comparison, ASR, defense metrics
4. **Live demo**: Modify `poison_rate` live to show impact
5. **Q&A prep**: Be ready to explain ASR, detection rate, false positives

---

**Created**: 2025-01-15
**Last Updated**: 2025-01-15
**Status**: ✅ Production Ready
**Platform**: Google Colab, Jupyter, Kaggle
**License**: MIT
