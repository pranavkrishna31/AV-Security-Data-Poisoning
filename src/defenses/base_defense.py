"""
Base Defense Class

This module provides the abstract base class for all defenses in the framework.
All defense implementations must inherit from BaseDefense and implement required methods.

Author: AV-Security-Data-Poisoning Team
Date: 2025-01-05
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, Tuple, List
import logging
import torch
import numpy as np
from pathlib import Path
import yaml
import json
import time


class BaseDefense(ABC):
    """
    Abstract base class for all defenses.

    This class defines the interface that all defense implementations must follow.
    It provides common functionality for configuration, logging, detection, and overhead measurement.

    Attributes:
        config (Dict[str, Any]): Defense configuration parameters
        defense_type (str): Type/name of the defense
        logger (logging.Logger): Logger instance for this defense

    Example:
        >>> from src.defenses.detection import AnomalyDetector
        >>> defense = AnomalyDetector(config={"threshold": 0.95})
        >>> is_attacked = defense.detect_attack(suspicious_data)
        >>> clean_data = defense.defend(suspicious_data)
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the defense with configuration.

        Args:
            config: Dictionary containing defense parameters
                   Common keys: threshold, detection_method, etc.
        """
        self.config = config
        self.defense_type = self.__class__.__name__
        self.logger = self._setup_logger()

        # Defense statistics
        self.stats = {
            "total_inputs": 0,
            "attacks_detected": 0,
            "false_positives": 0,
            "false_negatives": 0,
            "total_latency_ms": 0.0,
            "avg_latency_ms": 0.0
        }

        # Performance metrics
        self.overhead_stats = {
            "total_time_ms": 0.0,
            "num_inferences": 0,
            "avg_overhead_ms": 0.0
        }

        self.logger.info(f"Initialized {self.defense_type} with config: {config}")

    @abstractmethod
    def defend(self, input_data: torch.Tensor, **kwargs) -> torch.Tensor:
        """
        Apply defense mechanism to input data.

        This is the main method that implements the defense logic,
        either by transforming the input or by filtering/rejecting it.

        Args:
            input_data: Potentially attacked input data
            **kwargs: Additional defense-specific parameters

        Returns:
            Defended/cleaned data with same shape as input

        Raises:
            NotImplementedError: If not implemented by subclass
        """
        raise NotImplementedError(
            f"{self.defense_type}.defend() must be implemented"
        )

    @abstractmethod
    def detect_attack(
        self,
        input_data: torch.Tensor,
        **kwargs
    ) -> bool:
        """
        Detect if input data contains an attack.

        Args:
            input_data: Input data to check for attacks
            **kwargs: Additional detection parameters

        Returns:
            True if attack detected, False otherwise

        Raises:
            NotImplementedError: If not implemented by subclass
        """
        raise NotImplementedError(
            f"{self.defense_type}.detect_attack() must be implemented"
        )

    def detect_batch(
        self,
        input_batch: torch.Tensor,
        **kwargs
    ) -> List[bool]:
        """
        Detect attacks in a batch of inputs.

        Args:
            input_batch: Batch of input data
            **kwargs: Additional detection parameters

        Returns:
            List of boolean values, True if attack detected in sample
        """
        results = []
        for i in range(input_batch.shape[0]):
            is_attack = self.detect_attack(input_batch[i:i+1], **kwargs)
            results.append(is_attack)
        return results

    def measure_overhead(
        self,
        input_data: torch.Tensor,
        num_iterations: int = 100
    ) -> Dict[str, float]:
        """
        Measure computational overhead of defense.

        Args:
            input_data: Sample input data
            num_iterations: Number of iterations for averaging

        Returns:
            Dictionary with overhead metrics (latency_ms, throughput_fps)
        """
        self.logger.info(f"Measuring overhead with {num_iterations} iterations")

        # Warmup
        for _ in range(10):
            _ = self.defend(input_data)

        # Measure
        start_time = time.time()
        for _ in range(num_iterations):
            _ = self.defend(input_data)
        end_time = time.time()

        total_time_s = end_time - start_time
        avg_latency_ms = (total_time_s / num_iterations) * 1000
        throughput_fps = num_iterations / total_time_s

        overhead = {
            "avg_latency_ms": avg_latency_ms,
            "throughput_fps": throughput_fps,
            "total_time_s": total_time_s,
            "num_iterations": num_iterations
        }

        self.logger.info(
            f"Overhead: {avg_latency_ms:.2f} ms/sample, "
            f"{throughput_fps:.2f} FPS"
        )

        return overhead

    def evaluate_detection(
        self,
        clean_data: torch.Tensor,
        attacked_data: torch.Tensor
    ) -> Dict[str, float]:
        """
        Evaluate detection performance (DR, FPR, etc.).

        Args:
            clean_data: Clean data (should not trigger detection)
            attacked_data: Attacked data (should trigger detection)

        Returns:
            Dictionary with metrics: DR, FPR, precision, recall, F1
        """
        # Detect on clean data (should be False)
        clean_results = self.detect_batch(clean_data)
        false_positives = sum(clean_results)
        true_negatives = len(clean_results) - false_positives

        # Detect on attacked data (should be True)
        attack_results = self.detect_batch(attacked_data)
        true_positives = sum(attack_results)
        false_negatives = len(attack_results) - true_positives

        # Calculate metrics
        detection_rate = true_positives / len(attack_results) if len(attack_results) > 0 else 0.0
        false_positive_rate = false_positives / len(clean_results) if len(clean_results) > 0 else 0.0
        precision = true_positives / (true_positives + false_positives) if (true_positives + false_positives) > 0 else 0.0
        recall = detection_rate
        f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0

        metrics = {
            "detection_rate": detection_rate,
            "false_positive_rate": false_positive_rate,
            "precision": precision,
            "recall": recall,
            "f1_score": f1_score,
            "true_positives": true_positives,
            "false_positives": false_positives,
            "true_negatives": true_negatives,
            "false_negatives": false_negatives
        }

        self.logger.info(
            f"Detection Metrics - DR: {detection_rate:.2%}, "
            f"FPR: {false_positive_rate:.2%}, F1: {f1_score:.3f}"
        )

        return metrics

    def save_defense_config(self, filepath: str) -> None:
        """
        Save defense configuration for reproducibility.

        Args:
            filepath: Path to save configuration (YAML or JSON)
        """
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)

        if filepath.suffix == ".yaml" or filepath.suffix == ".yml":
            with open(filepath, 'w') as f:
                yaml.dump(self.config, f, default_flow_style=False)
        elif filepath.suffix == ".json":
            with open(filepath, 'w') as f:
                json.dump(self.config, f, indent=2)
        else:
            raise ValueError(f"Unsupported file format: {filepath.suffix}")

        self.logger.info(f"Saved defense config to {filepath}")

    def load_defense_config(self, filepath: str) -> Dict[str, Any]:
        """
        Load defense configuration from file.

        Args:
            filepath: Path to configuration file (YAML or JSON)

        Returns:
            Configuration dictionary
        """
        filepath = Path(filepath)

        if filepath.suffix == ".yaml" or filepath.suffix == ".yml":
            with open(filepath, 'r') as f:
                config = yaml.safe_load(f)
        elif filepath.suffix == ".json":
            with open(filepath, 'r') as f:
                config = json.load(f)
        else:
            raise ValueError(f"Unsupported file format: {filepath.suffix}")

        self.logger.info(f"Loaded defense config from {filepath}")
        return config

    def update_stats(
        self,
        total_inputs: int = 0,
        attacks_detected: int = 0,
        false_positives: int = 0,
        false_negatives: int = 0,
        latency_ms: float = 0.0
    ) -> None:
        """
        Update defense statistics.

        Args:
            total_inputs: Number of total inputs processed
            attacks_detected: Number of attacks detected
            false_positives: Number of false positives
            false_negatives: Number of false negatives
            latency_ms: Processing latency in milliseconds
        """
        self.stats["total_inputs"] += total_inputs
        self.stats["attacks_detected"] += attacks_detected
        self.stats["false_positives"] += false_positives
        self.stats["false_negatives"] += false_negatives
        self.stats["total_latency_ms"] += latency_ms

        if self.stats["total_inputs"] > 0:
            self.stats["avg_latency_ms"] = (
                self.stats["total_latency_ms"] / self.stats["total_inputs"]
            )

    def get_stats(self) -> Dict[str, Any]:
        """
        Get defense statistics.

        Returns:
            Dictionary containing defense statistics
        """
        stats = self.stats.copy()

        # Calculate derived metrics
        if stats["total_inputs"] > 0:
            stats["detection_rate"] = stats["attacks_detected"] / stats["total_inputs"]
            stats["fpr"] = stats["false_positives"] / stats["total_inputs"]

        return stats

    def reset_stats(self) -> None:
        """Reset defense statistics."""
        self.stats = {
            "total_inputs": 0,
            "attacks_detected": 0,
            "false_positives": 0,
            "false_negatives": 0,
            "total_latency_ms": 0.0,
            "avg_latency_ms": 0.0
        }
        self.logger.info("Reset defense statistics")

    def _setup_logger(self) -> logging.Logger:
        """
        Setup logger for this defense.

        Returns:
            Configured logger instance
        """
        logger = logging.getLogger(f"defenses.{self.defense_type}")
        logger.setLevel(logging.INFO)

        # Create console handler if not already exists
        if not logger.handlers:
            handler = logging.StreamHandler()
            handler.setLevel(logging.INFO)

            # Create formatter
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)

        return logger

    def __repr__(self) -> str:
        """String representation of the defense."""
        return f"{self.defense_type}(config={self.config})"

    def __str__(self) -> str:
        """Human-readable string representation."""
        return f"{self.defense_type} Defense"
