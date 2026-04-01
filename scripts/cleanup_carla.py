import carla
import logging

def cleanup():
    try:
        client = carla.Client("127.0.0.1", 2000)
        client.set_timeout(10.0)
        world = client.get_world()
        
        # Disable sync mode if it was stuck
        settings = world.get_settings()
        settings.synchronous_mode = False
        world.apply_settings(settings)
        
        # Destroy all actors
        actors = world.get_actors()
        for actor in actors:
            if actor.type_id.startswith("vehicle.") or actor.type_id.startswith("sensor.") or actor.type_id.startswith("walker."):
                actor.destroy()
        
        print("Successfully cleaned up all actors and reset CARLA.")
    except Exception as e:
        print(f"Cleanup failed: {e}")

if __name__ == "__main__":
    cleanup()
