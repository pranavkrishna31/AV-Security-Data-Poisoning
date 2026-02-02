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

def test_single_scenario():
    """
    Runs only Scenario 1 to verify end-to-end functionality.
    """
    logger.info("Initializing Experiment Manager...")
    em = ExperimentManager(carla_host="127.0.0.1", carla_port=2000)
    
    if not em.interface:
        logger.error("Could not connect to CARLA server. Please ensure CarlaUE4 is running.")
        return

    scenario_id = 1
    logger.info(f"--- Testing Single Scenario {scenario_id} ---")
    
    try:
        # Run for 20 seconds
        result = em.run_experiment(scenario_id=scenario_id, attack_type="patch", duration=20.0)
        
        if "error" in result:
            logger.error(f"Scenario {scenario_id} Failed: {result['error']}")
        else:
            logger.info(f"Scenario {scenario_id} Completed Successfully.")
            logger.info(f"Stats: {result}")
            
    except Exception as e:
        logger.error(f"Exception during Scenario {scenario_id}: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_single_scenario()
