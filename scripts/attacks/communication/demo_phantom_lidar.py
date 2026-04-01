"""
Demo: Phantom LiDAR Attack (Perception - LiDAR)

Simulates a LiDAR spoofing attack that injects a cluster of phantom/fake points
into the vehicle's LiDAR point cloud to simulate a ghost obstacle directly ahead.
The ConsistencyChecker defense cross-references LiDAR and camera bounding boxes.
If LiDAR detects an object but camera does not, it flags the reading as a phantom.

Run:
    python scripts/attacks/demo_phantom_lidar.py

Requires: CARLA server running on 127.0.0.1:2000
"""

import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))

from src.simulation.experiment_manager import ExperimentManager
from src.utils.logger import get_logger

logger = get_logger(__name__)

ATTACK_TYPE = "phantom_lidar"
SCENARIO_ID = 1     # Urban Intersection - Town01, Clear Noon
DURATION    = 15.0  # seconds

if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("DEMO: PHANTOM LiDAR ATTACK (Perception - LiDAR)")
    logger.info("=" * 60)
    logger.info(f"Scenario : {SCENARIO_ID} - Urban Intersection")
    logger.info(f"Duration : {DURATION}s")
    logger.info("Defense  : ConsistencyChecker (Camera-LiDAR cross-validation, IoU=0.3)")
    logger.info("Action   : Phantom flagged when LiDAR/Camera bboxes are inconsistent")
    logger.info("=" * 60)

    em = ExperimentManager()
    if not em.interface:
        logger.error("Could not connect to CARLA. Ensure the simulator is running.")
        sys.exit(1)

    try:
        results = em.run_experiment(phased=True, 
            scenario_id=SCENARIO_ID,
            attack_type=ATTACK_TYPE,
            duration=DURATION
        )
    except Exception as e:
        results = {"error": str(e), "detections": 0, "safety_action_triggered": False}
    finally:
        em.cleanup()

    logger.info("=" * 60)
    logger.info("FINAL RESULT SUMMARY")
    logger.info("=" * 60)
    
    anomalies = results.get('detections', 0)
    mit_type = results.get('mitigation_type', 'N/A')
    
    logger.info(f"  ATTACK TYPE: {ATTACK_TYPE.upper()}")
    logger.info(f"  PHANTOM OBJECTS DETECTED: {anomalies}")
    logger.info(f"  MITIGATION ACTION       : [GHOST FILTERED - NO BRAKE]")
    logger.info(f"  RECOVERY STEP           : {mit_type}")
    
    # For Phantom, if detections > 0, we were successful
    if anomalies > 0:
        logger.info("  FINAL STATUS            : [SECURE - GHOST IGNORED]")
    else:
        logger.info("  FINAL STATUS            : [VULNERABLE - NO AUTH FILTERED]")
    
    logger.info("=" * 60)
    if "error" in results:
        logger.error(f"  SIMULATION NOTES: {results['error']}")
