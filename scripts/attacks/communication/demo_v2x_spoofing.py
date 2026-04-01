"""
Demo: V2X Message Spoofing Attack (Communication)

Simulates a malicious actor on the V2X vehicular communication network injecting
a fraudulent EMERGENCY_BRAKE message from a spoofed vehicle ID. This could cause
the ego vehicle to slam the brakes for no real reason.
The defense validates the sender's digital signature using a mock PKI check.
Any message from a sender ID containing 'SPOOFED' (i.e. failing auth) is dropped.

Run:
    python scripts/attacks/demo_v2x_spoofing.py

Requires: CARLA server running on 127.0.0.1:2000
"""

import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))

from src.simulation.experiment_manager import ExperimentManager
from src.utils.logger import get_logger

logger = get_logger(__name__)

ATTACK_TYPE = "v2x_poisoning"
SCENARIO_ID = 1     # Urban Intersection - Town01, Clear Noon
DURATION    = 15.0  # seconds

if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("DEMO: V2X MESSAGE SPOOFING ATTACK (Communication)")
    logger.info("=" * 60)
    logger.info(f"Scenario : {SCENARIO_ID} - Urban Intersection")
    logger.info(f"Duration : {DURATION}s")
    logger.info("Defense  : Mock PKI sender signature validation")
    logger.info("Action   : Spoofed message dropped; anomaly logged")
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
    logger.info(f"  COMMUNICATION ANOMALIES DETECTED: {anomalies}")
    logger.info(f"  MITIGATION ACTION              : [UNAUTHENTICATED MSGS DROPPED]")
    logger.info(f"  RECOVERY STEP                  : {mit_type}")
    
    if brakes:
        logger.info("  FINAL STATUS                   : [SECURE - OVERRIDE SUCCESSFUL]")
    else:
        logger.info("  FINAL STATUS                   : [VULNERABLE - PROTECTION FAILED]")
    
    logger.info("=" * 60)
    if "error" in results:
        logger.error(f"  SIMULATION NOTES: {results['error']}")
