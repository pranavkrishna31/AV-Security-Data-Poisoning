# Architectural Decision Log

**Purpose**: Document all significant architectural and design decisions made during the project

---

## Decision Format

Each decision follows this structure:
- **Decision ID**: Unique identifier (DEC-XXX)
- **Date**: When the decision was made
- **Status**: Proposed, Accepted, Rejected, Superseded
- **Context**: Why this decision was needed
- **Decision**: What was decided
- **Alternatives Considered**: Other options evaluated
- **Rationale**: Why this decision was made
- **Consequences**: Expected outcomes and tradeoffs
- **Related Decisions**: Links to related decisions

---

## Decisions

### DEC-001: Repository Name

**Date**: 2025-01-05
**Status**: Accepted

**Context**: Need to choose a clear, professional repository name that stands out and accurately describes the project.

**Decision**: Repository name: `AV-Security-Data-Poisoning`

**Alternatives Considered**:
1. `Autonomous-Vehicle-Security` (shorter, broader scope)
2. `Self-Driving-Data-Poisoning-Threats` (more specific to description)
3. `AV-Adversarial-ML-Security` (adversarial ML focus)

**Rationale**:
- Clear and descriptive: immediately conveys "autonomous vehicle" + "security" + "data poisoning"
- Professional naming convention with hyphens
- Not too long (26 characters)
- Balances specificity with clarity
- Good for SEO and discoverability

**Consequences**:
- ✅ Clear project identity
- ✅ Easy to remember and share
- ✅ Aligns with research focus

**Related Decisions**: None

---

### DEC-002: Project Structure

**Date**: 2025-01-05
**Status**: Accepted

**Context**: Need to design a scalable, modular project structure for production-grade research code.

**Decision**: Adopt layered modular architecture inspired by DoS-Resilient-Routing project with separate directories for src/, docs/, tests/, experiments/, results/, data/, models/, config/, scripts/, notebooks/, docker/, todo/, paper/, benchmarks/.

**Alternatives Considered**:
1. Flat structure (all code in one directory)
2. Monolithic structure (src/ only with subdirectories)
3. Research-only structure (minimal organization)

**Rationale**:
- Proven structure from DoS project works well
- Clear separation of concerns (code, docs, tests, data, results)
- Scalable to large projects (10,000+ LOC)
- Supports reproducibility (Docker, config, scripts)
- Academic publication ready (paper/ directory)
- Production-grade quality

**Consequences**:
- ✅ Clear organization
- ✅ Easy navigation for collaborators
- ✅ Supports both research and production workflows
- ⚠️ More directories to manage
- ⚠️ Initial setup time longer

**Related Decisions**: DEC-003

---

### DEC-003: Documentation Approach

**Date**: 2025-01-05
**Status**: Accepted

**Context**: Need comprehensive documentation for research reproducibility and collaboration.

**Decision**: Create 13 comprehensive markdown files (00-OVERVIEW through 13-COMPLEXITY-TIMELINE) with extensive research citations (50+ papers).

**Alternatives Considered**:
1. Single README.md only (minimal documentation)
2. Sphinx/readthedocs auto-generated docs
3. Wiki-based documentation
4. Jupyter notebooks as documentation

**Rationale**:
- Markdown is simple, version-controllable, and readable
- Numbered files provide clear navigation order
- Comprehensive docs essential for reproducibility
- Research citations add academic value
- Easy to convert to other formats (HTML, PDF) if needed
- Follows academic best practices

**Consequences**:
- ✅ High-quality documentation
- ✅ Academic credibility
- ✅ Easy for collaborators to understand
- ⚠️ Time investment in writing (~40 hours)
- ⚠️ Need to keep docs updated

**Related Decisions**: DEC-002

---

### DEC-004: Programming Language & Framework

**Date**: 2025-01-05
**Status**: Accepted

**Context**: Need to choose programming language and deep learning framework.

**Decision**:
- **Language**: Python 3.9+
- **Deep Learning**: PyTorch 2.0+ (primary), TensorFlow 2.x (secondary for comparisons)
- **Data**: NumPy, Pandas, OpenCV, Open3D

**Alternatives Considered**:
1. TensorFlow/Keras only
2. JAX for research flexibility
3. Python 3.11+ (newer version)
4. C++ for performance

**Rationale**:
- Python is the de facto standard for ML research
- PyTorch has better research flexibility (dynamic graphs)
- PyTorch ecosystem is mature (torchvision, detectron2, MMDetection3D)
- Python 3.9 balances compatibility and features
- TensorFlow as secondary allows model comparisons
- C++ premature optimization; Python performance sufficient with PyTorch

**Consequences**:
- ✅ Fast prototyping
- ✅ Large ecosystem and community support
- ✅ Easy to find collaborators
- ⚠️ Python performance limitations (mitigated by PyTorch C++ backend)
- ⚠️ GIL issues for parallelism (mitigated by multiprocessing)

**Related Decisions**: DEC-007

---

### DEC-005: Simulation Platform

**Date**: 2025-01-05
**Status**: Accepted

**Context**: Need realistic AV simulation for attack evaluation.

**Decision**:
- **Primary**: CARLA 0.9.15 (comprehensive AV simulator)
- **Secondary**: SUMO 1.18+ (traffic simulation)
- **Integration**: Co-simulation when needed

**Alternatives Considered**:
1. LGSVL (Unity-based, high fidelity)
2. AirSim (Microsoft, drone focus)
3. Gazebo + ROS (robotics focus)
4. Only CARLA (no traffic simulation)

**Rationale**:
- CARLA is industry standard for AV research
- Full sensor suite (camera, LiDAR, radar, GPS, IMU)
- Python API for easy integration
- Active development and community
- SUMO adds microscopic traffic simulation
- Co-simulation enables V2X attack scenarios
- LGSVL project discontinued
- Gazebo more complex setup

**Consequences**:
- ✅ Realistic sensor simulation
- ✅ Rich scenario creation
- ✅ Active community support
- ⚠️ High computational requirements (GPU needed)
- ⚠️ CARLA installation can be tricky (mitigated with Docker)
- ⚠️ Co-simulation adds complexity

**Related Decisions**: DEC-006

---

### DEC-006: Deployment & Reproducibility

**Date**: 2025-01-05
**Status**: Accepted

**Context**: Need to ensure reproducibility for research and ease of deployment.

**Decision**:
- **Containerization**: Docker + docker-compose
- **Configuration**: YAML files for all experiments
- **CI/CD**: GitHub Actions
- **Versioning**: Git + GitHub (private initially, public on publication)

**Alternatives Considered**:
1. Conda environments only (no Docker)
2. Vagrant for VMs
3. Manual installation instructions
4. Kubernetes for orchestration

**Rationale**:
- Docker ensures reproducibility across systems
- YAML configs enable experiment versioning
- GitHub Actions free for public repos
- Git is standard for version control
- Kubernetes overkill for single-node deployment
- Conda doesn't capture system dependencies

**Consequences**:
- ✅ Reproducible experiments
- ✅ Easy setup for collaborators
- ✅ Automated testing via CI/CD
- ⚠️ Docker learning curve
- ⚠️ Container size can be large (CARLA ~20GB)

**Related Decisions**: DEC-002, DEC-005

---

### DEC-007: Testing Strategy

**Date**: 2025-01-05
**Status**: Accepted

**Context**: Need comprehensive testing for production-grade quality.

**Decision**:
- **Framework**: pytest
- **Coverage**: >80% target
- **Types**: Unit (30+), Integration (30+), Scenario (20+), E2E (10+)
- **E2E Testing**: CARLA-based scenarios with pytest (NOT Playwright)
- **CI/CD**: Automated testing on every commit

**Alternatives Considered**:
1. unittest (Python standard library)
2. Playwright for E2E (web testing tool - not applicable)
3. Manual testing only
4. Lower coverage target (50%)

**Rationale**:
- pytest is more powerful than unittest (fixtures, parametrize)
- 80% coverage is industry standard
- CARLA scenarios are AV-specific, not web apps (Playwright is for web)
- Automated testing prevents regressions
- Multiple test types ensure comprehensive coverage

**Consequences**:
- ✅ High code quality
- ✅ Catch bugs early
- ✅ Confidence in changes
- ⚠️ Time investment in test writing (~160 hours in Phase 4)
- ⚠️ Slower development initially

**Related Decisions**: DEC-004, DEC-005

---

### DEC-008: Datasets

**Date**: 2025-01-05
**Status**: Accepted

**Context**: Need realistic datasets for training and evaluation.

**Decision**:
- **Primary**: KITTI (object detection), nuScenes (360° perception)
- **Secondary**: Waymo (optional, 500GB), GTSRB (traffic signs), AV-GPS-Dataset (GPS spoofing)
- **Synthetic**: CARLA-generated data

**Alternatives Considered**:
1. Only KITTI (most common, but limited)
2. Only nuScenes (most comprehensive, but 200GB)
3. Only synthetic CARLA data (no real-world)
4. BDD100K (100K videos, very large)

**Rationale**:
- KITTI is standard benchmark for object detection
- nuScenes provides 360° coverage and 3D annotations
- Multiple datasets ensure generalization
- AV-GPS-Dataset specific to GPS spoofing research
- Waymo optional due to size (500GB)
- CARLA data complements real-world datasets

**Consequences**:
- ✅ Comprehensive evaluation
- ✅ Standard benchmarks for comparison
- ⚠️ Large storage requirements (~250GB+)
- ⚠️ Download time significant (datasets ~200GB)

**Related Decisions**: DEC-005

---

### DEC-009: Timeline & Scope

**Date**: 2025-01-05
**Status**: Accepted

**Context**: Need realistic timeline for full production-grade implementation.

**Decision**:
- **Duration**: 20 weeks (5 months) full-time
- **Phases**: 5 phases × 4 weeks each
- **Buffer**: 4 additional weeks for contingency
- **Scope**: Full implementation (7 attacks, 5 defenses, 100+ tests, paper)

**Alternatives Considered**:
1. MVP approach (8-10 weeks, minimal features)
2. 12-week timeline (accelerated, fewer features)
3. 6-month timeline (more buffer)
4. Flexible/adaptive timeline

**Rationale**:
- 20 weeks allows comprehensive implementation
- 4-week phases provide clear milestones
- 20% buffer (4 weeks) for risks
- User requested full implementation
- Proven timeline from DoS project (16 weeks) + research extension
- Academic publication requires comprehensive evaluation

**Consequences**:
- ✅ Comprehensive high-quality output
- ✅ Academic publication ready
- ⚠️ Significant time commitment (800 hours)
- ⚠️ Risk of timeline overrun

**Related Decisions**: All previous decisions

---

### DEC-010: Defense Evaluation Metrics

**Date**: 2025-01-05
**Status**: Accepted

**Context**: Need clear metrics to evaluate defense effectiveness.

**Decision**:
- **Detection Rate (DR)**: >90% target
- **False Positive Rate (FPR)**: <5% target
- **Overhead**: <20% latency increase target
- **Attack Success Rate (ASR)**: >70% baseline for attacks

**Alternatives Considered**:
1. Only accuracy metrics (no overhead)
2. Lower targets (DR >80%, FPR <10%)
3. Stricter targets (DR >95%, FPR <1%)

**Rationale**:
- DR >90% ensures effective attack detection
- FPR <5% avoids false alarms (critical for safety)
- Overhead <20% maintains real-time performance
- Targets align with recent research (GPS-IDS: 94.4% F1-score)
- Stricter targets may be unrealistic

**Consequences**:
- ✅ Clear success criteria
- ✅ Realistic targets
- ⚠️ May need to optimize defenses significantly

**Related Decisions**: DEC-007

---

---

### DEC-011: CPU-Only, Free, Cross-Platform Approach

**Date**: 2025-01-05
**Status**: Accepted

**Context**: User wants the project to be accessible, free, and runnable on any system without GPU requirements or cloud service costs.

**Decision**:
- **CPU-Only**: No GPU required, runs on any modern CPU
- **100% Free**: No AWS/GCP/Azure accounts needed
- **Cross-Platform**: Windows 10/11, macOS, Linux, Google Colab
- **Optional GPU**: Can use free Google Colab/Kaggle GPUs if available
- **Docker Optional**: Native Python installation preferred

**Alternatives Considered**:
1. GPU-required approach (excluded - not accessible)
2. Cloud-required approach (excluded - costs money)
3. Linux-only approach (excluded - not cross-platform)

**Rationale**:
- **Accessibility**: Anyone can run the project without hardware purchases
- **Cost**: $0 total cost - no cloud accounts, no GPU needed
- **Reproducibility**: Works on Windows, Mac, Linux equally
- **Flexibility**: Optional GPU acceleration via free Colab/Kaggle
- **Educational**: Students/researchers can run without budget
- **Open Science**: Truly open and accessible research

**Consequences**:
- ✅ Zero cost barrier to entry
- ✅ Maximum accessibility and reproducibility
- ✅ Cross-platform compatibility
- ⚠️ Training may be slower on CPU (mitigated: pretrained models, smaller datasets)
- ⚠️ Need to optimize for CPU performance
- ⚠️ CARLA may be optional (CPU-intensive simulator)

**Implementation Changes**:
- Use CPU-optimized PyTorch
- Use pretrained models (transfer learning)
- Use smaller dataset subsets (KITTI subset instead of full nuScenes)
- Make CARLA optional (use synthetic data alternatives)
- Optimize batch sizes for 8GB RAM systems
- Test on Windows, Mac, Linux
- Provide Google Colab notebooks

**Related Decisions**: DEC-004, DEC-005, DEC-006, DEC-009

---

## Future Decisions

**Pending**:
- DEC-012: Model architecture selection (YOLOv8 vs. smaller models)
- DEC-013: Dataset size optimization (KITTI subset vs. full dataset)
- DEC-014: Publication venue (IEEE S&P vs. USENIX Security vs. CCS)

---

**Status**: Active - decisions logged as made
**Review Frequency**: Weekly
**Next Review**: 2025-01-12 (End of Week 1)
