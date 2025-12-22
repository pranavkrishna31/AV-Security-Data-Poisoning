"""
Test Script for Phase 2 Attacks

This script verifies the implementation of various attack vectors 
by running them on synthetic data.

Author: AV-Security-Data-Poisoning Team
Date: 2025-01-05
"""

import torch
import numpy as np
from src.attacks.data_poisoning.label_flip_attack import LabelFlipAttack
from src.attacks.data_poisoning.backdoor_trigger import BackdoorTrigger
from src.attacks.localization.gps_spoofing import GPSSpoofing
from src.attacks.communication.v2x_poisoning import V2XPoisoning
from src.attacks.attack_manager import AttackManager


def test_label_flip():
    print("\n--- Testing Label Flip Attack ---")
    labels = torch.tensor([1, 2, 3, 4, 1, 2, 3, 4])
    config = {
        "poison_rate": 0.5,
        "mode": "targeted",
        "source_class": 1,
        "target_class": 0,
        "num_classes": 5
    }
    attack = LabelFlipAttack(config)
    poisoned_labels = attack.generate(None, labels)
    
    print(f"Original labels: {labels.tolist()}")
    print(f"Poisoned labels: {poisoned_labels.tolist()}")
    print(f"Stats: {attack.get_stats()}")


def test_backdoor():
    print("\n--- Testing Backdoor Trigger Attack ---")
    images = torch.zeros((2, 3, 32, 32))
    labels = torch.tensor([1, 2])
    config = {
        "trigger_type": "square",
        "trigger_size": 4,
        "poison_rate": 1.0,
        "target_class": 0
    }
    attack = BackdoorTrigger(config)
    poisoned_images, poisoned_labels = attack.generate(images, labels)
    
    print(f"Original labels: {labels.tolist()}")
    print(f"Poisoned labels: {poisoned_labels.tolist()}")
    # Check if trigger was added (non-zero pixels)
    trigger_sum = torch.sum(poisoned_images[0]).item()
    print(f"Trigger pixel sum: {trigger_sum:.2f}")


def test_gps_spoofing():
    print("\n--- Testing GPS Spoofing ---")
    lat, lon = 52.5200, 13.4050  # Berlin
    config = {"mode": "offset", "offset_lat": 0.001, "offset_lon": 0.001}
    attack = GPSSpoofing(config)
    s_lat, s_lon = attack.generate(lat, lon)
    
    error = attack.evaluate_success((lat, lon), (s_lat, s_lon))
    print(f"Original: {lat:.4f}, {lon:.4f}")
    print(f"Spoofed:  {s_lat:.4f}, {s_lon:.4f}")
    print(f"Localization Error: {error:.2f} meters")


def test_v2x_poisoning():
    print("\n--- Testing V2X Poisoning ---")
    msg = {"vehicle_id": "AV_01", "latitude": 52.5200, "longitude": 13.4050, "speed": 20.0}
    config = {"attack_mode": "false_position", "position_error": 10.0}
    attack = V2XPoisoning(config)
    p_msg = attack.generate(msg)
    
    print(f"Original: {msg}")
    print(f"Poisoned: {p_msg}")


def test_attack_manager():
    print("\n--- Testing Attack Manager ---")
    manager = AttackManager()
    manager.register_attack("my_gps_attack", {"type": "gps_spoofing", "mode": "noise", "noise_std": 0.01})
    
    lat, lon = 52.5200, 13.4050
    s_lat, s_lon = manager.execute_attack("my_gps_attack", lat, lon)
    print(f"Manager executed GPS noise attack: {s_lat:.4f}, {s_lon:.4f}")


if __name__ == "__main__":
    test_label_flip()
    test_backdoor()
    test_gps_spoofing()
    test_v2x_poisoning()
    test_attack_manager()
    print("\n✅ All Phase 2 attack tests complete!")
