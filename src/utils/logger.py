"""
Logger Utility

This module provides a centralized logging configuration for the entire project.
Supports console and file logging with colored output and multiple log levels.

Author: AV-Security-Data-Poisoning Team
Date: 2025-01-05
"""

import logging
import sys
from pathlib import Path
from typing import Optional
from datetime import datetime
import colorlog


class Logger:
    """
    Centralized logger configuration.

    Provides console and file logging with colored output and
    configurable log levels.

    Example:
        >>> logger = Logger.get_logger(__name__)
        >>> logger.info("Starting experiment...")
        >>> logger.warning("GPU not available, using CPU")
        >>> logger.error("Dataset not found!")
    """

    _loggers = {}  # Cache loggers

    @staticmethod
    def get_logger(
        name: str,
        level: str = "INFO",
        log_file: Optional[str] = None,
        console: bool = True
    ) -> logging.Logger:
        """
        Get or create a logger instance.

        Args:
            name: Logger name (usually __name__)
            level: Log level ('DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL')
            log_file: Optional file path for file logging
            console: Whether to log to console

        Returns:
            Configured logger instance
        """
        # Return cached logger if exists
        cache_key = f"{name}_{level}_{log_file}_{console}"
        if cache_key in Logger._loggers:
            return Logger._loggers[cache_key]

        # Create new logger
        logger = logging.getLogger(name)
        logger.setLevel(getattr(logging, level.upper()))
        logger.propagate = False  # Don't propagate to root logger

        # Remove existing handlers
        logger.handlers = []

        # Console handler with colors
        if console:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(getattr(logging, level.upper()))

            # Colored formatter
            console_formatter = colorlog.ColoredFormatter(
                '%(log_color)s%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S',
                log_colors={
                    'DEBUG': 'cyan',
                    'INFO': 'green',
                    'WARNING': 'yellow',
                    'ERROR': 'red',
                    'CRITICAL': 'red,bg_white',
                },
                reset=True,
                style='%'
            )
            console_handler.setFormatter(console_formatter)
            logger.addHandler(console_handler)

        # File handler (plain text, no colors)
        if log_file:
            log_path = Path(log_file)
            log_path.parent.mkdir(parents=True, exist_ok=True)

            file_handler = logging.FileHandler(log_path)
            file_handler.setLevel(getattr(logging, level.upper()))

            file_formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            file_handler.setFormatter(file_formatter)
            logger.addHandler(file_handler)

        # Cache logger
        Logger._loggers[cache_key] = logger

        return logger

    @staticmethod
    def setup_experiment_logger(
        experiment_name: str,
        log_dir: str = "logs",
        level: str = "INFO"
    ) -> logging.Logger:
        """
        Setup logger for an experiment with timestamped log file.

        Args:
            experiment_name: Name of the experiment
            log_dir: Directory to store log files
            level: Log level

        Returns:
            Configured logger for the experiment
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = f"{log_dir}/{experiment_name}_{timestamp}.log"

        logger = Logger.get_logger(
            name=experiment_name,
            level=level,
            log_file=log_file,
            console=True
        )

        logger.info("=" * 60)
        logger.info(f"Experiment: {experiment_name}")
        logger.info(f"Timestamp: {timestamp}")
        logger.info(f"Log file: {log_file}")
        logger.info("=" * 60)

        return logger

    @staticmethod
    def log_system_info(logger: logging.Logger) -> None:
        """
        Log system information (CPU, RAM, GPU, etc.).

        Args:
            logger: Logger instance to use
        """
        import platform
        import psutil
        import torch

        logger.info("=" * 60)
        logger.info("System Information")
        logger.info("=" * 60)

        # Platform info
        logger.info(f"OS: {platform.system()} {platform.release()}")
        logger.info(f"Platform: {platform.platform()}")
        logger.info(f"Machine: {platform.machine()}")
        logger.info(f"Processor: {platform.processor()}")

        # CPU info
        logger.info(f"CPU Cores: {psutil.cpu_count(logical=False)} physical, "
                   f"{psutil.cpu_count(logical=True)} logical")
        logger.info(f"CPU Frequency: {psutil.cpu_freq().current:.2f} MHz")

        # RAM info
        ram = psutil.virtual_memory()
        logger.info(f"RAM: {ram.total / (1024**3):.2f} GB total, "
                   f"{ram.available / (1024**3):.2f} GB available")

        # Disk info
        disk = psutil.disk_usage('/')
        logger.info(f"Disk: {disk.total / (1024**3):.2f} GB total, "
                   f"{disk.free / (1024**3):.2f} GB free")

        # PyTorch info
        logger.info(f"PyTorch Version: {torch.__version__}")
        logger.info(f"CUDA Available: {torch.cuda.is_available()}")

        if torch.cuda.is_available():
            logger.info(f"CUDA Version: {torch.version.cuda}")
            logger.info(f"GPU: {torch.cuda.get_device_name(0)}")
            logger.info(f"GPU Memory: {torch.cuda.get_device_properties(0).total_memory / (1024**3):.2f} GB")
        else:
            logger.info("Running on CPU (no GPU detected)")

        logger.info("=" * 60)

    @staticmethod
    def log_config(logger: logging.Logger, config: dict, title: str = "Configuration") -> None:
        """
        Log configuration dictionary in a formatted way.

        Args:
            logger: Logger instance to use
            config: Configuration dictionary
            title: Title for the configuration section
        """
        import json

        logger.info("=" * 60)
        logger.info(title)
        logger.info("=" * 60)
        logger.info(json.dumps(config, indent=2))
        logger.info("=" * 60)


# Convenience functions
def get_logger(name: str, level: str = "INFO") -> logging.Logger:
    """
    Convenience function to get a logger.

    Args:
        name: Logger name (usually __name__)
        level: Log level

    Returns:
        Configured logger
    """
    return Logger.get_logger(name, level)


def setup_experiment_logger(experiment_name: str) -> logging.Logger:
    """
    Convenience function to setup experiment logger.

    Args:
        experiment_name: Name of the experiment

    Returns:
        Configured experiment logger
    """
    return Logger.setup_experiment_logger(experiment_name)
