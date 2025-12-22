"""
Unit tests for Attack and Defense components.
"""

import unittest
import torch
import numpy as np
from src.defenses.detection.anomaly_detector import AnomalyDetector
from src.simulation.attack_injector import AttackInjector
from src.defenses.robustness.input_transforms import InputTransformDefense

class TestAttacks(unittest.TestCase):
    def setUp(self):
        self.injector = AttackInjector()
        
    def test_patch_injection(self):
        img = np.zeros((100, 100, 3), dtype=np.uint8)
        patched = self.injector.inject_camera_attack(img, "patch")
        self.assertTrue(np.sum(patched) > 0)
        self.assertEqual(patched.shape, img.shape)

    def test_gps_spoofing(self):
        loc = np.array([0, 0, 0])
        spoofed = self.injector.inject_gps_spoofing(loc, drift=10.0)
        dist = np.linalg.norm(spoofed - loc)
        self.assertTrue(dist > 0)

class TestDefenses(unittest.TestCase):
    def test_anomaly_detector(self):
        detector = AnomalyDetector(config={"method": "statistical"})
        # Clean data
        clean = np.random.randn(10, 20)
        detector.fit(clean)
        
        # Normal sample
        sample = torch.randn(1, 20).cpu()
        is_attack = detector.detect_attack(sample)
        self.assertIsInstance(is_attack, (bool, np.bool_))

    def test_input_transforms(self):
        img = torch.rand(1, 3, 32, 32)
        defense = InputTransformDefense({"method": "bit_reduction", "bit_depth": 3})
        cleansed = defense.defend(img)
        self.assertEqual(cleansed.shape, img.shape)
        # Check quantization
        unique_vals = len(torch.unique(cleansed))
        self.assertTrue(unique_vals <= 2**3 * 3) # Max 8 levels per channel

if __name__ == "__main__":
    unittest.main()
