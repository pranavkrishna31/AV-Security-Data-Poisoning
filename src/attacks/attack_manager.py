"""
Attack Manager Implementation

This module provides a unified interface for managing and executing 
various attacks within the AV-Security framework.

Author: AV-Security-Data-Poisoning Team
Date: 2025-01-05
"""

import yaml
from typing import Any, Dict, Optional, List, Type
from src.attacks.base_attack import BaseAttack
from src.utils.logger import get_logger

logger = get_logger(__name__)


class AttackManager:
    """
    Unified manager for all attack types.
    
    Allows for easy configuration and execution of multiple attacks 
    from a single interface.
    """

    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize Attack Manager.

        Args:
            config_path: Path to a YAML configuration file
        """
        self.attacks: Dict[str, BaseAttack] = {}
        if config_path:
            self.load_config(config_path)

    def load_config(self, config_path: str):
        """
        Load attack configurations from a YAML file.
        """
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
            
        for attack_name, attack_config in config.get('attacks', {}).items():
            self.register_attack(attack_name, attack_config)

    def register_attack(self, name: str, config: Dict[str, Any]):
        """
        Instantiate and register an attack.
        """
        attack_type = config.get('type')
        
        # Mapping of type strings to classes
        from src.attacks.data_poisoning.label_flip_attack import LabelFlipAttack
        from src.attacks.data_poisoning.backdoor_trigger import BackdoorTrigger
        from src.attacks.perception.adversarial_patch import AdversarialPatch
        from src.attacks.localization.gps_spoofing import GPSSpoofing
        
        type_map = {
            'label_flip': LabelFlipAttack,
            'backdoor': BackdoorTrigger,
            'adversarial_patch': AdversarialPatch,
            'gps_spoofing': GPSSpoofing
        }
        
        if attack_type in type_map:
            self.attacks[name] = type_map[attack_type](config)
            logger.info(f"Registered attack: {name} ({attack_type})")
        else:
            logger.error(f"Unknown attack type: {attack_type}")

    def get_attack(self, name: str) -> Optional[BaseAttack]:
        """
        Retrieve a registered attack by name.
        """
        return self.attacks.get(name)

    def execute_attack(self, name: str, *args, **kwargs) -> Any:
        """
        Execute a specific attack.
        """
        attack = self.get_attack(name)
        if attack:
            return attack.generate(*args, **kwargs)
        else:
            logger.error(f"Attack {name} not found.")
            return None
