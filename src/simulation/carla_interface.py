"""
CARLA Simulator Interface

This module provides a high-level wrapper for the CARLA simulator API,
handling connection, actor spawning, and sensor management.

Author: AV-Security-Data-Poisoning Team
Date: 2025-01-05
"""

import carla
import random
import time
import numpy as np
import logging
from typing import List, Dict, Optional, Tuple, Any
from pathlib import Path

from src.utils.logger import get_logger

logger = get_logger(__name__)


class CarlaInterface:
    """
    Interface for interacting with the CARLA simulator.
    """

    def __init__(
        self,
        host: str = "127.0.0.1",
        port: int = 2000,
        timeout: float = 10.0,
        map_name: str = "Town01"
    ):
        """
        Initialize connection to CARLA.

        Args:
            host: CARLA server host
            port: CARLA server port
            timeout: Connection timeout in seconds
            map_name: Name of the map to load
        """
        self.actors = []
        self.sensors = {}
        self.client = carla.Client(host, port)
        self.client.set_timeout(timeout)
        
        try:
            self.world = self.client.get_world()
            if map_name and not self.world.get_map().name.endswith(map_name):
                logger.info(f"Loading map {map_name}...")
                self.world = self.client.load_world(map_name)
        except Exception as e:
            logger.error(f"Failed to connect to CARLA server: {e}")
            raise

        self.blueprint_library = self.world.get_blueprint_library()
        self.map = self.world.get_map()
        
        logger.info(f"Connected to CARLA: {self.world.get_map().name}")

    def spawn_vehicle(
        self,
        model: str = "vehicle.tesla.model3",
        transform: Optional[carla.Transform] = None,
        autopilot: bool = False,
        role_name: str = "ego_vehicle"
    ) -> carla.Vehicle:
        """
        Spawn a vehicle in the world.

        Args:
            model: Blueprint ID of the vehicle
            transform: Spawn location and rotation
            autopilot: Whether to enable autopilot
            role_name: Name for the vehicle role

        Returns:
            Spawned vehicle actor
        """
        blueprint = self.blueprint_library.find(model)
        blueprint.set_attribute('role_name', role_name)

        if transform is None:
            spawn_points = self.map.get_spawn_points()
            transform = random.choice(spawn_points) if spawn_points else carla.Transform()

        vehicle = self.world.try_spawn_actor(blueprint, transform)
        
        if vehicle is not None:
            vehicle.set_autopilot(autopilot)
            self.actors.append(vehicle)
            logger.info(f"Spawned vehicle {model} at {transform.location}")
            return vehicle
        else:
            logger.error(f"Failed to spawn vehicle {model}")
            return None

    def setup_sensor(
        self,
        sensor_type: str,
        transform: carla.Transform,
        attach_to: carla.Actor,
        attributes: Optional[Dict[str, str]] = None,
        callback: Optional[Any] = None
    ) -> carla.Sensor:
        """
        Attach a sensor to an actor.

        Args:
            sensor_type: Blueprint ID of the sensor (e.g., 'sensor.camera.rgb')
            transform: Relative transform to the parent actor
            attach_to: Parent actor
            attributes: Sensor attributes (e.g., image_size_x)
            callback: Function to call when data is received

        Returns:
            Spawned sensor actor
        """
        blueprint = self.blueprint_library.find(sensor_type)
        
        if attributes:
            for key, value in attributes.items():
                blueprint.set_attribute(key, str(value))

        sensor = self.world.spawn_actor(
            blueprint,
            transform,
            attach_to=attach_to
        )

        if callback:
            sensor.listen(callback)
        
        sensor_id = f"{sensor_type}_{len(self.sensors)}"
        self.sensors[sensor_id] = sensor
        self.actors.append(sensor)
        
        logger.info(f"Setup sensor {sensor_type} attached to {attach_to.type_id}")
        return sensor

    def set_weather(self, weather_params: carla.WeatherParameters):
        """Set world weather."""
        self.world.set_weather(weather_params)
        logger.info("Updated weather parameters")

    def cleanup(self):
        """Destroy all spawned actors."""
        for actor in self.actors:
            if actor.is_alive:
                actor.destroy()
        self.actors = []
        self.sensors = {}
        logger.info("Cleaned up all actors")

    def __del__(self):
        self.cleanup()


# Helper functions for data processing
def process_rgb_image(image: carla.Image) -> np.ndarray:
    """Convert CARLA image to numpy array (BGRA -> RGB)."""
    array = np.frombuffer(image.raw_data, dtype=np.dtype("uint8"))
    array = np.reshape(array, (image.height, image.width, 4))
    array = array[:, :, :3]  # Remove alpha channel
    return array[:, :, ::-1]  # BGR to RGB


def process_lidar_data(data: carla.LidarMeasurement) -> np.ndarray:
    """Convert CARLA LiDAR data to numpy array."""
    points = np.frombuffer(data.raw_data, dtype=np.dtype('f4'))
    points = np.reshape(points, (int(points.shape[0] / 4), 4))
    return points
