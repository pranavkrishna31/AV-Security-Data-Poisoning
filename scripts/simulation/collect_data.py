"""
Data Collection Script for CARLA

This script spawns a vehicle in CARLA, attaches a camera, and records
sensor data for training and validation.

Author: AV-Security-Data-Poisoning Team
Date: 2025-01-05
"""

import os
import time
import cv2
import numpy as np
import argparse
from pathlib import Path
from src.simulation.carla_interface import CarlaInterface, process_rgb_image
from src.utils.logger import get_logger

logger = get_logger(__name__)


def run_data_collection(args):
    """
    Main data collection loop.
    """
    # Create output directory
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Initialize CARLA
    carla_sim = CarlaInterface(host=args.host, port=args.port, map_name=args.map)
    
    try:
        # Spawn ego vehicle
        ego_vehicle = carla_sim.spawn_vehicle(autopilot=True)
        if not ego_vehicle:
            return

        # Setup camera
        import carla
        camera_transform = carla.Transform(carla.Location(x=1.5, z=2.4))
        camera_attributes = {
            'image_size_x': str(args.width),
            'image_size_y': str(args.height),
            'fov': '90'
        }
        
        frame_count = 0
        
        def camera_callback(image):
            nonlocal frame_count
            if frame_count % args.skip_frames == 0:
                img_array = process_rgb_image(image)
                img_path = output_dir / f"frame_{frame_count:06d}.jpg"
                cv2.imwrite(str(img_path), cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR))
            frame_count += 1

        carla_sim.setup_sensor(
            'sensor.camera.rgb',
            camera_transform,
            attach_to=ego_vehicle,
            attributes=camera_attributes,
            callback=camera_callback
        )

        logger.info(f"Starting data collection. Saving to {output_dir}")
        logger.info("Press Ctrl+C to stop...")
        
        while frame_count < args.num_frames:
            time.sleep(0.1)
            
    except KeyboardInterrupt:
        logger.info("Data collection interrupted by user.")
    finally:
        carla_sim.cleanup()
        logger.info("Cleanup complete.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="CARLA Data Collection")
    parser.add_argument("--host", default="127.0.0.1", help="CARLA host")
    parser.add_argument("--port", type=int, default=2000, help="CARLA port")
    parser.add_argument("--map", default="Town01", help="CARLA map name")
    parser.add_argument("--output_dir", default="data/raw/carla_collected", help="Output directory")
    parser.add_argument("--num_frames", type=int, default=1000, help="Number of frames to collect")
    parser.add_argument("--skip_frames", type=int, default=10, help="Save every Nth frame")
    parser.add_argument("--width", type=int, default=800, help="Image width")
    parser.add_argument("--height", type=int, default=600, help="Image height")
    
    args = parser.parse_args()
    run_data_collection(args)
