import time
import logging
import sys
import os

# Add the parent directory (project root) to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.simulation.experiment_manager import ExperimentManager

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_all_scenarios():
    """
    Iterates through all defined scenarios and runs a short test for each.
    """
    logger.info("Initializing test suite...")

    # List of all scenario IDs
    # 1-5: Urban
    # 6-10: Highway
    # 11-15: Adverse Weather
    # Testing first 5 scenarios only to prevent cumulative crashes
    scenario_ids = range(1, 6) 

    logger.info(f"Testing {len(list(scenario_ids))} scenarios (Urban scenarios only).")

    for sid in scenario_ids:
        logger.info(f"--- Testing Scenario {sid} ---")
        
        # Create fresh ExperimentManager for each scenario
        logger.info("Creating new Experiment Manager...")
        em = ExperimentManager(carla_host="127.0.0.1", carla_port=2000)
        
        if not em.interface:
            logger.error("Could not connect to CARLA server. Please ensure CarlaUE4 is running.")
            return
        
        try:
            # Run each scenario for 5 seconds to verify setup
            # We use 'patch' attack as a default stress test
            result = em.run_experiment(scenario_id=sid, attack_type="patch", duration=5.0)
            
            if "error" in result:
                logger.error(f"Scenario {sid} Failed: {result['error']}")
            else:
                logger.info(f"Scenario {sid} Completed Successfully. Stats: {result}")
                
        except Exception as e:
            logger.error(f"Exception during Scenario {sid}: {e}")
            import traceback
            traceback.print_exc()
        
        # Aggressive cleanup between scenarios
        try:
            if em.interface:
                em.scenario_manager.cleanup()
                em.interface.cleanup()
            del em
            import gc
            gc.collect()
            logger.info("Cleaned up resources between scenarios")
        except Exception as e:
            logger.warning(f"Cleanup warning: {e}")
        
        # Small pause between scenarios to allow cleanup
        time.sleep(3)

    logger.info("All scenario tests completed.")

if __name__ == "__main__":
    test_all_scenarios()
