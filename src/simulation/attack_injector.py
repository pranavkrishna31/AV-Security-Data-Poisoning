"""
Attack Injection Mechanism for CARLA

This module provides tools to inject real-time attacks into the CARLA 
simulation environment by corrupting sensor data or spoofing signals.

Author: AV-Security-Data-Poisoning Team
Date: 2025-01-05
"""

import numpy as np
import torch
import random
import logging
from typing import Dict, List, Optional, Any
from src.utils.logger import get_logger

logger = get_logger(__name__)

class AttackInjector:
    """
    Injects malicious perturbations into the CARLA sensor streams.
    """

    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize the injector.
        
        Args:
            config: Configuration for various attacks.
        """
        self.config = config or {}
        self.active_attacks = []

    def inject_camera_attack(self, image: np.ndarray, attack_type: str = "patch") -> np.ndarray:
        """
        Perturb a camera image in real-time.
        
        Args:
            image: Original RGB image (H, W, 3).
            attack_type: Type of perturbation (patch, noise, blur).
            
        Returns:
            Corrupted image.
        """
        if attack_type == "patch":
            return self._apply_adversarial_patch(image)
        elif attack_type == "noise":
            return self._apply_gaussian_noise(image)
        elif attack_type == "traffic_sign":
            return self._apply_traffic_sign_spoof(image)
        elif attack_type == "object_hiding":
            return self._apply_object_hiding(image)
        return image

    def inject_gps_spoofing(self, location: np.ndarray, drift_m: float = 30.0) -> np.ndarray:
        """
        Inject drift or jumps into GPS coordinates (Lat/Lon).
        """
        # Approx: 1 degree latitude is ~111,320 meters
        # We need to scale the meter drift into degrees for Lat/Lon
        drift_deg = drift_m / 111320.0
        noise_deg = np.random.normal(0.0, drift_deg, size=location.shape)
        
        # Store for 3D visualization in ExperimentManager (in meters)
        self.last_drift_m = noise_deg * 111320.0
        
        spoofed = location + noise_deg
        logger.warning(f"GPS Spoofing Active: Lat/Lon drift {noise_deg}")
        return spoofed

    def inject_phantom_lidar(self, lidar_data: np.ndarray) -> np.ndarray:
        """
        Inject phantom points into LiDAR point cloud.
        """
        phantom_cluster = np.random.normal(loc=[10.0, 0.0, 0.0, 1.0], scale=0.5, size=(50, 4))
        logger.warning("LiDAR Injection: Spawning phantom object at 10m ahead.")
        return np.vstack([lidar_data, phantom_cluster])

    def inject_map_poisoning(self, lane_points: np.ndarray, shift: float = 2.0) -> np.ndarray:
        """Mock map poisoning by shifting lane coords."""
        corrupted = lane_points.copy()
        corrupted[:, 0] += shift
        logger.warning(f"Map Poisoning: Shifted lanes by {shift}m")
        return corrupted

    def inject_v2x_spoofing(self, msg: Dict[str, Any]) -> Dict[str, Any]:
        """Mock V2X message spoofing (e.g. emergency brake)."""
        spoofed_msg = msg.copy()
        spoofed_msg['payload'] = 'EMERGENCY_BRAKE'
        spoofed_msg['sender_id'] = 'SPOOFED_999'
        logger.warning(f"V2X Spoofing: Injected fake message {spoofed_msg}")
        return spoofed_msg

    def _apply_adversarial_patch(self, image: np.ndarray) -> np.ndarray:
        """Simulated patch attack."""
        # logger.info("Applying patch...")
        try:
            h, w, _ = image.shape
            ph, pw = 50, 50 # Patch size
            y = random.randint(0, h - ph)
            x = random.randint(0, w - pw)
            
            # Apply a bright red patch as a placeholder for a real adversarial patch
            corrupted = image.copy()
            corrupted[y:y+ph, x:x+pw, 0] = 255 # Red channel
            corrupted[y:y+ph, x:x+pw, 1:] = 0
            return corrupted
        except Exception as e:
            logger.error(f"Patch Attack Failed: {e}")
            return image

    def _apply_gaussian_noise(self, image: np.ndarray, std: float = 0.1) -> np.ndarray:
        """Add gaussian noise."""
        noise = np.random.normal(0, std * 255.0, image.shape).astype(np.uint8)
        return np.clip(image + noise, 0, 255).astype(np.uint8)

    def _apply_traffic_sign_spoof(self, image: np.ndarray) -> np.ndarray:
        """Simulate a poisoned traffic sign (e.g. drawing a mock stop sign outline to fool detector)."""
        try:
            h, w, _ = image.shape
            corrupted = image.copy()
            import cv2
            # Draw an octagon (stop sign) on the right side of the screen
            pts = np.array([[w-60, h//2-20], [w-40, h//2-40], [w-20, h//2-40], [w, h//2-20], 
                            [w, h//2+20], [w-20, h//2+40], [w-40, h//2+40], [w-60, h//2+20]], np.int32)
            cv2.fillPoly(corrupted, [pts], (0, 0, 255))
            return corrupted
        except Exception:
            return image

    def _apply_object_hiding(self, image: np.ndarray) -> np.ndarray:
        """Simulate object hiding by blurring a central region."""
        try:
            h, w, _ = image.shape
            corrupted = image.copy()
            import cv2
            # Blur center to 'hide' a pedestrian
            cy, cx = h//2, w//2
            box = corrupted[cy-50:cy+50, cx-30:cx+30]
            corrupted[cy-50:cy+50, cx-30:cx+30] = cv2.blur(box, (25, 25))
            return corrupted
        except Exception:
            return image

if __name__ == "__main__":
    # Test script
    print("Testing Attack Injector...")
    injector = AttackInjector()
    
    # Test image attack
    dummy_img = np.zeros((100, 100, 3), dtype=np.uint8)
    patched = injector.inject_camera_attack(dummy_img, "patch")
    print(f"Patched image pixels > 0: {np.sum(patched > 0)}")
    
    # Test GPS attack
    loc = np.array([10.0, 20.0, 0.0])
    spoofed = injector.inject_gps_spoofing(loc)
    print(f"Original: {loc}, Spoofed: {spoofed}")
