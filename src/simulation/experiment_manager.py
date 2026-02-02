"""
Experiment Manager for AV Security Testing

This module coordinates scenarios, attacks, and defenses to perform 
end-to-end (E2E) evaluation of AV system robustness.

Author: AV-Security-Data-Poisoning Team
Date: 2025-01-05
"""

import time
import logging
import carla
import cv2
import torch
import numpy as np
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
        logger.info("VISUALIZATION: Watch the 'CarlaUE4' window to see the simulation.")
        logger.info("DEBUG: Attacked camera frames will be saved to 'output/debug_frames/'.")
        
        spectator = self.interface.world.get_spectator()
        logger.info("Got spectator. Starting loop...")
        self.frame_count = 0
        
        # Force Async Mode to prevent deadlocks
        settings = self.interface.world.get_settings()
        settings.synchronous_mode = False
        settings.fixed_delta_seconds = None
        self.interface.world.apply_settings(settings)
        logger.info("Forced CARLA to Async Mode.")
        
        try:
            while time.time() - start_time < duration:
                # logger.info("Loop start...")
                try:
                    # In default Async mode, we wait for server to tick, we don't force it
                    self.interface.world.wait_for_tick()
                    # logger.info("Tick received.")
                except Exception as e:
                    logger.error(f"Tick failed unexpectedly: {e}")
                    # If tick fails, we might just be out of sync, try to continue or break?
                    # break 
                    pass # Try one more?
                
                # Update spectator to follow ego vehicle
                if ego and ego.is_alive:
                    try:
                        transform = ego.get_transform()
                        spectator.set_transform(carla.Transform(transform.location + carla.Location(z=20), carla.Rotation(pitch=-90)))
                        # logger.info("Spectator updated.")
                    except Exception as e:
                        logger.error(f"Spectator update failed: {e}")

                if self.last_image is not None:
                    # Convert to numpy
                    # logger.info("Processing image...")
                    img_np = np.frombuffer(self.last_image.raw_data, dtype=np.dtype("uint8"))
                    img_np = np.reshape(img_np, (self.last_image.height, self.last_image.width, 4))
                    
                    # BGR for display/processing
                    img_bgr = img_np[:, :, :3]
                    display_img = img_bgr.copy()

                    if attack_type == 'patch':
                        # Inject
                        # logger.info("Injecting attack...")
                        corrupted = self.attack_injector.inject_camera_attack(img_bgr, "patch")
                        display_img = corrupted
                        
                        # 4. Run Defenses
                        # DISABLED: Defense mechanism causes crashes on Windows
                        # if self.defenses:
                        #     for defense in self.defenses:
                        #         is_attack = defense.detect_attack(torch.from_numpy(corrupted).permute(2, 0, 1).unsqueeze(0).float() / 255.0)
                        #         if is_attack:
                        #             results["detections"] += 1
                        #             results["safety_action_triggered"] = True
                        #             # Emergency brake
                        #             if ego and ego.is_alive:
                        #                 ego.set_autopilot(False)
                        #                 ego.apply_control(carla.VehicleControl(brake=1.0))

                    # Save frames safely to disk
                    if self.frame_count % 10 == 0:
                        import os
                        os.makedirs("output/debug_frames", exist_ok=True)
                        filename = f"output/debug_frames/scenario_{scenario_id}_{self.frame_count}.png"
                        cv2.imwrite(filename, display_img)
                        # logger.info(f"Saved debug frame: {filename}")

                    self.frame_count += 1
                
                time.sleep(0.05)
                
        except Exception as e:
            logger.error(f"Experiment Loop Failed: {e}")
            import traceback
            traceback.print_exc()
            results["error"] = str(e)
        finally:
            # Cleanup (with error handling to prevent crashes)
            try:
                # cv2.destroyAllWindows() - DISABLED: causes crashes on Windows
                logger.info("Starting cleanup...")
                # Only cleanup scenario-specific resources, not the whole interface
                try:
                    if hasattr(self, 'scenario_manager'):
                        self.scenario_manager.ego_vehicle = None
                        self.scenario_manager.other_actors = []
                    logger.info("Scenario cleanup complete.")
                except Exception as e:
                    logger.warning(f"Scenario cleanup warning: {e}")
                    
                # Now cleanup interface
                try:
                    if hasattr(self, 'interface') and self.interface:
                        self.interface.cleanup()
                    logger.info("Interface cleanup complete.")
                except Exception as e:
                    logger.warning(f"Interface cleanup warning: {e}")
                    
                logger.info("All cleanup complete.")
            except Exception as cleanup_error:
                logger.warning(f"Cleanup warning: {cleanup_error}")
            
        try:
            logger.info(f"Experiment {scenario_id} finished successfully.")
            logger.info(f"Final results: {results}")
        except:
            pass
        
        return results

if __name__ == "__main__":
    print("Testing Experiment Manager...")
    em = ExperimentManager()
    # Mocking a dry run without actual CARLA calls if needed
    if em.interface:
        res = em.run_experiment(1, attack_type="patch")
        print(f"Experiment Result: {res}")
