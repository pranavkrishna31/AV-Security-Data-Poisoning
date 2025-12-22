# Phase 2: Attack Implementation - Detailed Task List

This document tracks the specific implementation tasks for **Phase 2 (Weeks 5-8)**. The goal of this phase is to implement 7 major attack vectors, generate poisoned datasets, and evaluate attack effectiveness against the baseline models.

---

## 🧪 Week 5: Data Poisoning Attacks
**Objective**: Implement training-time attacks that corrupt the model's learning process.

- [x] **Training Set Poisoning**
    - [x] Implement `src/attacks/data_poisoning/label_flip_attack.py`.
    - [x] Implement dirty-label poisoning (random and targeted flips).
    - [x] Create script for testing poison rates (`scripts/attacks/generate_poisoned_data.py`).
    - [x] Evaluate impact on GTSRB classifier accuracy.
- [x] **Backdoor Attacks**
    - [x] Implement `src/attacks/data_poisoning/backdoor_trigger.py`.
    - [x] Create trigger patterns (checkerboard, single pixel, random noise).
    - [x] Create script to inject triggers into datasets.
    - [x] Create script to train poisoned models (`scripts/training/train_poisoned_model.py`).
- [x] **Clean-Label Attacks**
    - [x] Implement `src/attacks/data_poisoning/clean_label_attack.py`.
    - [x] Implement feature collision techniques.
    - [x] Document evaluation of stealthiness vs. effectiveness.

---

## 👁️ Week 6: Perception Attacks
**Objective**: Implement evasion attacks that target the model's inference process.

- [x] **Adversarial Patch Generation**
    - [x] Implement `src/attacks/perception/adversarial_patch.py`.
    - [x] Use PGD (Projected Gradient Descent) optimization for patch generation.
    - [x] Create test block for YOLOv8 patch evaluation.
- [x] **Object Hiding Attacks**
    - [x] Implement `src/attacks/perception/object_hiding.py`.
    - [x] Generate perturbations to hide specific classes (e.g., pedestrians).
    - [x] Implement effectiveness evaluation logic.
- [x] **Traffic Sign & LiDAR Attacks**
    - [x] Implement `src/attacks/perception/traffic_sign_adversarial.py`.
    - [x] Implement `src/attacks/perception/lidar_spoofing.py`.
    - [x] Create phantom objects in LiDAR point clouds.

---

## 📍 Week 7: Localization Attacks
**Objective**: Target the vehicle's positioning and navigation systems.

- [x] **GPS Spoofing**
    - [x] Implement `src/attacks/localization/gps_spoofing.py`.
    - [x] Simulate signal manipulation (offset, drift, jump).
    - [x] Implement coordinate transformation for error measurement.
    - [x] Measure localization error in meters.
- [x] **Map & SLAM Attacks**
    - [x] Implement `src/attacks/localization/map_poisoning.py`.
    - [x] Corrupt HD map data (road topology, landmarks).
    - [x] Implement `src/attacks/localization/slam_attack.py` (drift injection).

---

## 📡 Week 8: Communication Attacks & Integration
**Objective**: Target V2X communication and unify the attack framework.

- [x] **V2X Communication Attacks**
    - [x] Implement `src/attacks/communication/v2x_poisoning.py`.
    - [x] Simulate message corruption.
- [x] **Sensor Fusion Attacks**
    - [x] Implement `src/attacks/communication/sensor_fusion_attack.py`.
    - [x] Coordinate multi-modal attacks (e.g., simultaneous Camera + LiDAR attack).
- [x] **Attack Framework Integration**
    - [x] Create a unified `AttackManager` class.
    - [x] Implement YAML-based attack configurations.
    - [x] Finalize Attack Taxonomy documentation (`docs/02-ATTACK-TAXONOMY.md`).

---

## 📊 Success Criteria for Phase 2
- [ ] All 7 attack types are functional and reproducible.
- [ ] Attack Success Rate (ASR) is measured for each attack.
- [ ] Poisoned models are saved in `models/poisoned/`.
- [ ] Attack results are documented with visualizations in `results/attacks/`.
