# 🚗 AV-Security-Data-Poisoning: Research Project Documentation

## 1. Project Overview
The **AV-Security-Data-Poisoning** project is a comprehensive research initiative dedicated to evaluating the security and robustness of **Autonomous Vehicle (AV) Perception Systems** against data-centric threats. 

Autonomous vehicles rely on Deep Learning models to interpret traffic signs, detect obstacles, and navigate safely. This project demonstrates how these models can be "poisoned" during training to behave maliciously when triggered, and how cutting-edge defense mechanisms can stop these attacks in real-time.

---

## 2. Research Methodology (5-Phase Roadmap)
The project was executed in five distinct phases, moving from initial setup to real-time simulation and final analysis.

### Phase 1: Foundation & Setup
```text
[ GTSRB Data ] ----> [ Resize/Norm ] ----> [ CNN Model ] ----> [ 96% Acc ]
[ KITTI Data ] ----> [ YOLOv8 Prep ] ----> [ Baseline  ] ----> [ Clean  ]
```
*   **Dataset Acquisition**: Set up automated pipelines for the **GTSRB** (German Traffic Sign Recognition Benchmark) and **KITTI** (Object Detection) datasets.
*   **Baseline Modeling**: Developed and trained a high-performance CNN classifier (GTSRB) and integrated **YOLOv8** for object detection.
*   **Infrastructure**: Established a modular codebase with centralized logging, preprocessing, and model management.

### Phase 2: Attack Implementation
```text
[ Clean Image ]
      +                 [ Attack Manager ]       [ Poisoned Model ]
[ Trigger Pattern ]  ------------------------>  [ Target: Class X ]
      +
[ Label Flips ]
```
Implemented **7 distinct attack vectors** targeting different AV layers:
1.  **Backdoor Trigger Attacks**: Injecting hidden patterns (e.g., checkerboards) into images to force specific misclassifications at runtime.
2.  **Label Flipping**: Manipulating target labels in the training set to degrade overall model reliability.
3.  **Clean-Label Poisoning**: Subtle feature-space manipulations that are imperceptible to human auditors but corrupt model learning.
4.  **Adversarial Patches**: Creating physical-world patches that can hide objects from AV cameras.
5.  **GPS Spoofing**: Simulating coordinate drift to disrupt localization and navigation.
6.  **Sensor Fusion Attacks**: Corrupting data streams between LiDAR and Camera sensors.
7.  **V2X Communication Attacks**: Simulating corrupted infrastructure-to-vehicle messages.

### Phase 3: Defense Implementation
```text
                  +--------------------------------+
[ Test Input ]--->| STRIP Defense (Perturb/Entropy) |
                  +---------------+----------------+
                                  |
               [ High Entropy ]   v   [ Low Entropy ]
                (SAFE IMAGE) -------- (BACKDOOR DETECTED)
```
Developed a multi-layered defense strategy:
*   **STRIP (Runtime Detection)**: Strong Intentional Perturbation makes predictions unstable for clean inputs but detects "stubborn" backdoor predictions.
*   **Activation Clustering**: A training-time defense that analyzes the latent space of the neural network to identify poisoned clusters.
*   **Isolation Forest**: A baseline anomaly detection approach to identify outliers in feature space.
*   **Input Transformation**: Real-time smoothing and cropping to remove potential triggers before they reach the model.

### Phase 4: Simulation & Integration
```text
[ Sensor Stream ]
      |
      v
[ Perception  ] <--- [ Inject Attacks ]
      |
      v
[ Decision    ] ---> [ Action: Fail-Safe ]
```
*   **AV Pipeline Simulation**: Created a high-fidelity simulation engine that feeds video streams into the perception pipeline.
*   **Decision Logic**: Implemented "Fail-Safe" modes for the vehicle (e.g., "Reduce Speed & Ignore Sign") when the defense detects a high-probability attack.
*   **CARLA Framework**: Prepared integration scripts for the **CARLA 3D Simulator** for real-world environmental testing.

### Phase 5: Analysis & Publication
```text
[ Grad-CAM Map ] ----+
                     |
[ ASR/F1 Metrics ] --+---> [ PROJECT FINAL REPORT ]
                     |
[ t-SNE Clustering ]-+
```
*   **Explainable AI (XAI)**: Used **Grad-CAM** to visualize exactly *where* the poisoned model is looking (proving it focuses on triggers rather than traffic signs).
*   **Security Metrics**: Calculated **Attack Success Rate (ASR)**, **Defense Recall**, and **False Positive Rates (FPR)**.
*   **Comprehensive Reporting**: Built an automated generator to produce research summaries and performance graphs.

---

## 3. Key Findings
1.  **High Vulnerability**: Backdoor attacks can achieve >95% success rate with as little as 10% poisoned training data.
2.  **Perceptual Stealth**: Many attacks are virtually indistinguishable from clean data to the human eye, making manual auditing insufficient.
3.  **Strategic Defense**: While simple anomaly detection (Isolation Forest) fails to stop advanced backdoors, entropy-based defenses (STRIP) provide excellent protection during deployment.

---

## 4. Technical Stack
*   **Deep Learning**: PyTorch, YOLOv8
*   **Datasets**: GTSRB, KITTI
*   **Simulation**: CARLA, Python
*   **Analysis**: Scikit-Learn (Anomaly Detection), OpenCV (Image Perturbation), Matplotlib & Seaborn (Visualization)

---

## 5. How to Run the Demo
1.  Open the `AV_Security_Data_Poisoning_Demo.ipynb` notebook.
2.  Run the **Phase 1 & 2** cells to train a baseline model and inject an attack.
3.  Execute **Phase 3 & 4** to see the STRIP defense monitor the simulated AV stream.
4.  Generate the final research report in **Phase 5**.

---
*Documentation generated on 2026-01-07 by Antigravity AI Assistant.*
