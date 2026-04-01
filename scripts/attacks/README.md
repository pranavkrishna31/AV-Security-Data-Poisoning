# Attack Demonstration Scripts

Each script runs **one specific attack + its mitigation** in the CARLA simulator independently.

## Prerequisites
1. CARLA Simulator running on `127.0.0.1:2000`
2. Dependencies installed: `pip install -r requirements.txt`
3. Run all commands from the **project root** directory

---

## 📁 Folder Structure

```
scripts/attacks/
├── perception/               # Camera & LiDAR attacks
│   ├── demo_adversarial_patch.py
│   ├── demo_sensor_noise.py
│   ├── demo_traffic_sign_spoof.py
│   └── demo_object_hiding.py
│
├── localization/             # GPS & Map attacks
│   ├── demo_gps_spoofing.py
│   └── demo_map_poisoning.py
│
└── communication/            # V2X & Sensor Fusion attacks
    ├── demo_phantom_lidar.py
    └── demo_v2x_spoofing.py
```

---

## 📸 Perception Attacks

| Attack | Script | Defense |
|---|---|---|
| Adversarial Patch | `perception/demo_adversarial_patch.py` | Median Filter (InputTransformDefense) |
| Sensor Noise | `perception/demo_sensor_noise.py` | Median Filter (InputTransformDefense) |
| Traffic Sign Spoof | `perception/demo_traffic_sign_spoof.py` | Median Filter (InputTransformDefense) |
| Object Hiding | `perception/demo_object_hiding.py` | Median Filter (InputTransformDefense) |

```bash
python scripts/attacks/perception/demo_adversarial_patch.py
python scripts/attacks/perception/demo_sensor_noise.py
python scripts/attacks/perception/demo_traffic_sign_spoof.py
python scripts/attacks/perception/demo_object_hiding.py
```

---

## 📍 Localization Attacks

| Attack | Script | Defense |
|---|---|---|
| GPS Spoofing | `localization/demo_gps_spoofing.py` | GPSIDS (velocity anomaly + emergency brake) |
| HD Map Poisoning | `localization/demo_map_poisoning.py` | Lane shift threshold detector (> 1.0m) |

```bash
python scripts/attacks/localization/demo_gps_spoofing.py
python scripts/attacks/localization/demo_map_poisoning.py
```

---

## 📡 Communication Attacks

| Attack | Script | Defense |
|---|---|---|
| Phantom LiDAR | `communication/demo_phantom_lidar.py` | ConsistencyChecker (Camera-LiDAR cross-check) |
| V2X Message Spoofing | `communication/demo_v2x_spoofing.py` | Mock PKI sender signature validation |

```bash
python scripts/attacks/communication/demo_phantom_lidar.py
python scripts/attacks/communication/demo_v2x_spoofing.py
```

---

## 📂 Output
- Mitigated camera frames saved to: `output/debug_frames/`
- Full logs printed to the console with timestamps
