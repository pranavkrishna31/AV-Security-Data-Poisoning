import time
import logging
from src.simulation.experiment_manager import ExperimentManager

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_all_scenarios():
    """
    Iterates through all 15 defined scenarios and runs a short test for each.
    """
    logger.info("Initializing Experiment Manager...")
    em = ExperimentManager(carla_host="127.0.0.1", carla_port=2000)
    
    if not em.interface:
        logger.error("Could not connect to CARLA server. Please ensure CarlaUE4 is running.")
        return

    # List of all scenario IDs
    # 1-5: Urban
    # 6-10: Highway
    # 11-15: Adverse Weather
    scenario_ids = range(1, 16) 

    logger.info(f"found {len(scenario_ids)} scenarios to test.")

    for sid in scenario_ids:
        logger.info(f"--- Testing Scenario {sid} ---")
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
        
        # Small pause between scenarios to allow cleanup
        time.sleep(2)

    logger.info("All scenario tests completed.")

if __name__ == "__main__":
    test_all_scenarios()
