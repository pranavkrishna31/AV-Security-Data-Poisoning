# Project Roadmap & Feature Checklist

This document provides a high-level overview of the development phases and specific features required to complete the **AV-Security-Data-Poisoning** project.

For a more detailed weekly breakdown, see [todo/ROADMAP.md](../todo/ROADMAP.md) and [docs/13-COMPLEXITY-TIMELINE.md](13-COMPLEXITY-TIMELINE.md).

---

## 🟢 Phase 1: Foundation & Setup (Weeks 1-4)
*Focus: Infrastructure, datasets, and baseline models.*

- [x] **Project Infrastructure**: Directory structure, Git, Docker, and CI/CD setup.
- [x] **Core Documentation**: Architecture, threat models, and safety standards.
- [x] **CARLA Integration**: 
    - [x] Install CARLA 0.9.15.
    - [x] Implement `src/simulation/carla_interface.py` for sensor data collection.
- [x] **Dataset Pipeline**: 
    - [x] Implement loaders for KITTI, nuScenes, and GTSRB.
    - [x] Create preprocessing and augmentation pipelines.
- [x] **Baseline Model Training**:
    - [x] YOLOv8 for Object Detection (KITTI).
    - [x] DeepLabv3 for Semantic Segmentation (nuScenes).
- [x] **Benchmarking**: Establish clean-model performance metrics.

---

## 🔴 Phase 2: Attack Implementation (Weeks 5-8)
*Focus: Implementing 7 major attack vectors.*

- [x] **Data Poisoning Attacks**:
    - [x] Label Flipping (Random/Targeted).
    - [x] Backdoor Trigger Injection (Checkerboard/Single Pixel).
    - [x] Clean-Label Attacks (Feature collision).
- [x] **Perception Attacks**:
    - [x] Adversarial Patch Generation (PGD optimization).
    - [x] Object Hiding (perturbations to hide pedestrians).
    - [x] LiDAR Spoofing (phantom object injection).
- [x] **Localization Attacks**:
    - [x] GPS Spoofing (offset/drift simulation).
    - [x] Map Poisoning (HD map corruption).
- [x] **Communication Attacks**: 
    - [x] V2X Message Corruption.
    - [x] Multi-modal Sensor Fusion Attacks.

---

## 🛡️ Phase 3: Defense Implementation (Weeks 9-12)
*Focus: Implementing 5 state-of-the-art defense mechanisms.*

- [x] **Anomaly Detection**:
    - [x] Statistical Methods (Z-score, IQR).
    - [x] ML-based (Isolation Forest, DBSCAN).
    - [x] LSTM-based sequence anomaly detection.
- [x] **Backdoor Scanning**:
    - [x] Universal Litmus Patterns (ULP).
    - [x] Neural Cleanse (trigger inversion).
- [x] **Robustness Enhancement**:
    - [x] Adversarial Training pipeline.
    - [x] Certified Defense (Randomized Smoothing).
- [x] **System-Level Defense**:
    - [x] **GPS-IDS**: Cross-validating GPS with IMU/Odometry.
    - [x] Multi-modal sensor fusion consistency checks.
- [x] **Safety Fallback**: Safe envelopes and emergency braking logic.

---

## 🚗 Phase 4: Simulation & Integration (Weeks 13-16)
*Focus: Real-world testing in CARLA.*

- [x] **Scenario Creation**: 15+ scenarios (Urban, Highway, Adverse Weather).
- [x] **Attack Injection Framework**: Real-time injection into live simulations.
- [x] **End-to-End Testing**:
    - [x] Run scenarios with Attacks vs. Defenses.
    - [x] Measure safety impact (collisions, traffic violations).
- [x] **Optimization**: Ensure real-time constraints (<100ms latency).

---

## 📝 Phase 5: Analysis & Publication (Weeks 17-20)
*Focus: Research output and final release.*

- [x] **Statistical Analysis**: Significance testing (t-tests, ANOVA) in `generate_final_report.py`.
- [x] **Visualization**: Publication-quality figures and ROC curves in `visualize_results.py`.
- [x] **Academic Paper**: Final technical report in `results/FINAL_PROJECT_REPORT.md`.
- [x] **Code Release**: Final repository cleanup and packaging.

---

## 🚀 Current Capabilities

### 1. Attack Suite
*   **Data Poisoning**: Label flipping, backdoor trigger injection, clean-label attacks.
*   **Sensor Saturation**: Adversarial patches, object hiding, LiDAR point injection.
*   **Signal Manipulation**: GPS spoofing (drift/jump), IMU noise injection.

### 2. Defense Framework
*   **Anomaly Detection**: Multivariate clustering (Isolation Forest/DBSCAN) and sequential tracking (LSTM).
*   **Model Scanning**: Universal Litmus Patterns (ULP), Neural Cleanse (trigger inversion), and Activation Clustering.
*   **Robustness**: Certified robustness (Randomized Smoothing) and PGD-based Adversarial Training.
*   **System-Level**: Multi-modal consistency checkers (Camera-LiDAR) and GPS Intrusion Detection (GPS-IDS).
*   **Resilience**: Automated safety fallback with emergency braking and lane stabilization.

### 3. Simulation & Analysis
*   **CARLA Environment**: 15+ high-fidelity scenarios across multiple towns and weather conditions.
*   **End-to-End Orchestration**: Unified pipeline for large-scale experiment execution.
*   **Advanced Analytics**: Automated generation of ROC curves, ASR benchmarks, and latency profiling.

## 📊 Current Progress Summary
- **Overall Completion**: 100%
- **Current Phase**: COMPLETED
- **Next Major Milestone**: PROJECT ARCHIVED.
