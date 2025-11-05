"""
Configuration Loader Utility

This module provides functionality to load and manage configuration files
(YAML, JSON) for experiments, attacks, defenses, and models.

Author: AV-Security-Data-Poisoning Team
Date: 2025-01-05
"""

import os
import yaml
import json
from pathlib import Path
from typing import Dict, Any, Optional, Union
import logging


logger = logging.getLogger(__name__)


class ConfigLoader:
    """
    Configuration loader for YAML and JSON files.

    Supports nested configurations, environment variable substitution,
    and default value handling.

    Example:
        >>> config = ConfigLoader.load_config("config/attacks/gps_spoofing.yaml")
        >>> epsilon = config.get("attack", {}).get("epsilon", 0.031)
    """

    @staticmethod
    def load_config(filepath: Union[str, Path]) -> Dict[str, Any]:
        """
        Load configuration from YAML or JSON file.

        Args:
            filepath: Path to configuration file

        Returns:
            Configuration dictionary

        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file format is not supported
        """
        filepath = Path(filepath)

        if not filepath.exists():
            raise FileNotFoundError(f"Config file not found: {filepath}")

        # Load based on extension
        if filepath.suffix in [".yaml", ".yml"]:
            return ConfigLoader._load_yaml(filepath)
        elif filepath.suffix == ".json":
            return ConfigLoader._load_json(filepath)
        else:
            raise ValueError(
                f"Unsupported config format: {filepath.suffix}. "
                "Use .yaml, .yml, or .json"
            )

    @staticmethod
    def _load_yaml(filepath: Path) -> Dict[str, Any]:
        """Load YAML configuration file."""
        try:
            with open(filepath, 'r') as f:
                config = yaml.safe_load(f)
            logger.info(f"Loaded YAML config from {filepath}")
            return config or {}
        except yaml.YAMLError as e:
            logger.error(f"Error parsing YAML file {filepath}: {e}")
            raise

    @staticmethod
    def _load_json(filepath: Path) -> Dict[str, Any]:
        """Load JSON configuration file."""
        try:
            with open(filepath, 'r') as f:
                config = json.load(f)
            logger.info(f"Loaded JSON config from {filepath}")
            return config
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing JSON file {filepath}: {e}")
            raise

    @staticmethod
    def save_config(
        config: Dict[str, Any],
        filepath: Union[str, Path],
        format: str = "yaml"
    ) -> None:
        """
        Save configuration to file.

        Args:
            config: Configuration dictionary to save
            filepath: Path to save configuration
            format: File format ('yaml' or 'json')
        """
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)

        if format == "yaml":
            with open(filepath, 'w') as f:
                yaml.dump(config, f, default_flow_style=False, sort_keys=False)
        elif format == "json":
            with open(filepath, 'w') as f:
                json.dump(config, f, indent=2)
        else:
            raise ValueError(f"Unsupported format: {format}")

        logger.info(f"Saved config to {filepath}")

    @staticmethod
    def merge_configs(*configs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Merge multiple configuration dictionaries.

        Later configs override earlier ones.

        Args:
            *configs: Variable number of config dictionaries

        Returns:
            Merged configuration dictionary
        """
        merged = {}
        for config in configs:
            merged = ConfigLoader._deep_merge(merged, config)
        return merged

    @staticmethod
    def _deep_merge(base: Dict, update: Dict) -> Dict:
        """
        Deep merge two dictionaries.

        Args:
            base: Base dictionary
            update: Dictionary to merge into base

        Returns:
            Merged dictionary
        """
        result = base.copy()
        for key, value in update.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = ConfigLoader._deep_merge(result[key], value)
            else:
                result[key] = value
        return result

    @staticmethod
    def get_nested(
        config: Dict[str, Any],
        keys: str,
        default: Any = None,
        separator: str = "."
    ) -> Any:
        """
        Get nested value from configuration using dot notation.

        Args:
            config: Configuration dictionary
            keys: Dot-separated keys (e.g., "attack.epsilon")
            default: Default value if key not found
            separator: Key separator (default: ".")

        Returns:
            Value at nested key or default

        Example:
            >>> config = {"attack": {"epsilon": 0.031, "steps": 10}}
            >>> epsilon = ConfigLoader.get_nested(config, "attack.epsilon")
            >>> print(epsilon)  # 0.031
        """
        keys_list = keys.split(separator)
        value = config

        for key in keys_list:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default

        return value

    @staticmethod
    def validate_config(
        config: Dict[str, Any],
        required_keys: list,
        config_name: str = "config"
    ) -> None:
        """
        Validate that configuration contains required keys.

        Args:
            config: Configuration to validate
            required_keys: List of required keys (supports dot notation)
            config_name: Name of config for error messages

        Raises:
            ValueError: If required keys are missing
        """
        missing_keys = []

        for key in required_keys:
            value = ConfigLoader.get_nested(config, key)
            if value is None:
                missing_keys.append(key)

        if missing_keys:
            raise ValueError(
                f"{config_name} missing required keys: {missing_keys}"
            )

        logger.info(f"Config validation passed for {config_name}")


# Convenience function
def load_config(filepath: Union[str, Path]) -> Dict[str, Any]:
    """
    Convenience function to load configuration.

    Args:
        filepath: Path to configuration file

    Returns:
        Configuration dictionary
    """
    return ConfigLoader.load_config(filepath)
