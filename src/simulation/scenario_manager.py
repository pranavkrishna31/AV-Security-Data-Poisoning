"""
Scenario Manager for CARLA

This module manages the definition and execution of driving scenarios 
for testing AV robustness against attacks and evaluation of defenses.

Author: AV-Security-Data-Poisoning Team
Date: 2025-01-05
"""

import carla
import time
import random
import logging
from typing import List, Dict, Optional, Any
from src.simulation.carla_interface import CarlaInterface
from src.utils.logger import get_logger

logger = get_logger(__name__)

class ScenarioManager:
    """
    Manages the lifecycle of standard driving scenarios in CARLA.
    """

    def __init__(self, interface: CarlaInterface):
        """
        Initialize the manager.
        
        Args:
            interface: An initialized CarlaInterface instance.
        """
        self.interface = interface
        self.world = interface.world
        self.map = interface.map
        
        self.ego_vehicle = None
        self.other_actors = []

    def setup_urban_scenario_1(self):
        """
        Scenario 1: Simple Urban Intersection (Town01)
        Ego vehicle drives through an intersection with light traffic.
        """
        logger.info("Setting up Scenario 1: Urban Intersection (Town01)")
        
        # 1. Weather: Cloudy Noon (Better for visibility)
        self.interface.set_weather(carla.WeatherParameters.CloudyNoon)
        
        # 2. Spawn Ego Vehicle
        spawn_points = self.map.get_spawn_points()
        # spawn_points[5] is a great long stretch in Town01
        ego_spawn = spawn_points[5] 
        self.ego_vehicle = self.interface.spawn_vehicle(role_name="ego_vehicle", transform=ego_spawn, autopilot=True)
        
        # Force all traffic lights to stay GREEN for the duration of the demo
        traffic_lights = self.world.get_actors().filter('traffic.traffic_light')
        for tl in traffic_lights:
            tl.set_state(carla.TrafficLightState.Green)
            tl.set_green_time(1000.0) # Stay green for 1000 seconds
        
        # 3. Spawn NO background traffic for a clear demo path
        self._spawn_random_traffic(n_vehicles=0, n_pedestrians=0)
        
        return self.ego_vehicle

    def setup_urban_scenario_2(self):
        """
        Scenario 2: Pedestrian Crossing (Town01)
        Ego vehicle encounters pedestrians crossing the road.
        """
        logger.info("Setting up Scenario 2: Pedestrian Crossing")
        
        # 1. Weather: Soft Rain
        self.interface.set_weather(carla.WeatherParameters.SoftRainNoon)
        
        # 2. Spawn Ego
        spawn_points = self.map.get_spawn_points()
        ego_spawn = spawn_points[10] # Town01
        self.ego_vehicle = self.interface.spawn_vehicle(role_name="ego_vehicle", transform=ego_spawn, autopilot=True)
        
        # 3. Spawn real pedestrians in front of the car
        blueprint_library = self.world.get_blueprint_library()
        ped_bps = blueprint_library.filter("walker.pedestrian.*")
        
        # Calculate a point 15 meters in front of the ego vehicle
        fwd = ego_spawn.get_forward_vector()
        start_loc = ego_spawn.location + fwd * 15.0
        
        # Spawn a group of 5 pedestrians in a line
        for i in range(5):
            bp = random.choice(ped_bps)
            # Offset each pedestrian slightly to the side to create a line
            offset = carla.Location(y=(i - 2) * 1.5) 
            spawn_loc = start_loc + offset
            spawn_loc.z += 1.0 # Lift slightly to avoid ground collision
            
            transform = carla.Transform(spawn_loc, carla.Rotation())
            walker = self.world.try_spawn_actor(bp, transform)
            
            if walker:
                self.other_actors.append(walker)
                self.interface.actors.append(walker) # Register for auto-cleanup
                logger.info(f"Spawned pedestrian {walker.id} at {spawn_loc}")
        
        return self.ego_vehicle

    def setup_urban_scenario_3(self):
        """
        Scenario 3: Dense City Traffic (Town03)
        Ego vehicle in complex urban environment with high density.
        """
        logger.info("Setting up Scenario 3: Dense City Traffic (Town03)")
        
        # Ensure we are in Town03
        if "Town03" not in self.world.get_map().name:
            logger.warning("Scenario 3 requires Town03. Loading Town03...")
            # Load world with extended timeout (map loading can be slow)
            self.interface.client.set_timeout(30.0)  # 30 second timeout for map loading
            self.interface.client.load_world("Town03")
            
            # Wait for world to be ready
            import time
            time.sleep(2.0)
            
            # Update Interface references because world object changed
            self.interface.world = self.interface.client.get_world()
            self.interface.map = self.interface.world.get_map()
            self.interface.blueprint_library = self.interface.world.get_blueprint_library()
            
            # Reset timeout to normal
            self.interface.client.set_timeout(10.0)
            logger.info("Successfully loaded Town03")
            # Clear actor lists as new world starts fresh
            self.interface.actors = []
            self.interface.sensors = {}
            # Update local references
            self.world = self.interface.world
            self.map = self.interface.map
        
        # 1. Weather: Cloudy Noon
        self.interface.set_weather(carla.WeatherParameters.CloudyNoon)
        
        # 2. Spawn Ego
        spawn_points = self.map.get_spawn_points()
        ego_spawn = random.choice(spawn_points)
        self.ego_vehicle = self.interface.spawn_vehicle(role_name="ego_vehicle", transform=ego_spawn, autopilot=True)
        
        # 3. High density traffic
        self._spawn_random_traffic(n_vehicles=30, n_pedestrians=20)
        
        return self.ego_vehicle

    def setup_urban_scenario_4(self):
        """
        Scenario 4: Limited Visibility - Fog (Town01)
        Ego vehicle navigating in heavy fog.
        """
        logger.info("Setting up Scenario 4: Foggy Navigation")
        
        # 1. Weather: Heavy Fog
        weather = carla.WeatherParameters(
            cloudiness=80.0,
            precipitation=0.0,
            sun_altitude_angle=20.0,
            fog_density=80.0,
            fog_distance=5.0
        )
        self.interface.set_weather(weather)
        
        # 2. Spawn Ego
        spawn_points = self.map.get_spawn_points()
        ego_spawn = random.choice(spawn_points)
        self.ego_vehicle = self.interface.spawn_vehicle(role_name="ego_vehicle", transform=ego_spawn, autopilot=True)
        
        self._spawn_random_traffic(n_vehicles=8, n_pedestrians=5)
        
        return self.ego_vehicle

    def setup_urban_scenario_5(self):
        """
        Scenario 5: Night Driving (Town03)
        Ego vehicle in urban night settings.
        """
        logger.info("Setting up Scenario 5: Night Driving")
        
        # 1. Weather: Night

        
        self.interface.set_weather(carla.WeatherParameters.ClearNight)
        
        # 2. Spawn Ego
        spawn_points = self.map.get_spawn_points()
        ego_spawn = random.choice(spawn_points)
        self.ego_vehicle = self.interface.spawn_vehicle(role_name="ego_vehicle", transform=ego_spawn, autopilot=True)
        
        self._spawn_random_traffic(n_vehicles=10, n_pedestrians=5)
        
        return self.ego_vehicle

    def setup_highway_scenario_1(self):
        """Scenario 6: High-Speed Cruising (Town04 - Highway)"""
        logger.info("Setting up Scenario 6: Highway Cruising")
        # Town04 is the highway map in CARLA
        if "Town04" not in self.world.get_map().name:
            logger.warning("Scenario 6 requires Town04. Loading Town04...")
            self.interface.client.load_world("Town04")
            # Update Interface references because world object changed
            self.interface.world = self.interface.client.get_world()
            self.interface.map = self.interface.world.get_map()
            self.interface.blueprint_library = self.interface.world.get_blueprint_library()
            # Clear actor lists as new world starts fresh
            self.interface.actors = []
            self.interface.sensors = {}
            # Update local references
            self.world = self.interface.world
            self.map = self.interface.map

        self.interface.set_weather(carla.WeatherParameters.ClearNoon)
        self.ego_vehicle = self.interface.spawn_vehicle(role_name="ego_vehicle", autopilot=True)
        self._spawn_random_traffic(n_vehicles=20)
        return self.ego_vehicle

    def setup_adverse_scenario_1(self):
        """Scenario 11: Heavy Rain Storm (Town01)"""
        logger.info("Setting up Scenario 11: Heavy Rain Storm")
        self.interface.set_weather(carla.WeatherParameters.HardRainNoon)
        self.ego_vehicle = self.interface.spawn_vehicle(role_name="ego_vehicle", autopilot=True)
        return self.ego_vehicle

    def setup_highway_scenario_2(self):
        """Scenario 7: Lane Merging (Town04)"""
        logger.info("Setting up Scenario 7: Lane Merging")
        self.interface.set_weather(carla.WeatherParameters.ClearNoon)
        self.ego_vehicle = self.interface.spawn_vehicle(role_name="ego_vehicle", autopilot=True)
        return self.ego_vehicle

    def setup_highway_scenario_3(self):
        """Scenario 8: High Traffic Highway (Town04)"""
        self.interface.set_weather(carla.WeatherParameters.ClearNoon)
        self.ego_vehicle = self.interface.spawn_vehicle(role_name="ego_vehicle", autopilot=True)
        self._spawn_random_traffic(n_vehicles=50)
        return self.ego_vehicle

    def setup_highway_scenario_4(self):
        """Scenario 9: Highway Exit (Town04)"""
        return self.setup_highway_scenario_1()

    def setup_highway_scenario_5(self):
        """Scenario 10: Highway Night (Town04)"""
        self.interface.set_weather(carla.WeatherParameters.ClearNight)
        self.ego_vehicle = self.interface.spawn_vehicle(role_name="ego_vehicle", autopilot=True)
        return self.ego_vehicle

    def setup_adverse_scenario_2(self):
        """Scenario 12: Night Rain (Town03)"""
        self.interface.set_weather(carla.WeatherParameters.HardRainNight)
        self.ego_vehicle = self.interface.spawn_vehicle(role_name="ego_vehicle", autopilot=True)
        return self.ego_vehicle

    def setup_adverse_scenario_3(self):
        """Scenario 13: Midnight Storm (Town01)"""
        self.interface.set_weather(carla.WeatherParameters.CloudyNight)
        return self.setup_adverse_scenario_1()

    def setup_adverse_scenario_4(self):
        """Scenario 14: Sunset Rain (Town05)"""
        self.interface.set_weather(carla.WeatherParameters.SoftRainSunset)
        return self.ego_vehicle

    def setup_adverse_scenario_5(self):
        """Scenario 15: Morning Fog (Town01)"""
        self.interface.set_weather(carla.WeatherParameters.FadedFogMorning)
        return self.ego_vehicle

    def _spawn_random_traffic(self, n_vehicles: int, n_pedestrians: int):
        """Helper to fill the world with actors, avoiding overlaps."""
        blueprint_library = self.world.get_blueprint_library()
        vehicles_bps = blueprint_library.filter("vehicle.*")
        
        spawn_points = list(self.map.get_spawn_points())
        random.shuffle(spawn_points)
        
        # Remove points that are too close to the ego vehicle's current position
        if self.ego_vehicle:
            ego_loc = self.ego_vehicle.get_location()
            spawn_points = [p for p in spawn_points if p.location.distance(ego_loc) > 5.0]

        # Spawn Vehicles
        count = 0
        for i, transform in enumerate(spawn_points):
            if count >= n_vehicles:
                break
            
            bp = random.choice(vehicles_bps)
            actor = self.interface.spawn_vehicle(model=bp.id, transform=transform, autopilot=True, role_name=f"bg_vehicle_{count}")
            if actor:
                self.other_actors.append(actor)
                count += 1
                
        # Spawning walkers is more complex in CARLA (requires WalkerAIController)
        # For now, we log the intent. In a real sim, we'd use a dedicated helper.
        logger.info(f"Spawned {count} background vehicles. Pedestrians ({n_pedestrians}) targeted (placeholder).")

    def run_scenario(self, duration: float = 30.0):
        """Run the active scenario for a specified duration."""
        if not self.ego_vehicle:
            logger.error("No ego vehicle spawned for scenario!")
            return
            
        logger.info(f"Running scenario for {duration} seconds...")
        start_time = time.time()
        
        try:
            while time.time() - start_time < duration:
                self.world.tick()
                # Here we could record data or check for collisions
                time.sleep(0.1)
        except KeyboardInterrupt:
            logger.info("Scenario interrupted by user.")
        finally:
            logger.info("Scenario execution finished.")

    def cleanup(self):
        """Cleanup all actors."""
        self.interface.cleanup()
        self.ego_vehicle = None
        self.other_actors = []

if __name__ == "__main__":
    # Test script (requires running CARLA server)
    try:
        it = CarlaInterface()
        sm = ScenarioManager(it)
        sm.setup_urban_scenario_1()
        sm.run_scenario(5.0)
        sm.cleanup()
    except Exception as e:
        print(f"Simulation test failed (likely no CARLA server): {e}")
