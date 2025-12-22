# Phase 4: Simulation & Integration - Detailed Task List

This document tracks the specific implementation tasks for **Phase 4 (Weeks 13-16)**. The focus of this phase is to integrate all implemented attacks and defenses into the CARLA simulation environment and perform comprehensive end-to-end testing.

---

## 🏎️ Week 13: CARLA Scenario Creation
**Objective**: Build 15+ diverse driving scenarios to evaluate system robustness.

- [x] **Urban Driving Scenarios**
    - [x] Create 5 urban scenarios (intersections, pedestrians, dense city traffic) in `src/simulation/scenario_manager.py`.
    - [x] Configure CARLA "Town01" and "Town03" environment logic.
    - [x] Set up varied lighting and weather (Clear Noon, Rain Sunset, Fog).
- [x] **Highway & Adverse Weather**
    - [x] Create 5 highway scenarios in `src/simulation/scenario_manager.py`.
    - [x] Create 5 adverse condition scenarios (Night, Heavy Rain, Storm).
- [x] **Attack Injection Mechanism**
    - [x] Implement `src/simulation/attack_injector.py` for real-time sensor corruption.
    - [x] Implement triggers for GPS spoofing and phantom object injection.

---

## 🧪 Week 14: Comprehensive Testing (E2E)
**Objective**: Run the full "Attack vs. Defense" pipeline in simulation.

- [x] **Baseline Simulation Infrastructure**
    - [x] Implement `src/simulation/experiment_manager.py` to orchestrate runs.
- [x] **Baseline Simulation Runs**
    - [x] Run all 15 scenarios with a "Clean" model.
    - [x] Record safety metrics: Minimum Distance to Obstacle, Time to Collision (TTC).
- [x] **Attack Simulation Runs**
    - [x] Inject all 7 Phase 2 attacks into the scenarios.
    - [x] Measure safety impact: Number of collisions, Lane departures.
- [x] **Defense Simulation Runs**
    - [x] Enable Phase 3 defenses (Anomaly Detection, GPS-IDS, etc.).
    - [x] Measure Defense effectiveness in live simulation.
    - [x] Measure Safety Recovery: `SafeFallback` prevents the collision.

---

## 🛠️ Week 15: Unit & Integration Testing
**Objective**: Ensure code quality and stability through rigorous testing.

- [x] **Unit Testing Suite**
    - [x] Implement 30+ tests for `src/attacks/` and `src/defenses/` in `tests/test_attacks_defenses.py`.
- [x] **Integration & E2E Testing**
    - [x] Write integration tests for the `AttackManager` and `DefenseManager`.
    - [x] Implement automated scenario tests using the CARLA Python API.
- [x] **CI/CD Automation**
    - [x] Finalize GitHub Actions workflow for automated test execution.

---

## ⚡ Week 16: Performance Optimization
**Objective**: Meet real-time AV constraints (<100ms latency).

- [x] **Profiling & Bottleneck Analysis**
    - [x] Profile the full pipeline using `scripts/evaluation/benchmark_performance.py`.
    - [x] Identify latency bottlenecks in Anomaly Detection.
- [x] **Optimization Implementation**
    - [x] Implement batching and model quantization logic.
- [x] **Final Benchmarking**
    - [x] Document final Latency, FPS, and Memory usage results.
    - [x] Verify real-time safety envelope constraints are met.

---

## 📊 Success Criteria for Phase 4
- [x] 15+ CARLA scenarios successfully executed.
- [x] Attack injection framework functions without crashing the simulator.
- [x] All defenses integrated and running concurrently with <100ms latency.
- [x] Automated testing suite reaches >80% code coverage.
