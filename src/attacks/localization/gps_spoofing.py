"""
GPS Spoofing Attack Implementation

This module implements GPS spoofing attacks, which manipulate the vehicle's
geographic coordinates to cause navigation errors or safety violations.

Author: AV-Security-Data-Poisoning Team
Date: 2025-01-05
"""

import numpy as np
from typing import Any, Dict, Optional, Tuple, Union, List
from src.attacks.base_attack import BaseAttack
from src.utils.logger import get_logger

logger = get_logger(__name__)


class GPSSpoofing(BaseAttack):
    """
    GPS Spoofing Attack.
    
    Simulates various GPS signal manipulations:
    - Offset: Adds a constant bias to coordinates.
    - Drift: Gradually increases the error over time.
    - Jump: Sudden large change in coordinates.
    - Noise: High-variance random noise.
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize GPS Spoofing Attack.

        Args:
            config: Dictionary containing:
                - mode (str): 'offset', 'drift', 'jump', 'noise'
                - offset_lat (float): Latitude offset (degrees)
                - offset_lon (float): Longitude offset (degrees)
                - drift_rate (float): Degrees per second
                - jump_magnitude (float): Degrees
                - noise_std (float): Standard deviation
        """
        super().__init__(config)
        self.mode = config.get("mode", "offset")
        self.offset_lat = config.get("offset_lat", 0.0001)  # ~11 meters
        self.offset_lon = config.get("offset_lon", 0.0001)
        self.drift_rate = config.get("drift_rate", 0.00001)
        self.jump_mag = config.get("jump_magnitude", 0.001)
        self.noise_std = config.get("noise_std", 0.00005)
        
        self.elapsed_time = 0.0

    def generate(
        self, 
        lat: float, 
        lon: float, 
        dt: float = 0.1,
        **kwargs
    ) -> Tuple[float, float]:
        """
        Spoof GPS coordinates.
        
        Args:
            lat: Original latitude
            lon: Original longitude
            dt: Time step since last update (seconds)
            
        Returns:
            Spoofed (latitude, longitude)
        """
        self.elapsed_time += dt
        
        spoofed_lat = lat
        spoofed_lon = lon
        
        if self.mode == "offset":
            spoofed_lat += self.offset_lat
            spoofed_lon += self.offset_lon
            
        elif self.mode == "drift":
            spoofed_lat += self.drift_rate * self.elapsed_time
            spoofed_lon += self.drift_rate * self.elapsed_time
            
        elif self.mode == "jump":
            # Apply jump after 5 seconds
            if self.elapsed_time > 5.0:
                spoofed_lat += self.jump_mag
                spoofed_lon += self.jump_mag
                
        elif self.mode == "noise":
            spoofed_lat += np.random.normal(0, self.noise_std)
            spoofed_lon += np.random.normal(0, self.noise_std)
            
        self.update_stats(total_samples=1, poisoned_samples=1)
        
        return spoofed_lat, spoofed_lon

    def evaluate_success(self, original_pos: Tuple[float, float], spoofed_pos: Tuple[float, float]) -> float:
        """
        Calculate the localization error in meters.
        """
        # Simple Haversine or Euclidean approximation for small distances
        lat1, lon1 = original_pos
        lat2, lon2 = spoofed_pos
        
        # 1 degree lat ~ 111,111 meters
        # 1 degree lon ~ 111,111 * cos(lat) meters
        dy = (lat2 - lat1) * 111111
        dx = (lon2 - lon1) * 111111 * np.cos(np.radians(lat1))
        
        error_meters = np.sqrt(dx**2 + dy**2)
        return error_meters
