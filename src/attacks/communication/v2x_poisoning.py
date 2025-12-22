"""
V2X Communication Poisoning Attack Implementation

This module implements attacks on Vehicle-to-Everything (V2X) communication,
simulating the injection of false or corrupted safety messages.

Author: AV-Security-Data-Poisoning Team
Date: 2025-01-05
"""

import json
from typing import Any, Dict, Optional, Tuple, Union, List
from src.attacks.base_attack import BaseAttack
from src.utils.logger import get_logger

logger = get_logger(__name__)


class V2XPoisoning(BaseAttack):
    """
    V2X Communication Poisoning Attack.
    
    Manipulates Basic Safety Messages (BSM) or Cooperative Awareness 
    Messages (CAM) to create phantom vehicles or hide real ones in 
    the network.
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize V2X Poisoning Attack.

        Args:
            config: Dictionary containing:
                - attack_mode (str): 'false_position', 'ghost_vehicle', 'message_delay'
                - position_error (float): Error to inject in meters
                - delay_ms (int): Message delay in milliseconds
        """
        super().__init__(config)
        self.mode = config.get("attack_mode", "false_position")
        self.pos_error = config.get("position_error", 5.0)
        self.delay = config.get("delay_ms", 500)

    def generate(
        self, 
        message: Dict[str, Any], 
        **kwargs
    ) -> Dict[str, Any]:
        """
        Poison a V2X message.
        
        Args:
            message: Original BSM/CAM message as a dictionary
            
        Returns:
            Poisoned message
        """
        poisoned_msg = message.copy()
        
        if self.mode == "false_position":
            # Inject error into latitude/longitude
            # 1 meter ~ 0.000009 degrees
            poisoned_msg['latitude'] += (self.pos_error / 111111.0)
            poisoned_msg['longitude'] += (self.pos_error / (111111.0 * 0.7)) # Approx for mid-lat
            
        elif self.mode == "ghost_vehicle":
            # Create a completely new message for a vehicle that doesn't exist
            poisoned_msg['vehicle_id'] = "GHOST_99"
            poisoned_msg['speed'] = 25.0
            
        self.update_stats(total_samples=1, poisoned_samples=1)
        
        return poisoned_msg

    def evaluate_success(self, original: Dict[str, Any], poisoned: Dict[str, Any]) -> float:
        """
        Measure the discrepancy injected.
        """
        if self.mode == "false_position":
            return self.pos_error
        return 1.0
