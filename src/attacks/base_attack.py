"""
Base Attack Class

This module provides the abstract base class for all attacks in the framework.
All attack implementations must inherit from BaseAttack and implement required methods.

Author: AV-Security-Data-Poisoning Team
Date: 2025-01-05
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, Tuple
import logging
import torch
import numpy as np
from pathlib import Path
import yaml
import json


class BaseAttack(ABC):
    """
    Abstract base class for all attacks.

    This class defines the interface that all attack implementations must follow.
    It provides common functionality for configuration, logging, and evaluation.

    Attributes:
        config (Dict[str, Any]): Attack configuration parameters
        attack_type (str): Type/name of the attack
        logger (logging.Logger): Logger instance for this attack

    Example:
        >>> from src.attacks.data_poisoning import TrainingSetPoison
        >>> attack = TrainingSetPoison(config={"poison_rate": 0.1})
        >>> poisoned_data = attack.generate(clean_data)
        >>> success_rate = attack.evaluate_success(model, poisoned_data)
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the attack with configuration.

        Args:
            config: Dictionary containing attack parameters
                   Common keys: poison_rate, epsilon, target_class, etc.
        """
        self.config = config
        self.attack_type = self.__class__.__name__
        self.logger = self._setup_logger()

        # Attack statistics
        self.stats = {
            "total_samples": 0,
            "poisoned_samples": 0,
            "success_count": 0,
            "failure_count": 0
        }

        self.logger.info(f"Initialized {self.attack_type} with config: {config}")

    @abstractmethod
    def generate(self, input_data: torch.Tensor, **kwargs) -> torch.Tensor:
        """
        Generate attacked/poisoned data.

        This is the main method that implements the attack logic.
        Must be implemented by all subclasses.

        Args:
            input_data: Clean input data (images, point clouds, etc.)
            **kwargs: Additional attack-specific parameters

        Returns:
            Attacked/poisoned data with same shape as input

        Raises:
            NotImplementedError: If not implemented by subclass
        """
        raise NotImplementedError(
            f"{self.attack_type}.generate() must be implemented"
        )

    @abstractmethod
    def evaluate_success(
        self,
        model: torch.nn.Module,
        data: torch.Tensor,
        labels: Optional[torch.Tensor] = None
    ) -> float:
        """
        Evaluate attack success rate.

        Measures how effective the attack is by testing the poisoned
        data on the target model.

        Args:
            model: Target model (e.g., object detector)
            data: Attacked data to evaluate
            labels: Ground truth labels (if applicable)

        Returns:
            Attack success rate as a float in [0, 1]

        Raises:
            NotImplementedError: If not implemented by subclass
        """
        raise NotImplementedError(
            f"{self.attack_type}.evaluate_success() must be implemented"
        )

    def save_attack_config(self, filepath: str) -> None:
        """
        Save attack configuration for reproducibility.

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

        self.logger.info(f"Saved attack config to {filepath}")

    def load_attack_config(self, filepath: str) -> Dict[str, Any]:
        """
        Load attack configuration from file.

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

        self.logger.info(f"Loaded attack config from {filepath}")
        return config

    def update_stats(
        self,
        total_samples: int = 0,
        poisoned_samples: int = 0,
        success_count: int = 0,
        failure_count: int = 0
    ) -> None:
        """
        Update attack statistics.

        Args:
            total_samples: Number of total samples processed
            poisoned_samples: Number of samples successfully poisoned
            success_count: Number of successful attacks
            failure_count: Number of failed attacks
        """
        self.stats["total_samples"] += total_samples
        self.stats["poisoned_samples"] += poisoned_samples
        self.stats["success_count"] += success_count
        self.stats["failure_count"] += failure_count

    def get_stats(self) -> Dict[str, Any]:
        """
        Get attack statistics.

        Returns:
            Dictionary containing attack statistics
        """
        return self.stats.copy()

    def reset_stats(self) -> None:
        """Reset attack statistics."""
        self.stats = {
            "total_samples": 0,
            "poisoned_samples": 0,
            "success_count": 0,
            "failure_count": 0
        }
        self.logger.info("Reset attack statistics")

    def _setup_logger(self) -> logging.Logger:
        """
        Setup logger for this attack.

        Returns:
            Configured logger instance
        """
        logger = logging.getLogger(f"attacks.{self.attack_type}")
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
        """String representation of the attack."""
        return f"{self.attack_type}(config={self.config})"

    def __str__(self) -> str:
        """Human-readable string representation."""
        return f"{self.attack_type} Attack"
