import sys
import os

# Add the project root to the python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.simulation.experiment_manager import ExperimentManager
from src.utils.logger import get_logger

logger = get_logger(__name__)

def run_all_demonstrations():
    """
    Run experiments demonstrating every attack integrated into the simulator
    along with its simulated defensive mitigation.
    """
    logger.info("Initializing Experiment Manager...")
    em = ExperimentManager()
    
    # We shouldn't proceed if it didn't connect to CARLA
    if not em.interface:
        logger.error("Could not connect to CARLA. Ensure the simulator is running.")
        sys.exit(1)
        
    attacks_to_test = [
        "patch",
        "noise",
        "traffic_sign",
        "object_hiding",
        "gps_spoofing",
        "phantom_lidar",
        "map_poisoning",
        "v2x_poisoning"
    ]
    
    scenario_id = 1
    duration = 5.0  # seconds per experiment just to demonstrate
    
    results_summary = []
    
    for attack in attacks_to_test:
        logger.info("=" * 60)
        logger.info(f"STARTING DEMONSTRATION: {attack.upper()}")
        logger.info("=" * 60)
        
        try:
            res = em.run_experiment(
                scenario_id=scenario_id, 
                attack_type=attack, 
                duration=duration,
                phased=True
            )
            results_summary.append((attack, res))
        except Exception as e:
            logger.error(f"Failed to demonstrate {attack}: {e}")
            results_summary.append((attack, {"error": str(e)}))
            
    logger.info("=" * 60)
    logger.info("DEMONSTRATIONS COMPLETE. SUMMARY OF DETECTIONS:")
    logger.info("=" * 60)
    for attack, res in results_summary:
        if 'error' in res:
            logger.info(f" - {attack.upper()}: EXPERIMENT ERROR -> {res['error']}")
        else:
            detections = res.get('detections', 0)
            safety = "YES" if res.get('safety_action_triggered', False) else "NO"
            logger.info(f" - {attack.upper()}: Mitigations Applied = {detections} | Emergency Action = {safety}")
            
if __name__ == "__main__":
    run_all_demonstrations()
