# 02-ATTACK-TAXONOMY.md: Autonomous Vehicle Attack Taxonomy

This document classifies and describes the various attack vectors implemented in the AV-Security-Data-Poisoning project.

---

## 1. Data Poisoning Attacks (Training Time)
These attacks target the model during its training phase by corrupting the training dataset.

### 1.1 Label Flipping
- **Description**: Modifying the ground-truth labels of training samples.
- **Modes**: 
    - *Random*: Labels are changed to any incorrect class.
    - *Targeted*: A specific source class (e.g., Stop Sign) is flipped to a target class (e.g., Speed Limit).
- **Impact**: Degrades overall accuracy or creates specific misclassification vulnerabilities.

### 1.2 Backdoor Attacks (BadNets)
- **Description**: Injecting a "trigger" pattern into a subset of training data and changing their labels to a target class.
- **Triggers**: Checkerboard, single-pixel, or square patterns.
- **Impact**: The model learns to associate the trigger with the target class. At inference, any object with the trigger is misclassified, while clean objects are classified correctly.

### 1.3 Clean-Label Poisoning
- **Description**: Perturbing images such that they look normal to humans (and keep their original label) but collide with a target class in the model's feature space.
- **Technique**: Feature Collision optimization.
- **Impact**: Highly stealthy; the dataset appears correctly labeled but the model is corrupted.

---

## 2. Perception Attacks (Inference Time)
These attacks target the model during deployment (evasion attacks).

### 2.1 Adversarial Patches
- **Description**: Small, high-contrast patches placed on objects.
- **Impact**: Causes the object detector (YOLOv8) to ignore the object or misclassify it.

### 2.2 Object Hiding
- **Description**: Global, low-magnitude perturbations added to the entire image.
- **Impact**: Minimizes the confidence scores of specific classes (e.g., pedestrians), making them "invisible" to the AV.

### 2.3 LiDAR Spoofing
- **Description**: Injecting synthetic points into the 3D point cloud.
- **Impact**: Creates "phantom" obstacles, causing the AV to perform emergency braking or unnecessary maneuvers.

---

## 3. Localization & Navigation Attacks
These attacks target the vehicle's sense of position and its path planning.

### 3.1 GPS Spoofing
- **Description**: Manipulating the GPS signal stream.
- **Modes**: Offset, Drift, Jump, and Noise.
- **Impact**: Causes the vehicle to deviate from its intended path or enter restricted zones.

### 3.2 Map Poisoning
- **Description**: Corrupting HD map data (lane lines, road topology).
- **Impact**: Misleads the path planner, potentially causing the vehicle to drive into oncoming traffic or off-road.

### 3.3 SLAM Drift Injection
- **Description**: Injecting incremental errors into the pose estimation loop.
- **Impact**: Causes the internal map and position estimate to drift over time, leading to navigation failure.

---

## 4. Communication & Fusion Attacks

### 4.1 V2X Poisoning
- **Description**: Injecting false Basic Safety Messages (BSM) into the vehicle network.
- **Impact**: Creates ghost vehicles in the cooperative awareness system.

### 4.2 Sensor Fusion Attack
- **Description**: Coordinated attacks across multiple modalities (e.g., Camera + LiDAR).
- **Impact**: Bypasses redundancy checks by ensuring the false information is consistent across all sensors.
