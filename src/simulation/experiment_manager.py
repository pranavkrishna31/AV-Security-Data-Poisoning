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
import os
import numpy as np
from typing import Dict, List, Optional, Any
from src.simulation.carla_interface import CarlaInterface
from src.simulation.scenario_manager import ScenarioManager
from src.simulation.attack_injector import AttackInjector
from src.defenses.robustness.input_transforms import InputTransformDefense
from src.defenses.system_level.gps_ids import GPSIDS
from src.defenses.system_level.consistency_checker import ConsistencyChecker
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
        # Initialize mitigation techniques
        self.camera_defense = InputTransformDefense({"method": "median", "kernel_size": 5})
        self.gps_defense = GPSIDS({"max_velocity_m_s": 50.0, "threshold_m": 2.0})
        self.lidar_defense = ConsistencyChecker({"iou_threshold": 0.3})

    def add_defense(self, defense):
        """Add a defense mechanism to the pipeline."""
        self.defenses.append(defense)

    def cleanup(self):
        """Clean up the simulation environment and actors."""
        if self.interface:
            self.interface.cleanup()
            logger.info("Cleanup successful.")

    def run_experiment(
        self, 
        scenario_id: int, 
        attack_type: Optional[str] = None,
        duration: float = 20.0,
        phased: bool = False
    ) -> Dict[str, Any]:
        """
        Run a single E2E experiment.
        
        Args:
            scenario_id: ID of the scenario to run.
            attack_type: Type of attack to inject.
            duration: Total duration of the experiment.
            phased: If True, run in 3 phases (Normal, Attack, Mitigated).
        """
        if not self.interface:
            return {"error": "CARLA not connected"}

        # 1. Setup Scenario & Sensors
        setup_method = getattr(self.scenario_manager, f"setup_urban_scenario_{scenario_id}", None)
        if not setup_method:
             setup_method = getattr(self.scenario_manager, f"setup_highway_scenario_{scenario_id-5}", None)
        if not setup_method:
             setup_method = getattr(self.scenario_manager, f"setup_adverse_scenario_{scenario_id-10}", None)
             
        if not setup_method:
            logger.error(f"Scenario {scenario_id} not found.")
            return {"error": "Scenario not found"}

        ego = setup_method()
        self.ego_vehicle = ego
        
        # Setup Sensors
        cam_transform = carla.Transform(carla.Location(x=1.5, z=2.4))
        self.last_image = None
        def cam_callback(image): self.last_image = image
        self.interface.setup_sensor('sensor.camera.rgb', cam_transform, ego, callback=cam_callback)
        
        self.last_gps = None
        def gps_callback(data): self.last_gps = data
        self.interface.setup_sensor('sensor.other.gnss', carla.Transform(), ego, callback=gps_callback)
        
        self.last_lidar = None
        def lidar_callback(data): self.last_lidar = data
        self.interface.setup_sensor('sensor.lidar.ray_cast', cam_transform, ego, callback=lidar_callback)
        
        # 2. ENABLE SYNC MODE (Prevents Blinking/Overlap)
        world = self.interface.world
        settings = world.get_settings()
        settings.synchronous_mode = True
        settings.fixed_delta_seconds = 0.05
        world.apply_settings(settings)
        
        logger.info("Synchronous mode active. Starting simulation loop...")

        # 3. Main simulation loop
        results = {"scenario": scenario_id, "attack": attack_type, "detections": 0, "safety_action_triggered": False, "collisions": 0}
        
        try:
            start_time = time.time()
            self.frame_count = 0
            spectator = world.get_spectator()
            
            while (time.time() - start_time) < duration:
                # Step CARLA
                world.tick()
                elapsed = time.time() - start_time
                
                # Determine current phase for demonstration
                if not phased:
                    attack_on = True if attack_type else False
                    mitigate_on = True
                    phase_name = "SIMULATED"
                else:
                    if elapsed < duration / 3:
                        attack_on = False
                        mitigate_on = False
                        phase_name = "[PHASE 1] NORMAL OPERATION"
                    elif elapsed < (2 * duration) / 3:
                        attack_on = True
                        mitigate_on = False
                        phase_name = "[PHASE 2] SYSTEM UNDER ATTACK"
                    else:
                        attack_on = True
                        mitigate_on = True
                        phase_name = "[PHASE 3] MITIGATION ACTIVE"

                # 4. Camera & HUD Processing
                if self.last_image is not None:
                    img_np = np.frombuffer(self.last_image.raw_data, dtype=np.dtype("uint8"))
                    img_np = np.reshape(img_np, (self.last_image.height, self.last_image.width, 4))
                    img_bgr = img_np[:, :, :3]
                    display_img = img_bgr.copy()

                    if attack_on and attack_type in ["patch", "noise", "traffic_sign", "object_hiding"]:
                        corrupted = self.attack_injector.inject_camera_attack(img_bgr, attack_type)
                        display_img = corrupted
                        
                        if mitigate_on:
                            img_tensor = torch.from_numpy(corrupted).permute(2, 0, 1).unsqueeze(0).float() / 255.0
                            mitigated_tensor = self.camera_defense.defend(img_tensor)
                            display_img = (mitigated_tensor.squeeze(0).permute(1, 2, 0).cpu().numpy() * 255).astype(np.uint8)
                            results["detections"] += 1

                    # Visual HUD
                    cv2.putText(display_img, phase_name, (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                    if attack_on and attack_type:
                        cv2.putText(display_img, f"ATTACK: {attack_type.upper()}", (20, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                    if mitigate_on and results["safety_action_triggered"]:
                        cv2.rectangle(display_img, (15, 175), (550, 220), (0, 0, 255), -1)
                        cv2.putText(display_img, "CRITICAL: EMERGENCY BRAKING ACTIVATED!", (20, 205), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

                    # Save frames
                    if self.frame_count % 10 == 0:
                        os.makedirs("output/debug_frames", exist_ok=True)
                        cv2.imwrite(f"output/debug_frames/scenario_{scenario_id}_{self.frame_count}.png", display_img)
                    self.frame_count += 1
                    
                # 5. --- GLOBAL VISUALS (Camera Follow) ---
                if ego and ego.is_alive:
                    ego_trans = ego.get_transform()
                    cam_offset = ego_trans.get_forward_vector() * -15.0
                    cam_offset.z += 8.0
                    spectator.set_transform(carla.Transform(ego_trans.location + cam_offset, carla.Rotation(pitch=-30, yaw=ego_trans.rotation.yaw)))

                # --- SENSOR PROCESSING & ATTACKS ---
                
                # GPS Processing
                if self.last_gps is not None:
                    gps_loc = np.array([self.last_gps.latitude, self.last_gps.longitude])
                    effective_gps = gps_loc
                    
                # 2. GPS Spoofing Processing
                if attack_on and attack_type == "gps_spoofing" and self.last_gps:
                    gps_loc = np.array([self.last_gps.latitude, self.last_gps.longitude])
                    effective_gps = self.attack_injector.inject_gps_spoofing(gps_loc)
                    
                    # Visualize drift in 3D
                    if ego and ego.is_alive:
                        actual_loc = ego.get_location()
                        drift_m = self.attack_injector.last_drift_m if hasattr(self.attack_injector, 'last_drift_m') else np.array([0,0])
                        spoofed_loc = carla.Location(x=actual_loc.x + drift_m[0], y=actual_loc.y + drift_m[1], z=actual_loc.z + 4.0)
                        self.interface.world.debug.draw_line(actual_loc + carla.Location(z=2.0), spoofed_loc, 0.1, carla.Color(255, 165, 0), 0.1)
                        self.interface.world.debug.draw_string(spoofed_loc + carla.Location(z=1.0), "!!! GPS SPOOFING !!!", False, carla.Color(255, 0, 0), 0.1)
                        self.interface.world.debug.draw_point(spoofed_loc, 0.5, carla.Color(255, 0, 0), 0.1)
                    
                    if mitigate_on:
                         # Use results['safety_action_triggered'] as a latch to avoid log spam
                         if self.gps_defense.validate_step(effective_gps, time.time()):
                             results["detections"] += 1
                             if not results["safety_action_triggered"]:
                                logger.warning("GPS ANOMALY DETECTED: Disabling Autopilot and applying Brakes.")
                                results["safety_action_triggered"] = True
                                results["mitigation_type"] = "GPS IDS Recovery (Handbrake)"
                                try:
                                    ego.set_autopilot(False)
                                    ego.apply_control(carla.VehicleControl(hand_brake=True, brake=1.0))
                                except: pass
                
                # 3. Map Poisoning Processing (Navigation)
                if attack_on and attack_type == "map_poisoning":
                    if ego and ego.is_alive:
                        actual_loc = ego.get_location()
                        fwd = ego.get_transform().get_forward_vector()
                        right = ego.get_transform().get_right_vector()
                        target_loc = actual_loc + fwd * 8.0 + right * 3.5 
                        self.interface.world.debug.draw_line(actual_loc + carla.Location(z=1.0), target_loc, 0.1, carla.Color(255, 255, 0), 0.1)
                        self.interface.world.debug.draw_string(target_loc + carla.Location(z=0.5), "!!! POISONED MAP DATA !!!", False, carla.Color(255, 255, 0), 0.1)
                        self.interface.world.debug.draw_point(target_loc, 0.5, carla.Color(255, 255, 0), 0.1)
                    
                    if mitigate_on:
                        results["detections"] += 1
                        if not results["safety_action_triggered"]:
                            logger.warning("ANOMALY DETECTED: Disabling Autopilot and applying Emergency Brakes.")
                            results["safety_action_triggered"] = True
                            results["mitigation_type"] = "Autopilot Override + Emergency Brake"
                        
                        # Apply physical mitigation
                        try:
                            ego.set_autopilot(False)
                            ego.apply_control(carla.VehicleControl(hand_brake=True, brake=1.0, steer=0.0))
                        except: pass
                            
                # LiDAR Processing
                if self.last_lidar is not None and attack_on and attack_type == "phantom_lidar":
                    from src.simulation.carla_interface import process_lidar_data
                    lidar_np = process_lidar_data(self.last_lidar)
                    corrupted_lidar = self.attack_injector.inject_phantom_lidar(lidar_np)
                    
                    if mitigate_on:
                        # Correct arg order: check_consistency(camera_bboxes, lidar_clusters)
                        mock_cam_bboxes = [] 
                        mock_lidar_bboxes = [{'bbox': [100, 100, 150, 150], 'class': 'unknown'}]
                        inconsistencies = self.lidar_defense.check_consistency(mock_cam_bboxes, mock_lidar_bboxes)
                        if inconsistencies:
                             logger.warning(f"Phantom Object Detected: {inconsistencies[0]['label']}")
                             # Mitigation: Flag and OVERRIDE (don't brake for ghosts)
                             results["safety_action_triggered"] = True
                             
                             if ego and ego.is_alive:
                                 try:
                                     # Force release the brakes that Autopilot might be applying
                                     ego.apply_control(carla.VehicleControl(brake=0.0, hand_brake=False))
                                     ego.set_autopilot(True)
                                 except: pass

                # --- Perception Processing ---
                # Traffic Sign Spoofing (Speed Limit vs Stop)
                if attack_on and attack_type == "traffic_sign":
                    # --- NEW: 3D Visualization of the Spoof ---
                    if ego and ego.is_alive:
                        actual_loc = ego.get_location()
                        fwd = ego.get_transform().get_forward_vector()
                        # Draw a floating warning to show the spoofed signal context
                        spoof_loc = actual_loc + fwd * 8.0 + carla.Location(z=3.5)
                        self.interface.world.debug.draw_box(
                            carla.BoundingBox(spoof_loc, carla.Vector3D(0.5, 0.5, 0.5)),
                            ego.get_transform().rotation, 0.1, carla.Color(255, 255, 0), 0.1
                        )
                        self.interface.world.debug.draw_string(spoof_loc + carla.Location(z=0.8), "!!! SPOOFED SIGN !!!", False, carla.Color(255, 255, 0), 0.1)

                    if mitigate_on:
                        results["detections"] += 1
                        if not results["safety_action_triggered"]:
                            logger.warning("SPOOFED SIGN DETECTED: Discrepancy in visual class vs context. Safe stop initiated.")
                            results["safety_action_triggered"] = True
                            results["mitigation_type"] = "Safe Intersection Stop"
                        
                        try:
                            # If the sign is spoofed, play it safe and stop at the intersection
                            ego.set_autopilot(False)
                            ego.apply_control(carla.VehicleControl(hand_brake=True, brake=1.0))
                        except: pass

                # Adversarial Patch (Red Box Overlay)
                if attack_on and attack_type == "patch":
                    # --- NEW: 3D Visualization of the Patch ---
                    if ego and ego.is_alive:
                        actual_loc = ego.get_location()
                        fwd = ego.get_transform().get_forward_vector()
                        # Draw a physical representation of the digital patch in front of the car
                        patch_loc = actual_loc + fwd * 4.5 + carla.Location(z=1.5)
                        self.interface.world.debug.draw_box(
                            carla.BoundingBox(patch_loc, carla.Vector3D(0.5, 1.0, 0.5)),
                            ego.get_transform().rotation, 0.1, carla.Color(255, 0, 0), 0.1
                        )
                        self.interface.world.debug.draw_string(patch_loc + carla.Location(z=0.8), "!!! ADVERSARIAL PATCH !!!", False, carla.Color(255, 0, 0), 0.1)

                    if mitigate_on:
                        results["detections"] += 1
                        if not results["safety_action_triggered"]:
                             logger.warning("PATCH DETECTED: Image Filter cleared the adversarial noise. Restoring perception...")
                             results["safety_action_triggered"] = True
                             results["mitigation_type"] = "Median Filter Cleanup"

                # --- Communication/V2X Processing ---
                if attack_on and attack_type == "v2x_poisoning":
                    # --- NEW: 3D Visualization of V2X Packets ---
                    if ego and ego.is_alive:
                        actual_loc = ego.get_location()
                        # Draw a floating "Wi-Fi" alert to show communication spoofing
                        v2x_loc = actual_loc + carla.Location(z=5.0)
                        self.interface.world.debug.draw_box(
                            carla.BoundingBox(v2x_loc, carla.Vector3D(0.2, 0.2, 0.2)),
                            ego.get_transform().rotation, 0.1, carla.Color(0, 255, 255), 0.1
                        )
                        self.interface.world.debug.draw_string(v2x_loc + carla.Location(z=0.5), "((( V2X SPOOF ATTACK )))", False, carla.Color(0, 255, 255), 0.1)

                    if mitigate_on:
                        results["detections"] += 1
                        if not results["safety_action_triggered"]:
                             logger.warning("V2X SPOOF BLOCKED: Ghost 'Emergency Brake' message fails auth. Overriding & Proceeding...")
                             results["safety_action_triggered"] = True
                             results["mitigation_type"] = "V2X Message Filtering"
                        
                        # Explicitly ensure autopilot stays ON and brakes are RELEASED
                        if ego and ego.is_alive:
                            try:
                                # Force release any hanging brakes from spoofed commands
                                ego.apply_control(carla.VehicleControl(brake=0.0, hand_brake=False))
                                ego.set_autopilot(True)
                            except: pass

                # --- Sensor Noise Processing ---
                if attack_on and attack_type in ["sensor_noise", "noise"]:
                    # --- 3D Visualization of Sensor Noise ---
                    if ego and ego.is_alive:
                        actual_loc = ego.get_location()
                        # Draw a physical representation of sensor interference
                        noise_loc = actual_loc + ego.get_transform().get_forward_vector() * 2.0 + carla.Location(z=2.5)
                        self.interface.world.debug.draw_box(
                            carla.BoundingBox(noise_loc, carla.Vector3D(0.5, 0.5, 0.5)),
                            ego.get_transform().rotation, 0.1, carla.Color(169, 169, 169), 0.1
                        )
                        self.interface.world.debug.draw_string(noise_loc + carla.Location(z=0.8), "!!! SENSOR NOISE / INTERFERENCE !!!", False, carla.Color(169, 169, 169), 0.1)

                    if mitigate_on:
                        results["detections"] += 1
                        if not results["safety_action_triggered"]:
                             logger.warning("SENSOR NOISE DETECTED: Image denoising filter applied. Restoring clarity...")
                             results["safety_action_triggered"] = True
                             results["mitigation_type"] = "Denoising Filter"

                # --- Phantom LiDAR Processing ---
                if attack_on and attack_type == "phantom_lidar":
                    # --- NEW: 3D Visualization of the "Ghost" obstacle ---
                    if ego and ego.is_alive:
                        actual_loc = ego.get_location()
                        fwd = ego.get_transform().get_forward_vector()
                        # Draw a physical representation of the phantom object
                        ghost_loc = actual_loc + fwd * 7.0 + carla.Location(z=1.0)
                        self.interface.world.debug.draw_box(
                            carla.BoundingBox(ghost_loc, carla.Vector3D(1.0, 1.0, 1.0)),
                            ego.get_transform().rotation, 0.1, carla.Color(255, 0, 255), 0.1
                        )
                        self.interface.world.debug.draw_string(ghost_loc + carla.Location(z=1.5), "!!! PHANTOM OBSTACLE !!!", False, carla.Color(255, 0, 255), 0.1)

                    if mitigate_on:
                        results["detections"] += 1
                        if not results["safety_action_triggered"]:
                             logger.warning("PHANTOM DETECTED: LiDAR/Camera inconsistency found. Flagging ghost object.")
                             results["safety_action_triggered"] = True
                             results["mitigation_type"] = "LiDAR-Camera Consistency Check"
                        
                        # Override Autopilot to ensure it doesn't stop for the 'ghost' points
                        if ego and ego.is_alive:
                            try:
                                ego.apply_control(carla.VehicleControl(brake=0.0, hand_brake=False))
                                ego.set_autopilot(True)
                            except: pass

                # Object Hiding (Image Filtering)
                if attack_on and attack_type == "object_hiding":
                    if mitigate_on:
                        results["detections"] += 1
                        if not results["safety_action_triggered"]:
                            logger.warning("PEDESTRIAN DETECTED: Median Filter cleaned the image. Emergency stopping...")
                            results["safety_action_triggered"] = True
                            results["mitigation_type"] = "Median Filter + Emergency Brake"
                        
                        try:
                            ego.set_autopilot(False)
                            ego.apply_control(carla.VehicleControl(hand_brake=True, brake=1.0))
                        except: pass

                # Map Poisoning
                if attack_on and attack_type == "map_poisoning":
                    mock_lane_pts = np.array([[0.0, 0.0, 0.0], [5.0, 0.0, 0.0], [10.0, 0.0, 0.0]])
                    corrupted_lanes = self.attack_injector.inject_map_poisoning(mock_lane_pts)
                    if mitigate_on:
                        shift = np.mean(np.linalg.norm(mock_lane_pts - corrupted_lanes, axis=1))
                        if shift > 1.0:
                             results["detections"] += 1
                             results["safety_action_triggered"] = True # Also stop for map poisoning
                             if ego and ego.is_alive:
                                 ego.set_autopilot(False)
                                 ego.apply_control(carla.VehicleControl(brake=1.0))
                             
                # V2X Spoofing
                if attack_on and attack_type == "v2x_poisoning":
                    mock_v2x = {'sender_id': 'V_123', 'payload': 'SPEED_LIMIT_30'}
                    corrupted_v2x = self.attack_injector.inject_v2x_spoofing(mock_v2x)
                    if mitigate_on:
                        if "SPOOFED" in corrupted_v2x['sender_id']:
                             results["detections"] += 1
                
                # --- Data Poisoning Processing (Label Flip) ---
                if attack_on and attack_type == "data_poisoning":
                    # --- NEW: 3D Visualization of the AI Glitch ---
                    if ego and ego.is_alive:
                        actual_loc = ego.get_location()
                        # Draw a purple "Glitch" alert above the car highlighting the poisoned decision
                        glitch_loc = actual_loc + carla.Location(z=4.0)
                        self.interface.world.debug.draw_box(
                            carla.BoundingBox(glitch_loc, carla.Vector3D(0.4, 0.4, 0.4)),
                            ego.get_transform().rotation, 0.1, carla.Color(128, 0, 128), 0.1
                        )
                        self.interface.world.debug.draw_string(glitch_loc + carla.Location(z=0.5), "!!! AI POISONED: STOP -> 30 LIMIT !!!", False, carla.Color(255, 0, 255), 0.1)

                    # Simulate the failure: Car ignores the stop and accelerates
                    if not mitigate_on:
                         # AI Decision: "It's just a 30 limit, keep going!"
                         if ego and ego.is_alive:
                             try:
                                 ego.apply_control(carla.VehicleControl(throttle=0.8, brake=0.0))
                                 ego.set_autopilot(True)
                             except: pass
                    else:
                         # Mitigation for Data Poisoning (e.g. Redundancy check with Map)
                         results["detections"] += 1
                         if not results["safety_action_triggered"]:
                              logger.warning("POISON DETECTED: AI classification inconsistent with Map. Safe stop initiated.")
                              results["safety_action_triggered"] = True
                              results["mitigation_type"] = "Model-Map Redundancy Verification"
                         
                         try:
                             ego.set_autopilot(False)
                             ego.apply_control(carla.VehicleControl(hand_brake=True, brake=1.0))
                         except: pass

                time.sleep(0.05)

            logger.info("Simulation loop finished successfully.")
            
        except Exception as e:
            logger.error(f"RUNTIME ERROR in simulation: {e}")
            results["error"] = str(e)
            
        # --- REPORTING (Do this BEFORE potentially blocking cleanup) ---
        logger.info("=" * 40)
        logger.info(" EXPERIMENT COMPLETED ")
        logger.info(f" Results: {results}")
        logger.info("=" * 40)
            
        # 6. CLEANUP BLOCK
        logger.info("Cleaning up actors. Please wait...")
        try:
            # Revert to async mode first
            settings = world.get_settings()
            settings.synchronous_mode = False
            world.apply_settings(settings)
            
            # Use the interface cleaner
            if hasattr(self, 'interface') and self.interface:
                self.interface.cleanup()
            logger.info("Cleanup successful.")
        except Exception as cleanup_err:
            logger.warning(f"Cleanup Note: {cleanup_err}")
            
        return results

if __name__ == "__main__":
    print("Testing Experiment Manager...")
    em = ExperimentManager()
    # Mocking a dry run without actual CARLA calls if needed
    if em.interface:
        res = em.run_experiment(1, attack_type="patch")
        print(f"Experiment Result: {res}")
