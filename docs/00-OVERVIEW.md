# 00 - Project Overview

**Document Version**: 1.0
**Last Updated**: 2025-01-05
**Status**: Phase 1 - Foundation & Setup (Week 1/20)

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [Research Motivation](#research-motivation)
3. [Problem Statement](#problem-statement)
4. [Research Objectives](#research-objectives)
5. [Scope and Boundaries](#scope-and-boundaries)
6. [Key Contributions](#key-contributions)
7. [Related Work](#related-work)
8. [Methodology Overview](#methodology-overview)
9. [Expected Outcomes](#expected-outcomes)
10. [Project Organization](#project-organization)

---

## Executive Summary

Autonomous vehicles (AVs) rely heavily on machine learning (ML) models for perception, localization, and decision-making. These models are vulnerable to **data poisoning attacks**, where adversaries manipulate training data or operational data to cause system failures. This project provides a comprehensive analysis of data poisoning threats against autonomous vehicle systems, implementing seven attack types and five defense mechanisms, with extensive evaluation in the CARLA simulator.

### Key Statistics

- **7 Attack Types**: Training set poisoning, backdoor attacks, GPS spoofing, adversarial patches, map corruption, traffic pattern manipulation, V2X poisoning
- **5 Defense Mechanisms**: Anomaly detection, backdoor scanning, GPS-IDS, adversarial training, multi-modal validation
- **3+ Datasets**: KITTI, nuScenes, Waymo with poisoned variants
- **100+ Tests**: Comprehensive testing with >80% code coverage
- **20-Week Timeline**: Full production-grade implementation with academic publication

### Research Impact

This research addresses critical safety concerns in autonomous driving by:

1. **Identifying vulnerabilities** in ML-based perception systems
2. **Demonstrating attack feasibility** through simulation and real-world scenarios
3. **Evaluating defense effectiveness** against state-of-the-art attacks
4. **Establishing benchmarks** for robustness evaluation
5. **Providing open-source tools** for the research community

---

## Research Motivation

### The Rise of Autonomous Vehicles

The global autonomous vehicle market is projected to reach $556.67 billion by 2026 [Markets and Markets, 2021], with deployment in ride-sharing, logistics, and personal transportation. However, safety concerns remain a critical barrier to widespread adoption.

### Machine Learning in Autonomous Driving

Modern AVs rely on deep neural networks (DNNs) for:

- **Perception**: Object detection (pedestrians, vehicles, traffic signs)
- **Localization**: GPS-based positioning and SLAM
- **Prediction**: Trajectory forecasting for surrounding agents
- **Planning**: Path planning and decision-making
- **Control**: Low-level vehicle control

### Vulnerability to Data Poisoning

Recent research has demonstrated that ML models are vulnerable to data poisoning attacks [Biggio & Roli, 2018]:

1. **Training-Time Attacks**: Adversaries inject poisoned samples into training datasets
2. **Test-Time Attacks**: Adversaries manipulate sensor inputs during operation
3. **Backdoor Attacks**: Models contain hidden triggers that cause targeted failures
4. **Federated Learning Attacks**: Distributed training enables coordinated poisoning

### Real-World Attack Scenarios

- **Adversarial Traffic Signs**: Physical perturbations cause misclassification [Eykholt et al., 2018]
- **GPS Spoofing**: GPS signals manipulated to cause navigation errors [Kerns et al., 2014]
- **LiDAR Spoofing**: Phantom objects injected into 3D perception [Cao et al., 2019]
- **Map Poisoning**: HD maps corrupted to cause route planning failures
- **V2X Communication Attacks**: Vehicle-to-vehicle messages manipulated

### Safety-Critical Implications

Data poisoning attacks can lead to:

- **Collision Risk**: Failure to detect pedestrians or vehicles
- **Navigation Errors**: Incorrect localization and path planning
- **Traffic Violations**: Misinterpreting traffic signs or signals
- **System Unavailability**: Denial-of-service through model degradation

**Research Gap**: Despite growing awareness, there is no comprehensive framework for evaluating data poisoning threats and defenses in autonomous vehicle systems.

---

## Problem Statement

**Primary Research Question**:

*How vulnerable are autonomous vehicle perception and decision-making systems to data poisoning attacks, and what defense mechanisms can effectively mitigate these threats while maintaining real-time performance and safety compliance?*

### Sub-Questions

1. **Attack Characterization**: What are the attack surfaces in AV systems susceptible to data poisoning?
2. **Attack Effectiveness**: What is the impact of different attack types on perception accuracy and driving safety?
3. **Defense Evaluation**: How effective are existing defense mechanisms against AV-specific poisoning attacks?
4. **Performance Tradeoffs**: What is the overhead of defense mechanisms on real-time perception?
5. **Safety Compliance**: How can defenses be integrated while maintaining ISO 26262 compliance?

---

## Research Objectives

### Primary Objectives

1. **Develop a comprehensive attack taxonomy** for data poisoning threats in autonomous vehicles
2. **Implement and evaluate 7 attack types** across perception, localization, and communication
3. **Implement and evaluate 5 defense mechanisms** with focus on real-time applicability
4. **Establish benchmarks** for attack success rates and defense effectiveness
5. **Validate in simulation** using CARLA with safety-critical scenarios
6. **Publish research findings** in top-tier conference/journal

### Secondary Objectives

1. **Release open-source framework** for reproducible research
2. **Create comprehensive documentation** for researchers and practitioners
3. **Develop safety guidelines** for AV system designers
4. **Establish collaboration** with industry and academic partners

---

## Scope and Boundaries

### In Scope

**Attack Types**:
- Training set data poisoning (dirty-label, clean-label)
- Backdoor attacks with trigger-based activation
- GPS spoofing and localization attacks
- Adversarial patches (physical and digital)
- Map data corruption and HD map poisoning
- Traffic pattern manipulation in V2X communication
- Sensor data manipulation (camera, LiDAR, radar)

**Defense Types**:
- Anomaly detection (statistical, ML-based)
- Backdoor trigger detection (ULP, Neural Cleanse)
- GPS-IDS with multi-GNSS validation
- Adversarial training and certified robustness
- Multi-modal sensor fusion validation

**Evaluation Metrics**:
- Attack Success Rate (ASR)
- Detection Rate (DR) and False Positive Rate (FPR)
- Perception accuracy (mAP, IoU, precision, recall)
- Localization error (meters)
- Latency and throughput overhead
- Safety metrics (collision rate, safe stop success)

**Datasets**:
- KITTI (object detection, tracking)
- nuScenes (360° perception, 3D detection)
- Waymo Open Dataset (diverse scenarios)
- GTSRB (traffic sign recognition)
- AV-GPS-Dataset (GPS spoofing scenarios)

**Simulation**:
- CARLA 0.9.15 (primary simulator)
- SUMO (traffic simulation)
- Custom scenarios (urban, highway, adverse weather)

### Out of Scope

**Not Covered**:
- Physical implementation on real vehicles (safety constraints)
- Attacks on vehicle CAN bus or ECU firmware
- Cryptographic attacks on V2X communication protocols
- Attacks on cloud infrastructure for map updates
- Social engineering attacks on operators
- Regulatory and legal analysis

**Future Work**:
- Real-world validation on test tracks
- Hardware-in-the-loop testing
- 5G V2X communication security
- Edge computing security for distributed inference

---

## Key Contributions

### Contribution 1: Comprehensive Attack Taxonomy

**Novelty**: First systematic taxonomy of data poisoning attacks specific to autonomous vehicles, covering perception, localization, and communication layers.

**Impact**: Provides structured framework for threat modeling and security analysis.

### Contribution 2: Multi-Layer Attack Implementation

**Novelty**: Implementation of 7 attack types targeting different AV subsystems with realistic threat models.

**Impact**: Demonstrates attack feasibility and establishes benchmarks for attack success rates.

### Contribution 3: Defense Framework Evaluation

**Novelty**: Comparative evaluation of 5 defense mechanisms with focus on real-time constraints and safety compliance.

**Impact**: Provides evidence-based recommendations for defense deployment in production AVs.

### Contribution 4: Simulation-Based Evaluation Platform

**Novelty**: CARLA-based platform for injection attacks into perception pipeline with safety-critical scenario testing.

**Impact**: Enables reproducible research and standardized evaluation of AV security.

### Contribution 5: Safety-Aware Design Guidelines

**Novelty**: Integration of ISO 26262 safety principles with security defense mechanisms.

**Impact**: Bridges gap between safety and security communities in AV development.

### Contribution 6: Open-Source Research Framework

**Novelty**: Complete open-source implementation with datasets, models, and evaluation scripts.

**Impact**: Accelerates research and enables community-driven improvements.

---

## Related Work

### Data Poisoning Attacks

#### Foundational Work

**Poisoning Attacks on Machine Learning** [Biggio & Roli, 2018]
- Survey of poisoning attack taxonomy
- Threat models and adversary capabilities
- Gradient-based poisoning methods

**Targeted Backdoor Attacks** [Chen et al., 2017]
- Data poisoning with trigger-based activation
- Targeted misclassification attacks
- Evaluation on image classification tasks

**BadNets: Identifying Vulnerabilities** [Gu et al., 2019]
- Backdoor attacks in supply chain
- Trojan triggers in neural networks
- Defense strategies and detection methods

#### Clean-Label Attacks

**Poison Frogs!** [Shafahi et al., 2018]
- Clean-label poisoning without label manipulation
- Feature collision attacks
- Evaluation on ImageNet

**Gradient Matching** [Geiping et al., 2020]
- Witches' brew: gradient matching for poisoning
- Optimized poisoning in federated learning
- Theoretical analysis of attack success

#### Federated Learning Attacks

**Model Poisoning Attacks** [Bagdasaryan et al., 2020]
- Backdoor attacks in federated learning
- Constrained optimization for stealthiness
- Evaluation on CIFAR-10 and Reddit data

**FLStealth** [Zhang et al., 2023]
- Stealthy backdoor attacks in FL
- Adaptive attack against Byzantine defenses
- Evaluation on medical imaging

### Adversarial Attacks on Autonomous Vehicles

#### Physical Adversarial Examples

**Adversarial Patch** [Brown et al., 2017]
- Physical perturbations as adversarial patches
- Universal adversarial examples
- Evaluation on object detectors

**Robust Physical-World Attacks** [Eykholt et al., 2018]
- Adversarial perturbations on traffic signs
- Robust to viewpoint and lighting variations
- Real-world experiments with YOLO and Faster R-CNN

**Adversarial Objects Against LiDAR** [Cao et al., 2019]
- Spoofing attacks on LiDAR-based perception
- Physical object generation
- Evaluation on Apollo autonomous driving platform

#### Sensor-Specific Attacks

**Phantom Injection on Radars** [Yan et al., 2016]
- Spoofing attacks on automotive radars
- Signal injection techniques
- Experimental validation

**Camera-LiDAR Fusion Attacks** [Abdelkader et al., 2023]
- Attacks on multi-modal fusion
- Coordinated sensor manipulation
- Evaluation on nuScenes dataset

### GPS Spoofing and Localization Attacks

**GPS Spoofing in Unmanned Aircraft** [Kerns et al., 2014]
- GPS signal spoofing methodology
- Requirements for successful attacks
- Experimental capture of UAV

**GPS-IDS: Anomaly-Based Detection** [Albalawi et al., 2024]
- Intrusion detection system for GPS spoofing
- Machine learning-based anomaly detection
- 94.4% F1-score on AV-GPS-Dataset

**Multi-GNSS Resilience** [Lo et al., 2023]
- Using multiple satellite systems for robustness
- Cross-validation between GPS, GLONASS, Galileo
- Improved spoofing detection

### Defense Mechanisms

#### Backdoor Detection

**Neural Cleanse** [Wang et al., 2019]
- Trigger inversion for backdoor detection
- Optimization-based trigger identification
- Evaluation on multiple backdoor attacks

**Universal Litmus Patterns** [Kolouri et al., 2020]
- Universal patterns for backdoor detection
- Neural network fingerprinting
- Low overhead detection method

**Anti-Backdoor Learning** [Li et al., 2021]
- Training clean models on poisoned data
- Isolate and remove poisoned samples
- Theoretical guarantees

#### Adversarial Training

**Adversarial Training Basics** [Madry et al., 2018]
- PGD-based adversarial training
- Min-max optimization formulation
- Robustness evaluation on CIFAR-10

**Certified Adversarial Robustness** [Cohen et al., 2019]
- Randomized smoothing for certification
- Provable robustness guarantees
- Scalable to ImageNet

#### Byzantine-Robust Aggregation

**Krum and Multi-Krum** [Blanchard et al., 2017]
- Byzantine-robust aggregation for federated learning
- Distance-based outlier detection
- Convergence guarantees

**Trimmed Mean** [Yin et al., 2018]
- Byzantine-resilient distributed learning
- Coordinate-wise trimmed mean aggregation
- Theoretical analysis

### Autonomous Vehicle Security

**Comprehensive Security Survey** [Parkinson et al., 2017]
- Survey of cyber threats in AVs
- Attack surfaces and vulnerabilities
- Security architecture recommendations

**Experimental Analysis of Attack Surfaces** [Checkoway et al., 2011]
- Automotive attack surface analysis
- Remote exploitation of vehicles
- CAN bus vulnerabilities

**Security and Privacy in Vehicular Networks** [Petit & Shladover, 2015]
- Potential cyberattacks on automated vehicles
- Impact on traffic safety
- Countermeasures and recommendations

### Research Gaps

Despite extensive research, gaps remain:

1. **Lack of comprehensive evaluation**: No unified framework for evaluating attacks and defenses across perception, localization, and planning
2. **Limited real-world validation**: Most research uses small-scale datasets; simulation-based evaluation is underdeveloped
3. **Safety-security integration**: Few studies integrate ISO 26262 safety requirements with security defenses
4. **Performance overhead analysis**: Limited analysis of defense overhead on real-time perception
5. **Multi-attack scenarios**: Most research focuses on single attack types; coordinated attacks are underexplored

**This Project Addresses These Gaps** by providing a comprehensive, simulation-based evaluation platform with safety-aware design and performance analysis.

---

## Methodology Overview

### Phase 1: Foundation (Weeks 1-4)

- Literature review and taxonomy development
- Dataset preparation (KITTI, nuScenes, Waymo)
- CARLA simulator setup and baseline model training
- Establish baseline performance metrics

### Phase 2: Attack Implementation (Weeks 5-8)

- Implement 7 attack types with configurable parameters
- Generate poisoned datasets and adversarial examples
- Evaluate attack success rates on baseline models
- Document attack methodologies and threat models

### Phase 3: Defense Implementation (Weeks 9-12)

- Implement 5 defense mechanisms
- Train robust models with adversarial training
- Evaluate detection rates and overhead
- Comparative analysis of defense strategies

### Phase 4: Simulation & Integration (Weeks 13-16)

- Create CARLA scenarios (urban, highway, weather)
- Integrate attacks and defenses into simulation
- End-to-end testing with safety monitoring
- Collect comprehensive evaluation data

### Phase 5: Analysis & Publication (Weeks 17-20)

- Statistical analysis of results
- Generate publication-quality figures and tables
- Write academic paper (15+ pages)
- Prepare code release and documentation

---

## Expected Outcomes

### Technical Deliverables

1. **Attack Library**: 7 implemented attack types with documentation
2. **Defense Library**: 5 implemented defense mechanisms
3. **Evaluation Platform**: CARLA-based simulation framework
4. **Datasets**: Poisoned variants of KITTI, nuScenes
5. **Trained Models**: Baseline, poisoned, and robust models
6. **Test Suite**: 100+ tests with >80% coverage

### Research Deliverables

1. **Academic Paper**: 15+ page manuscript for IEEE/ACM conference
2. **Technical Report**: Extended version with detailed analysis
3. **Open-Source Release**: GitHub repository with MIT license
4. **Documentation**: 13 comprehensive technical documents
5. **Project Website**: Public-facing website with demos

### Performance Targets

- **Attack Success Rate**: >70% on baseline models
- **Defense Detection Rate**: >90% with <5% FPR
- **Perception Overhead**: <20% latency increase
- **Code Coverage**: >80% test coverage
- **Reproducibility**: 100% experiments reproducible via Docker

### Impact Metrics

- **Citations**: Target 50+ citations within 2 years
- **GitHub Stars**: Target 500+ stars
- **Community Adoption**: 10+ research groups using framework
- **Industry Impact**: Collaboration with 2+ AV companies

---

## Project Organization

### Team Structure

**Principal Investigator**:
- Overall project leadership
- Research direction and publication
- Industry collaboration

**Technical Lead** (this implementation):
- Architecture design and implementation
- Code review and quality assurance
- Documentation and testing

**Research Areas**:
- Attack research and implementation
- Defense research and implementation
- Simulation and evaluation
- Safety and standards compliance

### Communication

- **Weekly Progress Updates**: CURRENT-PHASE.md tracking
- **Decision Log**: Architectural decisions documented
- **Issue Tracking**: GitHub Issues for bugs and features
- **Documentation**: Comprehensive docs/ directory

### Quality Assurance

- **Code Review**: All PRs require review before merge
- **Testing**: >80% coverage, CI/CD automated
- **Documentation**: All public APIs documented
- **Standards**: ISO 26262 compliance guidelines

### Timeline

- **Phase 1**: Weeks 1-4 (Foundation & Setup)
- **Phase 2**: Weeks 5-8 (Attack Implementation)
- **Phase 3**: Weeks 9-12 (Defense Implementation)
- **Phase 4**: Weeks 13-16 (Simulation & Integration)
- **Phase 5**: Weeks 17-20 (Analysis & Publication)
- **Buffer**: 4 weeks for contingency

See [13-COMPLEXITY-TIMELINE.md](13-COMPLEXITY-TIMELINE.md) for detailed weekly breakdown.

---

## References

**Data Poisoning & Backdoor Attacks**:
- Biggio, B., & Roli, F. (2018). Wild patterns: Ten years after the rise of adversarial machine learning. Pattern Recognition, 84, 317-331.
- Chen, X., et al. (2017). Targeted backdoor attacks on deep learning systems using data poisoning. arXiv:1712.05526.
- Gu, T., et al. (2019). BadNets: Identifying vulnerabilities in the machine learning model supply chain. IEEE Access, 7, 47230-47244.
- Shafahi, A., et al. (2018). Poison frogs! targeted clean-label poisoning attacks on neural networks. NeurIPS.
- Geiping, J., et al. (2020). Witches' brew: Industrial scale data poisoning via gradient matching. ICLR.
- Bagdasaryan, E., et al. (2020). Backdoor attacks against learning systems. IEEE Euro S&P.
- Zhang, J., et al. (2023). FLStealth: Stealthy backdoor attack in federated learning. arXiv:2304.09877.

**Adversarial Attacks on AVs**:
- Brown, T., et al. (2017). Adversarial patch. arXiv:1712.09665.
- Eykholt, K., et al. (2018). Robust physical-world attacks on deep learning visual classification. CVPR.
- Cao, Y., et al. (2019). Adversarial sensor attack on LiDAR-based perception in autonomous driving. CCS.
- Yan, C., et al. (2016). Can you trust autonomous vehicles: Contactless attacks against sensors of self-driving vehicle. DEF CON 24.
- Abdelkader, G., et al. (2023). Security analysis of camera-LiDAR fusion in autonomous vehicles. IEEE Trans. ITS.

**GPS Spoofing**:
- Kerns, A., et al. (2014). Unmanned aircraft capture and control via GPS spoofing. Journal of Field Robotics, 31(4), 617-636.
- Albalawi, A., et al. (2024). GPS-IDS: An anomaly-based GPS spoofing detection framework for autonomous vehicles. Sensors, 24(1), 100.
- Lo, S., et al. (2023). Multi-GNSS resilience and security for autonomous vehicles. Navigation, 70(1).

**Defense Mechanisms**:
- Wang, B., et al. (2019). Neural cleanse: Identifying and mitigating backdoor attacks in neural networks. IEEE S&P.
- Kolouri, S., et al. (2020). Universal litmus patterns: Revealing backdoor attacks in CNNs. CVPR.
- Li, Y., et al. (2021). Anti-backdoor learning: Training clean models on poisoned data. NeurIPS.
- Madry, A., et al. (2018). Towards deep learning models resistant to adversarial attacks. ICLR.
- Cohen, J., et al. (2019). Certified adversarial robustness via randomized smoothing. ICML.
- Blanchard, P., et al. (2017). Machine learning with adversaries: Byzantine tolerant gradient descent. NeurIPS.
- Yin, D., et al. (2018). Byzantine-robust distributed learning. ICML.

**AV Security**:
- Parkinson, S., et al. (2017). Cyber threats facing autonomous and connected vehicles: Future challenges. IEEE Communications Magazine, 55(11), 26-33.
- Checkoway, S., et al. (2011). Comprehensive experimental analyses of automotive attack surfaces. USENIX Security.
- Petit, J., & Shladover, S. (2015). Potential cyberattacks on automated vehicles. IEEE Trans. ITS, 16(2), 546-556.

---

**Document Navigation**:
- **Next**: [01-ARCHITECTURE.md](01-ARCHITECTURE.md) - System Architecture and Components
- **Index**: [README.md](../README.md) - Project Home

---

**Status**: Phase 1 - Foundation & Setup (Week 1/20)
**Last Updated**: 2025-01-05
