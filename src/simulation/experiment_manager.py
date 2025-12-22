"""
Experiment Manager for AV Security Testing

This module coordinates scenarios, attacks, and defenses to perform 
end-to-end (E2E) evaluation of AV system robustness.

Author: AV-Security-Data-Poisoning Team
Date: 2025-01-05
"""

import time
import logging
from typing import Dict, List, Optional, Any
from src.simulation.carla_interface import CarlaInterface
from src.simulation.scenario_manager import ScenarioManager
from src.simulation.attack_injector import AttackInjector
from src.defenses.base_defense import BaseDefense
from src.utils.logger import get_logger

logger = get_logger(__name__)

class ExperimentManager:
    """
    Orchestrates AV security experiments.
    """

    def __init__(self, carla_host: str = "127.0.0.1", carla_port: int = 2000):
        """
        Initialize simulation components.
        """
        try:
            self.interface = CarlaInterface(host=carla_host, port=carla_port)
            self.scenario_manager = ScenarioManager(self.interface)
            self.attack_injector = AttackInjector()
        except Exception as e:
            logger.error(f"Failed to initialize CARLA simulation: {e}")
            self.interface = None

        self.defenses = []

    def add_defense(self, defense: BaseDefense):
        """Add a defense mechanism to the pipeline."""
        self.defenses.append(defense)

    def run_experiment(
        self, 
        scenario_id: int, 
        attack_type: Optional[str] = None,
        duration: float = 20.0
    ) -> Dict[str, Any]:
        """
        Run a single E2E experiment.
        """
        if not self.interface:
            return {"error": "CARLA not connected"}

        # 1. Setup Scenario
        setup_method = getattr(self.scenario_manager, f"setup_urban_scenario_{scenario_id}", None)
        if not setup_method:
             setup_method = getattr(self.scenario_manager, f"setup_highway_scenario_{scenario_id-5}", None)
        if not setup_method:
             setup_method = getattr(self.scenario_manager, f"setup_adverse_scenario_{scenario_id-10}", None)
             
        if not setup_method:
            logger.error(f"Scenario {scenario_id} not found.")
            return {}

        ego = setup_method()
        
        # Setup Camera Sensor for E2E flow
        cam_transform = carla.Transform(carla.Location(x=1.5, z=2.4))
        self.last_image = None
        
        def cam_callback(image):
            self.last_image = image

        self.interface.setup_sensor('sensor.camera.rgb', cam_transform, ego, callback=cam_callback)
        
        # 2. Results tracking
        results = {
            "scenario": scenario_id,
            "attack": attack_type,
            "detections": 0,
            "safety_action_triggered": False,
            "collisions": 0
        }
        
        def collision_callback(event):
            results["collisions"] += 1
            logger.warning("Collision detected!")

        self.interface.setup_sensor('sensor.other.collision', carla.Transform(), ego, callback=collision_callback)
        
        logger.info(f"Starting experiment: Scenario {scenario_id}, Attack {attack_type}")
        start_time = time.time()
        
        try:
            while time.time() - start_time < duration:
                self.interface.world.tick()
                
                # 3. Process Sensor Data + Attack Injection
                if self.last_image is not None and attack_type == 'patch':
                    # Convert to numpy
                    img_np = np.frombuffer(self.last_image.raw_data, dtype=np.dtype("uint8"))
                    img_np = np.reshape(img_np, (self.last_image.height, self.last_image.width, 4))[:, :, :3]
                    
                    # Inject
                    corrupted = self.attack_injector.inject_camera_attack(img_np, "patch")
                    
                    # 4. Run Defenses
                    for defense in self.defenses:
                        # Convert to tensor for defense
                        img_tensor = torch.from_numpy(corrupted).permute(2, 0, 1).float().unsqueeze(0) / 255.0
                        if defense.detect_attack(img_tensor):
                            results["detections"] += 1
                            # Trigger Fallback
                            results["safety_action_triggered"] = True
                            ego.set_autopilot(False)
                            ego.apply_control(carla.VehicleControl(brake=1.0))
                
                time.sleep(0.05)
                
        finally:
            self.scenario_manager.cleanup()
            
        return results

if __name__ == "__main__":
    print("Testing Experiment Manager...")
    em = ExperimentManager()
    # Mocking a dry run without actual CARLA calls if needed
    if em.interface:
        res = em.run_experiment(1, attack_type="patch")
        print(f"Experiment Result: {res}")
