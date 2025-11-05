# Project Backlog

**Last Updated**: 2025-01-05
**Status**: Phase 1 - Week 1

---

## Future Enhancements (Post-20 Weeks)

### Research Extensions

**Priority: High**
- [ ] Real-world validation on test tracks with physical AVs
- [ ] Hardware-in-the-loop (HIL) testing with actual sensors
- [ ] Extended evaluation on Waymo Open Dataset (500GB+)
- [ ] Evaluate on additional perception models (EfficientDet, CenterPoint)
- [ ] Multi-attack coordinated scenarios (GPS + camera + LiDAR simultaneously)

**Priority: Medium**
- [ ] 5G V2X communication security analysis
- [ ] Edge computing security for distributed AV inference
- [ ] Privacy-preserving defense mechanisms
- [ ] Transfer learning robustness analysis
- [ ] Cross-dataset generalization study

**Priority: Low**
- [ ] Adversarial attacks on end-to-end driving models (e.g., PilotNet)
- [ ] Reinforcement learning agent robustness
- [ ] Explainability of defense mechanisms
- [ ] Counterfactual analysis of attacks

---

### Additional Attack Types

**Priority: Medium**
- [ ] Model extraction attacks (steal AV perception models)
- [ ] Membership inference attacks (training data privacy)
- [ ] Gradient-based poisoning in distributed learning
- [ ] Physical-world LiDAR spoofing with lasers
- [ ] Acoustic attacks on ultrasonic sensors
- [ ] IMU spoofing via physical vibrations

**Priority: Low**
- [ ] Supply chain attacks on sensor firmware
- [ ] Side-channel attacks on AV compute units
- [ ] Timing attacks on perception pipeline

---

### Additional Defense Mechanisms

**Priority: High**
- [ ] Self-supervised learning for anomaly detection
- [ ] Transformer-based backdoor detection
- [ ] Continual learning with attack-aware updates
- [ ] Consensus-based multi-model voting

**Priority: Medium**
- [ ] Blockchain-based V2X authentication
- [ ] Zero-knowledge proofs for secure localization
- [ ] Homomorphic encryption for secure model inference
- [ ] Differential privacy in federated AV training

---

### Simulation & Testing

**Priority: Medium**
- [ ] LGSVL simulator integration
- [ ] AirSim simulator integration (drone AVs)
- [ ] Gazebo + ROS integration for robotics
- [ ] Co-simulation with ns-3 for V2X communication
- [ ] Digital twin for specific AV platforms (Tesla, Waymo)

**Priority: Low**
- [ ] VR/AR visualization of attack scenarios
- [ ] Real-time dashboard for monitoring attacks
- [ ] Interactive attack/defense playground

---

### Datasets

**Priority: High**
- [ ] Waymo Open Dataset integration (full 500GB)
- [ ] BDD100K (100K driving videos)
- [ ] Argoverse 2.0 (high-definition maps)
- [ ] Cityscapes (urban semantic segmentation)

**Priority: Medium**
- [ ] Custom dataset collection in CARLA (synthetic)
- [ ] Corrupted dataset variants (weather, sensor noise)
- [ ] Adversarial dataset benchmark creation

---

### Performance Optimization

**Priority: High**
- [ ] TensorRT optimization for NVIDIA GPUs
- [ ] ONNX export for cross-platform deployment
- [ ] Quantization (INT8) for edge devices
- [ ] Model pruning for faster inference

**Priority: Medium**
- [ ] Multi-GPU distributed training
- [ ] Mixed precision training (FP16)
- [ ] Gradient checkpointing for memory efficiency
- [ ] Knowledge distillation for smaller models

---

### Infrastructure

**Priority: Medium**
- [ ] Kubernetes deployment for scalable experiments
- [ ] MLflow experiment tracking integration
- [ ] DVC (Data Version Control) for datasets
- [ ] Kubeflow pipelines for automated workflows
- [ ] AWS/GCP cloud deployment scripts

**Priority: Low**
- [ ] Grafana dashboard for real-time monitoring
- [ ] Prometheus metrics collection
- [ ] ELK stack for log aggregation

---

### Documentation & Outreach

**Priority: High**
- [ ] Interactive project website with demos
- [ ] Video tutorials (YouTube series)
- [ ] Blog posts on key findings
- [ ] Conference presentation slides
- [ ] Workshop materials for teaching

**Priority: Medium**
- [ ] Podcast appearances to discuss research
- [ ] Twitter thread summaries of key results
- [ ] LinkedIn articles on AV security
- [ ] Reddit AMA (Ask Me Anything) session

---

### Collaboration Opportunities

**Priority: High**
- [ ] Partnership with AV companies (Tesla, Waymo, Cruise)
- [ ] Collaboration with academic labs (MIT, CMU, Stanford)
- [ ] Integration with Open-Source AV projects (Autoware, Apollo)

**Priority: Medium**
- [ ] Joint research with cybersecurity firms
- [ ] Government lab collaborations (DARPA, NIST)
- [ ] Standardization body engagement (ISO, SAE)

---

### Bugs & Known Issues

**None yet** (project just started)

---

### Ideas & Brainstorming

**Potential Research Directions**:
- Adversarial attacks on HD map generation models
- Poisoning attacks on crowd-sourced AV data
- Security of over-the-air (OTA) software updates
- Privacy leakage from AV sensor data
- Cross-vehicle attack propagation in V2V networks
- Game-theoretic analysis of attacker-defender dynamics
- Meta-learning for adaptive defenses
- Neuro-symbolic AI for explainable security

**Potential Applications**:
- AV security testing tool for manufacturers
- Certification framework for AV safety + security
- Red-teaming-as-a-service for AV companies
- Security training simulator for AV engineers

---

**Status**: Planning phase - will be updated throughout project
**Review Frequency**: Monthly
**Next Review**: 2025-02-05
