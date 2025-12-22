# Phase 1: Foundation & Setup - Detailed Task List

This document tracks the specific implementation tasks for **Phase 1 (Weeks 1-4)**. The goal of this phase is to establish the technical infrastructure, prepare datasets, and train baseline "clean" models.

---

## 🛠️ Task 1: Development Environment & Utilities
**Objective**: Create a stable, reproducible environment for all experiments.

- [x] **Environment Containerization**
    - [x] Create `docker/Dockerfile` (Python 3.9, PyTorch 2.0, CUDA support).
    - [x] Create `docker-compose.yml` for multi-container orchestration.
    - [x] Finalize `docker/requirements.txt` with all project dependencies.
- [x] **Core Utility Modules**
    - [x] `src/utils/config_loader.py`: YAML configuration parser.
    - [x] `src/utils/logger.py`: Standardized logging for attacks and defenses.
    - [x] `src/utils/metrics.py`: Implementation of mAP, IoU, and Attack Success Rate (ASR).
- [x] **CI/CD & Quality Control**
    - [x] Setup GitHub Actions for automated testing.
    - [x] Configure pre-commit hooks (Black, Isort, Flake8).

---

## 🚗 Task 2: CARLA Simulator Integration
**Objective**: Establish the bridge between Python and the 3D simulation environment.

- [x] **CARLA API Wrapper**
    - [x] Implement `src/simulation/carla_interface.py`.
    - [x] Add methods for world connection, vehicle spawning, and weather control.
- [x] **Sensor Suite Implementation**
    - [x] Implement RGB Camera data collection.
    - [x] Implement LiDAR point cloud collection.
    - [x] Implement GPS/IMU data stream handling.
- [x] **Data Recording Framework**
    - [x] Create scripts to record clean sensor data for training and validation.

---

## 📊 Task 3: Dataset Pipeline
**Objective**: Prepare and preprocess the data required for perception models.

- [x] **Dataset Acquisition**
    - [x] Create `scripts/data/download_kitti.py`.
    - [x] Create `scripts/data/download_nuscenes.py`.
    - [x] Create `scripts/data/download_gtsrb.py`.
- [x] **Data Loaders (`src/data/`)**
    - [x] Implement PyTorch `Dataset` classes for KITTI, GTSRB, and nuScenes.
    - [x] Implement efficient `DataLoader` with multi-processing.
- [x] **Preprocessing & Augmentation**
    - [x] Implement normalization and resizing logic.
    - [x] Implement data augmentation (rotation, flipping, noise injection).

---

## 🧠 Task 4: Baseline Model Training
**Objective**: Train the "clean" models that will serve as the target for future attacks.

- [x] **Object Detection (YOLOv8)**
    - [x] Implement YOLOv8 wrapper in `src/perception/object_detection/`.
    - [x] Create fine-tuning script for KITTI dataset.
- [x] **Traffic Sign Recognition (GTSRB)**
    - [x] Implement GTSRB classifier in `src/perception/traffic_sign_recognition/`.
    - [x] Create fine-tuning script for GTSRB dataset.
- [x] **Baseline Benchmarking**
    - [x] Create comprehensive evaluation script for clean models.
    - [x] Document baseline performance (mAP, IoU, Latency) in `results/baseline/`.

---

## 📅 Weekly Milestones
- **Week 1**: Environment setup, Docker, and Core Utilities.
- **Week 2**: CARLA Integration and Sensor Data Collection.
- **Week 3**: Dataset preparation and Data Loaders.
- **Week 4**: Baseline model training and Benchmarking.
