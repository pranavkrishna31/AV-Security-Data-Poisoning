# Project Roadmap & Feature Checklist

This document provides a high-level overview of the development phases and specific features required to complete the **AV-Security-Data-Poisoning** project.

For a more detailed weekly breakdown, see [todo/ROADMAP.md](../todo/ROADMAP.md) and [docs/13-COMPLEXITY-TIMELINE.md](13-COMPLEXITY-TIMELINE.md).

---

## 🟢 Phase 1: Foundation & Setup (Weeks 1-4)
*Focus: Infrastructure, datasets, and baseline models.*

- [x] **Project Infrastructure**: Directory structure, Git, Docker, and CI/CD setup.
- [x] **Core Documentation**: Architecture, threat models, and safety standards.
- [ ] **CARLA Integration**: 
    - [ ] Install CARLA 0.9.15.
    - [ ] Implement `src/simulation/carla_interface.py` for sensor data collection.
- [ ] **Dataset Pipeline**: 
    - [ ] Implement loaders for KITTI, nuScenes, and GTSRB.
    - [ ] Create preprocessing and augmentation pipelines.
- [ ] **Baseline Model Training**:
    - [ ] YOLOv8 for Object Detection (KITTI).
    - [ ] DeepLabv3 for Semantic Segmentation (nuScenes).
- [ ] **Benchmarking**: Establish clean-model performance metrics.

---

## 🔴 Phase 2: Attack Implementation (Weeks 5-8)
*Focus: Implementing 7 major attack vectors.*

- [ ] **Data Poisoning Attacks**:
    - [x] Label Flipping (Random/Targeted).
    - [x] Backdoor Trigger Injection (Checkerboard/Single Pixel).
    - [ ] Clean-Label Attacks (Feature collision).
- [ ] **Perception Attacks**:
    - [ ] Adversarial Patch Generation (PGD optimization).
    - [ ] Object Hiding (perturbations to hide pedestrians).
    - [ ] LiDAR Spoofing (phantom object injection).
- [ ] **Localization Attacks**:
    - [ ] GPS Spoofing (offset/drift simulation).
    - [ ] Map Poisoning (HD map corruption).
- [ ] **Communication Attacks**: 
    - [ ] V2X Message Corruption.
    - [ ] Multi-modal Sensor Fusion Attacks.

---

## 🛡️ Phase 3: Defense Implementation (Weeks 9-12)
*Focus: Implementing 5 state-of-the-art defense mechanisms.*

- [ ] **Anomaly Detection**:
    - [x] Statistical Methods (Z-score, IQR).
    - [x] ML-based (Isolation Forest, DBSCAN).
    - [ ] LSTM-based sequence anomaly detection.
- [ ] **Backdoor Scanning**:
    - [ ] Universal Litmus Patterns (ULP).
    - [ ] Neural Cleanse (trigger inversion).
- [ ] **Robustness Enhancement**:
    - [ ] Adversarial Training pipeline.
    - [ ] Certified Defense (Randomized Smoothing).
- [ ] **System-Level Defense**:
    - [ ] **GPS-IDS**: Cross-validating GPS with IMU/Odometry.
    - [ ] Multi-modal sensor fusion consistency checks.
- [ ] **Safety Fallback**: Safe envelopes and emergency braking logic.

---

## 🚗 Phase 4: Simulation & Integration (Weeks 13-16)
*Focus: Real-world testing in CARLA.*

- [ ] **Scenario Creation**: 15+ scenarios (Urban, Highway, Adverse Weather).
- [ ] **Attack Injection Framework**: Real-time injection into live simulations.
- [ ] **End-to-End Testing**:
    - [ ] Run scenarios with Attacks vs. Defenses.
    - [ ] Measure safety impact (collisions, traffic violations).
- [ ] **Optimization**: Ensure real-time constraints (<100ms latency).

---

## 📝 Phase 5: Analysis & Publication (Weeks 17-20)
*Focus: Research output and final release.*

- [ ] **Statistical Analysis**: Significance testing (t-tests, ANOVA).
- [ ] **Visualization**: Publication-quality figures and ROC curves.
- [ ] **Academic Paper**: Drafting a ~15-page paper for conference submission.
- [ ] **Code Release**: Final cleanup, MIT licensing, and public GitHub release.

---

## 📊 Current Progress Summary
- **Overall Completion**: ~5%
- **Current Phase**: Phase 1 (Foundation & Setup)
- **Next Major Milestone**: CARLA Integration & Baseline Model Training.
