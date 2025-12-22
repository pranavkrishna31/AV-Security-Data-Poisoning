# Phase 3: Defense Implementation - Detailed Task List

This document tracks the specific implementation tasks for **Phase 3 (Weeks 9-12)**. The goal of this phase is to implement 5 state-of-the-art defense mechanisms, evaluate their effectiveness against Phase 2 attacks, and measure computational overhead.

---

## 🛡️ Week 9: Anomaly Detection
**Objective**: Implement layers to detect malicious inputs or corrupted data patterns.

- [x] **Statistical Anomaly Detection**
    - [x] Implement `src/defenses/detection/anomaly_detector.py`.
    - [x] Use Z-score and PCA reconstruction for anomaly detection.
    - [x] Create script for evaluating detection on label-flipping attacks.
- [x] **ML-Based Clustering**
    - [x] Implement clustering-based detection in `src/defenses/detection/anomaly_detector.py`.
    - [x] Implement DBSCAN and Isolation Forest for multivariate anomaly detection.
    - [x] Evaluate detection performance on poisoned feature spaces.
- [x] **Sequential Anomaly Detection**
    - [x] Implement `src/defenses/detection/lstm_detector.py`.
    - [x] Train LSTM to learn normal driving sequences from clean data.
    - [x] Implement real-time sequence validation to flag temporal inconsistencies.

---

## 🔍 Week 10: Backdoor & Poisoning Scanning
**Objective**: Identify if a model has been compromised during training.

- [x] **Universal Litmus Patterns (ULP)**
    - [x] Implement `src/defenses/scanning/ulp_scanner.py`.
    - [x] Generate litmus patterns to detect architectural behavioral shifts.
    - [x] Evaluate detection rate on backdoored models.
- [x] **Neural Cleanse (Trigger Inversion)**
    - [x] Implement `src/defenses/scanning/neural_cleanse.py`.
    - [x] Implement optimization loop to reverse-engineer potential triggers.
    - [x] Visualize inverted triggers and compare with ground truth Phase 2 triggers.
- [x] **Activation Analysis**
    - [x] Implement `src/defenses/scanning/activation_clustering.py`.
    - [x] Use clustering on latent activations to isolate poisoned samples.

---

## 🦾 Week 11: Robustness Enhancement
**Objective**: Improve the model's inherent resistance to adversarial perturbations.

- [x] **Adversarial Training Pipeline**
    - [x] Create `src/defenses/robustness/adversarial_training.py` with PGD training logic.
    - [x] Train a robust model using a mix of clean and adversarial samples.
    - [x] Compare robustness vs. clean accuracy trade-offs.
- [x] **Certified Robustness (Randomized Smoothing)**
    - [x] Implement `src/defenses/robustness/randomized_smoothing.py`.
    - [x] Add noise-based certification for classifiers.
    - [x] Calculate certified radius ($\epsilon$) for model predictions.
- [x] **Input Transformation Defenses**
    - [x] Implement `src/defenses/robustness/input_transforms.py`.
    - [x] Implement JPEG compression, bit-depth reduction, and median filtering.
    - [x] Test "washing" effectiveness against adversarial patches.

---

## 🚦 Week 12: System-Level Defense & Safety Fallback
**Objective**: Implement cross-validation across the whole AV stack.

- [x] **GPS-IDS (Intrusion Detection System)**
    - [x] Implement `src/defenses/system_level/gps_ids.py`.
    - [x] Cross-validate GPS coordinates with IMU and wheel odometry.
    - [x] Implement velocity-based anomaly validation.
- [x] **Multi-Modal Consistency Framework**
    - [x] Implement `src/defenses/system_level/consistency_checker.py`.
    - [x] Cross-check detections between RGB Camera and LiDAR.
    - [x] Implement logic to flag "phantom" objects or "invisible" hazards.
- [x] **Safety Fallback & Emergency Logic**
    - [x] Implement `src/defenses/system_level/safe_fallback.py`.
    - [x] Define "Safety Envelopes" for real-time risk assessment.
    - [x] Integrate emergency braking/safe pull-over triggers into safety controller.

---

## 📊 Success Criteria for Phase 3
- [x] At least 5 distinct defense mechanisms are functional.
- [x] Anomaly detection achieves >85% Detection Rate (DR) on supported attacks.
- [x] System latency remains within real-time constraints (<100ms total overhead).
- [ ] Defense effectiveness is documented with ROC curves in `results/defenses/`.
