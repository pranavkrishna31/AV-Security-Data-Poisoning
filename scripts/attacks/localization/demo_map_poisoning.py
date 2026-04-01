"""
Demo: HD Map Poisoning Attack (Localization)

Simulates an attack on the HD Map infrastructure where lane node coordinates are
laterally shifted to pull the vehicle out of its correct lane. This mimics a
scenario where a malicious actor modifies map tile data on a cloud map server.
The defense monitors the magnitude of the incoming lane shift against a strict
1.0-meter threshold and rejects poisoned map data.

Run:
    python scripts/attacks/demo_map_poisoning.py

Requires: CARLA server running on 127.0.0.1:2000
"""

import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))

from src.simulation.experiment_manager import ExperimentManager
from src.utils.logger import get_logger

logger = get_logger(__name__)

ATTACK_TYPE = "map_poisoning"
SCENARIO_ID = 1     # Urban Intersection - Town01, Clear Noon
DURATION    = 15.0  # seconds

if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("DEMO: HD MAP POISONING ATTACK (Localization)")
    logger.info("=" * 60)
    logger.info(f"Scenario : {SCENARIO_ID} - Urban Intersection")
    logger.info(f"Duration : {DURATION}s")
    logger.info("Defense  : Lane shift anomaly detector (threshold=1.0m)")
    logger.info("Action   : Poisoned map tile rejected; anomaly flagged in logs")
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
        results = {"error": str(e)}

    logger.info("=" * 60)
    logger.info("FINAL RESULT SUMMARY")
    logger.info("=" * 60)
    
    anomalies = results.get('detections', 0)
    brakes = results.get('safety_action_triggered', False)
    
    logger.info(f"  ATTACK TYPE: {ATTACK_TYPE.upper()}")
    logger.info(f"  MAP ANOMALIES DETECTED: {anomalies}")
    logger.info(f"  MITIGATION ACTION     : {'[POISONED DATA REJECTED - BRAKES APPLIED]' if brakes else '[NONE]'}")
    
    if brakes:
        logger.info("  FINAL STATUS          : [SECURE - COLLISION PREVENTED]")
    else:
        logger.info("  FINAL STATUS          : [VULNERABLE - SYSTEM COMPROMISED]")
    
    logger.info("=" * 60)
    if "error" in results:
        logger.error(f"  SIMULATION ERROR: {results['error']}")
