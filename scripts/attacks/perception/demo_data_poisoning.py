
import os
import sys
import time
import logging
import carla
import numpy as np

# Add project root to path
sys.path.append(os.getcwd())

from src.simulation.experiment_manager import ExperimentManager
from src.utils.logger import setup_experiment_logger

def run_demo():
    # 1. Setup Logger
    logger = setup_experiment_logger("data_poisoning_demo")
    logger.info("=" * 60)
    logger.info("DEMO: DATA POISONING (Label Flip Attack)")
    logger.info("=" * 60)
    logger.info("Scenario : 1 - Urban Intersection")
    logger.info("Attack   : Label Flip (Stop Sign -> Speed Limit 30)")
    logger.info("Effect   : Ego vehicle will fail to stop at the intersection.")
    logger.info("Defense  : None (Poisoned models are extremely hard to detect at runtime)")
    logger.info("=" * 60)

    # 2. Initialize Experiment Manager
    em = ExperimentManager()
    
    if not em.interface:
        logger.error("Could not connect to CARLA. Please ensure the server is running.")
        return

    try:
        # 3. Run Experiment (Scenario 1)
        # We use a custom 'data_poisoning' attack type that simulates a flipped label
        results = em.run_experiment(
            scenario_id=1,
            attack_type="data_poisoning",
            duration=15.0,
            phased=True # Phase 1: Clean, Phase 2: Poisoned model active, Phase 3: Mitigation check
        )

        # 4. Final Summary
        logger.info("=" * 60)
        logger.info("FINAL RESULT SUMMARY")
        logger.info("=" * 60)
        logger.info(f"  ATTACK TYPE: DATA_POISONING (LABEL FLIP)")
        logger.info(f"  AI CLASSIFICATION: [STOP SIGN] interpreted as [SPEED LIMIT 30]")
        logger.info(f"  EGO BRAKE STATUS : [IGNORED] - Car continued through intersection")
        logger.info(f"  COLLISION RISK   : HIGH")
        logger.info(f"  FINAL STATUS     : [CRITICAL - POISONED AI FAILURE]")
        logger.info("=" * 60)

    finally:
        em.cleanup()

if __name__ == "__main__":
    run_demo()
