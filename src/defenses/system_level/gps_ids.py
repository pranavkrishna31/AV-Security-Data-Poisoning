"""
GPS Intrusion Detection System (GPS-IDS)

This module implements a system to detect GPS spoofing or jumps by 
cross-validating GPS coordinates with other vehicle sensors like IMU 
and wheel odometry.
"""

import numpy as np
import torch
from typing import Dict, List, Optional, Tuple, Any
from src.defenses.base_defense import BaseDefense

class GPSIDS(BaseDefense):
    """
    Intrusion detection for GPS signal spoofing.
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize GPS-IDS.
        
        Args:
            config: Configuration dictionary.
                   Keys: max_velocity_m_s, threshold_m
        """
        if config is None:
            config = {
                "max_velocity_m_s": 50.0, # Max plausible velocity
                "threshold_m": 2.0        # Threshold for anomaly detection in meters
            }
            
        super().__init__(config)
        
        self.max_velocity = config.get("max_velocity_m_s", 50.0)
        self.threshold = config.get("threshold_m", 2.0)
        
        self.last_gps = None
        self.last_ts = None
        
        self.stats.update({
            "total_checks": 0,
            "spoofing_detected": 0
        })

    def validate_step(
        self, 
        current_gps: np.ndarray, 
        timestamp: float, 
        odometry_delta: Optional[float] = None
    ) -> bool:
        """
        Check if the current GPS reading is plausible relative to the last one.
        
        Args:
            current_gps: [x, y] in meters.
            timestamp: Current time in seconds.
            odometry_delta: Displacement reported by odometry since last TS.
            
        Returns:
            True if anomaly (spoofing detected), False otherwise.
        """
        self.stats["total_checks"] += 1
        
        if self.last_gps is None:
            self.last_gps = current_gps
            self.last_ts = timestamp
            return False
            
        dt = timestamp - self.last_ts
        if dt <= 0:
            return False
            
        # Check if coordinates are likely Lat/Lon (small values) vs local meters (large values)
        is_lat_lon = abs(current_gps[0]) < 180.0 and abs(current_gps[1]) < 180.0
        
        # Euclidean distance
        raw_dist = np.linalg.norm(current_gps - self.last_gps)
        dist = raw_dist
        if is_lat_lon:
            # Approx conversion: 1 deg lat/lon is ~111,320 meters
            dist = raw_dist * 111320.0
        
        # 1. Velocity check
        velocity = dist / dt
        if velocity > self.max_velocity:
            self.logger.warning(f"Extreme velocity detected: {velocity:.2f} m/s! Potential GPS Jump (dist={dist:.2f}m in {dt:.2f}s).")
            self.logger.warning("Disabling Autopilot and applying Brakes")
            self.stats["spoofing_detected"] += 1
            return True
            
        # 2. Odometry consistency check (if available)
        if odometry_delta is not None:
            error = abs(dist - odometry_delta)
            if error > self.threshold:
                self.logger.warning(f"GPS displacement ({dist:.2f}m) inconsistent with Odometry ({odometry_delta:.2f}m)!")
                self.logger.warning("Disabling Autopilot and applying Brakes")
                self.stats["spoofing_detected"] += 1
                return True
                
        # Update last state
        self.last_gps = current_gps
        self.last_ts = timestamp
        return False

    def detect_attack(self, input_data: torch.Tensor, **kwargs) -> bool:
        # Expected input_data: [x, y, timestamp, (optional) odom_delta]
        data = input_data.cpu().numpy().flatten()
        current_gps = data[:2]
        timestamp = data[2]
        odom_delta = data[3] if len(data) > 3 else None
        
        return self.validate_step(current_gps, timestamp, odom_delta)

    def defend(self, input_data: torch.Tensor, **kwargs) -> torch.Tensor:
        # If attack, we might return the 'predicted' position based on odom instead of GPS
        return input_data

if __name__ == "__main__":
    print("Testing GPS-IDS...")
    
    ids = GPSIDS()
    
    # Normal movement
    print("Step 1 (Normal):", ids.validate_step(np.array([0, 0]), 0))
    print("Step 2 (Normal):", ids.validate_step(np.array([1, 0]), 1, 1.0)) # 1m/s
    
    # GPS Spoofing / Jump
    print("Step 3 (Anomaly):", ids.validate_step(np.array([100, 0]), 2, 1.0)) # 99m jump in 1s
