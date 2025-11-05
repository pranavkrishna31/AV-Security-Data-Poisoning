# 01 - System Architecture

**Document Version**: 1.0
**Last Updated**: 2025-01-05
**Status**: Phase 1 - Foundation & Setup (Week 1/20)

---

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [System Components](#system-components)
3. [Attack Layer](#attack-layer)
4. [Defense Layer](#defense-layer)
5. [Perception Layer](#perception-layer)
6. [Simulation Layer](#simulation-layer)
7. [Data Management Layer](#data-management-layer)
8. [Testing & Evaluation Layer](#testing--evaluation-layer)
9. [Interface Specifications](#interface-specifications)
10. [Deployment Architecture](#deployment-architecture)

---

## Architecture Overview

The AV-Security-Data-Poisoning project follows a **layered modular architecture** designed for extensibility, reproducibility, and production-grade quality.

```
┌────────────────────────────────────────────────────────────────────┐
│                     USER INTERFACE LAYER                            │
│  (CLI, Jupyter Notebooks, Configuration Files, Scripts)            │
└──────────────────────────────┬─────────────────────────────────────┘
                               │
┌──────────────────────────────▼─────────────────────────────────────┐
│                    EXPERIMENT ORCHESTRATION                         │
│        (Experiment Runner, Metrics Collector, Logger)              │
└────────────┬─────────────────┬─────────────────┬───────────────────┘
             │                 │                 │
    ┌────────▼────┐   ┌───────▼────────┐   ┌───▼──────────┐
    │   ATTACK    │   │    DEFENSE     │   │  SIMULATION  │
    │    LAYER    │   │     LAYER      │   │    LAYER     │
    └────────┬────┘   └───────┬────────┘   └───┬──────────┘
             │                │                 │
             └────────┬───────┴─────────────────┘
                      │
         ┌────────────▼────────────┐
         │   PERCEPTION LAYER      │
         │ (Models, Pipelines)     │
         └────────────┬────────────┘
                      │
         ┌────────────▼────────────┐
         │  DATA MANAGEMENT LAYER  │
         │ (Loaders, Processors)   │
         └────────────┬────────────┘
                      │
         ┌────────────▼────────────┐
         │   INFRASTRUCTURE LAYER  │
         │ (Utils, Config, Logging)│
         └─────────────────────────┘
```

### Design Principles

1. **Modularity**: Each layer is independently testable and replaceable
2. **Extensibility**: New attacks/defenses can be added without modifying existing code
3. **Reproducibility**: All experiments configured via YAML files, executed in Docker
4. **Performance**: Optimized for real-time inference with minimal overhead
5. **Safety**: ISO 26262-aware design with fail-safe mechanisms
6. **Documentation**: Every component has comprehensive API documentation

---

## System Components

### Core Layers

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| **Attack** | Implement data poisoning attacks | TrainingPoison, BackdoorAttack, GPSSpoofing, AdversarialPatch |
| **Defense** | Implement protection mechanisms | AnomalyDetector, BackdoorScanner, GPS-IDS, AdversarialTraining |
| **Perception** | ML models for AV perception | YOLOv8, DeepLabv3, LaneScanNET, PointPillars |
| **Localization** | GPS, IMU, SLAM modules | GPSModule, IMUFusion, MapMatching, SLAM |
| **Simulation** | CARLA/SUMO interfaces | CARLAInterface, SUMOInterface, ScenarioGenerator |
| **Data Management** | Dataset loading and processing | DatasetLoader, PoisonInjector, DataAugmentation |
| **Utils** | Utilities and infrastructure | ConfigLoader, Logger, Metrics, Visualization |

### Module Dependencies

```
src/
├── attacks/          (depends on: data, models, utils)
├── defenses/         (depends on: attacks, models, utils)
├── perception/       (depends on: data, models, utils)
├── localization/     (depends on: data, utils)
├── simulation/       (depends on: perception, localization, utils)
├── data/             (depends on: utils)
├── models/           (depends on: data, utils)
├── utils/            (no dependencies - base layer)
└── pipeline/         (depends on: all above)
```

---

## Attack Layer

### Architecture

```
src/attacks/
├── base_attack.py                  # Abstract base class
├── data_poisoning/
│   ├── training_set_poison.py      # Training data poisoning
│   ├── backdoor_trigger.py         # Backdoor injection
│   ├── clean_label_attack.py       # Clean-label poisoning
│   └── federated_poison.py         # FL-based attacks
├── perception_attacks/
│   ├── adversarial_patch.py        # Physical patches
│   ├── object_hiding.py            # Detection evasion
│   ├── traffic_sign_poison.py      # Sign manipulation
│   └── lidar_spoofing.py           # LiDAR attacks
├── localization_attacks/
│   ├── gps_spoofing.py             # GPS manipulation
│   ├── map_poisoning.py            # HD map corruption
│   └── slam_attack.py              # SLAM poisoning
└── communication_attacks/
    ├── v2x_poisoning.py            # V2X message corruption
    └── sensor_fusion_attack.py     # Multi-modal attacks
```

### Base Attack Interface

```python
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
import torch

class BaseAttack(ABC):
    """Abstract base class for all attacks."""

    def __init__(self, config: Dict[str, Any]):
        """Initialize attack with configuration."""
        self.config = config
        self.attack_type = self.__class__.__name__
        self.logger = self._setup_logger()

    @abstractmethod
    def generate(self, input_data: torch.Tensor, **kwargs) -> torch.Tensor:
        """Generate attacked data."""
        pass

    @abstractmethod
    def evaluate_success(self, model: torch.nn.Module,
                         data: torch.Tensor) -> float:
        """Evaluate attack success rate."""
        pass

    def save_attack_config(self, filepath: str):
        """Save attack configuration for reproducibility."""
        pass
```

### Attack Workflow

```
1. Initialize Attack
   ↓
2. Load Target Model/Dataset
   ↓
3. Generate Attack
   ├── Data Poisoning: Inject poisoned samples
   ├── Adversarial: Generate perturbations
   ├── GPS Spoofing: Manipulate location data
   └── Backdoor: Insert triggers
   ↓
4. Apply Attack
   ↓
5. Evaluate Success Rate
   ↓
6. Log Results & Metrics
```

---

## Defense Layer

### Architecture

```
src/defenses/
├── base_defense.py                 # Abstract base class
├── detection/
│   ├── anomaly_detector.py         # Anomaly detection
│   ├── backdoor_scanner.py         # ULP-based detection
│   ├── gps_ids.py                  # GPS-IDS framework
│   └── multimodal_validator.py     # Cross-sensor validation
├── robustness/
│   ├── adversarial_training.py     # Adversarial training
│   ├── certified_defense.py        # Formal certification
│   ├── input_transform.py          # Preprocessing
│   └── ensemble_defense.py         # Model ensembling
└── system_level/
    ├── redundancy_manager.py       # Redundant sensors
    ├── plausibility_check.py       # Sanity checks
    └── safe_fallback.py            # Fail-safe mechanisms
```

### Base Defense Interface

```python
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
import torch

class BaseDefense(ABC):
    """Abstract base class for all defenses."""

    def __init__(self, config: Dict[str, Any]):
        """Initialize defense with configuration."""
        self.config = config
        self.defense_type = self.__class__.__name__
        self.logger = self._setup_logger()

    @abstractmethod
    def defend(self, input_data: torch.Tensor, **kwargs) -> torch.Tensor:
        """Apply defense mechanism."""
        pass

    @abstractmethod
    def detect_attack(self, input_data: torch.Tensor) -> bool:
        """Detect if input is attacked."""
        pass

    def measure_overhead(self) -> Dict[str, float]:
        """Measure computational overhead."""
        pass
```

### Defense Workflow

```
1. Initialize Defense
   ↓
2. Train/Configure Defense
   ├── Adversarial Training: Train on attacked data
   ├── Anomaly Detection: Learn normal distribution
   ├── GPS-IDS: Configure thresholds
   └── ULP: Generate litmus patterns
   ↓
3. Deploy Defense
   ↓
4. Monitor Inputs
   ↓
5. Detect Attacks
   ↓
6. Apply Mitigation
   ├── Reject: Block suspicious inputs
   ├── Transform: Preprocess inputs
   ├── Alert: Trigger safety fallback
   └── Log: Record incident
   ↓
7. Evaluate Effectiveness
```

---

## Perception Layer

### Architecture

```
src/perception/
├── object_detection/
│   ├── yolo_v8.py              # YOLOv8 implementation
│   ├── faster_rcnn.py          # Faster R-CNN
│   └── point_pillars.py        # 3D detection (LiDAR)
├── semantic_segmentation/
│   ├── deeplabv3.py            # DeepLabv3+
│   └── segformer.py            # SegFormer (transformer)
├── lane_detection/
│   ├── lane_scan_net.py        # LaneScanNET
│   └── persformer.py           # PersFormer
└── traffic_sign_recognition/
    └── gtsrb_classifier.py     # Traffic sign CNN
```

### Perception Pipeline

```
┌───────────────────────────────────────────────────────────┐
│                    Sensor Inputs                          │
│  Camera (RGB) │ LiDAR (Point Cloud) │ Radar │ GPS/IMU    │
└───────┬───────────────┬───────────────┬─────────┬─────────┘
        │               │               │         │
  ┌─────▼─────┐   ┌────▼─────┐   ┌────▼───┐   ┌─▼──────┐
  │  Image    │   │  Point   │   │ Radar  │   │  GPS   │
  │Preprocess │   │  Cloud   │   │ Signal │   │  Data  │
  │           │   │ Process  │   │ Process│   │        │
  └─────┬─────┘   └────┬─────┘   └────┬───┘   └─┬──────┘
        │               │               │         │
  ┌─────▼─────┐   ┌────▼──────┐       │         │
  │  Object   │   │ 3D Object │       │         │
  │ Detection │   │ Detection │       │         │
  │ (YOLO)    │   │(PointNet) │       │         │
  └─────┬─────┘   └────┬──────┘       │         │
        │               │               │         │
  ┌─────▼─────┐         │               │         │
  │ Semantic  │         │               │         │
  │Segmentation│        │               │         │
  │(DeepLab)  │         │               │         │
  └─────┬─────┘         │               │         │
        │               │               │         │
        └───────┬───────┴───────────────┴─────────┘
                │
        ┌───────▼────────┐
        │  Sensor Fusion │
        │  (Multi-modal) │
        └───────┬────────┘
                │
        ┌───────▼────────┐
        │ Scene Underst. │
        │  (Perception   │
        │   Pipeline)    │
        └────────────────┘
```

---

## Simulation Layer

### CARLA Interface Architecture

```
src/simulation/
├── carla_interface.py              # Main CARLA interface
├── sumo_interface.py               # SUMO traffic simulation
├── scenario_generator.py           # Scenario creation
└── sensor_simulator.py             # Virtual sensor management
```

### CARLA Integration Flow

```
┌──────────────────────────────────────────────────────┐
│              CARLA Simulator (0.9.15)                │
│  ┌────────────────────────────────────────────────┐  │
│  │              Simulation World                  │  │
│  │  • Physics Engine                              │  │
│  │  • Traffic Simulation                          │  │
│  │  •  Weather System                             │  │
│  │  • Pedestrian AI                               │  │
│  └────────────────┬───────────────────────────────┘  │
│                   │                                   │
│  ┌────────────────▼───────────────────────────────┐  │
│  │         Ego Vehicle (Autonomous Car)           │  │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐       │  │
│  │  │ Camera x6│ │  LiDAR   │ │ GPS/IMU  │       │  │
│  │  └────┬─────┘ └─────┬────┘ └────┬─────┘       │  │
│  └───────┼─────────────┼───────────┼─────────────┘  │
└──────────┼─────────────┼───────────┼────────────────┘
           │             │           │
    ┌──────▼─────────────▼───────────▼─────┐
    │      Python API (PythonAPI)           │
    │  • Sensor Data Collection             │
    │  • Vehicle Control                    │
    │  • Scenario Management                │
    └──────────────────┬────────────────────┘
                       │
    ┌──────────────────▼────────────────────┐
    │     AV-Security Framework             │
    │  ┌──────────────────────────────────┐ │
    │  │  Attack Injection Module         │ │
    │  │  • GPS Spoofing                  │ │
    │  │  • Sensor Manipulation           │ │
    │  │  • Adversarial Objects           │ │
    │  └──────────────────────────────────┘ │
    │  ┌──────────────────────────────────┐ │
    │  │  Perception Pipeline             │ │
    │  │  • Object Detection              │ │
    │  │  • Localization                  │ │
    │  │  • Planning                      │ │
    │  └──────────────────────────────────┘ │
    │  ┌──────────────────────────────────┐ │
    │  │  Defense Module                  │ │
    │  │  • Anomaly Detection             │ │
    │  │  • GPS-IDS                       │ │
    │  │  • Safety Monitor                │ │
    │  └──────────────────────────────────┘ │
    └───────────────────────────────────────┘
```

---

## Data Management Layer

### Architecture

```
src/data/
├── dataset_loader.py               # Load KITTI, nuScenes, etc.
├── data_augmentation.py            # Augmentation pipeline
├── poison_injector.py              # Inject poisoned samples
└── federated_data.py               # FL data management
```

### Data Flow

```
┌────────────────────────────────────────────────────────┐
│                    Raw Datasets                        │
│  KITTI │ nuScenes │ Waymo │ GTSRB │ AV-GPS-Dataset    │
└──────────────────────┬─────────────────────────────────┘
                       │
        ┌──────────────▼──────────────┐
        │      Data Preprocessing     │
        │  • Normalization            │
        │  • Resizing                 │
        │  • Format conversion        │
        └──────────────┬──────────────┘
                       │
        ┌──────────────▼──────────────┐
        │    Data Augmentation        │
        │  • Rotation                 │
        │  • Flipping                 │
        │  • Color jittering          │
        └──────────────┬──────────────┘
                       │
        ┌──────────────▼──────────────┐
        │   Poison Injection          │
        │  • Training poison          │
        │  • Backdoor triggers        │
        │  • Clean-label poison       │
        └──────────────┬──────────────┘
                       │
        ┌──────────────▼──────────────┐
        │    Dataset Split            │
        │  Train │ Val │ Test         │
        └──────────────┬──────────────┘
                       │
        ┌──────────────▼──────────────┐
        │     DataLoader              │
        │  (PyTorch DataLoader)       │
        └──────────────┬──────────────┘
                       │
                  ┌────▼─────┐
                  │  Model   │
                  │ Training │
                  └──────────┘
```

---

## Testing & Evaluation Layer

### Test Architecture

```
tests/
├── unit/                           # Unit tests (30+)
│   ├── test_attacks.py
│   ├── test_defenses.py
│   ├── test_perception.py
│   └── test_utils.py
├── integration/                    # Integration tests (30+)
│   ├── test_attack_defense.py
│   ├── test_perception_pipeline.py
│   └── test_simulation.py
├── scenario/                       # Scenario tests (20+)
│   ├── test_urban_driving.py
│   ├── test_highway_driving.py
│   └── test_attack_scenarios.py
├── validation/                     # Validation tests (10+)
│   ├── test_safety_compliance.py
│   └── test_robustness.py
└── e2e/                            # End-to-end tests (10+)
    ├── test_carla_e2e.py
    └── test_defense_effectiveness.py
```

### Testing Workflow

```
1. Code Commit
   ↓
2. Pre-commit Hooks
   ├── Black formatting
   ├── isort imports
   └── mypy type checking
   ↓
3. GitHub Actions CI/CD
   ├── Unit Tests (pytest tests/unit/)
   ├── Integration Tests (pytest tests/integration/)
   ├── Coverage Check (pytest --cov)
   └── Security Scan (bandit)
   ↓
4. Manual Testing
   ├── Scenario Tests
   ├── E2E Tests
   └── Performance Benchmarking
   ↓
5. Code Review
   ↓
6. Merge to Main
```

---

## Interface Specifications

### Configuration Interface (YAML)

```yaml
# config/attacks/data_poisoning.yaml
attack:
  type: "training_poison"
  poison_rate: 0.1                  # 10% poisoning
  target_class: "stop_sign"
  trigger_pattern: "checkerboard"
  trigger_size: [10, 10]
  epsilon: 0.031                    # Perturbation budget

dataset:
  name: "kitti"
  split: "train"
  augmentation: true

output:
  save_poisoned_dataset: true
  save_path: "data/poisoned/training_poison/"
  log_level: "INFO"
```

### API Interface

```python
# Example: Using attack API
from src.attacks.perception_attacks import AdversarialPatch
from src.perception.object_detection import YOLOv8Detector
from src.data import DatasetLoader

# Load model and data
model = YOLOv8Detector(config="config/models/yolo_config.yaml")
data_loader = DatasetLoader(dataset="kitti", split="test")

# Initialize attack
attack = AdversarialPatch(config={
    "epsilon": 0.031,
    "patch_size": (100, 100),
    "target_class": "pedestrian",
    "optimization_steps": 100
})

# Generate adversarial patch
for images, labels in data_loader:
    attacked_images = attack.generate(images, model=model, target=labels)
    success_rate = attack.evaluate_success(model, attacked_images)
    print(f"Attack Success Rate: {success_rate:.2%}")
```

---

## Deployment Architecture

### Docker Containerization

```
┌──────────────────────────────────────────────────────────┐
│                   Docker Host                             │
│  ┌────────────────────────────────────────────────────┐  │
│  │         AV-Security Container                      │  │
│  │  ┌──────────────────────────────────────────────┐  │  │
│  │  │    Application Layer                         │  │  │
│  │  │  • Python 3.9+                               │  │  │
│  │  │  • PyTorch 2.0                               │  │  │
│  │  │  • src/ modules                              │  │  │
│  │  └──────────────────────────────────────────────┘  │  │
│  │  ┌──────────────────────────────────────────────┐  │  │
│  │  │    CARLA Client                              │  │  │
│  │  │  • PythonAPI                                 │  │  │
│  │  │  • Sensor interfaces                         │  │  │
│  │  └──────────────────────────────────────────────┘  │  │
│  └───────────────────────┬──────────────────────────────┘  │
│                          │                                 │
│  ┌───────────────────────▼──────────────────────────────┐  │
│  │         CARLA Simulator Container                   │  │
│  │  • CARLA 0.9.15                                     │  │
│  │  • Unreal Engine                                    │  │
│  │  • GPU passthrough                                  │  │
│  └─────────────────────────────────────────────────────┘  │
│                                                            │
│  Volumes:                                                  │
│  • ./data → /data                                          │
│  • ./models → /models                                      │
│  • ./results → /results                                    │
└────────────────────────────────────────────────────────────┘
```

---

**Document Navigation**:
- **Previous**: [00-OVERVIEW.md](00-OVERVIEW.md) - Project Overview
- **Next**: [02-ATTACK-TAXONOMY.md](02-ATTACK-TAXONOMY.md) - Attack Taxonomy
- **Index**: [README.md](../README.md) - Project Home

---

**Status**: Phase 1 - Foundation & Setup (Week 1/20)
**Last Updated**: 2025-01-05
