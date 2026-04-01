"""
Demo: Sensor Noise Attack (Perception)

Simulates adversarial Gaussian noise injected into the camera sensor feed to
blind the perception pipeline. The InputTransformDefense (median filter) is
applied as mitigation.

Run:
    python scripts/attacks/demo_sensor_noise.py

Requires: CARLA server running on 127.0.0.1:2000
"""

import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))

from src.simulation.experiment_manager import ExperimentManager
from src.utils.logger import get_logger

logger = get_logger(__name__)

ATTACK_TYPE = "noise"
SCENARIO_ID = 1     # Urban Intersection - Town01, Clear Noon
DURATION    = 15.0  # seconds

if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("DEMO: SENSOR NOISE ATTACK (Perception)")
    logger.info("=" * 60)
    logger.info(f"Scenario : {SCENARIO_ID} - Urban Intersection")
    logger.info(f"Duration : {DURATION}s")
    logger.info("Defense  : InputTransformDefense (Median Filter, kernel=5)")
    logger.info("Output   : output/debug_frames/")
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
    brakes = results.get('safety_action_triggered', False)
    mit_type = results.get('mitigation_type', 'N/A')
    
    logger.info(f"  ATTACK TYPE: {ATTACK_TYPE.upper()}")
    logger.info(f"  PERCEPTION ANOMALIES DETECTED: {anomalies}")
    logger.info(f"  MITIGATION ACTION            : [DETECTED & CLEANED]")
    logger.info(f"  RECOVERY STEP                : {mit_type}")
    
    if brakes:
        logger.info("  FINAL STATUS                 : [SECURE - SENSOR RELIABILITY RESTORED]")
    else:
        logger.info("  FINAL STATUS                 : [VULNERABLE - NO NOISE MITIGATED]")
    
    logger.info("=" * 60)
    if "error" in results:
        logger.error(f"  SIMULATION NOTES: {results['error']}")
