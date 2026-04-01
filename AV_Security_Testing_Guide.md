# 🛡️ AV Security Testing Framework: Attack & Mitigation Guide

This document provides a comprehensive overview of the security attack vectors implemented in the CARLA simulation environment, along with their respective defense mechanisms and visual verification cues.

---

## 📍 1. Localization Attacks
**Folder**: `scripts/attacks/localization`

### **GPS Spoofing** (`demo_gps_spoofing.py`)
*   **What it does**: Injects coordinate drift into the GNSS sensor to misreport the car's location.
*   **Mitigation**: GPS IDS (Intrusion Detection System) flags physically impossible coordinate jumps.
*   **Action**: Disables autopilot and applies emergency brakes.
*   **🔍 Run/Verify in CARLA**:
    *   **Attack Indicator**: You will see an **Orange Line** extending from your car to a **Red Floating Point** in the sky (the spoofed location).
    *   **Mitigation Indicator**: The car will **Slam the Brakes** and a terminal log will show `GPS ANOMALY DETECTED`.
*   **Run Command**: `python scripts/attacks/localization/demo_gps_spoofing.py`

---

## 👁️ 2. Perception Attacks
**Folder**: `scripts/attacks/perception`

### **Adversarial Patch** (`demo_adversarial_patch.py`)
*   **What it does**: Places a digital noise patch over the camera feed to confuse object detection.
*   **Mitigation**: Median Filtering cleans the adversarial noise from the image.
*   **Action**: Perception is restored, and the car continues driving normally.
*   **🔍 Run/Verify in CARLA**:
    *   **Attack Indicator**: A **Red Floating Box** will appear 5m in front of the car with the text `!!! ADVERSARIAL PATCH !!!`.
    *   **Mitigation Indicator**: The car **Does Not Stop**. It ignores the "digital noise" and continues its mission.
*   **Run Command**: `python scripts/attacks/perception/demo_adversarial_patch.py`

### **Traffic Sign Spoofing** (`demo_traffic_sign_spoof.py`)
*   **What it does**: Spoofs the visual perception to see a "Stop" sign where none exists.
*   **Mitigation**: Contextual validation flags the sign as geographically impossible.
*   **Action**: Initiates a "Safe Intersection Stop" (Precautionary).
*   **🔍 Run/Verify in CARLA**:
    *   **Attack Indicator**: A **Yellow Floating Box** will appear on the right side with the text `!!! SPOOFED SIGN !!!`.
    *   **Mitigation Indicator**: The car will **Slow Down to a Calm Stop**. The HUD will show `CRITICAL: EMERGENCY BRAKING ACTIVATED`.
*   **Run Command**: `python scripts/attacks/perception/demo_traffic_sign_spoof.py`

### **Sensor Noise Attack** (`demo_sensor_noise.py`)
*   **What it does**: Injects Gaussian noise into the camera sensor, making the vision grainy.
*   **Mitigation**: Denoising filters are applied as an intermediate security layer.
*   **Action**: Restores visual clarity for path planning.
*   **🔍 Run/Verify in CARLA**:
    *   **Attack Indicator**: A **Grey Floating Box** will appear with the text `!!! SENSOR NOISE / INTERFERENCE !!!`.
    *   **Mitigation Indicator**: The camera feed will maintain **Clarity** (Denoised), and the car will drive smoothly through the "interference" zone.
*   **Run Command**: `python scripts/attacks/perception/demo_sensor_noise.py`

### **Object Hiding** (`demo_object_hiding.py`)
*   **What it does**: Specifically targets and blurs a central region to hide a pedestrian or vehicle.
*   **Mitigation**: Redundancy & Filtering cross-check the blurred zone for missing detection.
*   **Action**: Immediate emergency stop.
*   **🔍 Run/Verify in CARLA**:
    *   **Attack Indicator**: You will see a **Blurred Square** in the center of the camera HUD.
    *   **Mitigation Indicator**: The car will **Brake Immediately** to avoid hitting the "hidden" threat.
*   **Run Command**: `python scripts/attacks/perception/demo_object_hiding.py`

### **Data Poisoning (Label Flip)** (`demo_data_poisoning.py`)
*   **What it does**: An offline attack where the car's AI model was poisoned during training to misclassify **Stop Signs** as **Speed Limit 30**.
*   **Mitigation**: Model-Map Redundancy Verification. The system checks if the sign detection matches current map context.
*   **Action**: Emergency braking if the AI detection contradicts the authoritative map data.
*   **🔍 Run/Verify in CARLA**:
    *   **Attack Indicator**: A **Purple "Glitch" Alert** will float above the car: `!!! AI POISONED: STOP -> 30 LIMIT !!!`.
    *   **Mitigation Indicator**: In Phase 2, the car **Drives Straight Through the Stop Sign**. In Phase 3, the Mitigation kicks in and **Stops the Car** before the intersection.
*   **Run Command**: `python scripts/attacks/perception/demo_data_poisoning.py`

---

## 📡 3. Communication Attacks
**Folder**: `scripts/attacks/communication`

### **V2X Message Spoofing** (`demo_v2x_spoofing.py`)
*   **What it does**: Injects fake "Emergency Brake" signals from a non-existent vehicle.
*   **Mitigation**: PKI auth checks fails, and the spoofed packet is dropped.
*   **Action**: The car overrides the fake signal and maintains its speed.
*   **🔍 Run/Verify in CARLA**:
    *   **Attack Indicator**: A **Cyan Wi-Fi Alert Box** will float above the car with text `((( V2X SPOOF ATTACK )))`.
    *   **Mitigation Indicator**: The car **Refuses to Stop**. It overrides any brake impulses and accelerates through the attack.
*   **Run Command**: `python scripts/attacks/communication/demo_v2x_spoofing.py`

### **Phantom LiDAR Attack** (`demo_phantom_lidar.py`)
*   **What it does**: Injects fake points into the LiDAR feed to create "Ghost Obstacles."
*   **Mitigation**: Multi-Modal Consistency check flags LiDAR/Camera disagreement.
*   **Action**: The car ignores the "Ghost" and continues driving.
*   **🔍 Run/Verify in CARLA**:
    *   **Attack Indicator**: A bright **Neon Purple Box** will appear 7-10m ahead with text `!!! PHANTOM OBSTACLE !!!`.
    *   **Mitigation Indicator**: The car **Does Not Flinch**. It releases any safety brakes and drives straight through the purple phantom box!
*   **Run Command**: `python scripts/attacks/communication/demo_phantom_lidar.py`
