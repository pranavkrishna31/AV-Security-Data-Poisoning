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

def test_scenario(scenario_id, attack_type="patch", duration=20.0):
    """
    Run a specific scenario by ID.
    
    Args:
        scenario_id: Scenario number (1-15)
        attack_type: Type of attack ('patch', 'noise', 'gps')
        duration: Duration in seconds
    """
    logger.info(f"Initializing Experiment Manager for Scenario {scenario_id}...")
    em = ExperimentManager(carla_host="127.0.0.1", carla_port=2000)
    
    if not em.interface:
        logger.error("Could not connect to CARLA server. Please ensure CarlaUE4 is running.")
        return

    logger.info(f"--- Running Scenario {scenario_id} with {attack_type} attack for {duration}s ---")
    
    try:
        result = em.run_experiment(scenario_id=scenario_id, attack_type=attack_type, duration=duration)
        
        if "error" in result:
            logger.error(f"Scenario {scenario_id} Failed: {result['error']}")
        else:
            logger.info(f"Scenario {scenario_id} Completed Successfully.")
            logger.info(f"Final Stats: {result}")
            logger.info(f"Check 'output/debug_frames/' for attacked camera images")
            
    except Exception as e:
        logger.error(f"Exception during Scenario {scenario_id}: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # Cleanup
        try:
            em.scenario_manager.cleanup()
            em.interface.cleanup()
        except:
            pass

if __name__ == "__main__":
    # Parse command line arguments
    if len(sys.argv) < 2:
        print("\nUsage: python scripts/test_scenario.py <scenario_id> [attack_type] [duration]")
        print("\nExamples:")
        print("  python scripts/test_scenario.py 1              # Scenario 1, patch attack, 20s")
        print("  python scripts/test_scenario.py 3 noise        # Scenario 3, noise attack, 20s")
        print("  python scripts/test_scenario.py 5 patch 30     # Scenario 5, patch attack, 30s")
        print("\nScenario IDs:")
        print("  1  - Urban Intersection (Clear)")
        print("  2  - Pedestrian Crossing (Rain)")
        print("  3  - Dense City Traffic (Town03)")
        print("  4  - Foggy Navigation")
        print("  5  - Night Driving")
        print("  6  - Highway Cruising (Town04)")
        print("  7  - Highway Lane Change")
        print("  8  - Highway Merging")
        print("  9  - Highway Exit")
        print("  10 - Highway High-Speed")
        print("  11 - Heavy Rain")
        print("  12 - Storm")
        print("  13 - Dense Fog")
        print("  14 - Night + Rain")
        print("  15 - Extreme Weather")
        sys.exit(1)
    
    scenario_id = int(sys.argv[1])
    attack_type = sys.argv[2] if len(sys.argv) > 2 else "patch"
    duration = float(sys.argv[3]) if len(sys.argv) > 3 else 20.0
    
    test_scenario(scenario_id, attack_type, duration)
